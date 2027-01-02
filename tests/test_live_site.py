"""The live version must give the same answers as the installed tools.

Exports the site from the real warehouse, asks its engine questions in Node, and
compares the rows with answers.py. Skipped without a warehouse or Node.
"""

import json
import re
import shutil
import subprocess

import pytest

from coaches_booth import answers, config, metrics, site, tools, web

pytestmark = pytest.mark.skipif(
    not config.DB_PATH.exists() or not shutil.which("node"), reason="needs the warehouse and node")

NODE = """
import fs from "node:fs";
const [root, data] = process.argv.slice(2);
await import(root + "/engine.js");
const booth = globalThis.BOOTH_LIVE;
booth.from(async n => JSON.parse(fs.readFileSync(data + "/" + n)));
const out = [];
for (const [question, before] of JSON.parse(fs.readFileSync(0))) {
  const events = []; let answer = null;
  for await (const e of booth.ask(question, before)) events.push(e);
  try { answer = await booth.answer(question, before); } catch {}
  out.push({ events, answer });
}
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("live") / "site"
    site.export(out)
    return out


@pytest.fixture(scope="module")
def ask(built, tmp_path_factory):
    script = tmp_path_factory.mktemp("node") / "ask.mjs"
    script.write_text(NODE)
    data = next((built / "data").iterdir())

    def go(*questions):
        asked = [[q, []] if isinstance(q, str) else [q[-1], list(q[:-1])] for q in questions]
        done = subprocess.run(["node", str(script), str(built), str(data)], input=json.dumps(asked),
                              capture_output=True, text=True, check=True)
        return json.loads(done.stdout)
    return go


@pytest.fixture(scope="module")
def wh():
    wh = tools.open_warehouse()
    yield wh
    wh.con.close()


def rows(wh, fn, **kw):
    fn(wh, **kw)
    rec = wh.log.records[-1]
    return [dict(zip(rec.columns, r)) for r in rec.rows]


METRICS = {
    "sacks": "sacks", "sacks taken": "sacks_taken", "tackles": "tackles", "interceptions": "defensive_interceptions",
    "interceptions thrown": "interceptions_thrown", "touchdowns": "total_touchdowns", "scrimmage yards": "scrimmage_yards",
    "yards per carry": "yards_per_carry", "yards per attempt": "yards_per_attempt", "forced fumbles": "forced_fumbles",
    "completion percentage": "completion_percentage", "catch rate": "catch_rate", "longest field goal": "longest_field_goal",
    "field goals": "field_goals", "fantasy points": "fantasy_points", "fantasy points per game": "fantasy_ppg",
    "passing yards": "passing_yards", "rushing touchdowns": "rushing_tds", "receiving yards": "receiving_yards",
    "receptions": "receptions", "targets": "targets", "carries": "carries", "passing touchdowns": "passing_tds",
    "tackles for loss": "def_tackles_for_loss", "passes defended": "def_pass_defended", "quarterback hits": "def_qb_hits",
    "punt return yards": "punt_return_yards", "kick return yards": "kickoff_return_yards", "passing EPA": "passing_epa",
    "completions": "completions", "pass attempts": "attempts", "rushing yards": "rushing_yards",
    "receiving touchdowns": "receiving_tds", "air yards": "receiving_air_yards", "passing air yards": "passing_air_yards",
    "play-action rate": "play_action_rate", "EPA vs the blitz": "epa_vs_blitz", "blitz rate faced": "blitz_rate_faced",
    "pressure rate": "pressure_rate_faced", "EPA against man coverage": "epa_vs_man", "EPA against zone": "epa_vs_zone",
    "yards per route run against man": "yards_per_route_vs_man", "yards per route run vs zone coverage": "yards_per_route_vs_zone",
    "passer rating allowed": "passer_rating_allowed", "yards allowed per target": "yards_allowed_per_target",
    "completion rate allowed": "completion_rate_allowed", "field goals over expected": "field_goals_over_expected", "cap hit": "cap_hit",
    "drops": "drops", "drop rate": "drop_rate", "contested catch rate": "contested_catch_rate",
    "sack rate": "sack_rate", "bad throw rate": "bad_throw_rate", "turnover-worthy throw rate": "turnover_worthy_rate",
    "time to throw": "time_to_throw", "separation": "separation", "yards after catch over expected": "yac_over_expected",
    "rushing yards over expected": "rushing_yards_over_expected_per_carry", "yards after contact": "yards_after_contact_per_carry",
    "broken tackles": "broken_tackles", "missed tackle rate": "missed_tackle_rate", "pressures": "pressures",
    "target share": "target_share", "snap share": "snap_share", "yards per route run": "yards_per_route_run",
    "targets per route run": "targets_per_route_run", "red zone targets": "red_zone_targets",
    "carries inside the 5": "carries_inside_5", "rushing success rate": "rushing_success_rate", "CPOE": "passing_cpoe",
    "EPA per dropback": "epa_per_dropback", "turnovers": "turnovers", "takeaways": "takeaways",
    "deep throw rate": "deep_throw_rate", "deep throws": "deep_throws", "long run rate": "long_run_rate", "long runs": "long_runs",
    "air yards per target": "average_depth_of_target", "air yards per attempt": "average_pass_depth",
}
RATES = {m.id for m in metrics.load()[1] if m.volume}
SCOPES = [("this year", {}), ("in 1999", {"season": 1999}), ("in 2007", {"season": 2007}), ("in 2013", {"season": 2013}),
          ("in a season", {"all_seasons": True}), ("in the 2019 playoffs", {"season": 2019, "season_type": "POST"})]
FILTERS = [
    ("Best quarterback against the blitz in 2024", dict(metric="epa_vs_blitz", season=2024, position="QB")),
    ("Best wide receiver against man coverage in 2024", dict(metric="yards_per_route_vs_man", season=2024, position="WR")),
    ("Which quarterback was blitzed the most in 2023?", dict(metric="blitz_rate_faced", season=2023, position="QB")),
    ("Best drop rate among tight ends in 2023", dict(metric="drop_rate", season=2023, position="TE", order="lowest")),
    ("Which quarterback had the best sack rate in 2024?", dict(metric="sack_rate", season=2024, position="QB", order="lowest")),
    ("Who had the worst sack rate in 2024?", dict(metric="sack_rate", season=2024)),
    ("Lowest missed tackle rate among linebackers in 2023", dict(metric="missed_tackle_rate", season=2023, position="LB", order="lowest")),
    ("Who had the worst completion percentage in 2024?", dict(metric="completion_percentage", season=2024, order="lowest")),
    ("Who had the worst CPOE in 2024?", dict(metric="passing_cpoe", season=2024, order="lowest")),
    ("Who had the best turnover-worthy throw rate in 2025?", dict(metric="turnover_worthy_rate", season=2025, order="lowest")),
    ("Quickest time to throw in 2024", dict(metric="time_to_throw", season=2024, order="lowest")),
    ("Which running back had the most receptions in 2020?", dict(metric="receptions", season=2020, position="RB")),
    ("Who led the Eagles in rushing in 2024?", dict(metric="rushing_yards", season=2024, team="PHI")),
    ("Most sacks by a linebacker in 2015", dict(metric="sacks", season=2015, position="LB")),
    ("Who had the most fantasy points in full PPR in 2021?", dict(metric="fantasy_points", season=2021, scoring="ppr")),
    ("Which tight end had the most fantasy points per game in 2023?", dict(metric="fantasy_ppg", season=2023, position="TE")),
    ("Which quarterback threw the most interceptions in 2022?", dict(metric="interceptions_thrown", season=2022, position="QB")),
    ("Who threw the most touchdowns in 2007?", dict(metric="passing_tds", season=2007)),
    ("Which quarterback had the most air yards in 2019?", dict(metric="passing_air_yards", season=2019, position="QB")),
    ("Who threw for the most air yards in 2006?", dict(metric="passing_air_yards", season=2006)),
    ("Which tight end had the highest aDOT in 2023?", dict(metric="average_depth_of_target", season=2023, position="TE")),
    ("Who rushed for the most yards in 2012?", dict(metric="rushing_yards", season=2012)),
]


def test_leaders_agree(ask, wh):
    cases = [(f"Who had the most {say} {when}?", dict(metric=metric, **scope))
             for say, metric in METRICS.items() for when, scope in SCOPES] + FILTERS
    wrong = []
    for (question, kw), got in zip(cases, ask(*[q for q, _ in cases])):
        try:
            found = rows(wh, answers.leaders, **kw)
        except answers.BadRequest:  # never collected that season: both must say so
            if got["answer"] is not None or "nothing for" not in got["events"][-1]["text"]:
                wrong.append((question, "should have declined"))
            continue
        want = [(r["rank"], r["player"], r["season"], list(r.values())[-1]) for r in found
                if kw["metric"] in RATES or (list(r.values())[-1] or 0) > 0]
        have = [(r["rank"], r["player"], r["season"], r["value"]) for r in (got["answer"] or {"rows": []})["rows"]]
        # Names can be spelled two ways across seasons, so compare what must not differ.
        if [(r, s) for r, _, s, _ in sorted(want)] != [(r, s) for r, _, s, _ in sorted(have)] or any(
                abs(a[3] - b[3]) > 0.0011 for a, b in zip(sorted(want, key=lambda r: -r[3]), sorted(have, key=lambda r: -r[3]))):
            wrong.append((question, want[:3], have[:3]))
        elif len({p for _, p, _, _ in want} ^ {p for _, p, _, _ in have}) > 2:
            wrong.append((question, "players differ"))
    assert not wrong, wrong[:5]


def test_finishes_agree(ask, wh):
    cases = [(pos, rank, season, scoring, basis) for pos in ("QB", "RB", "WR", "TE") for rank in (1, 7, 18)
             for season in (1999, 2020, config.LAST_SEASON) for scoring in answers.SCORINGS for basis in ("total", "per_game")]
    said = {"half": "half PPR", "ppr": "full PPR", "std": "standard scoring"}
    got = ask(*[f"Who finished as the {p}{r} in {s} in {said[sc]}{' per game' if b == 'per_game' else ''}?"
                for p, r, s, sc, b in cases])
    for (pos, rank, season, scoring, basis), g in zip(cases, got):
        want = rows(wh, answers.fantasy_finish, position=pos, rank=rank, season=season, scoring=scoring, basis=basis)
        have = [r for r in g["answer"]["rows"] if r["rank"] == rank]
        assert len(want) == len(have), (pos, rank, season, scoring, basis)
        assert sorted(r["points"] for r in have) == pytest.approx(sorted(r[f"points_{scoring}"] for r in want))


@pytest.mark.parametrize("question, kw", [
    ("When did someone last score 18 fantasy points in 4 straight games?", dict(threshold=18, games=4)),
    ("When was the last time a tight end scored 20 points in 3 consecutive games in full PPR?",
     dict(threshold=20, games=3, position="TE", scoring="ppr")),
    ("Last time someone had 100 rushing yards in five straight games", dict(threshold=100, games=5, stat="rushing_yards")),
    ("Last time anyone had 300 passing yards in 6 games in a row in 2013", dict(threshold=300, games=6, stat="passing_yards", season=2013)),
])
def test_latest_streaks_agree(ask, wh, question, kw):
    answers.streak(wh, **kw)
    each = [dict(zip(r.columns, row)) for r in wh.log.records[-2:-1] for row in r.rows]
    got = ask(question)[0]["answer"]["rows"]
    assert [(r["player"], r["last_game"], r["average"]) for r in each] == [
        (r["player"], f"{r['season']} wk {r['last']}", pytest.approx(r["average"], abs=0.11)) for r in got]


@pytest.mark.parametrize("question, kw", [
    ("Longest streak of 100 yard rushing games", dict(threshold=100, stat="rushing_yards")),
    ("What is the longest streak of games with 20 fantasy points?", dict(threshold=20)),
    ("longest streak of games with a receiving touchdown", dict(threshold=1, stat="receiving_tds")),
])
def test_longest_streaks_agree(ask, wh, question, kw):
    want = rows(wh, answers.streak, find="longest", **kw)
    got = ask(question)[0]["answer"]["rows"]
    assert [(r["rank"], r["games"], r["last_game"]) for r in want] == [
        (r["rank"], r["value"], f"{r['season']} wk {r['last']}") for r in got]


def test_totals_and_players_match_sql(ask, wh):
    career, since, one, all_of = [g["answer"] for g in ask(
        "Who has the most career sacks?", "Most receiving yards since 2015",
        "How many passing yards did Patrick Mahomes have in 2023?", "How many passing yards does Tom Brady have?")]
    for got, col, year in ((career, "def_sacks", 1999), (since, "receiving_yards", 2015)):
        want = wh.con.execute(f"""SELECT sum({col}) FROM player_season_stats WHERE season_type = 'REG' AND season >= {year}
                                  AND player_display_name IS NOT NULL GROUP BY player_id ORDER BY 1 DESC LIMIT 10""").fetchall()
        assert [r["value"] for r in got["rows"]][:10] == [pytest.approx(w[0]) for w in want]
    assert one["value"] == 4183
    assert all_of["total"] == wh.con.execute(
        "SELECT sum(passing_yards) FROM player_season_stats WHERE season_type = 'REG' "
        "AND player_display_name = 'Tom Brady'").fetchone()[0]


@pytest.mark.parametrize("question", [
    "Who had the most sacks on third down in 2023?", "Who had the fewest interceptions in 2023?",
    "Which rookie had the most catches in 2024?", "How many sacks did the Lions have in 2024?",
    "Who had the most rushing yards in week 5?", "Most passing yards against the Packers in 2022",
    "How tall is Josh Allen?", "Most yards in 2023", "Who is the best quarterback?", "Which team has the best defense?",
    "Who had the most passing yards at home in 2021?",
    "Who had the second most sacks in 2020?", "Most sacks in the last three years", "most sacks by season",
    "Adrian Peterson 2009", "Who led the league in sacks in 1985?", "asdf", "?", "Who won the Super Bowl in 2019?",
    "Who averaged the most rushing yards per game in 2020?", "How many times did Tom Brady throw 5 touchdowns?",
])
def test_refuses_what_it_does_not_fully_understand(ask, question):
    got = ask(question)[0]
    assert got["answer"] is None, got["answer"]["text"][:200]
    assert got["events"][-1]["type"] == "done" and got["events"][-1]["text"]


def test_follow_ups_keep_the_subject(ask):
    year, metric, player, fresh = [g["answer"]["rows"][0] for g in ask(
        ["Who led the league in sacks in 2024?", "what about 2019?"],
        ["Who led the league in sacks in 2024?", "and interceptions?"],
        ["Josh Allen 2023", "and in 2020?"],
        ["Who led the Eagles in rushing in 2024?", "Who led the league in sacks in 2019?"])]
    assert (year["player"], year["season"]) == ("Shaquil Barrett", 2019)
    assert (metric["season"], metric["value"]) == (2024, 9)
    assert player["season"] == 2020 and player["passing_yards"] == 4544
    assert fresh["player"] == "Shaquil Barrett"


def test_every_suggestion_works(ask, built):
    home = json.loads(next((built / "data").iterdir()).joinpath("home.json").read_text())
    leaders = {r["player"] for b in home["boards"] for r in b["rows"]}
    asked = [f"How is {p}'s {home['season']} season going?" for p in leaders]
    asked += [r["q"] for r in json.loads((site.LIVE / "recorded.json").read_text())]
    for question, got in zip(asked, ask(*asked)):
        kinds = [e["type"] for e in got["events"]]
        assert ("data" in kinds or "note" in kinds) and kinds[-1] == "done", (question, got["events"])
        assert "offer" not in kinds, question


def test_page_carries_its_own_policy_and_engine(built):
    page = (built / "index.html").read_text()
    assert "Content-Security-Policy" in page and 'src="engine.js?' in page
    assert page.count("window.BOOTH_DATA") == 1
    assert "/Users/" not in "".join(p.read_text() for p in built.rglob("*") if p.suffix in (".html", ".js", ".json"))
    assert web.PAGE.read_text().count("BOOTH_DATA") == 0


def test_export_will_not_clear_someone_elses_folder(tmp_path):
    (tmp_path / "keep.txt").write_text("mine")
    with pytest.raises(FileExistsError):
        site.export(tmp_path)
    assert (tmp_path / "keep.txt").exists()


def test_the_site_talks_like_a_person(ask, built):
    """The site speaks for itself: no chatbot voice, and Claude is named only where
    people need to know the full version uses it."""
    got = ask("Who had the most sacks on third down in 2023?", "Who is the best quarterback?",
              "How is Josh Allen's 2025 season going?", "Who finished as the RB18 in 2020?",
              "When did someone last score 18 fantasy points in 4 straight games?", "Adrian Peterson 2009")
    said = [e["text"] for g in got for e in g["events"] if "text" in e]
    said += [r["a"] for r in json.loads((site.LIVE / "recorded.json").read_text())]
    for text in said:
        assert not re.search(r"\bI\b(?!-)|\bI'm\b|Claude|database|Bottom line|undefined|NaN", text), text[:300]


def test_seasons_a_stat_was_not_collected(ask):
    """2007 has 14 recorded targets league-wide. A leader named from those is wrong."""
    gone, tfl, career, line, one = ask(
        "Who had the most targets in 2007?", "Most tackles for loss in 2008", "Who has the most air yards since 1999?",
        "Randy Moss 2007", "How many air yards did Randy Moss have in 2007?")
    for got in (gone, tfl, one):
        assert got["answer"] is None and "nothing for" in got["events"][-1]["text"]
    assert "only go back to 2009" in career["answer"]["text"]
    assert "since 2009" in career["answer"]["text"] and "since 1999" not in career["answer"]["text"]
    assert "A dash means" in line["answer"]["text"]
    moss = next(r for r in line["answer"]["rows"] if r["season"] == 2007)
    assert moss["targets"] is None and moss["receiving_air_yards"] is None and moss["receiving_yards"] == 1493


def test_streak_charts_hold_the_real_games(ask, wh):
    """Both versions send the page the whole season, and it matches the game logs."""
    for question, kw, col in (
        ("When did someone last score 18 fantasy points in 4 straight games?", dict(threshold=18), "points_half"),
        ("Longest streak of 100 yard rushing games", dict(threshold=100, stat="rushing_yards", find="longest"), "rushing_yards"),
        ("longest streak of games with a receiving touchdown", dict(threshold=1, stat="receiving_tds", find="longest"), "receiving_tds")):
        live = next(e for e in ask(question)[0]["events"] if e["type"] == "data")["games"]
        full = web.parse_result(answers.streak(wh, **kw))["games"]
        for k in ("player", "season", "first", "last", "target"):
            assert live[k] == full[k], (question, k)
        logs = {}
        for pid, *game in wh.con.execute(f"""SELECT player_id, week, coalesce({col}, 0) FROM {'fantasy_weekly' if col == 'points_half' else 'player_stats_week'}
            WHERE player_display_name = ? AND season = ? AND season_type = 'REG' ORDER BY week""", [live["player"], live["season"]]).fetchall():
            logs.setdefault(pid, []).append(game)
        want = max(logs.values(), key=lambda log: sum(v for _, v in log))  # two players can share a name
        for got in (live, full):
            assert [w for w, _ in got["weeks"]] == [w for w, _ in want]
            assert [v for _, v in got["weeks"]] == pytest.approx([float(v) for _, v in want], abs=0.06)
            assert min(v for w, v in got["weeks"] if got["first"] <= w <= got["last"]) >= got["target"]


def test_game_by_game(ask, wh):
    chase, points, qb, again, whose, other, playoffs = ask(
        "Ja'Marr Chase game by game in 2024", "Derrick Henry fantasy points by week in 2024", "Chart Josh Allen's passing yards by week in 2023",
        ["Ja'Marr Chase game by game in 2024", "and in 2023?"], "Most passing yards by week", "Sacks by week for Josh Allen", "Josh Allen playoffs by week")
    for got, name, season, col in ((chase, "Ja'Marr Chase", 2024, "receiving_yards"), (qb, "Josh Allen", 2023, "passing_yards"),
                                   (again, "Ja'Marr Chase", 2023, "receiving_yards")):
        want = wh.con.execute(f"SELECT week, {col} FROM player_stats_week WHERE player_display_name = ? AND season = ? "
                              "AND season_type = 'REG' AND position IN ('QB', 'WR') ORDER BY week", [name, season]).fetchall()
        assert [(r["week"], r[col]) for r in got["answer"]["rows"]] == want
    total = wh.con.execute("SELECT sum(points_half) FROM fantasy_weekly WHERE player_display_name = 'Derrick Henry' "
                           "AND season = 2024 AND season_type = 'REG'").fetchone()[0]
    assert points["answer"]["total"] == pytest.approx(float(total))
    assert list(points["answer"]["rows"][0]) == ["week", "points"]
    for got in (whose, other, playoffs):
        assert got["answer"] is None and got["events"][-1]["text"]


@pytest.mark.parametrize("question, kw", [
    ("2x2 of air yards and fantasy points", dict(x="air yards", y="fantasy points")),
    ("Chart completion percentage and air yards", dict(x="completion_percentage", y="average_pass_depth")),
    ("deep throw rate and long run rate", dict(x="deep_throw_rate", y="long_run_rate")),
    ("2×2 of deep throw rate vs long run rate for quarterbacks in 2024", dict(x="deep_throw_rate", y="long_run_rate", position="QB", season=2024)),
    ("targets and fantasy points per game for tight ends in 2023", dict(x="targets", y="fantasy_ppg", position="TE", season=2023)),
    ("receiving yards and fantasy points in 2007", dict(x="receiving_yards", y="fantasy_points", season=2007)),
    ("rushing yards vs receiving yards in 2019", dict(x="rushing_yards", y="receiving_yards", season=2019)),
    ("target share and yards per route run in 2025", dict(x="target_share", y="yards_per_route_run", season=2025)),
    ("snap share vs fantasy points for running backs in 2023", dict(x="snap_share", y="fantasy_points", season=2023, position="RB")),
    ("CPOE and EPA per dropback in 2024", dict(x="passing_cpoe", y="epa_per_dropback", season=2024)),
    ("rushing success rate and EPA per dropback in 2024", dict(x="rushing_success_rate", y="epa_per_dropback", season=2024)),
    ("turnovers and takeaways by team in 2022", dict(x="turnovers", y="takeaways", by="team", season=2022)),
    ("time to throw and sack rate in 2024", dict(x="time_to_throw", y="sack_rate", season=2024)),
    ("separation vs yards after catch over expected in 2023", dict(x="separation", y="yac_over_expected", season=2023)),
    ("yards after contact and broken tackles in 2025", dict(x="yards_after_contact_per_carry", y="broken_tackles", season=2025)),
    ("pressures and missed tackle rate in 2024", dict(x="pressures", y="missed_tackle_rate", season=2024)),
    ("bad throw rate and turnover worthy throw rate by team in 2024", dict(x="bad_throw_rate", y="turnover_worthy_rate", by="team", season=2024)),
    ("play action rate vs EPA against the blitz in 2024", dict(x="play_action_rate", y="epa_vs_blitz", season=2024)),
    ("EPA vs man and EPA vs zone in 2023", dict(x="epa_vs_man", y="epa_vs_zone", season=2023)),
    ("drop rate and contested catch rate in 2025", dict(x="drop_rate", y="contested_catch_rate", season=2025)),
    ("yards per route run vs man and separation in 2024", dict(x="yards_per_route_vs_man", y="separation", season=2024)),
    ("points per drive and points allowed per drive in 2010", dict(x="points_per_drive", y="points_allowed_per_drive", season=2010)),
    ("cap hit and passing yards in 2024", dict(x="cap_hit", y="passing_yards", season=2024)),
    ("passer rating allowed and tackles in 2024", dict(x="passer_rating_allowed", y="tackles", season=2024)),
    ("red zone touchdown rate vs third down rate in 2024", dict(x="red_zone_td_rate", y="third_down_rate", season=2024)),
    ("blitz rate and sacks in 2024", dict(x="blitz_rate", y="sacks", season=2024)),
    ("sacks and tackles in 2021", dict(x="sacks", y="tackles", season=2021)),
    ("passing yards and rushing yards by team in 2020", dict(x="passing_yards", y="rushing_yards", by="team", season=2020)),
])
def test_2x2_charts_agree(ask, wh, question, kw):
    full = web.parse_result(answers.compare(wh, **kw))
    live = next(e for e in ask(question)[0]["events"] if e["type"] == "data")
    for axis in ("x", "y"):
        assert live["grid"][axis] | {"middle": 0} == full["grid"][axis] | {"middle": 0}
        assert live["grid"][axis]["middle"] == pytest.approx(full["grid"][axis]["middle"], abs=0.0011)
    assert live["grid"]["who"] == full["grid"]["who"]

    def dots(d):
        at = [d["columns"].index(k) for k in (d["columns"][0], d["grid"]["x"]["col"], d["grid"]["y"]["col"])]
        return sorted((round(float(r[at[1]]), 3), round(float(r[at[2]]), 3)) for r in d["rows"])
    a, b = dots(live), dots(full)
    assert len(a) == len(b) > 20  # names can differ: a few are spelled two ways in the feed
    for p, q in zip(a, b):
        assert p == pytest.approx(q, abs=0.0011)
    assert [c for c in full["columns"] if c != "side"] == live["columns"]


def test_2x2_needs_two_known_stats_and_one_season(ask):
    got = ask("2x2", "2x2 of sacks", "passing yards and points allowed", "completion percentage and air yards in 2003",
              "air yards and fantasy points since 2020", "2x2 of rushing yards and fantasy points and sacks")
    for g in got:
        assert g["answer"] is None and g["events"][-1]["text"]
    assert "Which two stats" in got[0]["events"][-1]["text"] and "Which two stats" in got[1]["events"][-1]["text"]


def test_a_2x2_can_be_followed_up(ask):
    later, pos, back = ask(["2x2 of air yards and fantasy points", "what about 2023?"],
                           ["2x2 of air yards and fantasy points", "and tight ends?"],
                           ["2x2 of air yards and fantasy points", "Who led the league in sacks in 2024?"])
    assert later["answer"]["grid"]["season"] == 2023 and pos["answer"]["grid"]["who"] == "tight ends"
    assert back["answer"]["rows"][0]["player"] == "Trey Hendrickson" and "grid" not in back["answer"]


def test_routes_wait_for_the_season_to_end(ask, wh):
    season, done = wh.con.execute("SELECT current_season, (SELECT max(season) FROM player_season_stats WHERE routes > 0) "
                                  "FROM warehouse_meta").fetchone()
    if season == done:
        pytest.skip("this season's routes are out")
    got = ask("Who leads the league in yards per route run this year?", "yards per route run in 2010",
              "Who has the best yards per route run?", "target share and yards per route run")
    assert got[2]["answer"]["rows"][0]["season"] == done and got[3]["answer"]["grid"]["season"] == done
    assert all(f"for {season} come out" in g["answer"]["text"] for g in got[2:])
    assert got[0]["answer"] is None and str(done) in got[0]["events"][-1]["text"]
    assert got[1]["answer"] is None and "2016" in got[1]["events"][-1]["text"]
    with pytest.raises(answers.BadRequest, match="after the season"):
        answers.leaders(wh, "yards_per_route_run")


def test_lowest_only_works_where_it_means_something(ask, wh):
    fewest, best = ask("Who had the lowest pressures in 2024?", "Who has the best time to throw?")
    assert fewest["answer"] is None and best["answer"] is None
    with pytest.raises(answers.BadRequest, match="tie at zero"):
        answers.leaders(wh, "interceptions_thrown", order="lowest")


def test_a_missing_number_is_never_shown_as_zero(ask):
    never, one, yards = ask("What was Peyton Manning's time to throw in 2010?", "Jalen Hurts snap share",
                            "What was Puka Nacua's yards per route run in 2025?")
    assert never["answer"] is None and one["answer"] is None
    assert "**3.67** yards per route run" in yards["answer"]["text"]


def test_team_rankings_agree(ask, wh):
    def case(metric, order="highest", season=2024, **kw):
        return dict(metric=metric, season=season, order=order, by="team", **kw)
    cases = [
        ("Which team had the most points per drive in 2024?", case("points_per_drive")),
        ("Which defense allowed the fewest points per drive in 2003?", case("points_allowed_per_drive", "lowest", 2003)),
        ("Which defense blitzed the most in 2024?", None),  # "blitzed" is the passer's word
        ("Which defense had the highest blitz rate in 2024?", case("blitz_rate")),
        ("Which team used the most motion in 2025?", case("motion_rate", season=2025)),
        ("Which team had the best third down rate in 2024?", case("third_down_rate")),
        ("Which defense had the best third down rate in 2024?", case("third_down_rate_allowed", "lowest")),
        ("Best third down defense in 2023", case("third_down_rate_allowed", "lowest", 2023)),
        ("Best red zone touchdown rate in 2024", case("red_zone_td_rate")),
        ("Best average starting field position in 2024", case("starting_field_position")),
        ("Which team had the highest pass rate over expected in 2024?", case("pass_rate_over_expected")),
        ("Highest screen rate in 2025", case("screen_rate", season=2025)),
        ("Which team had the highest no-huddle rate in 2024?", case("no_huddle_rate")),
        ("Best three and out rate in 1999", case("three_and_out_rate", "lowest", 1999)),
        ("Which team had the most sacks in 2024?", case("sacks")),
        ("Which team had the fewest turnovers in 2024?", case("turnovers", "lowest")),
        ("Which offense had the best sack rate in 2015?", case("sack_rate", "lowest", 2015)),
        ("Which team had the highest play action rate in 2025?", case("play_action_rate", season=2025)),
        ("Highest points per drive in the 2019 playoffs", case("points_per_drive", season=2019, season_type="POST")),
        ("Which team has the most points per drive this year?", case("points_per_drive", season=None)),
        ("Which team had the highest blitz rate in 2015?", "never"),
    ]
    for (question, kw), got in zip(cases, ask(*[q for q, _ in cases])):
        if kw is None:
            continue
        if kw == "never":
            assert got["answer"] is None and "2022" in got["events"][-1]["text"], question
            continue
        want = [(r["rank"], r["team"], list(r.values())[-1]) for r in rows(wh, answers.leaders, **kw)]
        have = [(r["rank"], r["team"], r["value"]) for r in got["answer"]["rows"]]
        assert [w[:2] for w in want] == [h[:2] for h in have], question
        assert all(abs(a[2] - b[2]) < 0.0011 for a, b in zip(want, have)), question


def test_team_questions_that_mean_something_else(ask, wh):
    """What a defense gave up is not what it did, and a whole team's stat is not a player's."""
    for got in ask("Which defense has the most rushing yards?", "Which offense has the most sacks?", "Sacks against the blitz",
                   "Completion percentage against man coverage", "Which team has the most separation?"):
        assert got["answer"] is None
    one, player = ask("Eagles points per drive in 2024", "Who led the Eagles in sacks in 2024?")
    assert one["answer"]["rows"][0]["rank"] == 6 and "**2.72** points per drive" in one["answer"]["text"]
    assert "player" in player["answer"]["rows"][0]
    with pytest.raises(answers.BadRequest, match="kept for teams"):
        answers.leaders(wh, "points_per_drive", position="QB")
    with pytest.raises(answers.BadRequest, match="isn't kept for teams"):
        answers.leaders(wh, "separation", by="team")


def test_side_by_side_matches_the_warehouse(ask, wh):
    got = ask("Compare Josh Allen and Patrick Mahomes in passing yards")[0]["answer"]
    want = dict(wh.con.execute("""SELECT season, list_sort(list(passing_yards)) FROM player_season_stats
        WHERE season_type = 'REG' AND player_id IN ('00-0034857', '00-0033873') GROUP BY 1""").fetchall())
    ours = {r["season"]: sorted(v for k, v in r.items() if k != "season" and v is not None) for r in got["rows"]}
    assert ours == want and "| Season | Josh Allen | Patrick Mahomes |" in got["text"]


def test_one_name_can_settle_another(ask):
    both, alone, linemen = (a["answer"] for a in ask("Compare Joe Burrow and Lamar Jackson", "Lamar Jackson passing yards in 2019", "Who is better, Myles Garrett or T.J. Watt?"))
    pick = ask("Did Patrick Mahomes or Tom Brady have more passing yards in 2020?")[0]["answer"]["text"]
    assert pick.startswith("**Patrick Mahomes**") and "4,740" in pick and "4,633" in pick
    assert "passing yards" in both["text"] and "3,127" in alone["text"] and "sacks" in linemen["text"]


def test_team_by_season_matches_the_warehouse(ask, wh):
    got = ask("Show the Lions' points per drive by season")[0]["answer"]["rows"]
    want = wh.con.execute("""SELECT season, round(points_per_drive, 3) FROM team_season_stats
        WHERE team = 'DET' AND season_type = 'REG' ORDER BY 1""").fetchall()
    assert [r["season"] for r in got] == [s for s, _ in want]
    assert all(abs(r["value"] - v) < 0.0011 for r, (_, v) in zip(got, want))


def test_every_kind_of_answer_suggests_what_to_ask_next(built):
    """Each suggestion is asked of the same engine, in the browser and here."""
    asked = ["Who leads the league in sacks this year?", "Who had the most passing yards in 2023?", "Who finished as the RB18 in 2020?",
             "When did someone last score 18 fantasy points in 4 straight games?", "Compare deep throw rate and long run rate",
             "Compare Josh Allen and Patrick Mahomes", "How is Bijan Robinson doing?", "Show Josh Allen week by week",
             "Which team scores the most points per drive?", "Show the Lions' points per drive by season", "Best third down defense in 2024",
             "Who has the highest cap hit this year?", "air yards and fantasy points for wide receivers", "How many receiving yards did Randy Moss have in 2003?"]
    asked += [f"Who had the most {say} in 2024?" for say in METRICS]
    script = f"""import fs from "node:fs"; await import({json.dumps(str(built / 'engine.js'))}); const B = globalThis.BOOTH_LIVE, v = fs.readdirSync({json.dumps(str(built / 'data'))})[0];
        B.from(async n => JSON.parse(fs.readFileSync({json.dumps(str(built / 'data'))} + "/" + v + "/" + n)));
        const out = []; for (const q of {json.dumps(asked)}) {{ const next = await B.next(q); for (const n of next) await B.answer(n); out.push(next); }}
        out.push(await B.next("Who had the most sacks on third down?")); console.log(JSON.stringify(out));"""
    done = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    *got, refused = json.loads(done.stdout)
    thin = [q for q, n in zip(asked, got) if len(n) < 2 or len(set(n)) < len(n) or q in n]
    assert not thin and refused == []
