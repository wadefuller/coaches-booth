"""Coaches Booth, a local web page for asking questions: `coaches-booth`.

The page posts a question here. This server runs the signed-in `claude` command
line tool with only the nfl-stats tools, and streams back what it is doing, the
data it found and the written answer, one JSON object per line.

It listens on this computer only, and answers only pages it served itself:
otherwise any website open in the browser could spend the user's Claude usage.
"""

from __future__ import annotations

import json
import os
import queue
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
import webbrowser
from collections.abc import Iterable, Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import answers, config, tools, warehouse

PORT = 8770
TIMEOUT = 240
MAX_QUESTION = 2000
PAGE = Path(__file__).with_name("web.html")
PREFIX = "mcp__nfl-stats__"
# Sent while Claude is quiet. Writing it fails once the page has gone, and that
# is what stops Claude.
PING = '{"type": "ping"}'
# Follow-up questions resume a Claude session, which is tied to its folder. This
# one is outside any project, so no CLAUDE.md is picked up.
SESSION_DIR = Path.home() / ".cache" / "coaches-booth"
HOME_BOARDS = [("passing_yards", "Passing yards"), ("rushing_yards", "Rushing yards"),
               ("receiving_yards", "Receiving yards"), ("sacks", "Sacks"),
               ("fantasy_points", "Half-PPR points")]
PAGE_NOTE = """\
Your answer appears on a page that draws charts by itself from your tables, so lean toward an \
answer it can draw. Before looking anything up, pick the chart that shows the most:
- Two different stats: a 2x2, with every qualifying player or team as a dot. This is the one to \
reach for whenever two stats are named or implied: "on the basis of EPA and win percentage", "X \
and Y", "X vs Y", "efficient but unlucky", "good on both", value for money (production against cap \
hit), volume against efficiency. "Best" or "most underrated" with no stat that settles it also \
works as a 2x2 of how much and how well. Use compare for one season. For several seasons \
together, or a stat compare lacks, use run_sql with chart_x and chart_y. Never settle for a \
ranking table when two stats were asked about. Say who stands out on both and who is high on just \
one, in a short paragraph or two, and skip the table.
- A ranking by one stat: one row per player or team, best first, becomes bars. Give 10 rows for a \
leaderboard here, not 5.
- One player or team over time: Season or Week as the first column, one row each, becomes a \
line or bars.
- Two or three players or teams over time: Season or Week first, then one column each headed \
only by the name, all the same stat, becomes a line for each. Put a short line above it naming \
the stat and ending in a colon: "Passing yards by season:"
- A streak you look up draws itself.
Two or three named players, or one over time, are lines or bars, not a 2x2.
When the answer is a single number, add the small table that puts it in context if you already \
have it or one more quick lookup gets it: his other seasons, his weeks, or who else is near the \
top. Leave the table out when there is nothing to compare. Don't mention the chart or say you \
can't draw. If someone wants another kind of chart, say this page draws rankings, seasons, \
weeks and 2x2s, and give the numbers.

After the answer, on its own last line, suggest two or three questions this fan would ask next, \
like this:
<next>Compare Josh Allen and Joe Burrow by season | Show Josh Allen week by week</next>
Make each one short, complete on its own with full names, answerable from this data, and about \
something you noticed in the numbers, and favor ones that make a good chart, with a 2x2 \
of two stats among them when it fits. Skip the line when \
you're asking a question back."""
NEXT = re.compile(r"\s*<next>(.*?)(?:</next>|$)\s*", re.S)
CSP = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
       "connect-src 'self'; img-src data:; base-uri 'none'; form-action 'none'; "
       "frame-ancestors 'self'")


# -- reading tool output -----------------------------------------------------

def parse_result(text: str) -> dict | None:
    """Turn a tool's text reply back into columns and rows, or None if it holds
    no table. Cells are cut by the ruler line, so a value may contain ' | '."""
    body, _, sql = text.partition("\nSQL:\n")
    lines = body.splitlines()
    ruler = next((i for i, line in enumerate(lines)
                  if i and line and set(line) <= {"-", "+"}), None)
    if ruler is None:
        return None
    spans, at = [], 0
    for part in lines[ruler].split("-+-"):
        spans.append((at, at + len(part)))
        at += len(part) + 3

    def cut(line: str) -> list[str]:
        return [line[a:b].strip() for a, b in spans]

    rows = []
    for line in lines[ruler + 1:]:
        if not line or (line.startswith("(") and " rows" in line):
            break
        rows.append(cut(line))
    first = lines[0]
    extra = {name: json.loads(line.removeprefix(mark)) for line in lines
             for name, mark in (("games", answers.GAMES), ("grid", answers.GRID)) if line.startswith(mark)}
    return {
        "columns": cut(lines[ruler - 1]),
        "rows": rows,
        "assumed": first.removeprefix("Assumptions: ") if first.startswith("Assumptions: ") else "",
        "truncated": "truncated to" in body,
        "sql": sql.strip(),
    } | extra


def step_label(tool: str, args: dict) -> str:
    if tool == "leaders":
        return f"Ranking players by {str(args.get('metric', 'that stat')).replace('_', ' ')}"
    if tool == "compare":
        return f"Comparing {args.get('x', 'one stat')} and {args.get('y', 'another')}".replace("_", " ")
    if tool == "resolve_player":
        return f"Looking up {args.get('name', 'the player')}"
    return {
        "fantasy_finish": "Checking fantasy finishes",
        "streak": "Searching game logs for streaks",
        "run_sql": "Digging through the stats",
        "sql_guide": "Checking how the stats are kept",
    }.get(tool, "Seeing what stats there are")


def translate(lines: Iterable[str]) -> Iterator[dict]:
    """Claude's stream-json output as the few events the page needs."""
    calls: dict[str, tuple[str, dict]] = {}
    for line in lines:
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind = ev.get("type")
        if kind == "stream_event":
            delta = ev.get("event", {}).get("delta", {})
            if delta.get("type") == "text_delta":
                yield {"type": "text", "text": delta["text"]}
        elif kind in ("assistant", "user"):
            content = ev.get("message", {}).get("content")
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_use" and block["name"].startswith(PREFIX):
                    tool = block["name"].removeprefix(PREFIX)
                    calls[block["id"]] = (tool, block["input"])
                    yield {"type": "step", "text": step_label(tool, block["input"])}
                elif block.get("type") == "tool_result" and block.get("tool_use_id") in calls:
                    tool, args = calls[block["tool_use_id"]]
                    body = block.get("content")
                    text = body if isinstance(body, str) else "\n".join(
                        b.get("text", "") for b in body or [])
                    if tool in ("sql_guide", "describe_table", "list_tables", "resolve_player"):
                        continue
                    found = parse_result(text)
                    if found:
                        found["sql"] = found["sql"] or args.get("query", "")
                        yield {"type": "data", **found}
        elif kind == "ping":
            yield ev
        elif kind == "result":
            if ev.get("is_error"):
                why = ev.get("result") or " ".join(map(str, ev.get("errors") or []))
                if "No conversation found" in why:
                    why = "This conversation can't be continued any more. Start a new question."
                if "/login" in why:
                    why = "Claude isn't signed in. Run `claude auth login` in a terminal, then ask again."
                yield {"type": "error", "text": why
                       or "Claude stopped before it finished. Try again."}
            else:
                text = ev.get("result") or ""
                asks = [q.strip() for m in NEXT.finditer(text) for q in re.split(r"[|\n]", m[1])]
                if any(asks):
                    yield {"type": "next", "questions": [q for q in asks if 5 < len(q) < 160][:3]}
                yield {"type": "done", "text": NEXT.sub("", text).rstrip(),
                       "session": ev.get("session_id")}


# -- running Claude ----------------------------------------------------------

def command(session: str | None) -> list[str]:
    server = {"command": sys.executable, "args": ["-m", "coaches_booth.mcp_server"],
              "env": {"COACHES_BOOTH_DB": str(config.DB_PATH)}}
    cmd = ["claude", "-p", "--mcp-config", json.dumps({"mcpServers": {"nfl-stats": server}}),
           "--strict-mcp-config", "--tools", "", "--allowedTools", "mcp__nfl-stats",
           "--append-system-prompt", PAGE_NOTE,
           "--output-format", "stream-json", "--include-partial-messages", "--verbose"]
    return cmd + (["--resume", session] if session else [])


def ask(question: str, session: str | None) -> Iterator[dict]:
    """Events for one question. Closing the generator stops Claude."""
    if not shutil.which("claude"):
        yield {"type": "error", "text": "The `claude` command line tool isn't installed. "
               "Install Claude Code from claude.com/claude-code, sign in with `claude auth login`, then ask again."}
        return
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(
        command(session), cwd=SESSION_DIR, text=True, encoding="utf-8", start_new_session=True,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    lines: queue.Queue[str | None] = queue.Queue()
    errors: list[str] = []

    def pump() -> None:
        for line in proc.stdout:
            lines.put(line)
        lines.put(None)

    pumps = [threading.Thread(target=pump, daemon=True),
             threading.Thread(target=lambda: errors.extend(proc.stderr), daemon=True)]
    for t in pumps:
        t.start()
    deadline = time.monotonic() + TIMEOUT
    ended = False
    try:
        try:
            # On stdin, so a question starting with "-" is never read as an option.
            proc.stdin.write(question)
            proc.stdin.close()
        except BrokenPipeError:
            pass

        def arriving() -> Iterator[str]:
            while True:
                if time.monotonic() > deadline:
                    raise TimeoutError
                try:
                    line = lines.get(timeout=1)
                except queue.Empty:
                    line = PING
                if line is None:
                    return
                yield line

        try:
            for ev in translate(arriving()):
                ended = ended or ev["type"] in ("done", "error")
                yield ev
        except TimeoutError:
            ended = True
            yield {"type": "error", "text": "That took longer than four minutes, so it was "
                   "stopped. Try a narrower question."}
        if not ended:
            pumps[1].join(2)
            yield {"type": "error", "text": "".join(errors).strip()[-300:]
                   or "Claude ended without an answer. Try again."}
    finally:
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            proc.kill()


# -- getting and updating the data -------------------------------------------

class Setup:
    """One build at a time, run from the page: the first download and updates."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.stage, self.done, self.total, self.error = "", 0, 0, ""

    def status(self) -> dict:
        return {"ready": config.DB_PATH.exists(), "claude": bool(shutil.which("claude")),
                "stage": self.stage, "done": self.done, "total": self.total,
                "error": self.error}

    def start(self) -> None:
        with self._lock:
            if self.stage:
                return
            self.stage, self.done, self.total, self.error = "download", 0, 1, ""
        threading.Thread(target=self._run, daemon=True).start()

    def _tell(self, stage: str, done: int, total: int) -> None:
        self.stage, self.done, self.total = stage, done, total

    def _run(self) -> None:
        try:
            # Files already on disk are kept, so a retry picks up where it stopped.
            report = warehouse.build(refresh_current=config.DB_PATH.exists(), progress=self._tell)
            if not report.published:
                self.error = ("The new data didn't pass its checks, so it wasn't used: "
                              + "; ".join(report.failures)[:300])
        except warehouse.AlreadyRunning:
            self.error = "An update is already running in another window. Try again in a few minutes."
        except Exception as exc:
            self.error = f"The download stopped: {exc}. Check your connection and try again."
        finally:
            self.stage = ""


SETUP = Setup()


# -- the page's own data -----------------------------------------------------

def home() -> dict:
    """How current the data is, and this season's leaders. No Claude involved."""
    wh = tools.open_warehouse()
    try:
        season, week, through = wh.con.execute(
            "SELECT current_season, last_week_with_stats, stats_through FROM warehouse_meta"
        ).fetchone()
        boards = []
        for metric, title in HOME_BOARDS:
            answers.leaders(wh, metric, limit=5)
            rec = wh.log.records[-1]
            rows = [dict(zip(rec.columns, r)) for r in rec.rows[:5]]
            if rows:
                boards.append({"title": title, "rows": [
                    {"rank": r["rank"], "player": r["player"], "team": r["team"],
                     "value": r[rec.columns[-1]]} for r in rows]})
        return {"season": season, "week": week, "through": str(through), "boards": boards}
    finally:
        wh.con.close()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args) -> None:
        pass

    def _trusted(self) -> bool:
        port = self.server.server_address[1]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        return (self.headers.get("Host") in hosts
                and (origin is None or origin.removeprefix("http://") in hosts))

    def _send(self, status: int, kind: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", CSP)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, value: dict) -> None:
        self._send(status, "application/json", json.dumps(value, default=str).encode())

    def do_GET(self) -> None:
        if not self._trusted():
            return self._json(403, {"error": "Open this page at localhost."})
        path = self.path.partition("?")[0]
        if path == "/":
            return self._send(200, "text/html; charset=utf-8", PAGE.read_bytes())
        if path == "/api/setup":
            return self._json(200, SETUP.status())
        if path == "/api/home":
            try:
                return self._json(200, home())
            except Exception as exc:  # the page still works without the boards
                return self._json(500, {"error": str(exc)})
        return self._json(404, {"error": "Not found."})

    def do_POST(self) -> None:
        # The JSON content type also makes a cross-site request need a preflight,
        # which this server never grants.
        if not self._trusted() or self.headers.get("Content-Type") != "application/json":
            return self._json(403, {"error": "Ask from the page itself."})
        if self.path == "/api/setup":
            SETUP.start()
            return self._json(200, SETUP.status())
        if self.path != "/api/ask":
            return self._json(404, {"error": "Not found."})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 20_000:
                raise ValueError
            body = json.loads(self.rfile.read(size))
            question = body["question"].strip()
            session = str(uuid.UUID(body["session"])) if body.get("session") else None
            if not 0 < len(question) <= MAX_QUESTION:
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            return self._json(400, {"error": f"Ask a question of up to {MAX_QUESTION} characters."})
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        events = ask(question, session)
        try:
            for ev in events:
                self.wfile.write(json.dumps(ev).encode() + b"\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass  # the person pressed Stop or closed the page
        finally:
            events.close()


def serve(port: int = PORT, open_browser: bool = True) -> int:
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as exc:
        print(f"Can't use port {port}: {exc.strerror}. Try --port {port + 1}.", file=sys.stderr)
        return 1
    server.daemon_threads = True
    url = f"http://localhost:{port}"
    print(f"Coaches Booth is at {url} (Ctrl+C to stop)", flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0
