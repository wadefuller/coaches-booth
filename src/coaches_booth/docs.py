"""Generate the schema reference the text-to-SQL prompt is built from.

This emits a *skeleton* -- row counts, season coverage, dtypes, null rates, and
enumerated values for low-cardinality columns -- into reference/tables/ in the data folder. Prose
column semantics get hand-written on top of it; the generated facts are the part
that must never drift from the warehouse, so they are regenerated on every
build rather than maintained by hand.

Null rate and distinct-value enumeration matter more than they look: a model
that can see `season_type` only ever holds 'REG' or 'POST', and that
`pbp.epa` is 6% null, writes materially better SQL than one working from a
bare DDL dump.
"""

from __future__ import annotations

import logging
from pathlib import Path

import duckdb

from . import config
from .sources import BY_TABLE

log = logging.getLogger(__name__)

# Above this many distinct values a column is described by range/examples
# rather than enumerated in full.
ENUM_LIMIT = 25


def _table_names(con: duckdb.DuckDBPyConnection) -> list[str]:
    """Base tables and views. Views are documented too -- they are the surface
    the agent is told to prefer, so omitting them would leave the best-shaped
    relations undocumented."""
    return [
        r[0]
        for r in con.execute(
            """
            SELECT table_name AS name FROM duckdb_tables()
            UNION
            SELECT view_name FROM duckdb_views()
            WHERE schema_name = 'main' AND NOT internal
            ORDER BY name
            """
        ).fetchall()
    ]


def _column_profile(con: duckdb.DuckDBPyConnection, table: str, n_rows: int) -> list[dict]:
    cols = con.execute(
        """
        SELECT column_name, data_type
        FROM duckdb_columns()
        WHERE table_name = ?
        ORDER BY column_index
        """,
        [table],
    ).fetchall()

    out = []
    for name, dtype in cols:
        q = f'"{name}"'
        nulls, distinct = con.execute(
            f"SELECT count(*) FILTER (WHERE {q} IS NULL), count(DISTINCT {q}) FROM {table}"
        ).fetchone()

        detail = ""
        if distinct and distinct <= ENUM_LIMIT:
            vals = con.execute(
                f"SELECT DISTINCT {q} FROM {table} WHERE {q} IS NOT NULL "
                f"ORDER BY 1 LIMIT {ENUM_LIMIT}"
            ).fetchall()
            detail = ", ".join(str(v[0]) for v in vals)
        elif dtype.upper() in {
            "INTEGER", "BIGINT", "DOUBLE", "FLOAT", "DECIMAL", "SMALLINT", "DATE",
        }:
            lo, hi = con.execute(
                f"SELECT min({q}), max({q}) FROM {table}"
            ).fetchone()
            detail = f"range {lo} .. {hi}"
        else:
            vals = con.execute(
                f"SELECT {q} FROM {table} WHERE {q} IS NOT NULL LIMIT 3"
            ).fetchall()
            detail = "e.g. " + ", ".join(str(v[0]) for v in vals)

        out.append(
            {
                "name": name,
                "type": dtype,
                "null_pct": (nulls / n_rows * 100) if n_rows else 0.0,
                "distinct": distinct,
                "detail": detail,
            }
        )
    return out


def _season_span(con: duckdb.DuckDBPyConnection, table: str) -> str:
    has_season = con.execute(
        "SELECT count(*) FROM duckdb_columns() WHERE table_name = ? AND column_name = 'season'",
        [table],
    ).fetchone()[0]
    if not has_season:
        return "n/a (not season-scoped)"
    lo, hi = con.execute(f"SELECT min(season), max(season) FROM {table}").fetchone()
    return f"{lo}-{hi}"


def write_table_doc(con: duckdb.DuckDBPyConnection, table: str, out_dir: Path) -> Path:
    n_rows = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
    source = BY_TABLE.get(table)
    profile = _column_profile(con, table, n_rows)

    lines = [
        f"# `{table}`",
        "",
        f"- **Rows:** {n_rows:,}",
        f"- **Seasons:** {_season_span(con, table)}",
        f"- **Grain:** {source.grain if source else 'derived view -- see views.py'}",
    ]
    if source:
        lines.append(f"- **Source:** `nflreadpy.{source.label}`")
    if source and source.notes:
        lines.append(f"- **Notes:** {source.notes}")

    lines += [
        "",
        "| column | type | null % | distinct | values |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for c in profile:
        detail = c["detail"].replace("|", "\\|")[:160]
        lines.append(
            f"| `{c['name']}` | {c['type']} | {c['null_pct']:.1f} | "
            f"{c['distinct']:,} | {detail} |"
        )

    path = out_dir / f"{table}.md"
    path.write_text("\n".join(lines) + "\n")
    return path


def build(con: duckdb.DuckDBPyConnection) -> list[Path]:
    out_dir = config.REFERENCE_DIR / "tables"
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for table in _table_names(con):
        paths.append(write_table_doc(con, table, out_dir))
        log.info("documented %s", table)

    index = ["# nflverse warehouse -- table index", ""]
    for table in _table_names(con):
        n = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        src = BY_TABLE.get(table)
        index.append(
            f"- [`{table}`](tables/{table}.md) -- {n:,} rows"
            + (f" -- {src.grain}" if src and src.grain else "")
        )
    (config.REFERENCE_DIR / "INDEX.md").write_text("\n".join(index) + "\n")
    return paths
