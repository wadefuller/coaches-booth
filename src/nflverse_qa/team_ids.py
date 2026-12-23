"""Canonical team abbreviations.

nflverse feeds do not agree on team codes, and the disagreements are silent --
they produce zero rows or a wrong boolean, never an error:

* `schedules` is era-accurate: OAK through 2019, LV from 2020; SD through 2016,
  LAC after; STL through 2015, LA after.
* `player_stats_week` uses the *current* franchise code for all history (LV back
  to 1999), except where it doesn't (both OAK and LV appear).
* `rosters_weekly` uses PFR-style codes: ARZ, BLT, CLV, HST, SL.

So `roster.team = schedule.home_team` is not a valid join, and comparisons like
`team = home_team` quietly evaluate false. Everything downstream normalizes
through `canon_team()` first.

Canonical form is the current franchise code in nflreadr convention (ARI, BAL,
CLE, HOU, JAX, LA, LAC, LV) -- matching the convention already used elsewhere in
this repo. Relocations collapse to the present-day code, so a 2005 Rams row
canonicalizes to LA; `game_results` still carries the era-accurate original for
anyone who needs to display it.
"""

from __future__ import annotations

import duckdb

# alias -> canonical current franchise code
ALIASES: dict[str, str] = {
    # PFR-style spellings used by rosters_weekly / depth_charts
    "ARZ": "ARI",
    "BLT": "BAL",
    "CLV": "CLE",
    "HST": "HOU",
    # Jacksonville: JAC in some feeds, JAX in others
    "JAC": "JAX",
    # Relocations
    "SL": "LA",     # St. Louis Rams (PFR spelling)
    "STL": "LA",    # St. Louis Rams
    "RAM": "LA",
    "SD": "LAC",    # San Diego Chargers
    "OAK": "LV",    # Oakland Raiders
    "LAR": "LA",
    "LVR": "LV",
    # Defunct/relocated historical codes that appear in old rows
    "PHO": "ARI",   # Phoenix Cardinals
    "RAI": "LV",
}


def build(con: duckdb.DuckDBPyConnection) -> int:
    """Create team_crosswalk and the canon_team() macro."""
    canonical = con.execute(
        "SELECT DISTINCT team_abbr FROM teams WHERE team_abbr IS NOT NULL"
    ).fetchall()
    rows = {c[0]: c[0] for c in canonical}
    rows.update(ALIASES)

    con.execute("DROP TABLE IF EXISTS team_crosswalk")
    con.execute("CREATE TABLE team_crosswalk (alias VARCHAR PRIMARY KEY, team VARCHAR)")
    con.executemany(
        "INSERT OR REPLACE INTO team_crosswalk VALUES (?, ?)",
        sorted(rows.items()),
    )

    # A macro rather than a join so generated SQL can use it inline. Unknown
    # codes pass through unchanged rather than becoming NULL -- a code we
    # haven't mapped should still match itself.
    #
    # Built as a literal CASE rather than a correlated subquery over
    # team_crosswalk: a scalar-subquery macro raises "more than one row
    # returned" once DuckDB decorrelates it inside a grouped view, and it costs
    # a lookup per row. The CASE is a pure expression, so it inlines anywhere.
    branches = "\n                ".join(
        f"WHEN '{alias}' THEN '{team}'"
        for alias, team in sorted(ALIASES.items())
        if alias != team
    )
    con.execute("DROP MACRO IF EXISTS canon_team")
    con.execute(
        f"""
        CREATE MACRO canon_team(t) AS
            CASE t
                {branches}
                ELSE t
            END
        """
    )
    return con.execute("SELECT count(*) FROM team_crosswalk").fetchone()[0]
