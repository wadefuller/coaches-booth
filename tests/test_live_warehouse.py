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

    feed = {r[0] for r in con.execute("DESCRIBE player_stats_week").fetchall()}
    ours = [c for c in metrics.gaps() if c in feed and c not in (
        "pacr", "racr", "wopr", "air_yards_share", "target_share", "passing_cpoe", "passing_yards_after_catch")]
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


def test_deep_throws_and_long_runs_match_play_by_play(con):
    """Counted once from play-by-play, then shared by player, team and live numbers."""
    for relation in ("player_season_stats", "team_season_stats"):
        got = dict(con.execute(f"SELECT season, sum(passing_deep_attempts) FROM {relation} WHERE season_type = 'REG' "
                               "AND season >= 2006 GROUP BY 1").fetchall())
        want = dict(con.execute("SELECT season, count(*) FROM pbp WHERE pass_attempt = 1 AND sack = 0 AND down IS NOT NULL "
                                "AND air_yards >= 20 AND season_type = 'REG' AND season >= 2006 GROUP BY 1").fetchall())
        assert got == want, relation
    runs, plays = con.execute("SELECT (SELECT sum(rushing_10) FROM player_season_stats WHERE season_type = 'REG'), "
                              "(SELECT count(*) FROM pbp WHERE rush_attempt = 1 AND rushing_yards >= 10 AND season_type = 'REG')").fetchone()
    assert abs(runs - plays) < 0.002 * plays


def test_counted_stats_match_play_by_play_and_snap_counts(con):
    """Each number in season_counts, worked out a second way."""
    one = lambda sql: con.execute(sql).fetchall()  # noqa: E731
    stats = ("FROM player_season_stats s JOIN x ON x.id = s.player_id AND x.season = s.season "
             "WHERE s.season_type = 'REG'")
    red = one(f"""WITH x AS (SELECT receiver_player_id AS id, season, count(*) AS n FROM pbp
        WHERE complete_pass + incomplete_pass + interception > 0 AND yardline_100 <= 20 AND down IS NOT NULL
          AND season_type = 'REG' GROUP BY ALL)
        SELECT count(*), sum(abs(n - red_zone_targets)), sum(n) {stats} AND s.season >= 2009""")[0]
    assert red[0] > 4000 and red[1] < 0.005 * red[2]
    epa = one(f"""WITH x AS (SELECT passer_player_id AS id, season, sum(cpoe) / count(cpoe) AS c FROM pbp
        WHERE season_type = 'REG' AND cpoe IS NOT NULL AND down IS NOT NULL AND sack = 0 GROUP BY ALL HAVING count(cpoe) > 100)
        SELECT count(*), max(abs(c - passing_cpoe)) {stats} AND s.season >= 2006""")[0]
    assert epa[0] > 700 and epa[1] < 1e-6
    drops = one("""SELECT count(*), count(*) FILTER (abs(dropbacks - attempts - sacks_suffered) > 0.35 * attempts)
        FROM player_season_stats WHERE season_type = 'REG' AND attempts >= 200""")[0]
    assert drops[1] == 0, drops
    snaps = one("""WITH x AS (SELECT i.gsis_id AS id, season, avg(offense_pct) AS share FROM snap_counts
        JOIN players i ON i.pfr_id = pfr_player_id WHERE game_type = 'REG' GROUP BY ALL)
        SELECT count(*), quantile_cont(abs(share - snap_share), 0.99) """ + stats + " AND offense_snaps >= 300")[0]
    assert snaps[0] > 3000 and snaps[1] < 0.03
    ranges = one("""SELECT min(target_share), max(target_share), max(snap_share), max(targets_per_route_run), max(yards_per_route_run)
        FROM player_season_stats WHERE season_type = 'REG' AND season >= 2009
          AND targets >= 50 AND coalesce(routes, 999) >= 200""")[0]
    assert 0 < ranges[0] and ranges[1] < 0.45 and ranges[2] <= 1 and ranges[3] < 0.5 and ranges[4] < 6


def test_routes_are_pass_plays_on_the_field(con):
    got = con.execute("""SELECT sum(routes), max(routes) FROM player_season_stats
                         WHERE season = 2023 AND season_type = 'REG'""").fetchone()
    drops = con.execute("SELECT count(*) FROM pbp WHERE season = 2023 AND season_type = 'REG' AND qb_dropback = 1 "
                        "AND down IS NOT NULL").fetchone()[0]
    assert 3 < got[0] / drops < 5 and got[1] < 800  # three to five receivers and tight ends a play


def test_every_giveaway_is_someone_elses_takeaway(con):
    give, take = con.execute("""SELECT sum(passing_interceptions + fumbles_lost_total),
        sum(def_interceptions + fumble_recovery_opp) FROM team_season_stats WHERE season_type = 'REG'""").fetchone()
    assert 0 <= give - take < 0.01 * give  # a fumble out of the end zone has no recovery


def test_season_rates_are_not_averages_of_weekly_rates(con):
    goff = con.execute("""SELECT passing_cpoe, racr IS NULL OR racr = receiving_yards / nullif(receiving_air_yards, 0)
        FROM player_season_stats WHERE player_display_name = 'Jared Goff' AND season = 2024 AND season_type = 'REG'""").fetchone()
    assert abs(goff[0] - 5.71) < 0.1 and goff[1]  # the average of his weekly numbers is 7.4


def test_every_source_column_is_accounted_for(con):
    from coaches_booth import coverage, metrics

    real = coverage.columns(con)
    found = coverage.sort_columns(real)
    assert len(found) == sum(map(len, real.values())) > 900
    # A new upstream column warns on a build; it must not stop the daily publish.
    assert sum(kind == "new" for *_, kind, _ in found) < 25
    assert coverage.sort_columns({"pbp": ["brand_new"], "nobody_listed": ["x"]}) == [
        ("nobody_listed", "x", "new", ""), ("pbp", "brand_new", "new", "")]
    # What a named metric reads must be listed as such.
    kinds = {c: kind for t, c, kind, _ in found if t == "player_stats_week"}
    used = set().union(*(m.columns for m in metrics.load()[1] if m.relation == "player_season_stats"))
    assert {c for c in used & kinds.keys() if kinds[c] != "metric"} == set()


def test_uncharted_games_do_not_flatter_anyone(con):
    """Pro Football Reference skipped some holiday games; the feed has them as zeros.
    Joe Burrow's 46 attempts on Thanksgiving 2025 must not count as 46 good throws."""
    blank = con.execute("""SELECT count(*) FROM (SELECT game_id FROM pfr_pass_week WHERE season = 2025
                           GROUP BY 1 HAVING sum(passing_bad_throws) = 0)""").fetchone()[0]
    assert blank >= 1  # if they are ever charted, this test and the notes can go
    rate, all_in = con.execute("""
        SELECT any_value(v.bad_throw_rate), sum(w.passing_bad_throws) / sum(s.attempts)
        FROM player_season_stats v JOIN players p ON p.gsis_id = v.player_id
        JOIN pfr_pass_week w ON w.pfr_player_id = p.pfr_id AND w.season = 2025 AND w.game_type = 'REG'
        JOIN player_stats_week s ON s.player_id = v.player_id AND s.season = 2025 AND s.week = w.week
        WHERE v.player_display_name = 'Joe Burrow' AND v.season = 2025 AND v.season_type = 'REG'""").fetchone()
    assert rate > all_in * 1.15


def test_charted_and_tracked_stats_match_their_source(con):
    n, off = con.execute("""SELECT count(*), max(abs(s.time_to_throw - n.avg_time_to_throw)) FROM player_season_stats s
        JOIN ngs_passing n ON n.player_gsis_id = s.player_id AND n.season = s.season AND n.season_type = s.season_type
        WHERE n.week = 0""").fetchone()
    assert n > 400 and off < 1e-9
    n, off = con.execute("""SELECT count(*), max(abs(s.separation - n.avg_separation)) FROM player_season_stats s
        JOIN ngs_receiving n ON n.player_gsis_id = s.player_id AND n.season = s.season AND n.season_type = s.season_type
        WHERE n.week = 0""").fetchone()
    assert n > 1200 and off < 1e-9
    # Run and catch charts are separate files; a player's total needs both, once each.
    ours, theirs = con.execute("""SELECT (SELECT sum(broken_tackles) FROM player_season_stats WHERE season >= 2018),
        (SELECT sum(rushing_broken_tackles) FROM pfr_rush_week) + (SELECT sum(receiving_broken_tackles) FROM pfr_rec_week)""").fetchone()
    assert 0.99 * theirs < ours <= theirs
    ours, theirs = con.execute("""SELECT (SELECT sum(pressures) FROM player_season_stats WHERE season >= 2018),
        (SELECT sum(def_pressures) FROM pfr_def_week)""").fetchone()
    assert 0.99 * theirs < ours <= theirs
    low, high = con.execute("""SELECT min(sacks_suffered / (attempts + sacks_suffered)), max(sacks_suffered / (attempts + sacks_suffered))
        FROM player_season_stats WHERE season_type = 'REG' AND attempts >= 200""").fetchone()
    assert 0.005 < low and high < 0.2


def test_gaps_of_counted_stats_match_what_was_collected(con):
    from coaches_booth import metrics, site

    feed = {r[0] for r in con.execute("DESCRIBE player_stats_week").fetchall()}
    counted = [c for c in metrics.gaps() if c not in feed]
    assert len(counted) >= 14
    for col in counted:
        view = "team" if col in site.TEAM_STATS else "player"
        have = {r[0] for r in con.execute(f"SELECT DISTINCT season FROM {view}_season_stats WHERE {col} IS NOT NULL").fetchall()}
        assert not have & set(metrics.gaps()[col]), col
        last = max(have)
        assert set(range(1999, last + 1)) - set(metrics.gaps()[col]) == have, col


def test_the_guide_reaches_claude_whole(con):
    """Past 50,000 characters Claude Code hands Claude a preview, and the rules are lost."""
    from coaches_booth import prompt

    guide = prompt.build(con, include_header=False)
    assert "third_down_failed" in guide and len(guide) < 48_000


def test_drives_add_up_to_the_scoreboard(con):
    """An offense's drive points plus returns and safeties make the final score."""
    made, allowed, board, drives = con.execute("""
        SELECT sum(points_per_drive * drives), sum(points_allowed_per_drive * drives), sum(points_for), sum(drives) / sum(games)
        FROM team_season_stats WHERE season = 2024 AND season_type = 'REG'""").fetchone()
    assert 0.92 * board < made < board and 10 < drives < 12
    same = con.execute("""SELECT season, sum(drive_points), sum(drive_points_against) FROM season_counts GROUP BY 1""").fetchall()
    assert all(a == b for _, a, b in same)


def test_charting_splits_match_their_source(con):
    q = lambda s: con.execute(s).fetchone()  # noqa: E731
    ours, theirs = q("""SELECT (SELECT sum(drops) FROM season_counts), (SELECT sum(receiving_drop) FROM pfr_rec_week)""")
    assert 0.97 * theirs < ours <= theirs
    ours, theirs = q("""SELECT (SELECT sum(dropbacks_vs_man) FROM team_season_stats WHERE season = 2024),
        (SELECT count(*) FROM participation o JOIN pbp p ON p.game_id = o.nflverse_game_id AND p.play_id = o.play_id
         WHERE p.season = 2024 AND p.qb_dropback = 1 AND p.down IS NOT NULL AND o.defense_man_zone_type = 'MAN_COVERAGE')""")
    assert ours == theirs
    # Every blitz faced by an offense was sent by a defense.
    faced, sent = q("SELECT sum(blitzed), sum(blitzes) FROM season_counts WHERE season = 2024")
    assert faced == sent > 5000
    over = q("SELECT count(*) FROM player_season_stats WHERE routes_vs_man + routes_vs_zone > routes")[0]
    assert over == 0
    # Pro Football Reference's own rate, by a slightly different count of plays.
    off = q("""SELECT median(abs(s.pressure_rate_faced - w.r)) FROM player_season_stats s JOIN players p ON p.gsis_id = s.player_id
        JOIN (SELECT pfr_player_id, season, sum(times_pressured) / sum(times_pressured / nullif(times_pressured_pct, 0)) AS r
              FROM pfr_pass_week WHERE game_type = 'REG' GROUP BY ALL) w ON w.pfr_player_id = p.pfr_id AND w.season = s.season
        WHERE s.season_type = 'REG' AND s.attempts >= 300""")[0]
    assert off < 0.02


def test_situational_and_coverage_stats_match_their_source(con):
    q = lambda s: con.execute(s).fetchone()  # noqa: E731
    # The Eagles' 2024 media guide: 98 of 235. StatMuse: Tampa Bay led at 50.9%.
    assert round(q("""SELECT third_down_rate FROM team_season_stats
        WHERE season = 2024 AND season_type = 'REG' AND team = 'PHI'""")[0], 4) == round(98 / 235, 4)
    assert q("""SELECT team, round(third_down_rate, 3) FROM team_season_stats
        WHERE season = 2024 AND season_type = 'REG' ORDER BY 2 DESC LIMIT 1""") == ("TB", 0.509)
    # A third down one team converts, another allowed.
    made, given = q("SELECT sum(thirds_made), sum(thirds_given) FROM season_counts WHERE season = 2024")
    assert made == given > 2500
    ours, theirs = q("""SELECT (SELECT sum(coverage_targets) FROM player_season_stats WHERE season >= 2018),
        (SELECT sum(def_targets) FROM pfr_def_week)""")
    assert 0.97 * theirs < ours <= theirs
    # The feed works out a rating per game; ours for a one-game season must match it.
    n, off = q("""SELECT count(*), max(abs(s.passer_rating_allowed - w.def_passer_rating_allowed)) FROM player_season_stats s
        JOIN players p ON p.gsis_id = s.player_id
        JOIN (SELECT * FROM pfr_def_week WHERE game_type != 'REG' QUALIFY count(*) OVER (PARTITION BY pfr_player_id, season) = 1) w
          ON w.pfr_player_id = p.pfr_id AND w.season = s.season
        WHERE s.season_type = 'POST' AND s.coverage_targets >= 3""")
    assert n > 200 and off < 0.1
    low, high = q("SELECT min(starting_field_position), max(starting_field_position) FROM team_season_stats WHERE season_type = 'REG'")
    assert 22 < low and high < 42
    # The kick model is fair on average: the league as a whole is near zero per try.
    assert abs(q("""SELECT sum(field_goals_over_expected) / sum(fg_att) FROM player_season_stats WHERE season >= 2010""")[0]) < 0.02


def test_cap_hits_come_once_per_player(con):
    """Each contract repeats a career of cap hits; counting them all would double the best-paid."""
    off = con.execute("""SELECT max(abs(s.cap_hit - y.cap)) FROM player_season_stats s
        JOIN (SELECT gsis_id, cap_year, sum(cap_number) AS cap FROM contract_years GROUP BY ALL) y
          ON y.gsis_id = s.player_id AND y.cap_year = s.season WHERE s.cap_hit IS NOT NULL""").fetchone()[0]
    top = con.execute("SELECT max(cap_hit) FROM player_season_stats WHERE season = 2024").fetchone()[0]
    assert off < 1e-6 and 40 < top < 70
    known, regulars = con.execute("""SELECT count(cap_hit), count(*) FROM player_season_stats
        WHERE season_type = 'REG' AND season >= 2013 AND (attempts >= 200 OR carries >= 100 OR targets >= 50)""").fetchone()
    assert known / regulars > 0.98
