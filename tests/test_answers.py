"""The three question tools, checked against independent recomputation."""

import re

import pytest

from coaches_booth import answers, config, metrics, tools, web

pytestmark = pytest.mark.skipif(not config.DB_PATH.exists(), reason="no warehouse")


@pytest.fixture
def wh():
    w = tools.open_warehouse()
    yield w
    w.con.close()


def rows(wh, i=0):
    r = wh.log.records[i]
    assert r.ok, r.error
    return [dict(zip(r.columns, row)) for row in r.rows]


def test_every_metric_ranks(wh):
    for m in metrics.load()[1]:
        if m.id != "fantasy_finish":
            assert "rank |" in answers.leaders(wh, m.id, season=2024), m.id


@pytest.mark.parametrize("metric,season,name,value", [
    ("sacks", 2021, "T.J. Watt", 22.5),
    ("rushing yards", 2020, "Derrick Henry", 2027),
    ("passing touchdowns", 2013, "Peyton Manning", 55),
    ("tackles", 2023, "Bobby Wagner", 183),
])
def test_known_leaders(wh, metric, season, name, value):
    answers.leaders(wh, metric, season=season, limit=1)
    top = rows(wh)
    assert (top[0]["player"], list(top[0].values())[-1]) == (name, value)


def test_ties_for_first_are_all_returned(wh):
    # Interceptions led by a tie in at least one of these seasons.
    for season in range(2010, 2025):
        text = answers.leaders(wh, "defensive_interceptions", season=season, limit=1)
        got = rows(wh, -1)
        n = wh.con.execute(
            "SELECT count(*) FROM player_season_stats WHERE season=$s AND season_type='REG' "
            "AND player_id IS NOT NULL AND def_interceptions = (SELECT max(def_interceptions) "
            "FROM player_season_stats WHERE season=$s AND season_type='REG')", {"s": season}).fetchone()[0]
        assert len(got) == n
        assert ("tied for first" in text) == (n > 1)


def test_defaults_to_current_season_and_says_how_fresh(wh):
    text = answers.leaders(wh, "sacks")
    cur, done = wh.con.execute(
        "SELECT current_season, regular_season_complete FROM warehouse_meta").fetchone()
    assert {r["season"] for r in rows(wh)} == {cur}
    assert ("SO FAR" in text) is not done


def test_rate_minimum_applies(wh):
    answers.leaders(wh, "yards_per_carry", season=2024, limit=50)
    assert wh.log.records[0].params["min_volume"] == 100


def test_scoring_choice_reaches_the_query(wh):
    seen = []
    for i, s in enumerate(("std", "half", "ppr")):
        answers.leaders(wh, "fantasy_points", season=2020, position="RB", scoring=s, limit=1)
        seen.append(list(rows(wh, i)[0].values())[-1])
    assert seen[0] < seen[1] < seen[2]


def test_finish_reports_other_definitions(wh):
    text = answers.fantasy_finish(wh, position="RB", rank=18, season=2020)
    assert rows(wh)[0]["player"] == "D'Andre Swift"
    assert "standard total: Mike Davis" in text
    assert "half-PPR per game: Kareem Hunt" in text


def test_fantasy_lookup_ignores_linemen_who_share_a_name(wh):
    text = answers.fantasy_finish(wh, player="Josh Allen", season=2024, position="QB")
    assert rows(wh)[0]["pos"] == "QB", text


def _brute(wh, table, col, threshold, size=None):
    logs: dict = {}
    for pid, season, week, v in wh.con.execute(
        f"SELECT player_id, season, week, coalesce({col}, 0) FROM {table} "
        "WHERE season_type='REG' AND player_id IS NOT NULL ORDER BY 1, 2, 3").fetchall():
        logs.setdefault((pid, season), []).append((week, v))
    best, latest = 0, []
    for (_, season), g in logs.items():
        run = 0
        for i, (week, v) in enumerate(g):
            run = run + 1 if v >= threshold else 0
            best = max(best, run)
            if size and i + 1 >= size and min(x for _, x in g[i + 1 - size:i + 1]) >= threshold:
                latest.append((season, week))
    return best, (max(latest), latest.count(max(latest))) if latest else None


@pytest.mark.parametrize("stat,table,col,threshold,size", [
    ("fantasy_points", "fantasy_weekly", "points_half", 18, 4),
    ("rushing_yards", "player_stats_week", "rushing_yards", 100, 4),
])
def test_streaks_match_brute_force(wh, stat, table, col, threshold, size):
    best, (last, n) = _brute(wh, table, col, threshold, size)
    answers.streak(wh, threshold, size, stat)
    got = rows(wh)
    assert len(got) == n
    assert {r["last_game"] for r in got} == {f"{last[0]} wk {last[1]}"}
    before = len(wh.log.records)
    answers.streak(wh, threshold, stat=stat, find="longest")
    assert rows(wh, before)[0]["games"] == best


@pytest.mark.parametrize("call", [
    lambda w: answers.leaders(w, "sakcs"),
    lambda w: answers.leaders(w, "sacks); DROP TABLE pbp; --"),
    lambda w: answers.leaders(w, "sacks", season=1995),
    lambda w: answers.leaders(w, "sacks", position="GOALIE"),
    lambda w: answers.leaders(w, "sacks", team="ZZZ"),
    lambda w: answers.fantasy_finish(w),
    lambda w: answers.fantasy_finish(w, position="K", rank=1),
    lambda w: answers.fantasy_finish(w, player="Nobody Atall"),
    lambda w: answers.streak(w, 0),
    lambda w: answers.streak(w, 18, games=1),
    lambda w: answers.streak(w, 18, stat="v; DROP TABLE pbp"),
    lambda w: answers.streak(w, 100, stat="passing_yards", player="Josh Allen"),
])
def test_bad_requests_explain_themselves(wh, call):
    with pytest.raises(answers.BadRequest) as e:
        call(wh)
    assert not re.search(r"Error|Traceback", str(e.value))


def test_a_2x2_of_team_results_works_in_plain_words(wh):
    for x, y in (("points scored", "points allowed"), ("points_for", "points_against")):
        got = web.parse_result(answers.compare(wh, x, y, season=2024))
        assert got["grid"]["who"] == "teams" and len(got["rows"]) == 32
        assert [got["grid"][k]["name"] for k in "xy"] == ["points scored", "points allowed"]
    with pytest.raises(answers.BadRequest, match="kept for teams"):
        answers.compare(wh, "wins", "sacks", by="player")


def test_a_query_can_draw_a_2x2(wh):
    from coaches_booth.web import parse_result
    sql = """SELECT s.player_display_name AS player, sum(s.passing_yards) AS yards, avg(g.team_won::INT) AS win_pct
             FROM player_game_log s JOIN player_game_log g USING (player_id, game_id)
             WHERE s.season BETWEEN 2021 AND 2024 AND s.season_type = 'REG' AND s.attempts > 10
             GROUP BY 1 HAVING count(*) >= 40"""
    got = parse_result(answers.chart_query(wh, sql, "yards", "win_pct"))
    assert got["grid"]["who"] == "players" and len(got["rows"]) > 10
    assert got["grid"]["y"]["percent"] and got["grid"]["y"]["name"] == "win percentage"
    assert not got["grid"]["x"]["percent"]
    assert got["grid"]["x"]["middle"] == sorted(float(r[1]) for r in got["rows"])[len(got["rows"]) // 2] or len(got["rows"]) % 2 == 0
    assert answers.GRID not in answers.chart_query(wh, sql)


@pytest.mark.parametrize("sql, x, y, why", [
    ("SELECT 'a' AS player, 1 AS p, 2 AS q", "p", "nope", "two different columns"),
    ("SELECT 'a' AS who, 1 AS p, 2 AS q", "p", "q", "`player` or `team`"),
    ("SELECT 'a' AS player, 1 AS p, 2 AS q", "p", "q", "only 1 rows"),
    ("SELECT 'a' AS player, 'x' AS p, 2 AS q FROM range(5)", "p", "q", "plain numbers"),
    ("SELECT range AS player, 1 AS p, 2 AS q FROM range(500)", "p", "q", "too many rows")])
def test_a_2x2_that_cant_be_drawn_says_why(wh, sql, x, y, why):
    out = answers.chart_query(wh, sql, x, y)
    assert why in out and answers.GRID not in out
