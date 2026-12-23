"""Load and verify the question -> SQL exemplars.

Few-shot exemplars are the highest-leverage part of a text-to-SQL prompt and
also the easiest to get quietly wrong: an exemplar with a typo, a stale column,
or a join that returns nothing still *looks* authoritative to the model and
teaches the broken pattern. So every exemplar is executed against the live
warehouse on each build, and the build fails if any of them do.

Two levels of assertion:

* `min_rows` -- the query must return at least this many rows. Catches joins
  that silently produce nothing, which is the dominant failure mode.
* `expect`   -- named columns of the first row must equal these values. Used
  where the answer is a known fact, so a warehouse regression surfaces here
  rather than in the eval set.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import duckdb
import yaml

from . import config

log = logging.getLogger(__name__)

EXEMPLAR_PATH = config.SCHEMA_DIR / "exemplars.yaml"


@dataclass
class Exemplar:
    id: str
    tier: str
    question: str
    sql: str
    teaches: str = ""
    min_rows: int = 1
    expect: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExemplarResult:
    exemplar: Exemplar
    passed: bool
    detail: str
    rows: int = 0

    def __str__(self) -> str:
        flag = "PASS" if self.passed else "FAIL"
        return f"[{flag}] {self.exemplar.tier} {self.exemplar.id}: {self.detail}"


def load(path: Path | None = None) -> list[Exemplar]:
    raw = yaml.safe_load((path or EXEMPLAR_PATH).read_text())
    out = []
    for item in raw["exemplars"]:
        out.append(
            Exemplar(
                id=item["id"],
                tier=item["tier"],
                question=item["question"],
                sql=item["sql"].strip(),
                teaches=" ".join(item.get("teaches", "").split()),
                min_rows=item.get("min_rows", 1),
                expect=item.get("expect") or {},
            )
        )
    ids = [e.id for e in out]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise ValueError(f"duplicate exemplar ids: {sorted(dupes)}")
    return out


def verify_one(con: duckdb.DuckDBPyConnection, ex: Exemplar) -> ExemplarResult:
    try:
        rel = con.execute(ex.sql)
        cols = [c[0] for c in rel.description]
        rows = rel.fetchall()
    except Exception as exc:
        return ExemplarResult(ex, False, f"{type(exc).__name__}: {exc}")

    if len(rows) < ex.min_rows:
        return ExemplarResult(
            ex, False, f"returned {len(rows)} rows, expected >= {ex.min_rows}", len(rows)
        )

    for key, want in ex.expect.items():
        if key not in cols:
            return ExemplarResult(ex, False, f"expected column {key!r} not in result", len(rows))
        got = rows[0][cols.index(key)]
        if got != want:
            return ExemplarResult(
                ex, False, f"{key}: got {got!r}, expected {want!r}", len(rows)
            )

    return ExemplarResult(ex, True, f"{len(rows)} rows", len(rows))


def verify_all(con: duckdb.DuckDBPyConnection) -> list[ExemplarResult]:
    return [verify_one(con, ex) for ex in load()]
