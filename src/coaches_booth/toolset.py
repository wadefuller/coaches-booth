"""The tools a model sees, defined once for both the agent loop and the MCP server.

Signatures become input schemas and docstrings become descriptions, so the
docstrings say when to call a tool, not only what it does.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from . import answers, prompt, tools

Scoring = Literal["half", "ppr", "std"]
SeasonType = Literal["REG", "POST"]
Runner = Callable[[Callable[[tools.Warehouse], str]], str]


def _safe(fn: Callable[[tools.Warehouse], str]) -> Callable[[tools.Warehouse], str]:
    def call(wh: tools.Warehouse) -> str:
        try:
            return fn(wh)
        except answers.BadRequest as exc:
            return f"ERROR: {exc}"
    return call


def build(run: Runner) -> list[Callable[..., str]]:
    """Tool functions bound to `run`, which supplies the warehouse for a call."""

    def leaders(
        metric: str,
        season: int | None = None,
        all_seasons: bool = False,
        position: str | None = None,
        team: str | None = None,
        season_type: SeasonType = "REG",
        scoring: Scoring = "half",
        limit: int = 10,
        order: Literal["highest", "lowest"] = "highest",
        by: Literal["player", "team"] | None = None,
    ) -> str:
        """Rank NFL players or teams by a season stat. Use for "who leads the league in
        sacks", "most rushing yards in 2023", "Lions target leaders" and "most
        receiving yards in a season". Also "which team has
        the most sacks" and points_per_drive. Do not answer these from memory.

        Args:
            metric: A stat such as sacks, passing_yards, rushing_tds, receptions,
                yards_per_carry, receiving_air_yards, fantasy_points or fantasy_ppg.
            season: Season year. Omit for the current season ("this year").
            all_seasons: True for the best single seasons since 1999.
            position: Optional, e.g. RB, WR, LB, DB.
            team: Optional team abbreviation, e.g. DET.
            season_type: REG for regular season, POST for playoffs.
            scoring: Fantasy metrics only: half, ppr or std.
            limit: How many ranks to return.
            order: lowest for rates where low is good (sack_rate, bad_throw_rate,
                turnover_worthy_rate, missed_tackle_rate) when asked who is best.
            by: team to rank teams; add team for where one team ranks. A team's
                offense and defense stats are its own, never what it allowed.
        """
        return run(_safe(lambda wh: answers.leaders(
            wh, metric, season, all_seasons, position, team, season_type, scoring, limit, order, by)))

    def compare(
        x: str,
        y: str,
        by: Literal["player", "team"] | None = None,
        position: str | None = None,
        season: int | None = None,
        season_type: SeasonType = "REG",
        scoring: Scoring = "half",
        minimum: int | None = None,
    ) -> str:
        """Two stats side by side for every qualifying player or team in a season,
        split into four groups at the median. Use for a 2x2, quadrant or scatter
        chart, or "who is high in both", within one season. For several seasons
        together, or a stat this lacks such as win percentage, use run_sql with
        chart_x and chart_y. Examples: air yards and fantasy points, completion
        percentage and air yards, deep throw rate and long run rate, points scored
        and points allowed. Works for players and for teams.

        Args:
            x: Stat across, as in leaders. Pair a rate with a rate: with
                completion_percentage, "air yards" is average_pass_depth.
            y: Stat up. Rates include deep_throw_rate and long_run_rate.
            by: player or team. Omit to let the stats decide: a passing stat with
                a rushing one compares teams.
            position: QB, RB, WR/TE, WR, TE, LB, DB... Omit to let the stats decide.
            season: Season year. Omit for the current season.
            season_type: REG for regular season, POST for playoffs.
            scoring: Fantasy metrics only: half, ppr or std.
            minimum: Attempts, carries, targets or tackles needed over the season.
                Omit for the usual cutoff, scaled to the weeks played.
        """
        return run(_safe(lambda wh: answers.compare(
            wh, x, y, by, position, season, season_type, scoring, minimum)))

    def fantasy_finish(
        position: str | None = None,
        rank: int | None = None,
        player: str | None = None,
        season: int | None = None,
        scoring: Scoring = "half",
        basis: Literal["total", "per_game"] = "total",
        top: int = 12,
    ) -> str:
        """Fantasy positional finishes since 1999. Use for "who was the RB18 in
        2020" (position and rank), "where did Saquon finish in 2024" (player) and
        "top 12 tight ends" (position). Default is half-PPR total points; the
        result also names who holds that rank under other definitions.

        Args:
            position: QB, RB, WR or TE. Also disambiguates a player's name.
            rank: The finish asked about, e.g. 18 for RB18.
            player: Player name, to see where they finished.
            season: Season year. Omit for the current season, or for a player's
                whole career.
            scoring: half, ppr or std.
            basis: total points, or per_game for points per game.
            top: List length when neither rank nor player is given.
        """
        return run(_safe(lambda wh: answers.fantasy_finish(
            wh, position, rank, player, season, scoring, basis, top)))

    def streak(
        threshold: float,
        games: int = 4,
        stat: str = "fantasy_points",
        find: Literal["latest", "longest"] = "latest",
        rule: Literal["each", "average"] = "each",
        scoring: Scoring = "half",
        player: str | None = None,
        position: str | None = None,
        season: int | None = None,
        season_type: SeasonType = "REG",
        across_seasons: bool = False,
    ) -> str:
        """Runs of consecutive games at or above a number. Use for "last time
        someone scored 18 fantasy points in 4 straight games" (latest) and
        "longest streak of 100-yard rushing games" (longest).

        Args:
            threshold: The per-game number, e.g. 18.
            games: Run length for find=latest. Ignored for longest.
            stat: fantasy_points, or a weekly stat such as rushing_yards,
                receptions, passing_tds or def_sacks.
            find: latest = most recent qualifying run; longest = longest runs.
            rule: each = every game reaches the number; average = the run averages it.
            scoring: Fantasy points only: half, ppr or std.
            player: Optional player name.
            position: Optional position, e.g. WR.
            season: Optional single season.
            season_type: REG or POST.
            across_seasons: True to let a run continue into the next season.
        """
        return run(_safe(lambda wh: answers.streak(
            wh, threshold, games, stat, find, rule, scoring, player, position,
            season, season_type, across_seasons)))

    def list_tables() -> str:
        """List every table and view in the nflverse warehouse. Call this when
        unsure what exists. Prefer the derived views over raw tables."""
        return run(lambda wh: wh.list_tables())

    def describe_table(name: str) -> str:
        """Column detail for one relation: types, null rates, and the values of
        low-cardinality columns. Call before querying a relation whose columns
        you have not seen, especially `pbp` (372 columns).

        Args:
            name: Exact relation name, e.g. pbp or player_season_stats.
        """
        return run(lambda wh: wh.describe_table(name))

    def resolve_player(name: str, position: str | None = None, season: int | None = None) -> str:
        """Resolve a player's name to candidate player_ids. Call before any
        run_sql query that filters on a player, and filter on the id. If more
        than one candidate comes back, ask the user which they mean.

        Args:
            name: Name as typed. Punctuation and suffixes are handled.
            position: Optional position filter, e.g. QB.
            season: Optional season the player must have been active in.
        """
        return run(lambda wh: wh.resolve_player(name, position=position, season=season))

    def run_sql(query: str, chart_x: str | None = None, chart_y: str | None = None) -> str:
        """Run one read-only DuckDB query over NFL data since 1999. Use when no
        other tool fits: situational play-by-play, team records, splits, joins.
        SELECT and WITH only; capped at 200 rows, so aggregate or LIMIT. An
        empty result is usually a filter or join-key problem, not a real absence.

        Args:
            query: A single SELECT or WITH statement.
            chart_x: To have the result drawn as a 2x2, the result column that goes
                across. Return everyone who qualifies, one row each (about 20 to 60),
                in a column named player or team. Leave rates as fractions.
                Add up to four columns with the counts behind the two stats, such as
                games, starts, dropbacks or record: they show when a dot is touched.
            chart_y: The result column that goes up. Plot real values, never negated ones.
        """
        return run(lambda wh: answers.chart_query(wh, query, chart_x, chart_y))

    return [leaders, compare, fantasy_finish, streak, list_tables, describe_table, resolve_player, run_sql]


def sql_guide_for(run: Runner) -> Callable[[], str]:
    """MCP only: the agent loop already has this as its system prompt."""

    def sql_guide() -> str:
        """Read once before the first run_sql call: data traps, what terms mean,
        the main views and their columns, worked example queries, and how current
        the data is. Not needed for leaders, compare, fantasy_finish or streak."""
        return run(lambda wh: prompt.build(wh.con, include_header=False))

    return sql_guide
