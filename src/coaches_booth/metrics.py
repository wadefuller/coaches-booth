"""Metric definitions: what a word in a question means, checked on every build.

schema/metrics.yaml is the single place a term is defined. It is rendered into
the prompt and executed here, so a renamed column breaks the build instead of
teaching the model SQL that no longer runs.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import duckdb
import yaml

from . import config

METRICS_PATH = config.SCHEMA_DIR / "metrics.yaml"


@dataclass(frozen=True)
class Metric:
    id: str
    synonyms: tuple[str, ...]
    definition: str
    relation: str
    sql: str
    volume: str | None = None  # column that must reach `minimum` over a full season
    minimum: int = 0

    @property
    def qualifier(self) -> str | None:
        return f"{self.volume} >= {self.minimum}" if self.volume else None

    @property
    def missing(self) -> frozenset[int]:
        """Seasons this can't be answered for, from the columns it uses."""
        used = set(re.findall(r"\w+", f"{self.sql} {self.volume or ''}"))
        return frozenset(y for col, years in gaps().items() if col in used for y in years)


@dataclass
class MetricResult:
    metric: Metric
    passed: bool
    detail: str

    def __str__(self) -> str:
        return f"[{'PASS' if self.passed else 'FAIL'}] metric {self.metric.id}: {self.detail}"


@cache
def gaps() -> dict[str, range]:
    raw = yaml.safe_load(METRICS_PATH.read_text())["gaps"]
    return {col: range(first, last + 1) for col, (first, last) in raw.items()}


def span(years) -> str:
    """{2003..2008} as "2003-2008"; every gap is one unbroken stretch."""
    return f"{min(years)}-{max(years)}"


def load(path: Path | None = None) -> tuple[list[str], list[Metric]]:
    """Return (default interpretations, metrics)."""
    raw = yaml.safe_load((path or METRICS_PATH).read_text())
    items = [
        Metric(
            id=m["id"],
            synonyms=tuple(m["synonyms"]),
            definition=" ".join(m["definition"].split()),
            relation=m["from"],
            sql=m["sql"],
            volume=m.get("volume"),
            minimum=m.get("minimum", 0),
        )
        for m in raw["metrics"]
    ]
    ids = [m.id for m in items]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate metric ids")
    return raw["defaults"], items


def verify_one(con: duckdb.DuckDBPyConnection, m: Metric) -> MetricResult:
    """The metric must run and have a non-zero value in the current season."""
    where = f"AND {m.qualifier}" if m.qualifier else ""
    # A rate's fixed volume floor may match nobody in September, so qualified
    # metrics are checked against every season instead of only the current one.
    season = "TRUE" if m.qualifier else "season = (SELECT current_season FROM warehouse_meta)"
    try:
        n = con.execute(
            f"SELECT count(*) FROM {m.relation} WHERE {season} {where} AND ({m.sql}) > 0"
        ).fetchone()[0]
    except Exception as exc:
        return MetricResult(m, False, f"{type(exc).__name__}: {exc}")
    return MetricResult(m, n > 0, f"{n:,} non-zero rows")


def verify_all(con: duckdb.DuckDBPyConnection) -> list[MetricResult]:
    return [verify_one(con, m) for m in load()[1]]


def render() -> str:
    """The prompt section."""
    defaults, items = load()
    out = ["Use these meanings unless the question says otherwise.", ""]
    out += [f"- {d}" for d in defaults]
    out += ["", "| metric | people say | meaning | SQL | from | min. volume |",
            "| --- | --- | --- | --- | --- | --- |"]
    out += [
        f"| {m.id} | {', '.join(m.synonyms)} | {m.definition}"
        f"{f' **No usable data {span(m.missing)}.**' if m.missing else ''} | `{m.sql}` "
        f"| `{m.relation}` | {m.qualifier or ''} |"
        for m in items
    ]
    return "\n".join(out)
