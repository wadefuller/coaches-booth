"""The published warehouse and prompt. Skipped when no warehouse is built."""

import pytest

from coaches_booth import config, exemplars, prompt, tools

pytestmark = pytest.mark.skipif(not config.DB_PATH.exists(), reason="no warehouse")


@pytest.fixture(scope="module")
def con():
    return tools.open_warehouse().con


def test_prompt_states_now_and_the_defaults(con):
    text = prompt.build(con)
    season = con.execute("SELECT current_season FROM warehouse_meta").fetchone()[0]
    assert f'"This year" and "this season" mean {season}' in text
    assert "half-PPR" in text
    assert text.index("# What the words mean") < text.index("# Right now")


def test_known_finishes(con):
    # 2020 RB18 has a different answer under each basis.
    q = "SELECT player_display_name FROM fantasy_finishes WHERE season=2020 AND position='RB' AND {}=18"
    names = {c: con.execute(q.format(c)).fetchall() for c in ("rank_half", "rank_std", "ppg_rank_half")}
    assert names == {"rank_half": [("D'Andre Swift",)], "rank_std": [("Mike Davis",)],
                     "ppg_rank_half": [("Kareem Hunt",)]}


def test_streak_exemplar_agrees_with_a_brute_force_scan(con):
    ex = next(e for e in exemplars.load() if e.id == "ev_streak_last_time")
    cur = con.execute(ex.sql)
    cols = [d[0] for d in cur.description]
    got = [dict(zip(cols, r)) for r in cur.fetchall()]
    got_each = {(r["player_display_name"], r["season"], r["to_week"]) for r in got if r["every_game_18"]}

    games: dict = {}
    for pid, name, season, week, pts in con.execute(
        "SELECT player_id, player_display_name, season, week, points_half FROM fantasy_weekly "
        "WHERE season_type='REG' ORDER BY player_id, season, week").fetchall():
        games.setdefault((pid, name, season), []).append((week, pts))
    runs = [(season, g[i][0], name) for (_, name, season), g in games.items()
            for i in range(3, len(g)) if min(p for _, p in g[i - 3:i + 1]) >= 18]
    last = max(r[:2] for r in runs)
    assert got_each == {(n, s, w) for s, w, n in runs if (s, w) == last}


def test_two_point_tries_have_no_down(con):
    """The SQL guide says `down IS NOT NULL` drops them. If that stops being true,
    targets and carries near the goal line come out too high."""
    n, with_down = con.execute(
        "SELECT count(*), count(down) FROM pbp WHERE two_point_attempt = 1").fetchone()
    assert n > 1000 and with_down == 0


def test_player_lookup_says_which_teams():
    """Without teams, two players with one name can't be told apart in a question
    back to the user, and Claude is told not to supply them from memory."""
    from coaches_booth import tools

    wh = tools.open_warehouse()
    try:
        found = wh.resolve_player("Mike Williams", season=2010)
    finally:
        wh.con.close()
    assert "AMBIGUOUS" in found and "TB 2010-2013" in found and "SEA 2010-2011" in found


def test_missing_seasons_are_exactly_the_ones_listed(con):
    """`gaps` in metrics.yaml must match the feed. A season missing from the list
    names wrong leaders; a season the feed later fills in is needlessly refused."""
    import statistics

    from coaches_booth import metrics

    ours = [c for c in metrics.gaps() if c not in ("pacr", "racr", "wopr", "air_yards_share", "target_share", "passing_cpoe",
                                                   "passing_yards_after_catch")]
    rows = con.execute(f"SELECT season, {', '.join(f'sum({c}) / count(DISTINCT game_id)' for c in ours)} "
                       "FROM player_stats_week GROUP BY season").fetchall()
    for i, col in enumerate(ours, 1):
        per_game = {r[0]: r[i] or 0 for r in rows}
        usual = statistics.median(v for y, v in per_game.items() if y not in metrics.gaps()[col])
        thin = {y for y, v in per_game.items() if v < 0.3 * usual}
        assert thin == set(metrics.gaps()[col]), col


def test_air_yards_match_play_by_play(con):
    """Where both feeds count the same targets, the air yards must agree. The stats
    feed credits a handful of players with one target play-by-play gives to nobody
    or someone else, and nflverse revises old games, so that count can move."""
    wrong, differ, n = con.execute("""
        WITH plays AS (SELECT receiver_player_id AS player_id, season, season_type,
                              sum(air_yards) AS air, count(*) AS thrown
                       FROM pbp WHERE play_type = 'pass' AND down IS NOT NULL AND season >= 2009 GROUP BY ALL)
        SELECT count(*) FILTER (thrown = targets AND abs(air - receiving_air_yards) > 5),
               count(*) FILTER (thrown <> targets), count(*)
        FROM plays JOIN player_season_stats USING (player_id, season, season_type) WHERE targets >= 20""").fetchone()
    assert n > 3000 and wrong == 0 and differ < 0.01 * n, (wrong, differ, n)
