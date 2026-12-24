"""The server as Claude sees it: a real subprocess, over stdio."""

import asyncio
import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from coaches_booth import agent, config, mcp_server, tools

pytestmark = pytest.mark.skipif(not config.DB_PATH.exists(), reason="no warehouse")


def test_over_stdio():
    async def go():
        params = StdioServerParameters(command=sys.executable, args=["-m", "coaches_booth.mcp_server"])
        async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
            init = await s.initialize()
            listed = (await s.list_tools()).tools
            calls = {}
            for name, args in {
                "leaders": {"metric": "sacks", "season": 2021},
                "fantasy_finish": {"position": "RB", "rank": 18, "season": 2020},
                "streak": {"threshold": 18},
                "run_sql": {"query": "DROP TABLE pbp"},
                "sql_guide": {},
            }.items():
                calls[name] = (await s.call_tool(name, args)).content[0].text
            return init, listed, calls

    init, listed, calls = asyncio.run(asyncio.wait_for(go(), 60))
    assert {t.name for t in listed} == {
        "leaders", "compare", "fantasy_finish", "streak", "list_tables", "describe_table",
        "resolve_player", "run_sql", "sql_guide"}
    # Claude Code truncates server instructions and tool descriptions at 2 KB.
    assert len(init.instructions) < 2000
    assert all(len(t.description) < 2000 for t in listed)
    assert "T.J. Watt" in calls["leaders"]
    assert "D'Andre Swift" in calls["fantasy_finish"]
    assert "average" in calls["streak"]
    assert calls["run_sql"].startswith("ERROR")
    assert "What the words mean" in calls["sql_guide"]


def test_each_call_sees_a_swapped_warehouse(tmp_path, monkeypatch):
    import duckdb

    def make(path, v):
        with duckdb.connect(str(path)) as c:
            c.execute(f"CREATE TABLE t AS SELECT {v} AS v")

    live = tmp_path / "w.duckdb"
    make(live, 1)
    monkeypatch.setattr(config, "DB_PATH", live)
    ask = lambda: mcp_server.with_fresh_warehouse(lambda wh: wh.run_sql("SELECT v FROM t"))  # noqa: E731
    assert "1" in ask().splitlines()[2]
    make(tmp_path / "new.duckdb", 2)
    (tmp_path / "new.duckdb").replace(live)
    assert "2" in ask().splitlines()[2]


def test_agent_loop_offers_the_same_tools():
    wh = tools.open_warehouse()
    assert len(agent._build_tools(wh)) == 8


def test_claude_is_told_how_answers_should_sound():
    """The voice rules only work if they reach Claude, and they must not crowd out
    the rules that keep answers right."""
    from coaches_booth import mcp_server, prompt

    sent = mcp_server.create().instructions
    assert prompt.VOICE in sent and "{" not in sent
    assert "Every number you state must come from a tool result" in sent
    assert "Say which defaults shaped the answer" in sent
