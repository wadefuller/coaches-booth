"""Local MCP server: the warehouse as tools for Claude Code and Claude Desktop.

    uv run nflverse-qa-mcp      # stdio; Claude starts it, you don't

Every call opens the warehouse afresh and closes it. The daily refresh swaps in
a new file, and a connection held for the life of the server would keep
answering from the old one.
"""

from __future__ import annotations

from collections.abc import Callable

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from . import config, tools, toolset

INSTRUCTIONS = """\
NFL stats and fantasy results since 1999, from a local nflverse warehouse \
refreshed daily. Use it for any question about NFL player, team or game stats.

- Every number you state must come from a tool result, never from memory.
- Use leaders, fantasy_finish or streak when one fits. Otherwise read sql_guide \
once, then use run_sql.
- Defaults: current season, regular season, half-PPR, finishes by total points, \
streaks as "at least N in every game". Say which defaults shaped the answer, and \
how current the data is when the season is in progress.
- Pass on the tool's notes when another reading changes the answer.
- If a name matches several players, ask which one.
- If the data does not cover the question, say so.
"""


def with_fresh_warehouse(fn: Callable[[tools.Warehouse], str]) -> str:
    if not config.DB_PATH.exists():
        return ("ERROR: no warehouse at " + str(config.DB_PATH)
                + ". Run `uv run nflverse-qa build` in nflverse_qa.")
    wh = tools.open_warehouse()
    try:
        return fn(wh)
    finally:
        wh.con.close()


def create() -> MCPServer:
    server = MCPServer("nfl-stats", title="NFL stats", instructions=INSTRUCTIONS,
                       log_level="WARNING")
    read_only = ToolAnnotations(read_only_hint=True, open_world_hint=False)
    for fn in [*toolset.build(with_fresh_warehouse), toolset.sql_guide_for(with_fresh_warehouse)]:
        server.add_tool(fn, annotations=read_only, structured_output=False)
    return server


def main() -> None:
    create().run("stdio")


if __name__ == "__main__":
    main()
