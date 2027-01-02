"""The local web page's server. Claude itself is replaced by a stand-in script."""

import http.client
import json
import os
import re
import stat
import threading
import time
from http.server import ThreadingHTTPServer

import pytest

from coaches_booth import config, tools, web

needs_db = pytest.mark.skipif(not config.DB_PATH.exists(), reason="no warehouse")


def _stream(*events):
    return [json.dumps(e) for e in events]


def _tool(name, args, result):
    return _stream(
        {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": "t1", "name": web.PREFIX + name, "input": args}]}},
        {"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": "t1", "content": [{"type": "text", "text": result}]}]}})


def test_parse_result_matches_the_real_table_format():
    rec = tools.QueryRecord(sql="x", columns=["player", "note"], row_count=2,
                            rows=[("Ja'Marr Chase", "a | b"), ("(none) rows", None)])
    got = web.parse_result("Assumptions: 2020.\n\n" + tools.format_table(rec) + "\n\nSQL:\nSELECT 1")
    assert got["columns"] == ["player", "note"]
    assert got["rows"][0] == ["Ja'Marr Chase", "a | b"]
    assert got["assumed"] == "2020." and got["sql"] == "SELECT 1" and not got["truncated"]


@pytest.mark.parametrize("text", ["", "ERROR: no", "(0 rows)", "3 candidate(s) for 'x'"])
def test_parse_result_without_a_table(text):
    assert web.parse_result(text) is None


def test_translate():
    table = tools.format_table(tools.QueryRecord(sql="", columns=["n"], rows=[(1,)], row_count=1))
    events = list(web.translate(
        ["not json"]
        + _tool("run_sql", {"query": "SELECT 1 AS n"}, table)
        + _stream({"type": "stream_event", "event": {"delta": {"type": "text_delta", "text": "One"}}},
                  {"type": "result", "result": "One.", "session_id": "s"})))
    assert [e["type"] for e in events] == ["step", "data", "text", "done"]
    assert events[1]["rows"] == [["1"]] and events[1]["sql"] == "SELECT 1 AS n"
    assert events[3] == {"type": "done", "text": "One.", "session": "s"}


def test_translate_reports_a_lost_conversation():
    ev, = web.translate(_stream({"type": "result", "is_error": True,
                                 "errors": ["No conversation found with session ID: x"]}))
    assert ev["type"] == "error" and "Start a new question" in ev["text"]


@pytest.fixture
def claude(tmp_path, monkeypatch):
    """Put a stand-in `claude` first on PATH; returns a function that sets its body."""
    def install(body):
        exe = tmp_path / "claude"
        exe.write_text("#!/bin/sh\n" + body)
        exe.chmod(exe.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setattr(web, "SESSION_DIR", tmp_path / "sessions")
    return install


def test_question_goes_in_on_stdin(claude):
    claude('q=$(cat); printf \'{"type":"result","result":"got %s","session_id":"s"}\\n\' "$q"\n')
    assert list(web.ask("--help", None))[-1]["text"] == "got --help"


def test_silent_failure_shows_stderr(claude):
    claude("cat >/dev/null; echo 'not signed in' >&2; exit 1\n")
    assert list(web.ask("hi", None)) == [{"type": "error", "text": "not signed in"}]


def test_closing_stops_claude(claude, tmp_path):
    claude(f"echo $$ > {tmp_path}/pid; exec sleep 60\n")
    events = web.ask("hi", None)
    assert next(events) == {"type": "ping"}
    pid = int((tmp_path / "pid").read_text())
    started = time.monotonic()
    events.close()
    assert time.monotonic() - started < 5
    with pytest.raises(ProcessLookupError):
        os.kill(pid, 0)


def test_slow_answers_time_out(claude, monkeypatch):
    monkeypatch.setattr(web, "TIMEOUT", 0)
    claude("exec sleep 60\n")
    ev, = web.ask("hi", None)
    assert ev["type"] == "error" and "was stopped" in ev["text"]


@pytest.fixture
def send():
    server = ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]

    def go(method, path, body=None, **headers):
        con = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        con.request(method, path, body, {k.replace("_", "-"): v.format(port=port)
                                         for k, v in headers.items()})
        r = con.getresponse()
        out = r.status, r.read().decode()
        con.close()
        return out
    yield go
    server.shutdown()
    server.server_close()


def test_only_its_own_page_may_ask(send, monkeypatch):
    asked = []
    monkeypatch.setattr(web, "ask", lambda q, s: (asked.append(q), (yield {"type": "done"}))[1:])
    ok = {"Content_Type": "application/json"}
    body = json.dumps({"question": "hi"})
    assert send("POST", "/api/ask", body, Origin="http://evil.test", **ok)[0] == 403
    assert send("POST", "/api/ask", body, Host="evil.test", **ok)[0] == 403
    assert send("POST", "/api/ask", body, Content_Type="text/plain")[0] == 403
    assert send("GET", "/", Host="evil.test")[0] == 403
    assert asked == []
    status, text = send("POST", "/api/ask", body, Origin="http://localhost:{port}", **ok)
    assert status == 200 and json.loads(text) == {"type": "done"} and asked == ["hi"]


@pytest.mark.parametrize("body", [
    "nope", "[]", "{}", '{"question": " "}', '{"question": 3}',
    '{"question": "hi", "session": "--dangerous"}', json.dumps({"question": "x" * 2001})])
def test_bad_questions_are_refused(send, body):
    assert send("POST", "/api/ask", body, Content_Type="application/json")[0] == 400


def test_page_is_served_and_self_contained(send):
    status, text = send("GET", "/")
    assert status == 200 and "<title>Coaches Booth</title>" in text
    assert "innerHTML" not in text  # answers are text, never markup
    # Links may go elsewhere, but the page itself loads nothing from other sites.
    assert 'src="http' not in text and not re.search(r'<(?!a )[^>]*href="http', text)


@needs_db
def test_home_boards():
    got = web.home()
    assert got["season"] >= 2026
    for board in got["boards"]:
        values = [r["value"] for r in board["rows"]]
        assert values == sorted(values, reverse=True) and 1 <= len(values) <= 5


def _wait(check, seconds=5):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.02)
    return False


@pytest.fixture
def setup(monkeypatch, tmp_path):
    """A fresh Setup with no database yet; returns it and a way to fake the build."""
    fresh = web.Setup()
    monkeypatch.setattr(web, "SETUP", fresh)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "nflverse.duckdb")
    return fresh, lambda fn: monkeypatch.setattr(web.warehouse, "build", fn)


def test_first_run_reports_progress_then_ready(send, setup):
    fresh, build = setup
    go, calls = threading.Event(), []

    def fake(refresh_current, progress):
        calls.append(refresh_current)
        progress("download", 3, 10)
        go.wait(5)
        config.DB_PATH.touch()
        return web.warehouse.BuildReport(published=True)

    build(fake)
    assert json.loads(send("GET", "/api/setup")[1])["ready"] is False
    ok = {"Content_Type": "application/json"}
    send("POST", "/api/setup", "{}", **ok)
    assert _wait(lambda: fresh.done == 3)
    send("POST", "/api/setup", "{}", **ok)  # a second press must not start a second build
    status = json.loads(send("GET", "/api/setup")[1])
    assert (status["stage"], status["done"], status["total"]) == ("download", 3, 10)
    go.set()
    assert _wait(lambda: not fresh.stage)
    assert fresh.status()["ready"] and not fresh.error and calls == [False]


def test_failed_setup_says_why_and_can_retry(setup):
    fresh, build = setup

    def offline(**kw):
        raise OSError("no network")

    build(offline)
    fresh.start()
    assert _wait(lambda: not fresh.stage) and "no network" in fresh.error
    build(lambda **kw: web.warehouse.BuildReport(failures=["duplicate keys"]))
    fresh.start()
    assert _wait(lambda: not fresh.stage) and "duplicate keys" in fresh.error
    assert not fresh.status()["ready"]


def test_other_sites_cannot_start_a_download(send, setup):
    assert send("POST", "/api/setup", "{}", Origin="http://evil.test", Content_Type="application/json")[0] == 403
    assert send("POST", "/api/setup", "{}", Content_Type="text/plain")[0] == 403
    assert not setup[0].stage


def test_shared_links_only_work_on_the_live_site():
    page = web.PAGE.read_text()
    live, installed = page.split("if (LIVE) {\n  const a")[1].split("} else get(")
    assert 'get("q")' in live and 'get("q")' not in installed


def test_questions_to_ask_next_leave_the_answer():
    said = "Josh Allen has 25.\n\n<next>Compare Josh Allen and Joe Burrow | Show Josh Allen week by week</next>"
    ask, done = web.translate(_stream({"type": "result", "result": said, "session_id": "s"}))
    assert ask == {"type": "next", "questions": ["Compare Josh Allen and Joe Burrow", "Show Josh Allen week by week"]}
    assert done["text"] == "Josh Allen has 25."
    # Cut off, or left out: still a clean answer.
    assert [e["type"] for e in web.translate(_stream({"type": "result", "result": "Hi.\n<next>", "session_id": "s"}))] == ["done"]


def test_every_step_has_loading_lines():
    """The steps both versions report each bring up their own lines, and every drawing named exists."""
    page = web.PAGE.read_text()
    block = lambda name, end: page.split(f"const {name} = ", 1)[1].split(end, 1)[0]  # noqa: E731
    steps = re.findall(r'^  \[/(.+?)/, "(\w+)"', block("STEPS", "\n];"), re.M)
    art = set(re.findall(r"^  (\w+): \[", block("ART", "\n};"), re.M))
    named = set(re.findall(r'(?:/, |\[)"([a-z]+)", ', block("STEPS", "\nconst YEAR")))
    assert len(named) > 8 and named <= art
    for tool in ("leaders", "compare", "fantasy_finish", "streak", "list_tables", "resolve_player", "run_sql", "sql_guide"):
        label = web.step_label(tool, {})
        assert any(re.search(p, label) for p, _ in steps), label
