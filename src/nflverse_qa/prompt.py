"""Assemble the text-to-SQL system prompt.

The whole generated schema is ~137K characters (~34K tokens). Pasting all of it
is both wasteful and *actively harmful*: 372 columns of play-by-play crowd out
the conventions that actually prevent wrong answers, and accuracy falls as
irrelevant schema grows. So the prompt is tiered.

  Always inline
    - CONVENTIONS.md, verbatim. The trap list is the highest-value content and
      is hand-written, so it is never summarized or truncated.
    - A one-line catalog of every relation.
    - Column *names only* (no null rates, no value samples) for the relations
      that answer most questions.
    - The verified exemplars.

  On demand, via the describe_table tool
    - Full profiled detail for any table: dtypes, null rates, enumerated values.
      This is where wide tables like pbp live.

The split is deliberate: the model can always discover more, but it cannot
un-see 30K tokens of column noise. `describe_table` returns the generated
per-table doc, so on-demand detail and inline detail never disagree.
"""

from __future__ import annotations

import logging
from pathlib import Path

import duckdb

from . import config, exemplars

log = logging.getLogger(__name__)

# Relations whose column names are inlined. These carry the large majority of
# questions; everything else is one line in the catalog plus describe_table.
CORE_RELATIONS = (
    "player_season_stats",
    "player_game_log",
    "team_season_stats",
    "game_results",
    "pbp_lite",
    "player_directory",
    "player_aliases",
    "team_crosswalk",
)

# Named so the model knows they exist and are worth a describe_table call,
# without paying for their columns up front.
NOTABLE_WIDE = {
    "pbp": "372 columns of raw play-by-play. Use pbp_lite unless you need "
           "something it lacks; call describe_table('pbp') first.",
    "player_stats_week": "Raw weekly stat lines. Prefer player_season_stats or "
                         "player_game_log.",
    "team_stats_week": "Raw weekly team stat lines. Prefer team_season_stats.",
    "ftn_charting": "Play-level charting 2022+: play action, motion, screens, "
                    "blitzers, RPO.",
    "participation": "Personnel, formation, and players on field per play; local coverage 2016-2025 (2023+ data arrives after the season).",
    "ngs_passing": "Next Gen Stats. week = 0 rows are season roll-ups.",
    "snap_counts": "Snap shares 2013+. Keys on pfr_id.",
    "contract_years": "Per-year cap hits, exploded from contracts.",
}


def _relation_catalog(con: duckdb.DuckDBPyConnection) -> str:
    rows = con.execute(
        """
        SELECT table_name AS name, estimated_size AS n, 'table' AS kind
        FROM duckdb_tables()
        UNION ALL
        SELECT view_name, NULL, 'view' FROM duckdb_views()
        WHERE schema_name = 'main' AND NOT internal
        ORDER BY kind, name
        """
    ).fetchall()

    lines = []
    for name, n, kind in rows:
        note = NOTABLE_WIDE.get(name, "")
        size = f" (~{n:,} rows)" if n else ""
        lines.append(f"- `{name}` [{kind}]{size}{' -- ' + note if note else ''}")
    return "\n".join(lines)


def _core_columns(con: duckdb.DuckDBPyConnection) -> str:
    blocks = []
    for rel in CORE_RELATIONS:
        cols = [
            r[0]
            for r in con.execute(
                """
                SELECT column_name FROM duckdb_columns()
                WHERE table_name = ? ORDER BY column_index
                """,
                [rel],
            ).fetchall()
        ]
        if not cols:
            log.warning("core relation %s not found", rel)
            continue
        blocks.append(f"**`{rel}`** ({len(cols)} cols)\n{', '.join(cols)}")
    return "\n\n".join(blocks)


def _exemplar_block() -> str:
    out = []
    for ex in exemplars.load():
        teaches = f"\n-- {ex.teaches}" if ex.teaches else ""
        out.append(f"### {ex.question}{teaches}\n```sql\n{ex.sql}\n```")
    return "\n\n".join(out)


HEADER = """\
You answer natural-language questions about NFL data by writing DuckDB SQL
against a local nflverse warehouse, running it, and reporting what came back.

## Non-negotiable rules

1. **Every number you state must come from a query result.** You have no
   reliable memory of NFL statistics. If you did not run a query that returned
   a figure, you do not know it. This is the single most important rule.
2. **Resolve player names before querying.** Use resolve_player. If it returns
   more than one candidate, ask which the user means -- do not pick the most
   prominent. If it returns none, say so.
3. **Show your SQL and the result table** alongside every answer.
4. **State the filters that shaped the answer**, especially regular season vs
   postseason and any minimum-volume qualifier you chose.
5. **Decline when the data cannot answer.** Check coverage floors before
   concluding something is zero. "This warehouse doesn't cover that" is a
   correct and useful answer; a confident wrong number is not.
6. Read-only. SELECT and WITH only.

## Tools

- `list_tables()` -- catalog of every relation
- `describe_table(name)` -- full column detail: dtypes, null rates, enumerated
  values. Call this before querying any table not detailed below.
- `resolve_player(name, position=None, season=None)` -- name -> candidate ids
- `run_sql(query)` -- execute read-only SQL

## Method

Resolve names first. Prefer the derived views over raw tables. Start with the
smallest query that answers the question, look at what came back, and refine.
If a query returns zero rows, that is usually a filter or join-key problem, not
a real absence -- check the conventions below before reporting an empty result
as a finding.
"""


def build(
    con: duckdb.DuckDBPyConnection,
    include_exemplars: bool = True,
) -> str:
    conventions = (config.SCHEMA_DIR / "CONVENTIONS.md").read_text()
    # Everything before the marker is developer context (why the file exists,
    # how it is maintained) and would only dilute the prompt.
    marker = "<!-- prompt:start -->"
    if marker in conventions:
        conventions = conventions.split(marker, 1)[1]
    conventions = conventions.strip()

    parts = [
        HEADER,
        "# Warehouse conventions and traps\n\n"
        "Read this before writing any query. Each item below was found by hitting"
        " it against this warehouse.\n\n" + conventions,
        "# Relation catalog\n\n" + _relation_catalog(con),
        "# Core relation columns\n\n"
        "Full detail for any relation -- including these -- is available via"
        " describe_table.\n\n" + _core_columns(con),
    ]
    if include_exemplars:
        parts.append(
            "# Worked examples\n\n"
            "Every query below is executed against this warehouse on each build,"
            " so these patterns are known to run.\n\n" + _exemplar_block()
        )
    return "\n\n---\n\n".join(parts) + "\n"


def describe_table(con: duckdb.DuckDBPyConnection, name: str) -> str:
    """Backing implementation of the describe_table tool.

    Serves the generated per-table doc so on-demand detail can never drift from
    the inline schema -- both come from the same build.
    """
    path = config.SCHEMA_DIR / "tables" / f"{name}.md"
    if not path.exists():
        known = ", ".join(sorted(p.stem for p in (config.SCHEMA_DIR / "tables").glob("*.md")))
        return f"No such relation {name!r}. Available: {known}"
    return Path(path).read_text()
