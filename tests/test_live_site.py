"""The live version must give the same answers as the installed tools.

Exports the site from the real warehouse, asks its engine questions in Node, and
compares the rows with answers.py. Skipped without a warehouse or Node.
"""

import json
import re
import shutil
import subprocess

import pytest

from coaches_booth import answers, config, site, tools, web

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
    "air yards per target": "average_depth_of_target", "air yards per attempt": "average_pass_depth",
}
SCOPES = [("this year", {}), ("in 1999", {"season": 1999}), ("in 2007", {"season": 2007}), ("in 2013", {"season": 2013}),
          ("in a season", {"all_seasons": True}), ("in the 2019 playoffs", {"season": 2019, "season_type": "POST"})]
FILTERS = [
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
                if (list(r.values())[-1] or 0) > 0]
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
    "Who had the most passing yards at home in 2021?", "Did Patrick Mahomes or Tom Brady have more passing yards in 2020?",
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
