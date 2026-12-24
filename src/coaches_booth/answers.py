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
import math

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


def _run(wh: tools.Warehouse, sql: str, params: dict) -> tools.QueryRecord:
    record = wh.execute(sql, params)
    if record.error:
        raise BadRequest(f"query failed: {record.error}")
    return record


def _report(assumed: list[str], record: tools.QueryRecord, notes: list[str]) -> str:
    out = ["Assumptions: " + "; ".join(assumed) + "."]
    out += ["", tools.format_table(record) if record.rows else "(no matching rows)"]
    if notes:
        out += [""] + [f"Note: {n}" for n in notes]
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


def _covered(m: metrics.Metric, season: int) -> None:
    if season in m.missing:
        raise BadRequest(f"No usable {m.id} data for {season}: it was not collected for "
                         f"{metrics.span(m.missing)}. Say so; do not work it out another way.")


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
) -> str:
    m = _find_metric(wh, metric)
    if m.id == "fantasy_finish":
        raise BadRequest("Use fantasy_finish for positional ranks.")
    scoring = _choice(scoring, SCORINGS, "scoring")
    season_type = _choice(season_type, SEASON_TYPES, "season_type")
    limit = max(1, min(int(limit), 50))
    pos_sql, params = _position_filter(wh, position)
    params |= {"stype": season_type, "limit": limit}
    assumed, notes = [f"{m.id} = {m.definition.rstrip('.')}"], []

    if all_seasons:
        season_sql = f"s.season NOT IN ({', '.join(map(str, sorted(m.missing)))})" if m.missing else "TRUE"
        assumed.append("best single seasons since 1999, not career totals")
        if m.missing:
            assumed.append(f"no usable {m.id} data for {metrics.span(m.missing)}, so those seasons are left out")
        weeks = FULL_SEASON_WEEKS
    else:
        params["season"] = _season(wh, season)
        _covered(m, params["season"])
        season_sql = "s.season = $season"
        assumed.append(_season_label(wh, params["season"]))
        weeks = _scalar(wh, "SELECT count(DISTINCT week) FROM player_stats_week "
                            "WHERE season = $s AND season_type = $t",
                        {"s": params["season"], "t": season_type}) or 0
    assumed.append(SEASON_TYPES[season_type])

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
SELECT rank() OVER (ORDER BY value DESC) AS rank, player, pos, team, season, games,
       value AS {m.id}
FROM base WHERE value IS NOT NULL
QUALIFY rank <= $limit
ORDER BY rank, player""".strip(), params)
    tied = [r for r in record.rows if r[0] == 1]
    if len(tied) > 1:
        notes.insert(0, f"{len(tied)} players are tied for first; name all of them.")
    return _report(assumed, record, notes)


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
            _covered(weekly, params["season"])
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
                       if any(r[-1] for r in record.rows) else [])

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
    return _report(assumed, record, notes)
