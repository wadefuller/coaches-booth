"""Definitions behind ranks and streaks, on a tiny hand-made league."""

import duckdb
import pytest

from coaches_booth import team_ids, views


@pytest.fixture
def con():
    c = duckdb.connect()
    c.execute("CREATE TABLE teams AS SELECT unnest(['KC', 'LV']) AS team_abbr")
    team_ids.build(c)
    c.execute("""CREATE TABLE player_stats_week (player_id VARCHAR, player_display_name VARCHAR,
        position VARCHAR, team VARCHAR, opponent_team VARCHAR, season INT, season_type VARCHAR,
        week INT, game_id VARCHAR, fantasy_points DOUBLE, fantasy_points_ppr DOUBLE)""")
    c.execute("CREATE TABLE rosters_weekly (gsis_id VARCHAR, season INT, week INT, position VARCHAR)")
    c.execute("CREATE TABLE schedules (season INT, game_type VARCHAR, home_score INT)")
    c.execute("INSERT INTO schedules VALUES (2020, 'REG', 10), (2021, 'REG', NULL)")

    def add(pid, pos, pts, rec=0, season=2020, stype="REG", roster=None):
        for week, p in pts.items():
            c.execute("INSERT INTO player_stats_week VALUES (?,?,?,'KC','LV',?,?,?,'g',?,?)",
                      [pid, pid, pos, season, stype, week, p, p + rec])
            c.execute("INSERT INTO rosters_weekly VALUES (?,?,?,?)", [pid, season, week, roster or pos])

    add("steady", "RB", {w: 10 for w in range(1, 11)})
    add("catcher", "RB", {w: 9 for w in range(1, 11)}, rec=4)
    add("star3", "RB", {1: 30, 2: 30, 3: 30})
    add("fullback", "FB", {1: 1})
    add("moved", "TE", {1: 50}, roster="WR")
    add("corner", "CB", {1: 6})
    add("steady", "RB", {19: 99}, stype="POST")
    add("steady", "RB", {1: 5}, season=2021)
    views.create_player_season_position(c)
    views.create_fantasy_weekly(c)
    views.create_fantasy_finishes(c)
    return c


def one(con, sql):
    return con.execute(sql).fetchone()


def test_half_is_midway(con):
    assert one(con, "SELECT points_std, points_half, points_ppr FROM fantasy_weekly "
                    "WHERE player_id='catcher' AND week=1") == (9, 11, 13)


def test_scoring_changes_the_rank(con):
    q = "SELECT rank_std, rank_half, rank_ppr FROM fantasy_finishes WHERE season=2020 AND player_id='{}'"
    assert one(con, q.format("steady")) == (1, 2, 2)
    assert one(con, q.format("catcher")) == (2, 1, 1)


def test_postseason_excluded_from_finishes(con):
    assert one(con, "SELECT points_std FROM fantasy_finishes WHERE season=2020 AND player_id='steady'")[0] == 100


def test_small_samples_are_unranked_per_game_and_do_not_push_others_down(con):
    q = "SELECT ppg_rank_std FROM fantasy_finishes WHERE season=2020 AND player_id='{}'"
    assert one(con, q.format("star3"))[0] is None
    assert one(con, q.format("steady"))[0] == 1


def test_positions_are_per_season(con):
    pos = dict(con.execute("SELECT player_id, position FROM fantasy_finishes WHERE season=2020").fetchall())
    assert pos["moved"] == "WR"
    assert pos["fullback"] == "RB"
    assert "corner" not in pos


def test_season_complete(con):
    assert con.execute("SELECT DISTINCT season, season_complete FROM fantasy_finishes ORDER BY 1"
                       ).fetchall() == [(2020, True), (2021, False)]


def test_longest_kick_is_not_summed():
    assert 'max("fg_long")' in views._rollup_exprs(["fg_long"])
    assert "sum(\"fg_made\") / nullif" in views._rollup_exprs(["fg_pct"])
