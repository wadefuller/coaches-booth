"""Write the live version: a folder of static files for any web host.

A static site can't run Claude or DuckDB, so this exports the numbers behind the
common questions and `live/engine.js` answers those in the visitor's browser. It
follows the same definitions as answers.py, and tests/test_live_site.py checks
that the two agree.

Each statistic is its own small file, so a visitor downloads only what their
question needs. The folder name changes with every export: a browser holding
last week's player list can never pair it with this week's numbers.
"""

from __future__ import annotations

import hashlib
import html
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from . import config, metrics, tools, web

LIVE = Path(__file__).with_name("live")
URL = "https://wadefuller.github.io/coaches-booth/"
ABOUT = ("NFL stats back to 1999. Ask who leads the league in sacks, who finished as the RB18, "
         "or how your running back is doing.")
# The page can't send headers from a static host, so the policy goes in the page.
CSP = ("default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'unsafe-inline'; "
       "connect-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'")

SEASON_STATS = (
    "passing_yards passing_tds passing_interceptions completions attempts sacks_suffered "
    "passing_epa carries rushing_yards rushing_tds receptions targets receiving_yards receiving_tds "
    "receiving_air_yards passing_air_yards passing_deep_attempts rushing_10 target_share snap_share offense_snaps routes yards_per_route_run "
    "targets_per_route_run red_zone_targets carries_inside_5 rushing_success_rate passing_cpoe dropbacks "
    "epa_per_dropback time_to_throw separation yac_over_expected rushing_yards_over_expected_per_carry "
    "yards_after_contact_per_carry broken_tackles pressures missed_tackle_rate tackle_tries bad_throw_rate "
    "turnover_worthy_rate play_action_rate blitz_rate_faced dropbacks_vs_blitz epa_vs_blitz pressure_rate_faced "
    "dropbacks_vs_man epa_vs_man dropbacks_vs_zone epa_vs_zone routes_vs_man yards_per_route_vs_man routes_vs_zone "
    "yards_per_route_vs_zone drops drop_rate contested_targets contested_catch_rate coverage_targets passer_rating_allowed yards_allowed_per_target "
    "completion_rate_allowed field_goals_over_expected cap_hit fumbles_lost_total fumble_recovery_opp special_teams_tds fumble_recovery_tds def_tds def_sacks def_interceptions "
    "def_tackles_solo def_tackles_with_assist def_tackle_assists def_tackles_for_loss "
    "def_fumbles_forced def_pass_defended def_qb_hits fg_made fg_att fg_long "
    "punt_return_yards kickoff_return_yards"
).split()
# Finished rates: here a zero is a real number and a blank means nobody measured it.
RATES = set("target_share snap_share yards_per_route_run targets_per_route_run rushing_success_rate passing_cpoe "
            "epa_per_dropback time_to_throw separation yac_over_expected rushing_yards_over_expected_per_carry "
            "yards_after_contact_per_carry missed_tackle_rate bad_throw_rate turnover_worthy_rate play_action_rate blitz_rate_faced "
            "epa_vs_blitz pressure_rate_faced epa_vs_man epa_vs_zone yards_per_route_vs_man yards_per_route_vs_zone "
            "drop_rate contested_catch_rate passer_rating_allowed yards_allowed_per_target completion_rate_allowed cap_hit".split())
# Only a whole offense or defense has these.
TEAM_STATS = ["points_per_drive", "points_allowed_per_drive", "three_and_out_rate", "blitz_rate", "motion_rate",
              "third_down_rate", "third_down_rate_allowed", "red_zone_td_rate", "starting_field_position",
              "pass_rate_over_expected", "screen_rate", "no_huddle_rate"]
WEEK_STATS = ("passing_yards passing_tds rushing_yards rushing_tds "
              "receiving_yards receiving_tds receptions").split()
SCORINGS = ("half", "ppr", "std")


def _num(v) -> float | int | None:
    if v is None:
        return None
    v = round(float(v) + (1e-9 if v > 0 else -1e-9 if v < 0 else 0), 3)  # halves go up, as in DuckDB
    return int(v) if v == int(v) else v


def _index(values: list) -> tuple[list, list[int]]:
    """Distinct values, and each value's place among them."""
    known = sorted({v for v in values if v is not None})
    at = {v: i for i, v in enumerate(known)}
    return known, [at.get(v, -1) for v in values]


def _sparse(values: list, keep_zero: bool = False) -> dict:
    """Only the rows that have a value: gaps between row numbers, then values."""
    gaps, kept, last = [], [], 0
    for i, v in enumerate(values):
        v = _num(v)
        if v is None or (v == 0 and not keep_zero):
            continue
        gaps.append(i - last)
        kept.append(v)
        last = i
    return {"i": gaps, "v": kept}


def _files(con) -> dict[str, object]:
    out: dict[str, object] = {}
    season, week, through, done = con.execute(
        "SELECT current_season, last_week_with_stats, stats_through, regular_season_complete "
        "FROM warehouse_meta").fetchone()
    weeks: dict[str, dict[int, int]] = {"REG": {}, "POST": {}}
    for s, kind, n in con.execute(
            "SELECT season, season_type, count(DISTINCT week) FROM player_stats_week "
            "GROUP BY ALL ORDER BY ALL").fetchall():
        weeks[kind][s] = n

    # -- player seasons
    rows = con.execute(f"""
        WITH pts AS (SELECT player_id, season, season_type,
                            {', '.join(f'sum(points_{s}) AS {s}' for s in SCORINGS)}
                     FROM fantasy_weekly GROUP BY ALL)
        SELECT s.player_id, s.player_display_name, s.season, s.season_type, s.games,
               array_to_string(list_transform(s.teams, lambda x: canon_team(x)), '/'),
               p.position, p.fantasy_position, s.position_group,
               {', '.join('s.' + c for c in SEASON_STATS)}, {', '.join('pts.' + s for s in SCORINGS)}
        FROM player_season_stats s
        JOIN player_season_position p USING (player_id, season)
        LEFT JOIN pts USING (player_id, season, season_type)
        WHERE s.player_display_name IS NOT NULL
        ORDER BY s.season, s.season_type, s.player_id""").fetchall()
    cols = list(zip(*rows))
    # The name on a player's most recent row; older feeds spell some differently.
    names = dict(zip(cols[0], cols[1]))
    ids = {p: i for i, p in enumerate(names)}
    core: dict[str, object] = {
        "meta": {"season": season, "week": week, "through": str(through), "done": done,
                 "first": min(cols[2]), "weeks": weeks,
                 "gaps": {c: [y[0], y[-1]] for c, y in metrics.gaps().items() if c in SEASON_STATS + TEAM_STATS},
                 "late": {c: con.execute(f"SELECT max(season) FROM player_season_stats WHERE {c} > 0").fetchone()[0]
                          for c in metrics.after_season()}},
        "players": list(names.values()),
        "p": [ids[p] for p in cols[0]], "s": list(cols[2]),
        "post": [int(t == "POST") for t in cols[3]], "g": list(cols[4]),
    }
    for key, values in (("team", cols[5]), ("pos", cols[6]), ("fpos", cols[7]), ("group", cols[8])):
        core[key + "s"], core[key] = _index(list(values))
    out["core.json"] = core
    for name, values in zip(SEASON_STATS, cols[9:]):
        out[f"season/{name}.json"] = _sparse(values, keep_zero=name in RATES)
    for name, values in zip(SCORINGS, cols[9 + len(SEASON_STATS):]):
        out[f"season/points_{name}.json"] = _sparse(values, keep_zero=True)

    # -- team seasons
    have = {r[0] for r in con.execute("DESCRIBE team_season_stats").fetchall()}
    stats = [c for c in SEASON_STATS if c in have] + TEAM_STATS
    stats += [c for c in ("wins", "losses", "ties") if c not in stats]
    rows = con.execute(f"SELECT canon_team(team), season, season_type, games, {', '.join(stats)} "
                       "FROM team_season_stats ORDER BY ALL").fetchall()
    cols = list(zip(*rows))
    out["teams.json"] = {"team": list(cols[0]), "s": list(cols[1]), "post": [int(t == "POST") for t in cols[2]],
                         "g": list(cols[3]), "stats": {n: [_num(v) for v in c] for n, c in zip(stats, cols[4:])}}

    # -- positional finishes
    fields = ["season", "position", "team", "games"] + [
        f"{k}_{s}" for k in ("points", "rank", "ppg_rank") for s in SCORINGS]
    rows = con.execute(f"SELECT player_id, {', '.join(fields)} FROM fantasy_finishes "
                       "ORDER BY season, position, rank_half, player_id").fetchall()
    cols = list(zip(*rows))
    out["finishes.json"] = {"p": [ids[p] for p in cols[0]]} | {
        f: [_num(v) if isinstance(v, float) else v for v in c] for f, c in zip(fields, cols[1:])}

    # -- weekly logs, for streaks
    rows = con.execute(f"""
        SELECT f.player_id, f.season, f.position, f.week,
               {', '.join('f.points_' + s for s in SCORINGS)}, {', '.join('s.' + c for c in WEEK_STATS)}
        FROM fantasy_weekly f JOIN player_stats_week s USING (player_id, season, week, season_type)
        WHERE f.season_type = 'REG' ORDER BY f.player_id, f.season, f.week""").fetchall()
    runs: dict[str, list] = {"p": [], "s": [], "pos": [], "n": []}
    last = None
    for player, year, pos, *_ in rows:
        if (player, year) != last:
            last = (player, year)
            runs["p"].append(ids[player]); runs["s"].append(year); runs["pos"].append(pos); runs["n"].append(0)
        runs["n"][-1] += 1
    cols = list(zip(*rows))
    out["weeks.json"] = runs | {"week": list(cols[3])}
    for name, values in zip([f"points_{s}" for s in SCORINGS] + WEEK_STATS, cols[4:]):
        out[f"week/{name}.json"] = _sparse(values)
    out["home.json"] = web.home()
    return out


def _page(data: str, version: str) -> str:
    """The same page the app serves, with the engine in front of it."""
    page = web.PAGE.read_text()
    head = f"""<meta http-equiv="Content-Security-Policy" content="{html.escape(CSP)}">
<meta name="description" content="{html.escape(ABOUT)}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website"><meta property="og:url" content="{URL}">
<meta property="og:title" content="Coaches Booth"><meta property="og:description" content="{html.escape(ABOUT)}">
<meta property="og:image" content="{URL}card.png"><meta name="twitter:card" content="summary_large_image">
</head>"""
    engine = f'<script>window.BOOTH_DATA = "{data}";</script>\n<script src="engine.js?{version}"></script>\n<script>\n{{'
    for old, new in (("</head>", head), ("<script>\n{", engine)):
        if page.count(old) != 1:
            raise ValueError(f"web.html no longer has exactly one {old!r}")
        page = page.replace(old, new)
    return page


def export(out: Path) -> list[Path]:
    wh = tools.open_warehouse()
    try:
        files = _files(wh.con)
    finally:
        wh.con.close()
    files["recorded.json"] = json.loads((LIVE / "recorded.json").read_text())
    text = {name: json.dumps(v, separators=(",", ":"), ensure_ascii=False) for name, v in files.items()}
    engine = (LIVE / "engine.js").read_bytes()
    version = hashlib.sha256("".join(text.values()).encode() + engine).hexdigest()[:10]

    if out.exists():
        # Only ever clear a folder this command wrote.
        if any(out.iterdir()) and not (out / ".coaches-booth").exists():
            raise FileExistsError(f"{out} has other files in it; choose an empty folder")
        shutil.rmtree(out)
    data = out / "data" / version
    for name, body in text.items():
        path = data / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
    (out / "index.html").write_text(_page(f"data/{version}/", version))
    (out / "engine.js").write_bytes(engine)
    shutil.copy(LIVE / "card.png", out / "card.png")
    (out / ".nojekyll").touch()  # GitHub Pages: serve the files as they are
    (out / ".coaches-booth").write_text(datetime.now(timezone.utc).isoformat(timespec="seconds"))
    return sorted(p for p in out.rglob("*") if p.is_file())
