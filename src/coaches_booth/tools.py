"""Tool implementations, independent of any LLM.

Deliberately separated from agent.py so the whole tool surface can be tested
without an API key. Everything the model can do to the warehouse goes through
here, which makes this the one place safety has to be enforced.

Three layers of enforcement on run_sql, because a prompt instruction is not a
security boundary:

1. The DuckDB connection is opened read-only. A DDL/DML statement fails in the
   engine even if the statement check above it were bypassed.
2. Statements are checked to be a single SELECT/WITH. This is about clear error
   messages and blocking multi-statement payloads, not about being the only
   guard.
3. Results are capped and queries are interrupted past a deadline, so a
   `SELECT * FROM pbp` can't wedge the session or blow up the context window.

Every query is recorded in a QueryLog regardless of outcome. That log is the
provenance shown alongside the answer -- the model states no number the log
can't account for.
"""

from __future__ import annotations

import logging
import re
import threading
import time
from dataclasses import dataclass, field
from typing import Any

import duckdb

from . import config, names, prompt

log = logging.getLogger(__name__)

MAX_ROWS = 200
QUERY_TIMEOUT_SECONDS = 30.0

# A leading statement must be SELECT or WITH. Leading comments and whitespace
# are stripped first so a commented query isn't rejected.
_COMMENT = re.compile(r"(--[^\n]*\n)|(/\*.*?\*/)", re.DOTALL)
_ALLOWED_START = re.compile(r"^\s*(select|with)\b", re.IGNORECASE)


@dataclass
class QueryRecord:
    """One executed query and what came back. The unit of provenance."""

    sql: str
    columns: list[str] = field(default_factory=list)
    rows: list[tuple] = field(default_factory=list)
    row_count: int = 0
    truncated: bool = False
    seconds: float = 0.0
    error: str | None = None
    params: dict | None = None

    @property
    def ok(self) -> bool:
        return self.error is None


@dataclass
class QueryLog:
    records: list[QueryRecord] = field(default_factory=list)

    def add(self, record: QueryRecord) -> QueryRecord:
        self.records.append(record)
        return record

    @property
    def successful(self) -> list[QueryRecord]:
        return [r for r in self.records if r.ok]


def _strip_comments(sql: str) -> str:
    return _COMMENT.sub(" ", sql)


def check_readonly(sql: str) -> str | None:
    """Return an error message if `sql` isn't a single read-only statement."""
    body = _strip_comments(sql).strip().rstrip(";")
    if not body:
        return "Empty query."
    if ";" in body:
        return (
            "Multiple statements are not allowed. Send one SELECT at a time."
        )
    if not _ALLOWED_START.match(body):
        return (
            "Only SELECT and WITH queries are allowed. This connection is "
            "read-only."
        )
    return None


def format_table(record: QueryRecord, max_col_width: int = 40) -> str:
    """Render a result as a compact text table for the model to read."""
    if record.error:
        return f"ERROR: {record.error}"
    if not record.rows:
        return "(0 rows)\n\nAn empty result is usually a filter or join-key problem -- check the conventions before reporting it as a real absence."

    def cell(v: Any) -> str:
        s = "NULL" if v is None else str(v)
        return s if len(s) <= max_col_width else s[: max_col_width - 1] + "…"

    header = [str(c) for c in record.columns]
    body = [[cell(v) for v in row] for row in record.rows]
    widths = [
        max(len(header[i]), *(len(r[i]) for r in body)) if body else len(header[i])
        for i in range(len(header))
    ]

    lines = [
        " | ".join(h.ljust(widths[i]) for i, h in enumerate(header)),
        "-+-".join("-" * w for w in widths),
    ]
    lines += [" | ".join(c.ljust(widths[i]) for i, c in enumerate(r)) for r in body]

    note = f"\n({record.row_count} rows"
    if record.truncated:
        note += f", truncated to {MAX_ROWS} -- add a LIMIT or aggregate further"
    note += f", {record.seconds:.2f}s)"
    return "\n".join(lines) + note


class Warehouse:
    """Read-only handle on the warehouse, plus the four tool operations.

    Holds the connection and the query log for one question.
    """

    def __init__(self, con: duckdb.DuckDBPyConnection, log_: QueryLog | None = None):
        self.con = con
        self.log = log_ or QueryLog()

    # -- tool: list_tables ---------------------------------------------------
    def list_tables(self) -> str:
        rows = self.con.execute(
            """
            SELECT table_name AS name, 'table' AS kind FROM duckdb_tables()
            UNION ALL
            SELECT view_name, 'view' FROM duckdb_views()
            WHERE schema_name = 'main' AND NOT internal
            ORDER BY kind, name
            """
        ).fetchall()
        return "\n".join(f"{kind:5s} {name}" for name, kind in rows)

    # -- tool: describe_table ------------------------------------------------
    def describe_table(self, name: str) -> str:
        return prompt.describe_table(self.con, name)

    # -- tool: resolve_player ------------------------------------------------
    def resolve_player(
        self, name: str, position: str | None = None, season: int | None = None
    ) -> str:
        hits = names.resolve(self.con, name, position=position, season=season)
        if not hits:
            return (
                f"No player matches {name!r}"
                + (f" at position {position}" if position else "")
                + (f" active in {season}" if season else "")
                + ". Check the spelling, or say the warehouse has no such player. "
                "Nicknames are not indexed."
            )
        lines = [
            f"{len(hits)} candidate(s) for {name!r}"
            + (" -- AMBIGUOUS, ask the user which one" if len(hits) > 1 else "")
        ]
        for h in hits:
            # Teams by season are how a reader tells two namesakes apart.
            stints = self.con.execute(
                "SELECT DISTINCT season, team FROM player_game_log "
                "WHERE player_id = ? AND team IS NOT NULL ORDER BY season", [h["gsis_id"]]).fetchall()
            spells: list[list] = []  # [team, first, last], a return being its own spell
            for year, team in stints:
                last = next((x for x in reversed(spells) if x[0] == team), None)
                if last and year - last[2] <= 1:
                    last[2] = year
                else:
                    spells.append([team, year, year])
            played = ", ".join(f"{t} {a}" + (f"-{b}" if b > a else "") for t, a, b in spells)
            lines.append(
                f"  player_id={h['gsis_id']}  {h['display_name']}  "
                f"pos={h['position'] or '??'}  seasons={h['first_season']}-{h['last_season']}  "
                f"games={h['games_played']}" + (f"  teams={played}" if played else "")
            )
        return "\n".join(lines)

    # -- tool: run_sql -------------------------------------------------------
    def run_sql(self, query: str) -> str:
        problem = check_readonly(query)
        if problem:
            record = self.log.add(QueryRecord(sql=query, error=problem))
            return f"ERROR: {problem}"
        return format_table(self.execute(query))

    def execute(self, query: str, params: dict | None = None) -> QueryRecord:
        """Run a query with the deadline and row cap, and log it."""
        started = time.monotonic()
        # DuckDB has no per-query timeout, so arm a watchdog that interrupts the
        # connection. Without this a full pbp scan can hang the whole session.
        watchdog = threading.Timer(QUERY_TIMEOUT_SECONDS, self.con.interrupt)
        watchdog.daemon = True
        watchdog.start()
        try:
            rel = self.con.execute(query, params) if params else self.con.execute(query)
            columns = [c[0] for c in rel.description]
            # Fetch one past the cap so truncation can be reported honestly
            # rather than silently handing back a partial answer.
            fetched = rel.fetchmany(MAX_ROWS + 1)
        except Exception as exc:
            return self.log.add(
                QueryRecord(
                    sql=query,
                    params=params,
                    seconds=time.monotonic() - started,
                    error=f"{type(exc).__name__}: {exc}",
                )
            )
        finally:
            watchdog.cancel()

        truncated = len(fetched) > MAX_ROWS
        rows = fetched[:MAX_ROWS]
        return self.log.add(
            QueryRecord(
                sql=query,
                params=params,
                columns=columns,
                rows=rows,
                row_count=len(rows),
                truncated=truncated,
                seconds=time.monotonic() - started,
            )
        )


def open_warehouse(log_: QueryLog | None = None) -> Warehouse:
    """Open a read-only connection with the json extension loaded."""
    con = duckdb.connect(str(config.DB_PATH), read_only=True)
    con.execute("LOAD json;")
    return Warehouse(con, log_)
