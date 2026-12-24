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

# Weekly rates that can be neither summed nor averaged: a two-target game must not
# weigh as much as a twelve-target one. The views work them out from season totals.
_WEEKLY_RATES = {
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
        if m in _WEEKLY_RATES:
            continue
        if m in _MAX_COLS:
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


def create_season_counts(con: duckdb.DuckDBPyConnection) -> None:
    """What the stats feed doesn't count, per player, team and season: added up
    from play-by-play, players on the field, and snap counts. Stored, because
    those are slow to scan. NULL means not collected, never zero.

    * Deep throws: 20+ air yards (the feed's passing_20 is completions that
      GAINED 20). Air yards and expected completions start in 2006.
    * Routes: pass plays a receiver or tight end was on the field for. Nobody
      publishes who ran a route on each play, so this counts a few plays where
      a tight end blocked. 2016+, and each season arrives after it ends.
    * Snap share is offensive snaps by backs, receivers and tight ends. 2013+.
    * Pro Football Reference charts bad throws, contact, broken and missed tackles
      and pressures, 2018+. It never charted a handful of holiday games a year and the
      feed stores those as zeros, so the rates leave out games where nobody has any. FTN flags throws that should have been picked, 2022+.
    * Next Gen Stats (tracking, 2016+, yards over expected 2018+) publishes a season
      figure only for players with enough volume, and none for the playoffs.
    * FTN also charts play action, blitzes and motion, 2022+, and contested targets,
      which it counted differently before 2023. Man and zone coverage is 2018+; a new
      provider from 2023 calls more plays man, and a season arrives after it ends.
    * Drives leave out ones that were only kneel-downs or a return. Points are the
      offense's own: touchdowns, conversions and field goals.
    * Coverage numbers name the nearest defender on a throw, by Pro Football
      Reference, 2018+. Huddles were barely recorded before 2006.
    """
    con.execute("""
        CREATE OR REPLACE TABLE season_counts AS
        WITH plays AS (
            SELECT *, canon_team(posteam) AS team FROM pbp WHERE down IS NOT NULL
        ), skill AS (
            SELECT player_id, season, fantasy_position AS pos FROM player_season_position
            WHERE fantasy_position IN ('RB', 'WR', 'TE')
        ), charted AS (
            SELECT game_id FROM pfr_pass_week GROUP BY 1 HAVING sum(passing_bad_throws) > 0
        ), drives AS (
            SELECT season, season_type, any_value(canon_team(posteam)) FILTER (WHERE down IS NOT NULL) AS team,
                   any_value(canon_team(defteam)) FILTER (WHERE down IS NOT NULL) AS against,
                   any_value(fixed_drive_result) AS result, max(first_down) AS moved, max(drive_inside20) = 1 AS red_zone,
                   arg_min(yardline_100, play_id) FILTER (WHERE down IS NOT NULL) AS start_at,
                   count(*) FILTER (WHERE down IS NOT NULL AND qb_kneel = 0 AND (pass_attempt = 1 OR rush_attempt = 1)) AS snaps,
                   sum(CASE WHEN touchdown = 1 AND td_team = posteam THEN 6 ELSE 0 END
                       + CASE WHEN field_goal_result = 'made' THEN 3 ELSE 0 END
                       + CASE WHEN extra_point_result = 'good' THEN 1 ELSE 0 END
                       + CASE WHEN two_point_conv_result = 'success' THEN 2 ELSE 0 END) AS points
            FROM pbp GROUP BY season, season_type, game_id, fixed_drive HAVING snaps > 0
        ), parts AS (
            SELECT passer_player_id AS player_id, team, season, season_type,
                   sum(CASE WHEN season >= 2006 THEN (coalesce(air_yards, 0) >= 20)::INT END) AS deep,
                   sum(cpoe) AS cpoe_sum, count(cpoe) AS cpoe_throws, count(*) AS throws
            FROM plays WHERE pass_attempt = 1 AND sack = 0 GROUP BY ALL
            UNION ALL BY NAME
            SELECT coalesce(passer_player_id, rusher_player_id) AS player_id, team, season, season_type,
                   count(qb_epa) AS dropbacks, sum(qb_epa) AS dropback_epa
            FROM plays WHERE qb_dropback = 1 GROUP BY ALL
            UNION ALL BY NAME
            SELECT rusher_player_id AS player_id, team, season, season_type,
                   count(success) AS rushes, sum(success) AS rush_successes,
                   count(*) FILTER (WHERE yardline_100 <= 5) AS inside_5
            FROM plays WHERE rush_attempt = 1 AND qb_kneel = 0 GROUP BY ALL
            UNION ALL BY NAME
            SELECT receiver_player_id AS player_id, team, season, season_type,
                   count(*) FILTER (WHERE yardline_100 <= 20) AS red_zone
            FROM plays WHERE pass_attempt = 1 AND sack = 0 AND season NOT BETWEEN 2003 AND 2008 GROUP BY ALL
            UNION ALL BY NAME
            SELECT r.player_id, r.team, r.season, r.season_type, count(*) AS routes,
                   count(*) FILTER (WHERE r.receiver_player_id = r.player_id) AS route_targets,
                   coalesce(sum(r.receiving_yards) FILTER (WHERE r.receiver_player_id = r.player_id), 0) AS route_yards,
                   count(*) FILTER (WHERE r.cover = 'MAN_COVERAGE') AS man_routes,
                   sum(r.receiving_yards) FILTER (WHERE r.receiver_player_id = r.player_id AND r.cover = 'MAN_COVERAGE') AS man_yards,
                   count(*) FILTER (WHERE r.cover = 'ZONE_COVERAGE') AS zone_routes,
                   sum(r.receiving_yards) FILTER (WHERE r.receiver_player_id = r.player_id AND r.cover = 'ZONE_COVERAGE') AS zone_yards
            FROM (SELECT unnest(string_split(o.offense_players, ';')) AS player_id, p.team, p.season,
                         p.season_type, p.receiver_player_id, p.receiving_yards, o.defense_man_zone_type AS cover
                  FROM participation o JOIN plays p ON p.game_id = o.nflverse_game_id AND p.play_id = o.play_id
                  WHERE p.qb_dropback = 1 AND o.offense_players <> '') r
            JOIN skill k ON k.player_id = r.player_id AND k.season = r.season AND k.pos <> 'RB'
            GROUP BY ALL
            UNION ALL BY NAME
            SELECT i.gsis_id AS player_id, canon_team(s.team) AS team, s.season,
                   CASE WHEN s.game_type = 'REG' THEN 'REG' ELSE 'POST' END AS season_type,
                   sum(s.offense_snaps) AS snaps, sum(t.snaps) AS team_snaps
            FROM snap_counts s
            JOIN (SELECT game_id, team, max(offense_snaps) AS snaps FROM snap_counts GROUP BY ALL) t USING (game_id, team)
            JOIN players i ON i.pfr_id = s.pfr_player_id
            JOIN skill k ON k.player_id = i.gsis_id AND k.season = s.season
            GROUP BY ALL
            UNION ALL BY NAME
            SELECT receiver_player_id AS player_id, team, season, season_type,
                   sum(yards_after_catch - xyac_mean_yardage) AS yac_extra,
                   count(yards_after_catch - xyac_mean_yardage) AS yac_catches
            FROM plays WHERE complete_pass = 1 AND season >= 2006 GROUP BY ALL
            UNION ALL BY NAME
            SELECT p.passer_player_id AS player_id, p.team, p.season, p.season_type,
                   count(*) FILTER (WHERE f.is_interception_worthy) AS worthy
            FROM ftn_charting f JOIN plays p ON p.game_id = f.nflverse_game_id AND p.play_id = f.nflverse_play_id
            WHERE p.pass_attempt = 1 AND p.sack = 0 GROUP BY ALL
            UNION ALL BY NAME
            SELECT i.gsis_id AS player_id, canon_team(w.team) AS team, w.season,
                   CASE WHEN w.game_type = 'REG' THEN 'REG' ELSE 'POST' END AS season_type,
                   sum(w.passing_bad_throws) AS bad_throws, sum(s.attempts) AS bad_tries
            FROM (SELECT *, sum(passing_bad_throws) OVER (PARTITION BY game_id) AS charted FROM pfr_pass_week) w
            JOIN players i ON i.pfr_id = w.pfr_player_id
            JOIN player_stats_week s ON s.player_id = i.gsis_id AND s.season = w.season AND s.week = w.week
            WHERE w.charted > 0 GROUP BY ALL
            UNION ALL BY NAME
            SELECT i.gsis_id AS player_id, canon_team(w.team) AS team, w.season,
                   CASE WHEN w.game_type = 'REG' THEN 'REG' ELSE 'POST' END AS season_type,
                   sum(w.rushing_yards_after_contact) FILTER (WHERE w.charted > 0) AS contact_yards,
                   sum(w.carries) FILTER (WHERE w.charted > 0) AS contact_carries,
                   sum(w.rushing_broken_tackles) AS broken
            FROM (SELECT *, sum(rushing_yards_after_contact) OVER (PARTITION BY game_id) AS charted FROM pfr_rush_week) w JOIN players i ON i.pfr_id = w.pfr_player_id GROUP BY ALL
            UNION ALL BY NAME
            SELECT i.gsis_id AS player_id, canon_team(w.team) AS team, w.season,
                   CASE WHEN w.game_type = 'REG' THEN 'REG' ELSE 'POST' END AS season_type,
                   sum(w.receiving_broken_tackles) AS broken
            FROM pfr_rec_week w JOIN players i ON i.pfr_id = w.pfr_player_id GROUP BY ALL
            UNION ALL BY NAME
            SELECT i.gsis_id AS player_id, canon_team(w.team) AS team, w.season,
                   CASE WHEN w.game_type = 'REG' THEN 'REG' ELSE 'POST' END AS season_type,
                   sum(w.def_pressures) AS pressures, sum(w.def_missed_tackles) FILTER (WHERE w.charted > 0) AS missed,
                   sum(w.def_missed_tackles + w.def_tackles_combined) FILTER (WHERE w.charted > 0) AS tackle_tries
            FROM (SELECT *, sum(def_missed_tackles) OVER (PARTITION BY game_id) AS charted FROM pfr_def_week) w JOIN players i ON i.pfr_id = w.pfr_player_id GROUP BY ALL
            UNION ALL BY NAME
            SELECT player_gsis_id AS player_id, canon_team(team_abbr) AS team, season, season_type,
                   avg_time_to_throw * attempts AS throw_time, attempts AS throw_timed
            FROM ngs_passing WHERE week = 0
            UNION ALL BY NAME
            SELECT player_gsis_id AS player_id, canon_team(team_abbr) AS team, season, season_type,
                   avg_separation * targets AS open_yards, targets AS open_targets
            FROM ngs_receiving WHERE week = 0
            UNION ALL BY NAME
            SELECT player_gsis_id AS player_id, canon_team(team_abbr) AS team, season, season_type,
                   rush_yards_over_expected_per_att * rush_attempts AS extra_yards,
                   CASE WHEN rush_yards_over_expected_per_att IS NOT NULL THEN rush_attempts END AS extra_carries
            FROM ngs_rushing WHERE week = 0
            UNION ALL BY NAME
            SELECT coalesce(p.passer_player_id, p.rusher_player_id) AS player_id, p.team, p.season, p.season_type,
                   count(*) AS charted_db, count(*) FILTER (WHERE f.is_play_action) AS play_action, count(*) FILTER (WHERE f.is_screen_pass) AS screens,
                   count(*) FILTER (WHERE f.n_blitzers > 0) AS blitzed,
                   sum(p.qb_epa) FILTER (WHERE f.n_blitzers > 0) AS blitz_epa
            FROM ftn_charting f JOIN plays p ON p.game_id = f.nflverse_game_id AND p.play_id = f.nflverse_play_id
            WHERE p.qb_dropback = 1 GROUP BY ALL
            UNION ALL BY NAME
            SELECT NULL AS player_id, canon_team(p.defteam) AS team, p.season, p.season_type,
                   count(*) AS faced_db, count(*) FILTER (WHERE f.n_blitzers > 0) AS blitzes
            FROM ftn_charting f JOIN plays p ON p.game_id = f.nflverse_game_id AND p.play_id = f.nflverse_play_id
            WHERE p.qb_dropback = 1 GROUP BY ALL
            UNION ALL BY NAME
            SELECT NULL AS player_id, p.team, p.season, p.season_type,
                   count(*) AS charted_plays, count(*) FILTER (WHERE f.is_motion) AS motion
            FROM ftn_charting f JOIN plays p ON p.game_id = f.nflverse_game_id AND p.play_id = f.nflverse_play_id
            WHERE p.qb_dropback = 1 OR (p.rush_attempt = 1 AND p.qb_kneel = 0) GROUP BY ALL
            UNION ALL BY NAME
            SELECT p.receiver_player_id AS player_id, p.team, p.season, p.season_type,
                   count(*) AS contested, count(*) FILTER (WHERE p.complete_pass = 1) AS contested_caught
            FROM ftn_charting f JOIN plays p ON p.game_id = f.nflverse_game_id AND p.play_id = f.nflverse_play_id
            WHERE p.pass_attempt = 1 AND p.sack = 0 AND f.is_contested_ball AND p.season >= 2023 GROUP BY ALL
            UNION ALL BY NAME
            SELECT coalesce(p.passer_player_id, p.rusher_player_id) AS player_id, p.team, p.season, p.season_type,
                   count(*) FILTER (WHERE o.defense_man_zone_type = 'MAN_COVERAGE') AS man_db,
                   sum(p.qb_epa) FILTER (WHERE o.defense_man_zone_type = 'MAN_COVERAGE') AS man_epa,
                   count(*) FILTER (WHERE o.defense_man_zone_type = 'ZONE_COVERAGE') AS zone_db,
                   sum(p.qb_epa) FILTER (WHERE o.defense_man_zone_type = 'ZONE_COVERAGE') AS zone_epa
            FROM participation o JOIN plays p ON p.game_id = o.nflverse_game_id AND p.play_id = o.play_id
            WHERE p.qb_dropback = 1 AND p.season >= 2018 GROUP BY ALL
            UNION ALL BY NAME
            SELECT i.gsis_id AS player_id, canon_team(w.team) AS team, w.season, CASE WHEN w.game_type = 'REG' THEN 'REG' ELSE 'POST' END AS season_type,
                   sum(w.times_pressured) AS pressured, sum(d.n) AS pressure_db
            FROM pfr_pass_week w JOIN players i ON i.pfr_id = w.pfr_player_id JOIN charted USING (game_id)
            JOIN (SELECT game_id, coalesce(passer_player_id, rusher_player_id) AS id, count(*) AS n
                  FROM plays WHERE qb_dropback = 1 GROUP BY ALL) d ON d.game_id = w.game_id AND d.id = i.gsis_id
            GROUP BY ALL
            UNION ALL BY NAME
            SELECT i.gsis_id AS player_id, canon_team(w.team) AS team, w.season, CASE WHEN w.game_type = 'REG' THEN 'REG' ELSE 'POST' END AS season_type,
                   sum(w.receiving_drop) AS drops, sum(s.targets) AS drop_tries
            FROM pfr_rec_week w JOIN players i ON i.pfr_id = w.pfr_player_id JOIN charted USING (game_id)
            JOIN player_stats_week s ON s.player_id = i.gsis_id AND s.season = w.season AND s.week = w.week
            GROUP BY ALL
            UNION ALL BY NAME
            SELECT NULL AS player_id, team, season, season_type, count(*) AS drives, sum(points) AS drive_points,
                   count(*) FILTER (WHERE result = 'Punt' AND snaps <= 3 AND moved = 0) AS three_outs
            FROM drives GROUP BY ALL
            UNION ALL BY NAME
            SELECT NULL AS player_id, against AS team, season, season_type, count(*) AS drives_faced, sum(points) AS drive_points_against
            FROM drives GROUP BY ALL
            UNION ALL BY NAME
            SELECT i.gsis_id AS player_id, canon_team(w.team) AS team, w.season, CASE WHEN w.game_type = 'REG' THEN 'REG' ELSE 'POST' END AS season_type,
                   sum(w.def_targets) AS cover_targets, sum(w.def_completions_allowed) AS cover_caught, sum(coalesce(w.def_yards_allowed, 0)) AS cover_yards,
                   sum(coalesce(w.def_receiving_td_allowed, 0)) AS cover_tds, sum(w.def_ints) AS cover_ints
            FROM pfr_def_week w JOIN players i ON i.pfr_id = w.pfr_player_id GROUP BY ALL
            UNION ALL BY NAME
            SELECT gsis_id AS player_id, NULL AS team, cap_year AS season, 'REG' AS season_type, sum(cap_number) AS cap
            FROM contract_years WHERE gsis_id IS NOT NULL AND cap_year >= 2013 GROUP BY ALL
            UNION ALL BY NAME
            SELECT kicker_player_id AS player_id, canon_team(posteam) AS team, season, season_type,
                   sum((field_goal_result = 'made')::INT - fg_prob) AS kicks_extra
            FROM pbp WHERE field_goal_attempt = 1 GROUP BY ALL
            UNION ALL BY NAME
            SELECT NULL AS player_id, team, season, season_type,
                   sum(third_down_converted) AS thirds_made, sum(third_down_converted + third_down_failed) AS thirds,
                   sum(pass_oe) / 100 AS pass_extra, count(pass_oe) AS pass_calls,
                   count(*) FILTER (WHERE season >= 2006 AND no_huddle = 1 AND (qb_dropback = 1 OR rush_attempt = 1)) AS hurried,
                   count(*) FILTER (WHERE season >= 2006 AND (qb_dropback = 1 OR rush_attempt = 1)) AS hurry_plays
            FROM plays GROUP BY ALL
            UNION ALL BY NAME
            SELECT NULL AS player_id, canon_team(defteam) AS team, season, season_type,
                   sum(third_down_converted) AS thirds_given, sum(third_down_converted + third_down_failed) AS thirds_faced
            FROM plays GROUP BY ALL
            UNION ALL BY NAME
            SELECT NULL AS player_id, team, season, season_type, count(*) FILTER (WHERE red_zone) AS trips,
                   count(*) FILTER (WHERE red_zone AND result = 'Touchdown') AS trip_tds, sum(100 - start_at) AS start_yards
            FROM drives GROUP BY ALL
            UNION ALL BY NAME
            SELECT player_id, canon_team(team) AS team, season, season_type,
                   sum(team_targets) AS team_targets, sum(team_air) AS team_air
            FROM (SELECT player_id, team, season, season_type,
                         sum(targets) OVER g AS team_targets, sum(receiving_air_yards) OVER g AS team_air
                  FROM player_stats_week WINDOW g AS (PARTITION BY season, season_type, week, team))
            GROUP BY ALL
        )
        SELECT player_id, team, season, season_type,
               sum(deep) AS deep, sum(cpoe_sum) AS cpoe_sum, sum(cpoe_throws) AS cpoe_throws,
               sum(dropbacks) AS dropbacks, sum(dropback_epa) AS dropback_epa,
               sum(rushes) AS rushes, sum(rush_successes) AS rush_successes, sum(inside_5) AS inside_5,
               sum(red_zone) AS red_zone, sum(routes) AS routes, sum(route_targets) AS route_targets,
               sum(route_yards) AS route_yards, sum(snaps) AS snaps, sum(team_snaps) AS team_snaps,
               sum(team_targets) AS team_targets, sum(team_air) AS team_air,
               sum(yac_extra) AS yac_extra, sum(yac_catches) AS yac_catches, sum(worthy) AS worthy,
               sum(throws) AS throws, sum(bad_throws) AS bad_throws, sum(bad_tries) AS bad_tries, sum(contact_yards) AS contact_yards,
               sum(contact_carries) AS contact_carries, sum(broken) AS broken, sum(pressures) AS pressures,
               sum(missed) AS missed, sum(tackle_tries) AS tackle_tries, sum(throw_time) AS throw_time,
               sum(throw_timed) AS throw_timed, sum(open_yards) AS open_yards, sum(open_targets) AS open_targets,
               sum(extra_yards) AS extra_yards, sum(extra_carries) AS extra_carries,
               sum(charted_db) AS charted_db, sum(play_action) AS play_action, sum(blitzed) AS blitzed,
               sum(blitz_epa) AS blitz_epa, sum(faced_db) AS faced_db, sum(blitzes) AS blitzes,
               sum(charted_plays) AS charted_plays, sum(motion) AS motion, sum(contested) AS contested,
               sum(contested_caught) AS contested_caught, sum(man_db) AS man_db, sum(man_epa) AS man_epa,
               sum(zone_db) AS zone_db, sum(zone_epa) AS zone_epa, sum(pressured) AS pressured,
               sum(pressure_db) AS pressure_db, sum(drops) AS drops, sum(drop_tries) AS drop_tries,
               sum(drives) AS drives, sum(drive_points) AS drive_points, sum(three_outs) AS three_outs,
               sum(drives_faced) AS drives_faced, sum(drive_points_against) AS drive_points_against, sum(man_routes) AS man_routes,
               sum(man_yards) AS man_yards, sum(zone_routes) AS zone_routes, sum(zone_yards) AS zone_yards,
               sum(cover_targets) AS cover_targets, sum(cover_caught) AS cover_caught, sum(cover_yards) AS cover_yards,
               sum(cover_tds) AS cover_tds, sum(cover_ints) AS cover_ints, sum(kicks_extra) AS kicks_extra,
               sum(thirds_made) AS thirds_made, sum(thirds) AS thirds, sum(pass_extra) AS pass_extra,
               sum(pass_calls) AS pass_calls, sum(hurried) AS hurried, sum(hurry_plays) AS hurry_plays,
               sum(thirds_given) AS thirds_given, sum(thirds_faced) AS thirds_faced, sum(trips) AS trips,
               sum(trip_tds) AS trip_tds, sum(start_yards) AS start_yards, sum(screens) AS screens, sum(cap) AS cap
        FROM parts WHERE team IS NOT NULL OR cap IS NOT NULL GROUP BY ALL""")


# Counted plays that read the same for a player and for a team.
_COUNTED = """sum(deep)::BIGINT AS passing_deep_attempts,
                   sum(cpoe_sum) / nullif(sum(cpoe_throws), 0) AS passing_cpoe,
                   sum(dropbacks)::BIGINT AS dropbacks,
                   sum(dropback_epa) / nullif(sum(dropbacks), 0) AS epa_per_dropback,
                   sum(rush_successes) / nullif(sum(rushes), 0) AS rushing_success_rate,
                   sum(inside_5)::BIGINT AS carries_inside_5,
                   sum(red_zone)::BIGINT AS red_zone_targets,
                   sum(worthy) / nullif(sum(throws), 0) AS turnover_worthy_rate,
                   sum(bad_throws) / nullif(sum(bad_tries), 0) AS bad_throw_rate,
                   sum(yac_extra) / nullif(sum(yac_catches), 0) AS yac_over_expected,
                   sum(contact_yards) / nullif(sum(contact_carries), 0) AS yards_after_contact_per_carry,
                   sum(broken)::BIGINT AS broken_tackles,
                   sum(pressures)::BIGINT AS pressures,
                   sum(tackle_tries)::BIGINT AS tackle_tries,
                   sum(missed) / nullif(sum(tackle_tries), 0) AS missed_tackle_rate,
                   sum(play_action) / nullif(sum(charted_db), 0) AS play_action_rate,
                   sum(blitzed) / nullif(sum(charted_db), 0) AS blitz_rate_faced,
                   sum(blitzed)::BIGINT AS dropbacks_vs_blitz,
                   sum(blitz_epa) / nullif(sum(blitzed), 0) AS epa_vs_blitz,
                   sum(pressured) / nullif(sum(pressure_db), 0) AS pressure_rate_faced,
                   nullif(sum(man_db), 0)::BIGINT AS dropbacks_vs_man,
                   sum(man_epa) / nullif(sum(man_db), 0) AS epa_vs_man,
                   nullif(sum(zone_db), 0)::BIGINT AS dropbacks_vs_zone,
                   sum(zone_epa) / nullif(sum(zone_db), 0) AS epa_vs_zone,
                   sum(drops)::BIGINT AS drops,
                   sum(drops) / nullif(sum(drop_tries), 0) AS drop_rate,
                   sum(contested)::BIGINT AS contested_targets,
                   sum(contested_caught) / nullif(sum(contested), 0) AS contested_catch_rate,
                   sum(cover_targets)::BIGINT AS coverage_targets,
                   sum(cover_yards) / nullif(sum(cover_targets), 0) AS yards_allowed_per_target,
                   sum(cover_caught) / nullif(sum(cover_targets), 0) AS completion_rate_allowed,
                   100 / 6 * (greatest(0, least(2.375, (sum(cover_caught) / nullif(sum(cover_targets), 0) - .3) * 5))
                       + greatest(0, least(2.375, (sum(cover_yards) / nullif(sum(cover_targets), 0) - 3) / 4))
                       + greatest(0, least(2.375, sum(cover_tds) / nullif(sum(cover_targets), 0) * 20))
                       + greatest(0, least(2.375, 2.375 - sum(cover_ints) / nullif(sum(cover_targets), 0) * 25))) + 0 * sum(cover_targets) / nullif(sum(cover_targets), 0) AS passer_rating_allowed,
                   sum(kicks_extra) AS field_goals_over_expected"""

# Stats of a whole offense or defense.
_TEAM_COUNTED = """sum(drives)::BIGINT AS drives,
                   sum(drive_points) / nullif(sum(drives), 0) AS points_per_drive,
                   sum(drive_points_against) / nullif(sum(drives_faced), 0) AS points_allowed_per_drive,
                   sum(three_outs) / nullif(sum(drives), 0) AS three_and_out_rate,
                   sum(blitzes) / nullif(sum(faced_db), 0) AS blitz_rate,
                   sum(motion) / nullif(sum(charted_plays), 0) AS motion_rate,
                   sum(thirds_made) / nullif(sum(thirds), 0) AS third_down_rate,
                   sum(thirds_given) / nullif(sum(thirds_faced), 0) AS third_down_rate_allowed,
                   sum(trip_tds) / nullif(sum(trips), 0) AS red_zone_td_rate,
                   sum(start_yards) / nullif(sum(drives), 0) AS starting_field_position,
                   sum(pass_extra) / nullif(sum(pass_calls), 0) AS pass_rate_over_expected,
                   sum(screens) / nullif(sum(charted_db), 0) AS screen_rate,
                   sum(hurried) / nullif(sum(hurry_plays), 0) AS no_huddle_rate"""


def create_player_season_stats(con: duckdb.DuckDBPyConnection) -> None:
    """Season totals per player. Weekly rows summed; rates are worked out from the totals."""
    measures = _numeric_measures(con, "player_stats_week", _STAT_ID_COLS | {"week"})
    con.execute("DROP VIEW IF EXISTS player_season_stats")
    con.execute(
        f"""
        CREATE VIEW player_season_stats AS
        SELECT s.*, d.* EXCLUDE (player_id, season, season_type, team_targets, team_air),
               s.passing_yards / nullif(s.passing_air_yards, 0) AS pacr,
               s.receiving_yards / nullif(s.receiving_air_yards, 0) AS racr,
               s.targets / nullif(d.team_targets, 0) AS target_share,
               s.receiving_air_yards / nullif(d.team_air, 0) AS air_yards_share,
               1.5 * s.targets / nullif(d.team_targets, 0)
                 + 0.7 * s.receiving_air_yards / nullif(d.team_air, 0) AS wopr
        FROM (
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
        GROUP BY player_id, season, season_type) s
        LEFT JOIN (SELECT player_id, season, season_type, {_COUNTED},
                          sum(throw_time) / nullif(sum(throw_timed), 0) AS time_to_throw,
                          sum(open_yards) / nullif(sum(open_targets), 0) AS separation,
                          sum(extra_yards) / nullif(sum(extra_carries), 0) AS rushing_yards_over_expected_per_carry,
                          sum(cap) AS cap_hit,
                          sum(routes)::BIGINT AS routes,
                          nullif(sum(man_routes), 0)::BIGINT AS routes_vs_man,
                          coalesce(sum(man_yards), 0) / nullif(sum(man_routes), 0) AS yards_per_route_vs_man,
                          nullif(sum(zone_routes), 0)::BIGINT AS routes_vs_zone,
                          coalesce(sum(zone_yards), 0) / nullif(sum(zone_routes), 0) AS yards_per_route_vs_zone,
                          sum(route_yards) / nullif(sum(routes), 0) AS yards_per_route_run,
                          sum(route_targets) / nullif(sum(routes), 0) AS targets_per_route_run,
                          sum(snaps)::BIGINT AS offense_snaps,
                          sum(snaps) / nullif(sum(team_snaps), 0) AS snap_share,
                          sum(team_targets) AS team_targets, sum(team_air) AS team_air
                   FROM season_counts WHERE player_id IS NOT NULL
                   GROUP BY player_id, season, season_type) d USING (player_id, season, season_type)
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
               any_value(COLUMNS(d.* EXCLUDE (team, season, season_type))),
               {_rollup_exprs(measures)}
        FROM team_stats_week s
        LEFT JOIN (SELECT team, season, season_type, {_COUNTED},
                   {_TEAM_COUNTED}
                   FROM season_counts GROUP BY team, season, season_type) d
               ON d.team = canon_team(s.team) AND d.season = s.season AND d.season_type = s.season_type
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
    create_player_season_position,
    create_contract_years,
    create_season_counts,
    create_player_season_stats,
    create_team_season_stats,
    create_player_game_log,
    create_pbp_lite,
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
