"""Build the warehouse into a staging file and publish it only if it is sound.

    fetch parquet -> build staging.duckdb -> gates -> atomic rename over live

Why a staging file rather than rebuilding in place:

* A bad download must not replace good data. nflverse loaders return empty or
  partial frames instead of erroring, so "the build finished" proves nothing.
* DuckDB refuses a writer while any reader has the file open. A rename does not
  care, and a reader holding the old file keeps a consistent view of it.

Gates come in two strengths. Integrity failures (duplicate keys, empty views,
broken exemplars) reject the build. Freshness gaps (a finished game not
published upstream yet) are recorded and shown to the model but do not block:
data missing one game still beats yesterday's data missing sixteen.
"""

from __future__ import annotations

import fcntl
import json
import logging
import os
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import duckdb

from . import config, docs, exemplars, ingest, metrics, names, team_ids, validate, views
from .sources import SOURCES

log = logging.getLogger(__name__)


@dataclass
class BuildReport:
    published: bool = False
    feeds: list[ingest.SourceResult] = field(default_factory=list)
    failures: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    passed: int = 0
    summary: str = ""


class AlreadyRunning(RuntimeError):
    pass


@contextmanager
def _lock():
    config.ensure_dirs()
    with open(config.DATA_DIR / ".build.lock", "w") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise AlreadyRunning("another coaches-booth build is running") from None
        yield


class _Status:
    """Same file shape as shared/status.R, so shared/wait_status.sh works."""

    def __init__(self, run: str):
        root = Path(os.environ.get("NFL_STACK_ROOT", config.PROJECT_ROOT.parent))
        self.path = root / ".status" / f"{run}.json"
        self.t0 = datetime.now()
        self.s = {"run": run, "state": "running", "step": "start",
                  "started": self.t0.isoformat(timespec="seconds"),
                  "pid": os.getpid(), "info": {}, "result": None, "error": None}

    def write(self, **kw) -> None:
        self.s.update(kw)
        now = datetime.now()
        self.s["updated"] = now.isoformat(timespec="seconds")
        self.s["elapsed_min"] = round((now - self.t0).total_seconds() / 60, 1)
        if not self.path.parent.is_dir():
            return
        tmp = self.path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(self.s))
        tmp.replace(self.path)


def _write_meta(con: duckdb.DuckDBPyConnection, feeds: list[ingest.SourceResult]) -> None:
    """Record what is loaded, so "this year" and "how fresh" are queryable."""
    con.execute(
        """
        CREATE OR REPLACE TABLE warehouse_meta AS
        WITH cur AS (SELECT max(season) AS s FROM player_stats_week),
        wk AS (
            SELECT week, count(*) FILTER (WHERE home_score IS NULL) AS unplayed
            FROM schedules, cur WHERE season = cur.s GROUP BY week
        ),
        loaded AS (
            SELECT max(week) AS w FROM player_stats_week, cur WHERE season = cur.s
        )
        SELECT cur.s AS current_season,
               (SELECT max(week) FROM wk, loaded
                WHERE unplayed = 0 AND week <= loaded.w) AS last_complete_week,
               loaded.w AS last_week_with_stats,
               (SELECT max(g.game_date) FROM game_results g
                WHERE g.game_id IN (SELECT game_id FROM player_stats_week)) AS stats_through,
               NOT EXISTS (SELECT 1 FROM schedules
                           WHERE season = cur.s AND game_type = 'REG'
                             AND home_score IS NULL) AS regular_season_complete,
               now()::TIMESTAMP AS built_at
        FROM cur, loaded
        """
    )
    con.execute(
        "CREATE OR REPLACE TABLE feed_status "
        "(feed VARCHAR, last_season INT, last_week INT, problem VARCHAR)"
    )
    by_table = {f.table: f for f in feeds}
    for src in SOURCES:
        cols = {
            r[0] for r in con.execute(
                "SELECT column_name FROM duckdb_columns() WHERE table_name = ?", [src.table]
            ).fetchall()
        }
        season = week = None
        if "season" in cols:
            season = con.execute(f"SELECT max(season) FROM {src.table}").fetchone()[0]
            if "week" in cols:
                week = con.execute(
                    f"SELECT max(week) FROM {src.table} WHERE season = ?", [season]
                ).fetchone()[0]
        problems = by_table[src.table].seasons_failed if src.table in by_table else {}
        text = "; ".join(f"{s}: {p}" for s, p in problems.items()) or None
        con.execute("INSERT INTO feed_status VALUES (?, ?, ?, ?)",
                    [src.table, season, week, text])


def _populate(path: Path, feeds: list[ingest.SourceResult], report: BuildReport) -> None:
    with duckdb.connect(str(path)) as con:
        con.execute("INSTALL json; LOAD json;")
        ingest.register_all(con, feeds)
        # canon_team() must exist before the views that call it.
        team_ids.build(con)
        report.failures += [f"view {f}" for f in views.build(con)]
        names.build(con)
        _write_meta(con, feeds)

        checks = validate.run_all(con, config.LAST_SEASON)
        results = exemplars.verify_all(con) + metrics.verify_all(con)
        for c in checks:
            if c.passed:
                report.passed += 1
            elif c.blocking:
                report.failures.append(f"{c.name}: {c.detail}")
            else:
                report.warnings.append(f"{c.name}: {c.detail}")
        for r in results:
            if r.passed:
                report.passed += 1
            else:
                report.failures.append(str(r))

        report.summary = "season {}, stats through {} (week {}; last complete week {})".format(
            *con.execute(
                "SELECT current_season, stats_through, last_week_with_stats, "
                "last_complete_week FROM warehouse_meta"
            ).fetchone()
        )
        if not report.failures:
            docs.build(con)


def build(
    tables: list[str] | None = None,
    refresh_all: bool = False,
    refresh_current: bool = False,
    fetch: bool = True,
    progress: Callable[[str, int, int], None] | None = None,
) -> BuildReport:
    """Fetch, build in staging, gate, publish. The live file changes only on success.

    `progress` is called with (stage, done, total) for the setup screen.
    """
    tell = progress or (lambda stage, done, total: None)
    report = BuildReport()
    with _lock():
        status = _Status("coaches_booth_refresh")
        try:
            if fetch:
                status.write(step="fetching feeds")
                report.feeds = ingest.fetch_all(
                    tables, refresh_all, refresh_current, lambda i, n: tell("download", i, n))
            staging = config.DB_PATH.with_suffix(".staging.duckdb")
            rejected = config.DB_PATH.with_suffix(".rejected.duckdb")
            for p in (staging, Path(f"{staging}.wal"), rejected):
                p.unlink(missing_ok=True)

            status.write(step="building and checking")
            tell("build", 0, 1)
            try:
                _populate(staging, report.feeds, report)
            except Exception as exc:
                log.exception("build failed")
                report.failures.append(f"build: {type(exc).__name__}: {exc}")

            for f in report.feeds:
                for season, why in f.seasons_failed.items():
                    report.warnings.append(f"feed {f.table} {season}: {why}")

            if report.failures:
                if staging.exists():
                    staging.replace(rejected)  # kept for inspection; one at most
                status.write(state="failed", step="rejected",
                             error="; ".join(report.failures)[:500])
            else:
                staging.replace(config.DB_PATH)
                report.published = True
                status.write(state="done", step="published",
                             result={"summary": report.summary,
                                     "warnings": len(report.warnings)})
        except BaseException as exc:
            status.write(state="failed", error=f"{type(exc).__name__}: {exc}"[:500])
            raise
    return report
