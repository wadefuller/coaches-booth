"""Download nflverse feeds to Parquet, then register them as DuckDB tables.

Two stages, deliberately separated:

1. `fetch_source` pulls one feed season-by-season and writes one Parquet file
   per season. Season chunking keeps peak memory bounded (play-by-play is ~400
   columns) and makes a failed run resumable -- seasons already on disk are
   skipped unless refreshed. A re-download that comes back empty or smaller
   than what is on disk is refused, because upstream loaders return partial
   frames instead of erroring.
2. `register_source` points DuckDB at the Parquet directory with
   `union_by_name`, so a season that gained or lost a column upstream widens the
   table instead of aborting the load.
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import duckdb
import nflreadpy as nfl
import polars as pl

from . import config
from .sources import SOURCES, Source

log = logging.getLogger(__name__)


@dataclass
class SourceResult:
    table: str
    rows: int
    columns: int
    seasons_written: list[int]
    seasons_failed: dict[int, str]
    seconds: float


ATTEMPTS = 3
RETRY_SECONDS = 5
# Upstream corrections remove the odd row; losing more than this is a partial
# download, not a correction.
MAX_SHRINK = 0.02


def _to_python(v):
    """Polars hands nested values over as Series; json.dumps(default=str) would
    silently store the Series' *printed preview* instead of its contents."""
    return v.to_list() if isinstance(v, pl.Series) else v


def _download(source: Source, seasons: list[int] | None) -> pl.DataFrame:
    """Load one feed, retrying. nflreadpy memoises, so a partial result would be
    served again on retry unless the cache is cleared first."""
    loader = getattr(nfl, source.loader)
    kwargs = dict(source.kwargs) | ({"seasons": seasons} if seasons else {})
    for attempt in range(1, ATTEMPTS + 1):
        try:
            df = loader(**kwargs)
            if df.height == 0:
                raise ValueError("empty")
            return _flatten_nested(df)
        except ValueError as exc:
            # nflreadpy raises this for seasons it knows are unpublished.
            if "Season must be" in str(exc) or attempt == ATTEMPTS:
                raise
        except Exception:
            if attempt == ATTEMPTS:
                raise
        nfl.clear_cache()
        time.sleep(RETRY_SECONDS)
    raise AssertionError("unreachable")


def write_guarded(df: pl.DataFrame, path) -> str | None:
    """Replace `path` atomically. Returns a reason if the write was refused."""
    if path.exists():
        old = pl.scan_parquet(path).select(pl.len()).collect().item()
        if df.height < old * (1 - MAX_SHRINK):
            return f"refused: download has {df.height:,} rows, have {old:,}; kept the old file"
    tmp = path.with_name(f".tmp-{path.name}")
    df.write_parquet(tmp)
    tmp.replace(path)
    return None


def _parquet_dir(source: Source):
    return config.PARQUET_DIR / source.table


def _season_path(source: Source, season: int):
    return _parquet_dir(source) / f"season={season}.parquet"


def _flatten_nested(df: pl.DataFrame) -> pl.DataFrame:
    """Serialize list/struct columns to JSON text.

    A handful of feeds carry nested columns -- notably `contracts.season_history`, a
    list-of-struct cap table per player. DuckDB can read nested types, but they
    are a trap for generated SQL: the model writes `WHERE col = 'x'` against a
    list and gets a type error it cannot diagnose. JSON text is honest, and
    DuckDB's json functions can still unnest it when a query genuinely needs to
    (see the contract_years view).

    A plain `cast(String)` fails on List(Struct), so encode explicitly.
    """
    nested = [
        c
        for c, dt in zip(df.columns, df.dtypes)
        if isinstance(dt, (pl.List, pl.Struct, pl.Array))
    ]
    if not nested:
        return df
    return df.with_columns(
        [
            pl.col(c)
            .map_elements(
                lambda v: json.dumps(_to_python(v), default=str) if v is not None else None,
                return_dtype=pl.String,
            )
            .alias(c)
            for c in nested
        ]
    )


def _targets(source: Source) -> list[tuple[int | None, Path]]:
    if source.seasonless:
        return [(None, _parquet_dir(source) / "all.parquet")]
    return [(s, _season_path(source, s)) for s in config.season_range(source.floor)]


def fetch_source(
    source: Source,
    refresh: bool = False,
    refresh_season: int | None = None,
    tick: Callable[[], None] = lambda: None,
) -> SourceResult:
    """Pull one feed to Parquet. Returns per-season success/failure detail.

    `refresh` re-downloads everything; `refresh_season` re-downloads that season
    and any seasonless feed. On failure the file already on disk is kept.
    """
    started = time.monotonic()
    out_dir = _parquet_dir(source)
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[int] = []
    failed: dict[int, str] = {}

    for season, path in _targets(source):
        tick()
        stale = refresh or (
            refresh_season is not None and season in (None, refresh_season)
        )
        key = season or 0
        if path.exists() and not stale:
            written.append(key)
            continue
        try:
            problem = write_guarded(_download(source, [season] if season else None), path)
        except Exception as exc:  # upstream 404s for seasons that don't exist yet
            if "Season must be" in str(exc):
                log.info("%-18s %s not published yet", source.table, season)
                continue
            problem = f"{type(exc).__name__}: {exc}"
        if problem:
            failed[key] = problem
            log.warning("%-18s %s FAILED %s", source.table, season or "all", problem)
        else:
            written.append(key)
            log.info("%-18s %s fetched", source.table, season or "all")

    # Row and column counts are filled in by register_source, which reads the
    # Parquet set through DuckDB's union_by_name. Counting here with a strict
    # polars scan would fail on legitimate schema drift between seasons --
    # depth_charts, for one, gains a column in 2025.
    return SourceResult(source.table, 0, 0, written, failed, time.monotonic() - started)


def register_source(
    con: duckdb.DuckDBPyConnection, source: Source
) -> tuple[int, int]:
    """(Re)create the DuckDB table backed by this source's Parquet files.

    `union_by_name` is what absorbs across-season schema drift: a season that
    gained a column widens the table and older seasons get NULL, rather than the
    whole load aborting.
    """
    out_dir = _parquet_dir(source)
    pattern = (out_dir / ("all.parquet" if source.seasonless else "season=*.parquet")).as_posix()

    con.execute(f"DROP TABLE IF EXISTS {source.table}")
    select = f"SELECT * FROM read_parquet('{pattern}', union_by_name = true)"

    if source.dedupe_keys:
        # Rank duplicates by how many columns are populated and keep the
        # fullest row. Upstream emits pairs that agree on every real field but
        # where one copy is missing external IDs (espn_id, pfr_id, ...), so
        # DISTINCT * would not collapse them and picking arbitrarily would
        # silently drop crosswalk IDs.
        cols = [
            r[0]
            for r in con.execute(
                f"DESCRIBE {select}"
            ).fetchall()
        ]
        populated = " + ".join(f'("{c}" IS NOT NULL)::INT' for c in cols)
        keys = ", ".join(f'"{k}"' for k in source.dedupe_keys)
        select = f"""
            SELECT * EXCLUDE (_rn) FROM (
                SELECT *, row_number() OVER (
                    PARTITION BY {keys} ORDER BY ({populated}) DESC
                ) AS _rn
                FROM ({select})
            ) WHERE _rn = 1
        """

    con.execute(f"CREATE TABLE {source.table} AS {select}")
    rows = con.execute(f"SELECT count(*) FROM {source.table}").fetchone()[0]
    cols = con.execute(
        "SELECT count(*) FROM duckdb_columns() WHERE table_name = ?", [source.table]
    ).fetchone()[0]
    return rows, cols


def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    config.ensure_dirs()
    return duckdb.connect(str(config.DB_PATH), read_only=read_only)


def fetch_all(
    tables: list[str] | None = None,
    refresh_all: bool = False,
    refresh_current: bool = False,
    progress: Callable[[int, int], None] | None = None,
) -> list[SourceResult]:
    """Download every configured source, or a named subset. `progress` is called
    with (files finished, files in total)."""
    config.ensure_dirs()
    known = {s.table for s in SOURCES}
    if unknown := set(tables or ()) - known:
        raise ValueError(f"unknown feeds: {sorted(unknown)}")
    season = config.LAST_SEASON if refresh_current else None
    wanted = [s for s in SOURCES if tables is None or s.table in tables]
    # The web page stays open for days, and nflreadpy would hand it the copy it
    # downloaded last time.
    nfl.clear_cache()
    total, started = sum(len(_targets(s)) for s in wanted), 0

    def tick() -> None:
        nonlocal started
        if progress:
            progress(started, total)
        started += 1

    return [fetch_source(s, refresh=refresh_all, refresh_season=season, tick=tick) for s in wanted]


def register_all(con: duckdb.DuckDBPyConnection, results: list[SourceResult]) -> None:
    """Load every feed that has Parquet on disk, whether or not it was fetched now."""
    by_table = {r.table: r for r in results}
    for source in SOURCES:
        if not any(_parquet_dir(source).glob("*.parquet")):
            continue
        rows, cols = register_source(con, source)
        if r := by_table.get(source.table):
            r.rows, r.columns = rows, cols
        log.info("registered %-18s %9d rows x %3d cols", source.table, rows, cols)
