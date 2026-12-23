"""Download nflverse feeds to Parquet, then register them as DuckDB tables.

Two stages, deliberately separated:

1. `fetch_source` pulls one feed season-by-season and writes one Parquet file
   per season. Season chunking keeps peak memory bounded (play-by-play is ~400
   columns) and makes a failed run resumable -- seasons already on disk are
   skipped unless `refresh=True`.
2. `register_source` points DuckDB at the Parquet directory with
   `union_by_name`, so a season that gained or lost a column upstream widens the
   table instead of aborting the load.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass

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


def _parquet_dir(source: Source):
    return config.PARQUET_DIR / source.table


def _season_path(source: Source, season: int):
    return _parquet_dir(source) / f"season={season}.parquet"


def _flatten_nested(df: pl.DataFrame) -> pl.DataFrame:
    """Serialize list/struct columns to JSON text.

    A handful of feeds carry nested columns -- notably `contracts.cols`, a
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
                lambda v: json.dumps(v, default=str) if v is not None else None,
                return_dtype=pl.String,
            )
            .alias(c)
            for c in nested
        ]
    )


def fetch_source(source: Source, refresh: bool = False) -> SourceResult:
    """Pull one feed to Parquet. Returns per-season success/failure detail."""
    started = time.monotonic()
    loader = getattr(nfl, source.loader)
    out_dir = _parquet_dir(source)
    out_dir.mkdir(parents=True, exist_ok=True)

    written: list[int] = []
    failed: dict[int, str] = {}
    rows = 0
    columns = 0

    if source.seasonless:
        path = out_dir / "all.parquet"
        if refresh or not path.exists():
            df = _flatten_nested(loader(**source.kwargs))
            df.write_parquet(path)
            log.info("%-18s %8d rows", source.table, df.height)
        return SourceResult(source.table, 0, 0, [], {}, time.monotonic() - started)

    for season in config.season_range(source.floor):
        path = _season_path(source, season)
        if path.exists() and not refresh:
            written.append(season)
            continue
        try:
            df = _flatten_nested(loader(seasons=[season], **source.kwargs))
        except Exception as exc:  # upstream 404s for seasons that don't exist yet
            failed[season] = f"{type(exc).__name__}: {exc}"
            log.warning("%-18s %d FAILED %s", source.table, season, exc)
            continue
        if df.height == 0:
            failed[season] = "empty"
            continue
        df.write_parquet(path)
        written.append(season)
        log.info("%-18s %d %7d rows x %3d cols", source.table, season, df.height, df.width)

    # Row and column counts are filled in by register_source, which reads the
    # Parquet set through DuckDB's union_by_name. Counting here with a strict
    # polars scan would fail on legitimate schema drift between seasons --
    # depth_charts, for one, gains a column in 2025.
    return SourceResult(
        source.table, rows, columns, written, failed, time.monotonic() - started
    )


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


def build(
    tables: list[str] | None = None, refresh: bool = False
) -> list[SourceResult]:
    """Fetch and register every configured source (or a named subset)."""
    config.ensure_dirs()
    selected = [s for s in SOURCES if tables is None or s.table in tables]
    results: list[SourceResult] = []

    for source in selected:
        result = fetch_source(source, refresh=refresh)
        results.append(result)

    by_table = {r.table: r for r in results}
    with connect() as con:
        for source in selected:
            if not _parquet_dir(source).exists():
                continue
            rows, cols = register_source(con, source)
            by_table[source.table].rows = rows
            by_table[source.table].columns = cols
            log.info("registered %-18s %9d rows x %3d cols", source.table, rows, cols)

    return results
