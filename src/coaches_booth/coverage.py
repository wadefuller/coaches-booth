"""What became of every column nflverse publishes.

schema/coverage.yaml sorts each source column by whether a named metric uses it.
Nothing here can say a stat is right; it says no column was overlooked.
"""

from __future__ import annotations

from collections import Counter
from fnmatch import fnmatchcase
from pathlib import Path

import duckdb
import yaml

from . import config

COVERAGE_PATH = config.SCHEMA_DIR / "coverage.yaml"
KINDS = {"metric": "in a named metric", "ready": "in a ready-made view", "ask": "Claude can look it up",
         "idea": "worth naming next", "skip": "left out on purpose", "new": "not looked at yet"}
# Tables this project builds; their columns come from the ones listed.
OURS = {"feed_status", "player_aliases", "player_directory", "player_season_position", "season_counts",
        "team_crosswalk", "warehouse_meta", "teams"}


def load(path: Path = COVERAGE_PATH) -> dict[str, list[tuple[str, list[str], str]]]:
    """{table: [(kind, patterns, note)]}, the shared rules last."""
    raw = yaml.safe_load(path.read_text())

    def rules(items: list[dict]) -> list[tuple[str, list[str], str]]:
        out = []
        for item in items:
            kind = next(k for k in item if k in KINDS)
            out.append((kind, item[kind], item.get("what") or item.get("why") or ""))
        return out
    return {t: rules(items) + rules(raw["everywhere"]) for t, items in raw["tables"].items()}


def sort_columns(tables: dict[str, list[str]], rules=None) -> list[tuple[str, str, str, str]]:
    """(table, column, kind, note) for every column."""
    rules = rules or load()
    out = []
    for table, columns in sorted(tables.items()):
        for col in columns:
            out.append((table, col, *next(((kind, note) for kind, patterns, note in rules.get(table, [])
                                           if any(fnmatchcase(col, p) for p in patterns)), ("new", ""))))
    return out


def columns(con: duckdb.DuckDBPyConnection) -> dict[str, list[str]]:
    rows = con.execute("SELECT table_name, list(column_name ORDER BY column_index) FROM duckdb_columns() "
                       "WHERE table_name IN (SELECT table_name FROM duckdb_tables()) GROUP BY ALL").fetchall()
    return {t: cols for t, cols in rows if t not in OURS}


def render(found: list[tuple[str, str, str, str]]) -> str:
    tables = sorted({t for t, *_ in found})
    count = Counter((t, k) for t, _, k, _ in found)
    out = [f"{'':16}" + "".join(f"{k:>8}" for k in KINDS)]
    out += [f"{t:16}" + "".join(f"{count[t, k] or '-':>8}" for k in KINDS) for t in tables]
    total = Counter(k for _, _, k, _ in found)
    out += [f"{'total':16}" + "".join(f"{total[k]:>8}" for k in KINDS), ""]
    out += [f"{k:8}{say}" for k, say in KINDS.items()]
    ideas = list(dict.fromkeys(note for *_, k, note in found if k == "idea"))
    if ideas:
        out += ["", "Worth naming next:"] + [f"  - {i}" for i in ideas]
    new = [f"{t}.{c}" for t, c, k, _ in found if k == "new"]
    if new:
        out += ["", "Not looked at yet: " + ", ".join(new)]
    return "\n".join(out)
