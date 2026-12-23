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
# Longest-of columns: a season's longest kick is the max, not the sum.
_MAX_COLS = {"fg_long", "pt_long"}
# Percentages recomputed from season totals.
_RATIO_COLS = {"fg_pct": ("fg_made", "fg_att"), "pat_pct": ("pat_made", "pat_att")}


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
        elif m in _MAX_COLS:
            parts.append(f'max("{m}") AS "{m}"')
        elif m in _RATIO_COLS:
            made, att = _RATIO_COLS[m]
            parts.append(f'sum("{made}") / nullif(sum("{att}"), 0) AS "{m}"')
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
            -- The league's own flags. Deriving a conversion from first_down
            -- counts penalty first downs and misses kneels; the official rate
            -- does neither.
            third_down_converted, third_down_failed,
            fourth_down_converted, fourth_down_failed,
            fixed_drive AS drive, fixed_drive_result AS drive_result,
            drive_inside20 = 1 AS drive_reached_red_zone,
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
    """One row per player, team and cap year, in $ millions.

    `contracts` has a row per contract, and each one repeats the player's entire
    career in `season_history`. Exploding every row counts a cap hit once per
    contract ever signed, so take the history from the latest contract only.
    """
    money = ("base_salary", "prorated_bonus", "roster_bonus", "option_bonus",
             "workout_bonus", "guaranteed_salary", "cap_number", "cap_percent", "cash_paid")
    cols = ", ".join(f"json_extract_string(y.raw, '$.{m}')::DOUBLE AS {m}" for m in money)
    con.execute("DROP VIEW IF EXISTS contract_years")
    con.execute(
        f"""
        CREATE VIEW contract_years AS
        WITH latest AS (
            SELECT * FROM contracts WHERE season_history IS NOT NULL
            QUALIFY row_number() OVER (PARTITION BY otc_id
                                       ORDER BY is_active DESC, year_signed DESC, value DESC) = 1
        )
        SELECT c.player, c.position, c.gsis_id, c.otc_id,
               try_cast(json_extract_string(y.raw, '$.year') AS INT) AS cap_year,
               json_extract_string(y.raw, '$.team') AS cap_team,
               {cols}
        FROM latest c, UNNEST(from_json(c.season_history, '["JSON"]')) AS y(raw)
        WHERE try_cast(json_extract_string(y.raw, '$.year') AS INT) IS NOT NULL
        """
    )


# Fullbacks compete with running backs in every fantasy format.
_FANTASY_POS = "CASE WHEN {c} IN ('FB', 'HB') THEN 'RB' WHEN {c} IN ('QB', 'RB', 'WR', 'TE') THEN {c} END"


def create_player_season_position(con: duckdb.DuckDBPyConnection) -> None:
    """The position a player held in a given season.

    The weekly stats feed stamps one position on a whole career, so Jordan
    Matthews is a TE in 2015 and every WR rank below him is off by one. Weekly
    rosters (2002+) know better; the feed is the fallback. A table, not a view:
    it scans every roster row.
    """
    con.execute(
        f"""
        CREATE OR REPLACE TABLE player_season_position AS
        WITH roster AS (
            SELECT gsis_id AS player_id, season, position,
                   row_number() OVER (PARTITION BY gsis_id, season
                                      ORDER BY count(*) DESC, position) AS rn
            FROM rosters_weekly
            WHERE gsis_id IS NOT NULL AND position IS NOT NULL
            GROUP BY gsis_id, season, position
        ),
        feed AS (
            SELECT player_id, season, any_value(position) AS position
            FROM player_stats_week WHERE player_id IS NOT NULL
            GROUP BY player_id, season
        )
        SELECT f.player_id, f.season,
               coalesce(r.position, f.position) AS position,
               coalesce({_FANTASY_POS.format(c="r.position")},
                        {_FANTASY_POS.format(c="f.position")}) AS fantasy_position
        FROM feed f
        LEFT JOIN roster r ON r.player_id = f.player_id AND r.season = f.season AND r.rn = 1
        """
    )


def create_fantasy_weekly(con: duckdb.DuckDBPyConnection) -> None:
    """One row per QB/RB/WR/TE game with all three scorings named explicitly."""
    con.execute(
        """
        CREATE OR REPLACE VIEW fantasy_weekly AS
        SELECT s.player_id, s.player_display_name, p.fantasy_position AS position,
               canon_team(s.team) AS team, canon_team(s.opponent_team) AS opponent,
               s.season, s.season_type, s.week, s.game_id,
               -- Counts games played, so "straight games" skips byes and absences.
               row_number() OVER (PARTITION BY s.player_id, s.season, s.season_type
                                  ORDER BY s.week) AS game_number,
               s.fantasy_points                              AS points_std,
               (s.fantasy_points + s.fantasy_points_ppr) / 2 AS points_half,
               s.fantasy_points_ppr                          AS points_ppr
        FROM player_stats_week s
        JOIN player_season_position p USING (player_id, season)
        WHERE p.fantasy_position IS NOT NULL
        """
    )


def create_fantasy_finishes(con: duckdb.DuckDBPyConnection) -> None:
    """Positional finishes per regular season, wide by scoring.

    Wide rather than one row per scoring: a query that forgets to choose a
    scoring should fail to find a column, not silently triple its rows.
    """
    scorings = ("std", "half", "ppr")
    totals = ", ".join(f"sum(points_{s}) AS points_{s}" for s in scorings)
    cols = ",\n               ".join(
        f"""round(points_{s}, 2) AS points_{s},
               rank() OVER (PARTITION BY season, position
                            ORDER BY round(points_{s}, 2) DESC) AS rank_{s},
               round(points_{s} / games, 2) AS ppg_{s},
               CASE WHEN ppg_qualified THEN
                   rank() OVER (PARTITION BY season, position, ppg_qualified
                                ORDER BY round(points_{s}, 2) / games DESC)
               END AS ppg_rank_{s}"""
        for s in scorings
    )
    con.execute(
        f"""
        CREATE OR REPLACE VIEW fantasy_finishes AS
        WITH weeks AS (
            SELECT season, max(week) AS through_week FROM fantasy_weekly
            WHERE season_type = 'REG' GROUP BY season
        ),
        remaining AS (
            SELECT season, count(*) FILTER (WHERE home_score IS NULL) AS unplayed
            FROM schedules WHERE game_type = 'REG' GROUP BY season
        ),
        totals AS (
            SELECT player_id, any_value(player_display_name) AS player_display_name,
                   position, season, arg_max(team, week) AS team,
                   count(*) AS games, {totals}
            FROM fantasy_weekly WHERE season_type = 'REG'
            GROUP BY player_id, position, season
        ),
        q AS (
            SELECT t.*, w.through_week, r.unplayed = 0 AS season_complete,
                   t.games >= w.through_week // 2 AS ppg_qualified
            FROM totals t JOIN weeks w USING (season) JOIN remaining r USING (season)
        )
        SELECT season, player_id, player_display_name, position, team, games,
               through_week, season_complete,
               {cols}
        FROM q
        """
    )


BUILDERS = (
    create_game_results,
    create_player_season_stats,
    create_team_season_stats,
    create_player_game_log,
    create_pbp_lite,
    create_contract_years,
    create_player_season_position,
    create_fantasy_weekly,
    create_fantasy_finishes,
)


def build(con: duckdb.DuckDBPyConnection) -> list[str]:
    """Create every view. Returns names of views that failed, for reporting."""
    failed = []
    for builder in BUILDERS:
        try:
            builder(con)
            log.info("view %s", builder.__name__.removeprefix("create_"))
        except Exception as exc:
            failed.append(f"{builder.__name__.removeprefix('create_')}: {exc}")
            log.error("view %s FAILED: %s", builder.__name__, exc)
    return failed
