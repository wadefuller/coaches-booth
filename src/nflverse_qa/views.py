"""Derived views -- the surface the text-to-SQL agent should prefer.

Raw nflverse tables are correct but hostile to generated SQL: play-by-play is
~400 columns wide, season totals don't exist anywhere (only weekly rows), and
the join keys between feeds are inconsistent. Most questions become a
single-table SELECT against one of these views, and a single-table SELECT is
dramatically likelier to be right.

Design rules for anything added here:

* Name columns the way a person would ask about them.
* Never silently mix regular season and postseason -- every view that spans both
  carries `season_type`, and the docs tell the agent to filter it.
* Push the known traps into the view rather than the prompt: `game_results`
  resolves `spread_line` sign conventions and winner logic once, so no generated
  query has to get it right again.
"""

from __future__ import annotations

import logging

import duckdb

log = logging.getLogger(__name__)

# Columns that identify a weekly stat row rather than measure something.
_STAT_ID_COLS = {
    "player_id", "player_name", "player_display_name", "position",
    "position_group", "headshot_url", "season", "week", "season_type",
    "game_id", "team", "opponent_team",
}
_TEAM_ID_COLS = {"season", "week", "team", "season_type", "game_id", "opponent_team"}

# Rate stats are averaged over games, not summed -- summing a share yields
# nonsense like a 340% target share.
_MEAN_COLS = {
    "target_share", "air_yards_share", "wopr", "racr", "pacr", "passing_cpoe",
}


def _numeric_measures(
    con: duckdb.DuckDBPyConnection, table: str, id_cols: set[str]
) -> list[str]:
    rows = con.execute(
        """
        SELECT column_name, data_type FROM duckdb_columns()
        WHERE table_name = ? ORDER BY column_index
        """,
        [table],
    ).fetchall()
    numeric = {"BIGINT", "INTEGER", "SMALLINT", "TINYINT", "DOUBLE", "FLOAT", "DECIMAL", "HUGEINT"}
    return [
        c for c, t in rows
        if c not in id_cols and t.upper().split("(")[0] in numeric
    ]


def _rollup_exprs(measures: list[str]) -> str:
    parts = []
    for m in measures:
        if m in _MEAN_COLS:
            parts.append(f'avg("{m}") AS "{m}"')
        else:
            parts.append(f'sum("{m}") AS "{m}"')
    return ",\n               ".join(parts)


def create_game_results(con: duckdb.DuckDBPyConnection) -> None:
    """One row per game with winner, margin, and market fields resolved.

    Two conventions worth burning in here rather than re-deriving per query:
    `result` is home_score - away_score, and `spread_line` is quoted from the
    HOME team's perspective (positive = home favored).
    """
    con.execute("DROP VIEW IF EXISTS game_results")
    con.execute(
        """
        CREATE VIEW game_results AS
        SELECT
            game_id, season, week, game_type,
            game_type = 'REG' AS is_regular_season,
            game_type <> 'REG' AS is_playoff,
            gameday::DATE AS game_date, weekday, gametime,
            home_team, away_team, home_score, away_score,
            home_score - away_score        AS home_margin,
            abs(home_score - away_score)   AS margin,
            CASE WHEN home_score > away_score THEN home_team
                 WHEN away_score > home_score THEN away_team END AS winning_team,
            CASE WHEN home_score > away_score THEN away_team
                 WHEN away_score > home_score THEN home_team END AS losing_team,
            home_score = away_score        AS is_tie,
            home_score + away_score        AS total_points,
            spread_line, total_line,
            home_moneyline, away_moneyline,
            (home_score - away_score) > spread_line  AS home_covered,
            (home_score + away_score) > total_line   AS went_over,
            div_game::BOOLEAN AS is_division_game,
            overtime::BOOLEAN AS went_to_overtime,
            roof, surface, temp, wind, stadium, location,
            home_rest, away_rest,
            home_coach, away_coach, referee,
            home_qb_id, home_qb_name, away_qb_id, away_qb_name,
            old_game_id
        FROM schedules
        WHERE home_score IS NOT NULL
        """
    )


def create_player_season_stats(con: duckdb.DuckDBPyConnection) -> None:
    """Season totals per player. Weekly rows summed; rate stats averaged."""
    measures = _numeric_measures(con, "player_stats_week", _STAT_ID_COLS | {"week"})
    con.execute("DROP VIEW IF EXISTS player_season_stats")
    con.execute(
        f"""
        CREATE VIEW player_season_stats AS
        SELECT player_id,
               any_value(player_display_name) AS player_display_name,
               any_value(position)            AS position,
               any_value(position_group)      AS position_group,
               season,
               season_type,
               count(DISTINCT week)           AS games,
               list_distinct(list(team))      AS teams,
               {_rollup_exprs(measures)}
        FROM player_stats_week
        GROUP BY player_id, season, season_type
        """
    )


def create_team_season_stats(con: duckdb.DuckDBPyConnection) -> None:
    measures = _numeric_measures(con, "team_stats_week", _TEAM_ID_COLS | {"week"})
    con.execute("DROP VIEW IF EXISTS team_season_stats")
    con.execute(
        f"""
        CREATE VIEW team_season_stats AS
        WITH record AS (
            SELECT canon_team(team) AS team, season, is_regular_season,
                   count(*) FILTER (WHERE canon_team(team) = canon_team(winning_team)) AS wins,
                   count(*) FILTER (WHERE canon_team(team) = canon_team(losing_team))  AS losses,
                   count(*) FILTER (WHERE is_tie)              AS ties,
                   sum(points_for)     AS points_for,
                   sum(points_against) AS points_against
            FROM (
                SELECT home_team AS team, home_score AS points_for,
                       away_score AS points_against, *
                FROM game_results
                UNION ALL
                SELECT away_team AS team, away_score AS points_for,
                       home_score AS points_against, *
                FROM game_results
            )
            GROUP BY 1, 2, 3
        )
        SELECT s.team, s.season, s.season_type,
               count(DISTINCT s.week) AS games,
               r.wins, r.losses, r.ties, r.points_for, r.points_against,
               {_rollup_exprs(measures)}
        FROM team_stats_week s
        LEFT JOIN record r
               ON r.team = canon_team(s.team) AND r.season = s.season
              AND r.is_regular_season = (s.season_type = 'REG')
        GROUP BY s.team, s.season, s.season_type,
                 r.wins, r.losses, r.ties, r.points_for, r.points_against
        """
    )


def create_player_game_log(con: duckdb.DuckDBPyConnection) -> None:
    """Weekly stat lines with game context (opponent, date, venue, outcome)."""
    con.execute("DROP VIEW IF EXISTS player_game_log")
    con.execute(
        """
        CREATE VIEW player_game_log AS
        SELECT s.*,
               canon_team(s.team)          AS team_std,
               canon_team(s.opponent_team) AS opponent_std,
               g.game_date, g.weekday,
               g.home_team, g.away_team,
               -- Team codes differ by feed (LV vs OAK, JAC vs JAX), so every
               -- comparison goes through canon_team; a raw `=` silently
               -- evaluates false. See team_ids.py.
               canon_team(s.team) = canon_team(g.home_team) AS is_home,
               CASE WHEN canon_team(s.team) = canon_team(g.home_team)
                    THEN 'home' ELSE 'away' END AS venue,
               canon_team(s.team) = canon_team(g.winning_team) AS team_won,
               CASE WHEN canon_team(s.team) = canon_team(g.home_team)
                    THEN g.home_margin ELSE -g.home_margin END AS team_margin,
               g.roof, g.surface, g.temp, g.wind, g.stadium,
               g.is_playoff, g.is_division_game
        FROM player_stats_week s
        LEFT JOIN game_results g USING (game_id)
        """
    )


def create_pbp_lite(con: duckdb.DuckDBPyConnection) -> None:
    """A narrow, plainly-named slice of play-by-play for situational questions.

    Full `pbp` stays available for anything exotic. This exists because ~400
    columns of context reliably produces worse SQL than ~60 well-chosen ones,
    and because the situational flags people actually ask about (red zone, third
    down, two-minute drill) are derived, not stored.
    """
    con.execute("DROP VIEW IF EXISTS pbp_lite")
    con.execute(
        """
        CREATE VIEW pbp_lite AS
        SELECT
            game_id, play_id, season, week, season_type, posteam, defteam,
            home_team, away_team, qtr, down, ydstogo, yardline_100,
            game_seconds_remaining, half_seconds_remaining,
            score_differential, posteam_score, defteam_score,
            play_type, "desc" AS play_description,  -- `desc` is reserved in SQL
            yards_gained, epa, wpa, success, air_yards, yards_after_catch,
            passer_player_id, passer_player_name,
            rusher_player_id, rusher_player_name,
            receiver_player_id, receiver_player_name,
            pass_attempt, rush_attempt, complete_pass, incomplete_pass,
            interception, sack, fumble_lost, touchdown, pass_touchdown,
            rush_touchdown, first_down, penalty, shotgun, no_huddle,
            qb_dropback, qb_scramble, field_goal_result, kick_distance,
            -- Derived situational flags. `yardline_100` is distance to the
            -- opponent's end zone, so red zone is <= 20.
            yardline_100 <= 20                       AS is_red_zone,
            yardline_100 <= 10                       AS is_inside_ten,
            down = 3                                 AS is_third_down,
            down IN (3, 4)                           AS is_late_down,
            half_seconds_remaining <= 120            AS is_two_minute,
            qtr >= 4 AND abs(score_differential) <= 8 AS is_clutch,
            ydstogo <= 2                             AS is_short_yardage
        FROM pbp
        """
    )


def create_contract_years(con: duckdb.DuckDBPyConnection) -> None:
    """Explode the JSON per-year cap table in `contracts` into rows."""
    con.execute("DROP VIEW IF EXISTS contract_years")
    con.execute(
        """
        CREATE VIEW contract_years AS
        SELECT c.player, c.position, c.team, c.gsis_id, c.otc_id,
               c.year_signed, c.years, c.value, c.apy, c.guaranteed,
               y.year::VARCHAR                AS cap_year,
               y.team                         AS cap_team,
               y.base_salary::DOUBLE          AS base_salary,
               y.prorated_bonus::DOUBLE       AS prorated_bonus,
               y.roster_bonus::DOUBLE         AS roster_bonus,
               y.guaranteed_salary::DOUBLE    AS guaranteed_salary,
               y.cap_number::DOUBLE           AS cap_number,
               y.cap_percent::DOUBLE          AS cap_percent,
               y.cash_paid::DOUBLE            AS cash_paid
        FROM contracts c,
             UNNEST(from_json(c.cols, '["JSON"]')) AS t(raw),
             LATERAL (
                 SELECT json_extract_string(raw, '$.year')             AS year,
                        json_extract_string(raw, '$.team')             AS team,
                        json_extract_string(raw, '$.base_salary')      AS base_salary,
                        json_extract_string(raw, '$.prorated_bonus')   AS prorated_bonus,
                        json_extract_string(raw, '$.roster_bonus')     AS roster_bonus,
                        json_extract_string(raw, '$.guaranteed_salary') AS guaranteed_salary,
                        json_extract_string(raw, '$.cap_number')       AS cap_number,
                        json_extract_string(raw, '$.cap_percent')      AS cap_percent,
                        json_extract_string(raw, '$.cash_paid')        AS cash_paid
             ) y
        WHERE c.cols IS NOT NULL
        """
    )


BUILDERS = (
    create_game_results,
    create_player_season_stats,
    create_team_season_stats,
    create_player_game_log,
    create_pbp_lite,
    create_contract_years,
)


def build(con: duckdb.DuckDBPyConnection) -> list[str]:
    """Create every view. Returns names of views that failed, for reporting."""
    failed = []
    for builder in BUILDERS:
        try:
            builder(con)
            log.info("view %s", builder.__name__.removeprefix("create_"))
        except Exception as exc:
            failed.append(f"{builder.__name__}: {exc}")
            log.error("view %s FAILED: %s", builder.__name__, exc)
    return failed
