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
