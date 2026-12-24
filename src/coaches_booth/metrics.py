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
    percent: bool = False  # shown as 64.1%, not 0.641
    low: bool = False  # the lowest number is the best one
    family: str | None = None  # who a 2x2 compares, where the SQL doesn't say

    @property
    def columns(self) -> set[str]:
        return set(re.findall(r"[a-z]\w*", f"{self.sql} {self.volume or ''}")) - {"nullif"}

    @property
    def qualifier(self) -> str | None:
        return f"{self.volume} >= {self.minimum}" if self.volume else None

    @property
    def missing(self) -> frozenset[int]:
        """Seasons this can't be answered for, from the columns it uses."""
        return frozenset(y for col, years in gaps().items() if col in self.columns for y in years)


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


@cache
def after_season() -> tuple[str, ...]:
    """Columns whose numbers for a season are published once it is over."""
    return tuple(yaml.safe_load(METRICS_PATH.read_text())["after_season"])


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
            percent=m.get("percent", False),
            low=m.get("low", False),
            family=m.get("family"),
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


def _since(m: Metric) -> str:
    return f"Starts {max(m.missing) + 1}." if min(m.missing) == 1999 else f"No usable data {span(m.missing)}."


def _where(m: Metric) -> str:
    sql = "" if m.sql == m.id else f"`{m.sql}`"
    return sql if m.relation == "player_season_stats" else f"{sql} from `{m.relation}`".strip()


def _short(text: str) -> str:
    """A definition without what the table's introduction already says."""
    for long, brief in ((", charted by Pro Football Reference", " (PFR)"), ("Pro Football Reference", "PFR"), (", charted by FTN", " (FTN)"),
                        ("from Next Gen Stats tracking", "from NGS"),
                        (" Regular season only.", ""), (", regular season only", ""),
                        (" Holiday games it never charted are left out.", ""),
                        (", and a few holiday games a year were never charted", ""),
                        (" A few holiday games a year were never charted, so a total can miss a game.", "")):
        text = text.replace(long, brief)
    return text


def render() -> str:
    """The prompt section."""
    defaults, items = load()
    out = ["Use these meanings unless the question says otherwise.", ""]
    out += [f"- {d}" for d in defaults]
    out += ["", "Metrics come from `player_season_stats` unless the SQL cell names another view. "
            "An empty SQL cell means the column has the metric's name. PFR is Pro Football Reference, which "
            "skipped a few holiday games a year; rates leave those out. NGS is Next Gen Stats tracking, regular "
            "season only. *Low* means lower is better, and *2018+* that the numbers start in 2018.", "",
            "| metric | people say | meaning | SQL | min. volume |",
            "| --- | --- | --- | --- | --- |"]
    out += [
        f"| {m.id} | {', '.join(s for s in m.synonyms if s != m.id.replace('_', ' '))} | {_short(m.definition)}"
        f"{' *Low.*' if m.low else ''}"
        f"{' ' + re.sub(r'^Starts (.*)[.]$', r'*\1+.*', _since(m)) if m.missing else ''} | {_where(m)} | {m.qualifier or ''} |"
        for m in items
    ]
    return "\n".join(out)
