"""Warehouse integrity checks.

Three families, in increasing order of what they can catch:

1. **Grain** -- the declared primary key is actually unique. Catches a duplicated
   season file or a feed whose key changed upstream.
2. **Referential** -- IDs join. Catches the crosswalk rotting (e.g. snap_counts
   keying on pfr_id while everything else keys on gsis_id).
3. **Cross-source agreement** -- the same quantity computed two independent ways
   agrees. This is the one that matters. A gold eval set built from this
   warehouse inherits whatever loading bug the warehouse has; deriving passing
   yards from raw play-by-play and from the pre-aggregated weekly stats, then
   diffing, is the only check here that can catch an error both the eval set and
   the agent would otherwise share.

Every check returns a Check rather than raising, so one failure does not mask
the rest.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

import duckdb

log = logging.getLogger(__name__)


@dataclass
class Check:
    name: str
    passed: bool
    detail: str

    def __str__(self) -> str:
        return f"[{'PASS' if self.passed else 'FAIL'}] {self.name}: {self.detail}"


def _exists(con: duckdb.DuckDBPyConnection, name: str) -> bool:
    """True for either a base table or a view -- most checks target views."""
    n = con.execute(
        """
        SELECT (SELECT count(*) FROM duckdb_tables() WHERE table_name = ?)
             + (SELECT count(*) FROM duckdb_views()  WHERE view_name  = ?)
        """,
        [name, name],
    ).fetchone()[0]
    return bool(n)


def check_grain(con, table: str, keys: list[str]) -> Check:
    name = f"grain:{table}({','.join(keys)})"
    if not _exists(con, table):
        return Check(name, False, "table missing")
    cols = ", ".join(f'"{k}"' for k in keys)
    dupes, total = con.execute(
        f"""
        SELECT coalesce(sum(n - 1), 0), (SELECT count(*) FROM {table})
        FROM (SELECT count(*) AS n FROM {table} GROUP BY {cols} HAVING count(*) > 1)
        """
    ).fetchone()
    return Check(
        name,
        dupes == 0,
        f"{dupes:,} duplicate rows over {total:,}" if dupes else f"unique over {total:,} rows",
    )


def check_fk(con, table: str, col: str, ref_table: str, ref_col: str) -> Check:
    name = f"fk:{table}.{col} -> {ref_table}.{ref_col}"
    if not (_exists(con, table) and _exists(con, ref_table)):
        return Check(name, False, "table missing")
    orphans, total = con.execute(
        f"""
        SELECT count(*) FILTER (WHERE r."{ref_col}" IS NULL AND t."{col}" IS NOT NULL),
               count(*) FILTER (WHERE t."{col}" IS NOT NULL)
        FROM {table} t
        LEFT JOIN (SELECT DISTINCT "{ref_col}" FROM {ref_table}) r
               ON t."{col}" = r."{ref_col}"
        """
    ).fetchone()
    pct = (orphans / total * 100) if total else 0.0
    return Check(name, pct < 1.0, f"{orphans:,}/{total:,} unmatched ({pct:.2f}%)")


def check_pbp_vs_player_stats(con, season: int, tol: float = 0.005) -> Check:
    """Passing yards from raw pbp vs the pre-aggregated weekly stats feed.

    Independent derivations of the same quantity. A mismatch means one of the
    two feeds loaded wrong, and a gold answer sourced from either would be
    silently wrong.
    """
    name = f"cross-source:passing_yards {season}"
    if not (_exists(con, "pbp") and _exists(con, "player_stats_week")):
        return Check(name, False, "table missing")

    row = con.execute(
        """
        WITH from_pbp AS (
            SELECT passer_player_id AS pid, sum(passing_yards) AS yds
            FROM pbp
            WHERE season = ? AND season_type = 'REG' AND passer_player_id IS NOT NULL
            GROUP BY 1
        ),
        from_stats AS (
            SELECT player_id AS pid, sum(passing_yards) AS yds
            FROM player_stats_week
            WHERE season = ? AND season_type = 'REG'
            GROUP BY 1
        )
        SELECT count(*),
               count(*) FILTER (
                   WHERE abs(coalesce(a.yds, 0) - coalesce(b.yds, 0))
                         > ? * greatest(abs(coalesce(b.yds, 0)), 1)
               )
        FROM from_pbp a FULL OUTER JOIN from_stats b USING (pid)
        """,
        [season, season, tol],
    ).fetchone()
    compared, mismatched = row
    return Check(
        name,
        mismatched == 0,
        f"{mismatched:,}/{compared:,} passers disagree beyond {tol:.1%}",
    )


def check_home_away_balance(con, tol: float = 0.10) -> Check:
    """Every team's game log should be ~50% home.

    A blunt but effective guard against the team-abbreviation trap: when a feed
    uses a code the crosswalk doesn't map, `is_home` silently evaluates false
    for that team and its home share collapses toward zero. This check is what
    caught JAC (0% home) and LV (13%) in the first place.
    """
    name = "home_share:player_game_log"
    if not _exists(con, "player_game_log"):
        return Check(name, False, "view missing")
    bad = con.execute(
        """
        SELECT team_std, count(*) AS n,
               count(*) FILTER (WHERE is_home) / count(*)::DOUBLE AS home_share
        FROM player_game_log
        WHERE game_date IS NOT NULL
        GROUP BY 1 HAVING count(*) > 500 AND abs(home_share - 0.5) > ?
        ORDER BY abs(home_share - 0.5) DESC
        """,
        [tol],
    ).fetchall()
    detail = (
        "all teams within 10pp of 50% home"
        if not bad
        else "; ".join(f"{t}={s:.0%} (n={n:,})" for t, n, s in bad[:6])
    )
    return Check(name, not bad, detail)


def check_season_coverage(con, table: str, expected_last: int) -> Check:
    name = f"coverage:{table}"
    if not _exists(con, table):
        return Check(name, False, "table missing")
    lo, hi = con.execute(f"SELECT min(season), max(season) FROM {table}").fetchone()
    return Check(name, hi is not None and hi >= expected_last, f"seasons {lo}-{hi}")


def run_all(con: duckdb.DuckDBPyConnection, last_season: int) -> list[Check]:
    checks: list[Check] = [
        check_grain(con, "players", ["gsis_id"]),
        check_grain(con, "schedules", ["game_id"]),
        check_grain(con, "pbp", ["game_id", "play_id"]),
        check_grain(con, "player_stats_week", ["player_id", "season", "week", "season_type"]),
        check_grain(con, "team_stats_week", ["team", "season", "week", "season_type"]),
        # `status` is part of the key: a player traded mid-week appears once per
        # transaction state (ACT/TRD/TRT/TRC), not once per week.
        check_grain(con, "rosters_weekly", ["season", "week", "team", "gsis_id", "status"]),
        check_grain(con, "team_crosswalk", ["alias"]),
        check_grain(con, "player_directory", ["gsis_id"]),
        check_grain(con, "player_aliases", ["alias", "gsis_id"]),
        check_fk(con, "player_stats_week", "player_id", "players", "gsis_id"),
        check_fk(con, "pbp", "game_id", "schedules", "game_id"),
        check_fk(con, "snap_counts", "pfr_player_id", "players", "pfr_id"),
        check_season_coverage(con, "pbp", last_season),
        check_season_coverage(con, "player_stats_week", last_season),
        check_home_away_balance(con),
    ]
    for season in (2003, 2013, 2023):
        checks.append(check_pbp_vs_player_stats(con, season))
    return checks
