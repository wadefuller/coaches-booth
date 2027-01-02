"""Tested answers to the three question shapes people ask most.

`leaders`, `fantasy_finish` and `streak` build their SQL from fixed templates,
so the same question always runs the same query. Each returns the assumptions it
made, the result, any note that would change the answer, and the SQL.

Callers' values are always bound as parameters. The only text spliced into SQL
is a metric expression from metrics.yaml or a column name checked against the
table.
"""

from __future__ import annotations

import difflib
import json
import math
import statistics
import re

from . import metrics, names, tools

SCORINGS = {"half": "half-PPR", "ppr": "full PPR", "std": "standard"}
FANTASY_POSITIONS = ("QB", "RB", "WR", "TE")
SEASON_TYPES = {"REG": "regular season", "POST": "playoffs"}
FULL_SEASON_WEEKS = 17


class BadRequest(ValueError):
    """The question can't be answered as asked; the message says what would work."""


def _scalar(wh: tools.Warehouse, sql: str, params=None):
    row = wh.con.execute(sql, params or {}).fetchone()
    return row[0] if row else None


def _choice(value: str, allowed, label: str) -> str:
    for a in allowed:
        if value.strip().lower() == a.lower():
            return a
    raise BadRequest(f"{label} must be one of {', '.join(allowed)}; got {value!r}.")


def _season(wh: tools.Warehouse, season: int | None) -> int:
    lo, hi = wh.con.execute(
        "SELECT (SELECT min(season) FROM player_stats_week), current_season FROM warehouse_meta"
    ).fetchone()
    if season is None:
        return hi
    if not lo <= season <= hi:
        raise BadRequest(f"No data for {season}; the warehouse covers {lo}-{hi}.")
    return season


def _season_label(wh: tools.Warehouse, season: int) -> str:
    cur, week, through, done = wh.con.execute(
        "SELECT current_season, last_week_with_stats, stats_through, regular_season_complete "
        "FROM warehouse_meta"
    ).fetchone()
    if season == cur and not done:
        return f"{season} SO FAR (in progress: through week {week}, {through:%B %-d, %Y})"
    return f"{season}"


def _position_filter(wh: tools.Warehouse, position: str | None) -> tuple[str, dict]:
    """Match a fantasy position, an exact position, or a group such as DB."""
    if not position:
        return "TRUE", {}
    pos = position.strip().upper()
    known = _scalar(
        wh,
        "SELECT count(*) FROM player_season_stats s JOIN player_season_position p "
        "USING (player_id, season) WHERE $pos IN (p.fantasy_position, p.position, s.position_group)",
        {"pos": pos},
    )
    if not known:
        raise BadRequest(f"Unknown position {position!r}. Try QB, RB, WR, TE, DL, LB, DB, CB, K.")
    if pos in FANTASY_POSITIONS:
        return "p.fantasy_position = $pos", {"pos": pos}
    return "$pos IN (p.position, s.position_group)", {"pos": pos}


def _team(wh: tools.Warehouse, team: str) -> str:
    code = _scalar(wh, "SELECT canon_team($t)", {"t": team.strip().upper()})
    if not _scalar(wh, "SELECT count(*) FROM team_season_stats WHERE canon_team(team) = $t", {"t": code}):
        raise BadRequest(f"Unknown team {team!r}. Use an abbreviation such as DET, KC or SF.")
    return code


def _player(wh: tools.Warehouse, name: str, position: str | None, fantasy: bool) -> tuple[str, str]:
    hits = [h for h in names.resolve(wh.con, name) if h["games_played"]]
    if position:
        want = position.strip().upper()
        hits = [h for h in hits if h["position"] == want] or hits
    if fantasy:
        # Only these positions have fantasy ranks, so a lineman who shares the
        # name was never a possible answer.
        hits = [h for h in hits if _scalar(
            wh, "SELECT count(*) FROM fantasy_weekly WHERE player_id = $p", {"p": h["gsis_id"]})]
    if not hits:
        raise BadRequest(f"No player with stats matches {name!r}. Check the spelling; nicknames are not indexed.")
    if len(hits) > 1:
        who = "; ".join(f"{h['display_name']} ({h['position']}, {h['first_season']}-{h['last_season']})"
                        for h in hits)
        raise BadRequest(f"{name!r} matches several players: {who}. Ask which one is meant, "
                         "then pass `position`, or use run_sql with the player_id.")
    return hits[0]["gsis_id"], hits[0]["display_name"]


# The line of a streak report that holds a whole season's games, as JSON.
GAMES = "Every game that season, as [week, value]: "
# The line of a comparison that tells the page how to draw its 2x2.
GRID = "2x2 chart: "


_LABELS = {"epa": "EPA", "rz": "red zone", "cpoe": "CPOE", "adot": "average target depth", "pct": "percentage", "yds": "yards",
           "td": "touchdown", "tds": "touchdowns", "ppg": "points per game", "qb": "QB", "avg": "average"}


def chart_query(wh: tools.Warehouse, query: str, x: str | None = None, y: str | None = None) -> str:
    """run_sql, plus the line that has the page draw two of its columns as a 2x2.

    `compare` covers one season and named metrics. This covers the rest: several
    seasons at once, or a stat such as win percentage that only a query can count."""
    out = wh.run_sql(query)
    if not (x or y) or out.startswith("ERROR"):
        return out
    record = wh.log.records[-1]
    cols = [str(c) for c in record.columns]
    who = "player" if "player" in cols else "team"
    problem = None
    if x not in cols or y not in cols or x == y:
        problem = f"chart_x and chart_y must be two different columns of the result: {', '.join(cols)}"
    elif who not in cols:
        problem = "name the column holding each dot's name `player` or `team`"
    elif record.truncated:
        problem = "too many rows; add a minimum so fewer qualify"
    else:
        rows = [r for r in record.rows if r[cols.index(x)] is not None and r[cols.index(y)] is not None]
        if len(rows) < 4:
            problem = f"only {len(rows)} rows have both stats; lower the minimum"
    if problem is None:
        try:
            axes = [_query_axis(c, [float(r[cols.index(c)]) for r in rows]) for c in (x, y)]
        except (TypeError, ValueError):
            problem = "both columns must be plain numbers"
    if problem:
        return f"{out}\n\nNo chart was drawn: {problem}. Fix it and run it again."
    return f"{out}\n\n{GRID}{json.dumps({'x': axes[0], 'y': axes[1], 'who': who + 's'})}"


def _query_axis(col: str, vals: list[float]) -> dict:
    words = col.lower().split("_")
    # Rates come out of a query as fractions; the page shows them as percents.
    percent = bool({"rate", "pct", "percentage", "percent", "share"} & set(words)) and max(map(abs, vals)) <= 1
    return {"col": col, "name": " ".join(_LABELS.get(w, w) for w in words), "percent": percent,
            "rate": any(v != int(v) for v in vals), "middle": statistics.median(vals)}


def _run(wh: tools.Warehouse, sql: str, params: dict) -> tools.QueryRecord:
    record = wh.execute(sql, params)
    if record.error:
        raise BadRequest(f"query failed: {record.error}")
    return record


def _report(assumed: list[str], record: tools.QueryRecord, notes: list[str],
            games: dict | None = None, grid: dict | None = None) -> str:
    out = ["Assumptions: " + "; ".join(assumed) + "."]
    out += ["", tools.format_table(record) if record.rows else "(no matching rows)"]
    if notes:
        out += [""] + [f"Note: {n}" for n in notes]
    if grid:
        out += ["", GRID + json.dumps(grid)]
    if games:
        out += ["", GAMES + json.dumps(games)]
    out += ["", "SQL:", record.sql]
    if record.params:
        out.append(f"-- parameters: {record.params}")
    return "\n".join(out)


def _stat_columns(wh: tools.Warehouse, relation: str) -> list[str]:
    return [r[0] for r in wh.con.execute(
        "SELECT column_name FROM duckdb_columns() WHERE table_name = $t AND data_type IN "
        "('BIGINT','INTEGER','DOUBLE','FLOAT','SMALLINT','HUGEINT') "
        "AND column_name NOT IN ('season', 'week', 'games')", {"t": relation}).fetchall()]


def _find_metric(wh: tools.Warehouse, name: str) -> metrics.Metric:
    """A metric id, one of its synonyms, or a plain stat column."""
    want = " ".join(name.lower().replace("_", " ").split())
    _, items = metrics.load()
    for m in items:
        if want in {m.id.replace("_", " "), *(s.lower() for s in m.synonyms)}:
            return m
    columns = _stat_columns(wh, "player_season_stats")
    col = want.replace(" ", "_").replace("touchdowns", "tds")
    if col in columns and not col.startswith("fantasy_points"):
        return metrics.Metric(col, (), f"Season total of `{col}`.", "player_season_stats", col)
    close = difflib.get_close_matches(want.replace(" ", "_"), [m.id for m in items] + columns, 6, 0.5)
    raise BadRequest(f"Unknown metric {name!r}."
                     + (f" Closest: {', '.join(close)}." if close else "")
                     + f" Defined metrics: {', '.join(m.id for m in items)}; or any numeric "
                     "column of player_season_stats.")


TEAM_ONLY = {"points_for", "points_against", "wins", "losses", "ties"}


def _team_metric(wh: tools.Warehouse, name: str) -> metrics.Metric:
    """As _find_metric, plus the plain columns only teams have."""
    col = "_".join(name.lower().replace("_", " ").split())
    col = {"points_scored": "points_for", "points_allowed": "points_against"}.get(col, col)
    if col in _stat_columns(wh, "team_season_stats") and col not in {m.id for m in metrics.load()[1]}:
        return metrics.Metric(col, (), f"Season total of `{col}`.", "team_season_stats", col)
    return _find_metric(wh, name)


def _covered(wh: tools.Warehouse, m: metrics.Metric, season: int) -> None:
    if season in m.missing:
        raise BadRequest(f"No usable {m.id} data for {season}: it was not collected for "
                         f"{metrics.span(m.missing)}. Say so; do not work it out another way.")
    for col in m.columns & set(metrics.after_season()):
        last = _scalar(wh, f"SELECT max(season) FROM player_season_stats WHERE {col} > 0", {})
        if season > last:
            raise BadRequest(f"{m.id} for {season} comes out after the season ends. The latest is {last}. "
                             f"Say so, and answer for {last} if no season was asked for.")


# --------------------------------------------------------------- leaders ----
def leaders(
    wh: tools.Warehouse,
    metric: str,
    season: int | None = None,
    all_seasons: bool = False,
    position: str | None = None,
    team: str | None = None,
    season_type: str = "REG",
    scoring: str = "half",
    limit: int = 10,
    order: str = "highest",
    by: str | None = None,
) -> str:
    if by is not None:
        by = _choice(by, ("player", "team"), "by")
    m = _team_metric(wh, metric)
    if m.relation == "team_season_stats" and (m.id in {x.id for x in metrics.load()[1]} | TEAM_ONLY or by == "team"):
        if by == "player" or position:
            raise BadRequest(f"{m.id} is kept for teams, not players. Leave out position and by.")
        by = "team"
    elif by != "team":
        m = _find_metric(wh, metric)
    if m.id == "fantasy_finish":
        raise BadRequest("Use fantasy_finish for positional ranks.")
    order = _choice(order, ("highest", "lowest"), "order")
    if order == "lowest" and by != "team" and not m.volume and m.id != "fantasy_ppg":
        raise BadRequest(f"The lowest {m.id} is a tie at zero among everyone who barely played. "
                         "Query player_season_stats with a minimum workload, and say what it was.")
    scoring = _choice(scoring, SCORINGS, "scoring")
    season_type = _choice(season_type, SEASON_TYPES, "season_type")
    limit = max(1, min(int(limit), 50))
    pos_sql, params = _position_filter(wh, position)
    params |= {"stype": season_type, "limit": limit}
    assumed, notes = [f"{m.id} = {m.definition.rstrip('.')}"], []
    if m.low or order == "lowest":
        assumed.append(f"ranked from the {order}" + (" (lower is better)" if m.low else ""))

    if all_seasons:
        season_sql = f"s.season NOT IN ({', '.join(map(str, sorted(m.missing)))})" if m.missing else "TRUE"
        assumed.append("best single seasons since 1999, not career totals")
        if m.missing:
            assumed.append(f"no usable {m.id} data for {metrics.span(m.missing)}, so those seasons are left out")
        weeks = FULL_SEASON_WEEKS
    else:
        params["season"] = _season(wh, season)
        _covered(wh, m, params["season"])
        season_sql = "s.season = $season"
        assumed.append(_season_label(wh, params["season"]))
        weeks = _scalar(wh, "SELECT count(DISTINCT week) FROM player_stats_week "
                            "WHERE season = $s AND season_type = $t",
                        {"s": params["season"], "t": season_type}) or 0
    assumed.append(SEASON_TYPES[season_type])
    if by == "team":
        return _team_leaders(wh, m, season_sql, params, order, team, position, assumed)

    fantasy = m.relation.startswith("fantasy_")
    volume_sql = "TRUE"
    if fantasy:
        assumed.append(f"{SCORINGS[scoring]} scoring")
        source = f"""(SELECT player_id, season, season_type, NULL AS position_group,
                      any_value(player_display_name) AS player_display_name,
                      list_distinct(list(team)) AS teams, count(*) AS games,
                      sum(points_{scoring}) AS points
               FROM fantasy_weekly GROUP BY player_id, season, season_type)"""
        value = "s.points / s.games" if m.id == "fantasy_ppg" else "s.points"
        if m.id == "fantasy_ppg":
            params["min_volume"] = max(1, weeks // 2)
            volume_sql = "s.games >= $min_volume"
            assumed.append(f"minimum {params['min_volume']} games")
    else:
        source, value = "player_season_stats", f"({m.sql})"
        if m.volume:
            # A full-season minimum would exclude everyone in September.
            params["min_volume"] = math.ceil(m.minimum * min(1.0, weeks / FULL_SEASON_WEEKS))
            volume_sql = f"s.{m.volume} >= $min_volume"
            assumed.append(f"minimum {params['min_volume']} {m.volume.replace('_', ' ')}")

    team_sql = "TRUE"
    if team:
        params["team"] = _team(wh, team)
        team_sql = "list_contains(list_transform(s.teams, lambda x: canon_team(x)), $team)"
        assumed.append(f"players who appeared for {params['team']}")
        notes.append("a traded player's total includes games for other teams.")

    record = _run(wh, f"""
WITH base AS (
    SELECT s.player_display_name AS player, coalesce(p.fantasy_position, p.position) AS pos,
           array_to_string(s.teams, '/') AS team, s.season, s.games,
           round(({value})::DOUBLE, 3) AS value
    FROM {source} s
    JOIN player_season_position p USING (player_id, season)
    WHERE {season_sql} AND s.season_type = $stype
      AND {pos_sql} AND {team_sql} AND {volume_sql}
)
SELECT rank() OVER (ORDER BY value {"DESC" if order == "highest" else "ASC"}) AS rank, player, pos, team, season, games,
       value AS {m.id}
FROM base WHERE value IS NOT NULL
QUALIFY rank <= $limit
ORDER BY rank, player""".strip(), params)
    tied = [r for r in record.rows if r[0] == 1]
    if len(tied) > 1:
        notes.insert(0, f"{len(tied)} players are tied for first; name all of them.")
    return _report(assumed, record, notes)


def _team_leaders(wh, m, season_sql, params, order, team, position, assumed) -> str:
    """Every team counts, so there is no minimum and the lowest total means something."""
    if position or m.relation.startswith("fantasy_") or not m.columns - {m.volume} <= {
            *_stat_columns(wh, "team_season_stats"), "games"}:
        raise BadRequest(f"{m.id} isn't kept for teams{' by position' if position else ''}. Use by='player'.")
    pick = "rank <= $limit"
    if team:
        params["team"] = _team(wh, team)
        pick = "team = $team"
        assumed.append(f"{params['team']}'s rank among all teams")
        del params["limit"]
    record = _run(wh, f"""
SELECT rank() OVER (ORDER BY value {"DESC" if order == "highest" else "ASC"}) AS rank, team, season, games, value AS {m.id}
FROM (SELECT canon_team(s.team) AS team, s.season, s.games, round(({m.sql})::DOUBLE, 3) AS value
      FROM team_season_stats s WHERE {season_sql} AND s.season_type = $stype)
WHERE value IS NOT NULL
QUALIFY {pick}
ORDER BY rank, team, season""".strip(), params)
    tied = [r for r in record.rows if r[0] == 1]
    return _report(assumed + ["one row per team"], record,
                   [f"{len(tied)} teams are tied for first; name all of them."] if len(tied) > 1 else [])


# --------------------------------------------------------------- compare ----
# Who belongs on a 2x2, and how much they must have played over a full season.
GROUPS = {
    "QB": ("quarterbacks", ("QB",), "attempts", 200),
    "RB": ("running backs", ("RB",), "carries", 100),
    "WR/TE": ("wide receivers and tight ends", ("WR", "TE"), "targets", 50),
    "WR": ("wide receivers", ("WR",), "targets", 50),
    "TE": ("tight ends", ("TE",), "targets", 50),
    "DEF": ("defenders", (), "def_tackles_solo + s.def_tackles_with_assist + s.def_tackle_assists", 20),
}
SHORT_NAMES = {"average_pass_depth": "air yards per attempt", "average_depth_of_target": "air yards per target",
               "completion_percentage": "completion rate", "fantasy_ppg": "fantasy points per game",
               "passing_cpoe": "completion rate over expected", "epa_per_dropback": "EPA per dropback",
               "carries_inside_5": "carries inside the 5",
               "play_action_rate": "play-action rate", "three_and_out_rate": "three-and-out rate",
               "epa_vs_blitz": "EPA per dropback against the blitz", "epa_vs_man": "EPA per dropback against man coverage",
               "epa_vs_zone": "EPA per dropback against zone coverage",
               "yards_per_route_vs_man": "yards per route run against man coverage",
               "yards_per_route_vs_zone": "yards per route run against zone coverage",
               "time_to_throw": "average time to throw", "separation": "average separation",
               "turnover_worthy_rate": "turnover-worthy throw rate", "yac_over_expected": "yards after catch over expected",
               "red_zone_td_rate": "red zone touchdown rate", "starting_field_position": "average starting field position",
               "pass_rate_over_expected": "pass rate over expected", "no_huddle_rate": "no-huddle rate",
               "points_for": "points scored", "points_against": "points allowed"}
# The season total that says most about a player's year, shown with each dot.
MAIN_STAT = {"QB": "passing_yards", "RB": "rushing_yards", "WR/TE": "receiving_yards", "WR": "receiving_yards",
             "TE": "receiving_yards"}
OTHER_SIDE = 30  # a rate from the other side of a player's game, such as a QB's runs


def _family(m: metrics.Metric) -> str:
    cols = m.sql
    if m.family:
        return m.family
    if m.relation.startswith("fantasy_"):
        return "fantasy"
    if "def_" in cols and "tds" not in cols:
        return "DEF"
    if re.search(r"passing_|attempts|completions|sacks_suffered", cols):
        return "QB"
    rush, rec = bool(re.search(r"rushing_|carries", cols)), bool(re.search(r"receiv|targets|recept", cols))
    return "both" if rush and rec else "RB" if rush else "WR/TE" if rec else "other"


def compare(
    wh: tools.Warehouse,
    x: str,
    y: str,
    by: str | None = None,
    position: str | None = None,
    season: int | None = None,
    season_type: str = "REG",
    scoring: str = "half",
    minimum: int | None = None,
) -> str:
    """Two stats for everyone who qualifies, split at the middle of the group."""
    scoring = _choice(scoring, SCORINGS, "scoring")
    season_type = _choice(season_type, SEASON_TYPES, "season_type")
    year = _season(wh, season)
    team_cols = set(_stat_columns(wh, "team_season_stats"))

    if by is not None:
        by = _choice(by, ("player", "team"), "by")
    named = {m.id for m in metrics.load()[1]} | TEAM_ONLY
    for m in (_team_metric(wh, x), _team_metric(wh, y)):
        if m.relation == "team_season_stats" and m.id in named:
            if by == "player" or position:
                raise BadRequest(f"{m.id} is kept for teams. Use by='team' with no position.")
            by = "team"
    find = _team_metric if by == "team" else _find_metric
    mx, my = find(wh, x), find(wh, y)
    if mx.id == my.id:
        raise BadRequest("Pick two different stats.")
    families = {_family(mx), _family(my)}
    if by is None:
        # A passer's stat against a runner's describes an offense, not a player.
        by = "team" if not position and "QB" in families and families & {"RB", "WR/TE"} else "player"
    for m in (mx, my):
        if m.id == "fantasy_finish":
            raise BadRequest("Use fantasy_points or fantasy_ppg, not a finish.")
        _covered(wh, m, year)
    weeks = _scalar(wh, "SELECT count(DISTINCT week) FROM player_stats_week "
                        "WHERE season = $s AND season_type = $t", {"s": year, "t": season_type}) or 0
    share = min(1.0, weeks / FULL_SEASON_WEEKS)
    params: dict = {"season": year, "stype": season_type}
    assumed = [f"{m.id} = {m.definition.rstrip('.')}" for m in (mx, my)]

    # What's behind each dot, for the page's tooltip: {column: sql}.
    behind = {m.volume: f"s.{m.volume}" for m in (mx, my) if m.volume and (by == "player" or m.volume in team_cols)}
    if by == "team":
        if season_type == "REG":
            behind["record"] = "concat(s.wins, '-', s.losses, CASE WHEN s.ties > 0 THEN concat('-', s.ties) END)"
        for m in (mx, my):
            if m.relation.startswith("fantasy_") or not m.columns <= team_cols:
                raise BadRequest(f"{m.id} isn't kept for teams. Use by='player'.")
        who, source = "teams", "SELECT canon_team(s.team) AS team, s.games, {x} AS x, {y} AS y{more} FROM team_season_stats s"
        where = "s.season = $season AND s.season_type = $stype"
        head = "team"
    else:
        key = (position or "").strip().upper().replace("&", "/").replace(" ", "")
        if not key:
            known = families - {"fantasy", "other"}
            key = ("RB" if "both" in known or known == {"RB", "WR/TE"} else
                   next(iter(known)) if len(known) == 1 else "")
            if not key:
                raise BadRequest("Which position? Pass QB, RB, WR/TE, WR, TE or a defensive position.")
        if key in GROUPS:
            who, spots, volume, floor = GROUPS[key]
            if volume == "targets" and year in metrics.gaps()["targets"]:
                volume, floor = "receptions", 30
            pos_sql = f"p.fantasy_position IN {spots}".replace(",)", ")") if spots else "s.position_group IN ('DL', 'LB', 'DB')"
        else:
            pos_sql, extra = _position_filter(wh, key)
            params |= extra
            who, volume, floor = f"players at {key}", *GROUPS["DEF"][2:]
        params["floor"] = max(1, minimum if minimum is not None else math.ceil(floor * share))
        tests = [f"(s.{volume}) >= $floor"]
        unit = "tackles" if "tackles" in volume else volume
        behind = {unit: f"(s.{volume})"} | behind
        if key in MAIN_STAT:
            behind[MAIN_STAT[key]] = f"s.{MAIN_STAT[key]}"
        assumed.append(f"{who} with at least {params['floor']} {unit}")
        for k, m in (("side_x", mx), ("side_y", my)):
            if m.volume and m.volume != volume and (k == "side_x" or m.volume != mx.volume):
                params[k] = max(1, math.ceil(min(OTHER_SIDE, m.minimum) * share))
                tests.append(f"s.{m.volume} >= ${k}")
                assumed.append(f"and at least {params[k]} {m.volume.replace('_', ' ')}")
            if m.id == "fantasy_ppg":
                params["half"] = max(1, weeks // 2)
                tests.append("f.games >= $half")
                assumed.append(f"and at least {params['half']} games")
        source = f"""SELECT s.player_display_name AS player, array_to_string(s.teams, '/') AS team, s.games, {{x}} AS x, {{y}} AS y{{more}}
    FROM player_season_stats s
    JOIN player_season_position p USING (player_id, season)
    LEFT JOIN (SELECT player_id, season, season_type, count(*) AS games, sum(points_{scoring}) AS points
               FROM fantasy_weekly GROUP BY ALL) f USING (player_id, season, season_type)"""
        where = f"s.season = $season AND s.season_type = $stype AND {pos_sql} AND " + " AND ".join(tests)
        head = "player, team"
    if "fantasy" in families:
        assumed.append(f"{SCORINGS[scoring]} scoring")
    assumed += [_season_label(wh, year), SEASON_TYPES[season_type]]

    def value(m: metrics.Metric) -> str:
        if m.relation.startswith("fantasy_"):
            return "f.points / f.games" if m.id == "fantasy_ppg" else "f.points"
        return f"({m.sql})"

    # Rank what is shown, so ties fall the same way on the live site.
    shown = {k: f"round(({value(m)})::DOUBLE, 3)" for k, m in (("x", mx), ("y", my))}
    # Hundreds of defenders have half a sack; the chart is about the ones who stand out.
    cap = ""
    if by == "player" and "tackles" in volume:
        cap = "ORDER BY both_ranks DESC, player LIMIT 100"
        assumed.append("at most the top 100 in the two stats combined")
    behind = {k: v for k, v in behind.items() if k not in (mx.id, my.id)}
    more = "".join(f", {v} AS {k}" for k, v in behind.items())
    record = _run(wh, f"""
WITH base AS (
    {source.format(**shown, more=more)}
    WHERE {where}
), ranked AS (
    SELECT *, percent_rank() OVER (ORDER BY x) + percent_rank() OVER (ORDER BY y) AS both_ranks
    FROM base WHERE x IS NOT NULL AND y IS NOT NULL
), kept AS (SELECT * FROM ranked {cap}), mid AS (SELECT median(x) AS mx, median(y) AS my FROM kept)
SELECT {head}, games, round(x::DOUBLE, 3) AS {mx.id}, round(y::DOUBLE, 3) AS {my.id}{"".join(f", {k}" for k in behind)},
       CASE WHEN x >= mx AND y >= my THEN 'high on both' WHEN x >= mx THEN 'high {mx.id} only'
            WHEN y >= my THEN 'high {my.id} only' ELSE 'low on both' END AS side
FROM kept, mid
ORDER BY both_ranks DESC, 1""".strip(), params)
    if len(record.rows) < 4:
        raise BadRequest(f"Only {len(record.rows)} {who} qualify, too few to split four ways. Lower `minimum`.")

    def axis(m: metrics.Metric, at: int) -> dict:
        vals = sorted(r[at] for r in record.rows)
        n = len(vals)
        label = SHORT_NAMES.get(m.id, m.id.replace("_", " "))
        return {"col": m.id, "name": f"{SCORINGS[scoring]} {label}" if m.relation.startswith("fantasy_") else label,
                "percent": m.percent, "rate": bool(m.volume) or m.family == "team" or m.id == "fantasy_ppg",
                "middle": (vals[(n - 1) // 2] + vals[n // 2]) / 2}

    first = record.columns.index(mx.id)
    return _report(assumed, record, [
        "each side is split at the group's median; rows run from highest on both to lowest on both."],
        grid={"x": axis(mx, first), "y": axis(my, first + 1), "who": who, "season": year})


# -------------------------------------------------------- fantasy_finish ----
def fantasy_finish(
    wh: tools.Warehouse,
    position: str | None = None,
    rank: int | None = None,
    player: str | None = None,
    season: int | None = None,
    scoring: str = "half",
    basis: str = "total",
    top: int = 12,
) -> str:
    scoring = _choice(scoring, SCORINGS, "scoring")
    basis = _choice(basis, ("total", "per_game"), "basis")
    prefix = "rank" if basis == "total" else "ppg_rank"
    col = f"{prefix}_{scoring}"
    basis_label = "total regular-season points" if basis == "total" else (
        "points per game, minimum half the season's weeks")
    assumed = [f"{SCORINGS[scoring]}", f"ranked by {basis_label}"]
    notes: list[str] = []
    fields = (f"season, player_display_name AS player, position AS pos, team, games, "
              f"points_{scoring}, rank_{scoring}, ppg_{scoring}, ppg_rank_{scoring}")

    if player:
        pid, display = _player(wh, player, position, fantasy=True)
        params: dict = {"pid": pid}
        where = "player_id = $pid"
        if season is not None:
            params["season"] = _season(wh, season)
            where += " AND season = $season"
            assumed.append(_season_label(wh, params["season"]))
        else:
            cur = _season(wh, None)
            assumed.append(f"every season since 1999; {_season_label(wh, cur)}")
        record = _run(wh, f"SELECT {fields}\nFROM fantasy_finishes\nWHERE {where}\nORDER BY season DESC", params)
        return _report([display, *assumed], record, notes)

    if not position:
        raise BadRequest("Give a position (QB, RB, WR or TE) or a player.")
    pos = _choice(position, FANTASY_POSITIONS, "position")
    params = {"pos": pos, "season": _season(wh, season)}
    assumed.append(_season_label(wh, params["season"]))
    if rank is None:
        params["n"] = max(1, min(int(top), 50))
        where = f"{col} <= $n"
    else:
        params["n"] = int(rank)
        where = f"{col} = $n"
    record = _run(wh, f"SELECT {fields}\nFROM fantasy_finishes\n"
                      f"WHERE season = $season AND position = $pos AND {where}\n"
                      f"ORDER BY {col}, player", params)
    if rank is not None:
        if not record.rows:
            notes.append(f"nobody holds {pos}{rank} exactly; a tie above it or too few players. "
                         "Ask for the top list instead.")
        others = {}
        for b, pre in (("total", "rank"), ("per_game", "ppg_rank")):
            for s in SCORINGS:
                if (b, s) == (basis, scoring):
                    continue
                who = wh.con.execute(
                    f"SELECT string_agg(player_display_name, ' and ' ORDER BY player_display_name) "
                    f"FROM fantasy_finishes WHERE season = $season AND position = $pos AND {pre}_{s} = $n",
                    params).fetchone()[0]
                others[f"{SCORINGS[s]} {'total' if b == 'total' else 'per game'}"] = who or "nobody"
        notes.append(f"{pos}{rank} by other definitions: "
                     + "; ".join(f"{k}: {v}" for k, v in others.items()) + ".")
    return _report(assumed, record, notes)


# ---------------------------------------------------------------- streak ----
def streak(
    wh: tools.Warehouse,
    threshold: float,
    games: int = 4,
    stat: str = "fantasy_points",
    find: str = "latest",
    rule: str = "each",
    scoring: str = "half",
    player: str | None = None,
    position: str | None = None,
    season: int | None = None,
    season_type: str = "REG",
    across_seasons: bool = False,
) -> str:
    find = _choice(find, ("latest", "longest"), "find")
    rule = _choice(rule, ("each", "average"), "rule")
    scoring = _choice(scoring, SCORINGS, "scoring")
    season_type = _choice(season_type, SEASON_TYPES, "season_type")
    if threshold <= 0:
        raise BadRequest("threshold must be above 0.")
    if find == "longest" and rule == "average":
        raise BadRequest("find='longest' needs rule='each'; an average has no natural end point.")
    if find == "latest" and not 2 <= games <= 40:
        raise BadRequest("games must be between 2 and 40.")

    col = stat.strip().lower().replace(" ", "_").replace("touchdowns", "tds")
    fantasy = col in ("fantasy_points", "fantasy", "points")
    if fantasy:
        col, label = f"f.points_{scoring}", f"{SCORINGS[scoring]} fantasy points"
        source = "fantasy_weekly f JOIN player_season_position p USING (player_id, season)"
    else:
        columns = _stat_columns(wh, "player_stats_week")
        if col == "sacks":
            col = "def_sacks"
        if col not in columns or col.startswith("fantasy_points"):
            close = difflib.get_close_matches(col, columns, 6, 0.5)
            raise BadRequest(f"Unknown weekly stat {stat!r}."
                             + (f" Closest: {', '.join(close)}." if close else ""))
        weekly = metrics.Metric(col, (), "", "player_stats_week", col)
        label, col = col.replace("_", " "), f"f.{col}"
        source = "player_stats_week f JOIN player_season_position p USING (player_id, season)"

    params: dict = {"stype": season_type, "threshold": threshold}
    where = ["f.season_type = $stype"]
    if position:
        params["pos"] = position.strip().upper()
        if not _scalar(wh, "SELECT count(*) FROM player_season_position "
                           "WHERE $pos IN (fantasy_position, position)", {"pos": params["pos"]}):
            raise BadRequest(f"Unknown position {position!r}.")
        where.append("$pos IN (p.fantasy_position, p.position)")
    if player:
        params["pid"], display = _player(wh, player, position, fantasy)
        where.append("f.player_id = $pid")
    if season is not None:
        params["season"] = _season(wh, season)
        where.append("f.season = $season")
        if not fantasy:
            _covered(wh, weekly, params["season"])
    elif not fantasy and weekly.missing:
        where.append(f"f.season NOT IN ({', '.join(map(str, sorted(weekly.missing)))})")
    part = "player_id" if across_seasons else "player_id, season"

    through, week = wh.con.execute(
        "SELECT stats_through, last_week_with_stats FROM warehouse_meta").fetchone()
    assumed = [
        f"{label} of at least {threshold:g} " + ("in every game" if rule == "each" else "on average"),
        "consecutive games played (byes and games without a stat line are skipped)",
        "runs may span seasons" if across_seasons else "within one season",
        SEASON_TYPES[season_type],
        f"{params['season']} only" if season is not None else "1999 onward",
        f"data through {through:%B %-d, %Y} (week {week}; nothing later has been played or loaded)",
    ]
    if season is None and not fantasy and weekly.missing:
        assumed.append(f"no usable data for {metrics.span(weekly.missing)}, so those seasons are left out")
    if player:
        assumed.insert(0, display)
    log_sql = f"""
WITH log AS (
    SELECT f.player_id, f.player_display_name AS player,
           coalesce(p.fantasy_position, p.position) AS pos, f.season, f.week,
           coalesce({col}, 0) AS v,
           row_number() OVER (PARTITION BY {', '.join('f.' + c for c in part.split(', '))}
                              ORDER BY f.season, f.week) AS n
    FROM {source}
    WHERE {' AND '.join(where)}
)"""

    def season_log(first_at: int, last_at: int) -> dict | None:
        """Every game of the top run's season, for the page to chart."""
        if not record.rows:
            return None
        top = record.rows[0]
        (s0, w0), (s1, w1) = (map(int, top[i].split(" wk ")) for i in (first_at, last_at))
        if s0 != s1:
            return None
        name = top[0] if first_at == 2 else top[1]
        logs: dict[str, list] = {}
        for pid, wk, v in wh.con.execute(
                f"{log_sql}\nSELECT player_id, week, v FROM log WHERE player = $name AND season = $s "
                "ORDER BY player_id, week",
                {k: v for k, v in params.items() if k not in ("threshold", "games")}
                | {"name": name, "s": s0}).fetchall():
            logs.setdefault(pid, []).append([wk, round(float(v), 1)])
        for log in logs.values():  # two players can share a name
            run = [v for wk, v in log if w0 <= wk <= w1]
            if run and (min(run) if rule == "each" else sum(run) / len(run)) >= threshold - 0.05:
                return {"player": name, "season": s0, "label": label, "target": threshold,
                        "first": w0, "last": w1, "weeks": log}
        return None

    if find == "longest":
        assumed.append("ten longest runs, ties included")
        record = _run(wh, f"""{log_sql},
hits AS (
    SELECT *, n - row_number() OVER (PARTITION BY {part} ORDER BY n) AS run
    FROM log WHERE v >= $threshold
),
last_game AS (SELECT player_id, max(season * 100 + week) AS last FROM log GROUP BY player_id)
SELECT rank() OVER (ORDER BY count(*) DESC) AS rank, any_value(player) AS player,
       arg_max(pos, n) AS pos, count(*) AS games,
       arg_min(season, n) || ' wk ' || arg_min(week, n) AS first_game,
       arg_max(season, n) || ' wk ' || arg_max(week, n) AS last_game,
       round(avg(v), 1) AS average,
       max(season * 100 + week) = any_value(last)
         AND max(season) = (SELECT current_season FROM warehouse_meta) AS active
FROM hits JOIN last_game USING (player_id)
GROUP BY {part}, run
QUALIFY rank <= 10
ORDER BY rank, max(season * 100 + week) DESC, player""".strip(), params)
        return _report(assumed, record,
                       ["`active` means the run includes the player's most recent game."]
                       if any(r[-1] for r in record.rows) else [], season_log(4, 5))

    params["games"] = int(games)
    span = int(games) - 1

    def latest(test: str) -> str:
        return f"""{log_sql},
runs AS (
    SELECT *, count(*) OVER w AS len, min(v) OVER w AS lowest, avg(v) OVER w AS average,
           first_value(season) OVER w AS s0, first_value(week) OVER w AS w0
    FROM log
    WINDOW w AS (PARTITION BY {part} ORDER BY n ROWS BETWEEN {span} PRECEDING AND CURRENT ROW)
)
SELECT player, pos, s0 || ' wk ' || w0 AS first_game, season || ' wk ' || week AS last_game,
       round(lowest, 1) AS lowest, round(average, 1) AS average
FROM runs WHERE len = $games AND {test} >= $threshold
QUALIFY dense_rank() OVER (ORDER BY season DESC, week DESC) = 1
ORDER BY average DESC, player""".strip()

    record = _run(wh, latest("lowest" if rule == "each" else "average"), params)
    assumed.insert(0, f"most recent {games}-game run")
    notes = []
    if len(record.rows) > 1:
        notes.append(f"{len(record.rows)} players finished a qualifying run that week; name them all.")
    if rule == "each":
        # "N per game in K straight" can also mean an average. Say how it differs.
        other = _run(wh, latest("average"), params)
        each = {(r[0], r[3]) for r in record.rows}
        extra = [r for r in other.rows if (r[0], r[3]) not in each]
        if extra:
            shown = ", ".join(f"{r[0]} ({r[5]})" for r in extra[:8])
            more = f" and {len(extra) - 8} more" if len(extra) > 8 else ""
            notes.append(f"counting a {games}-game AVERAGE of {threshold:g}+ instead, the latest is "
                         f"{extra[0][3]} and adds: {shown}{more}.")
    return _report(assumed, record, notes, season_log(2, 3))
