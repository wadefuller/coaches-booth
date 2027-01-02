"""The page charts a table's own cells. These run its chart code outside a browser."""

import json
import re
import shutil
import subprocess

import pytest

from coaches_booth import web

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs node")
CODE = re.search(r"// -- charts --\n(.*?)// -- end charts --", web.PAGE.read_text(), re.S).group(1)


def run(expression, *args):
    script = f"{CODE}\nconst args = {json.dumps(args)};\nconsole.log(JSON.stringify({expression}));"
    return json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)


def chartable(cols, rows, text=""):
    return run("chartable(...args)", cols, rows, text)


SEASONS = [["**2010**", "ARI", "16", "173", "1,137", "WR11"], ["2009", "ARI", "16", "153", "1,092", "WR4"],
           ["2008", "ARI", "16", "–", "1,434", "WR1"], ["2006", "ARI", "13", "–", "941", "WR24"]]


def test_a_season_table_becomes_one_chart_per_stat():
    got = chartable(["Season", "Team", "Games", "Targets", "Rec yds", "Finish"], SEASONS)
    assert [s["name"] for s in got["series"]] == ["Rec yds"]  # two known targets aren't a trend
    assert [(p["x"], p["y"]) for p in got["series"][0]["points"]] == [(2006, 941), (2008, 1434), (2009, 1092), (2010, 1137)]
    assert got["notes"][-1] == "ARI, 16 games, WR11" and got["partial"] is None


def test_it_opens_on_the_stat_you_asked_about():
    cols, rows = ["Season", "Wins", "Rec", "Points For"], [["2021", "3", "1", "325"], ["2022", "9", "1", "453"], ["2023", "12", "1", "461"]]
    assert run("chartable(...args)", cols, rows, "", "How have the Lions' wins changed?")["first"] == 0
    assert run("chartable(...args)", cols, rows, "", "How have the Lions done?")["first"] == 2


def test_short_headers_match_the_question():
    cols, rows = ["Season", "Rush TD", "Total TD", "Rush Yds"], [["2024", "14", "15", "1,456"], ["2025", "7", "11", "1,478"], ["2026", "7", "9", "1,219"]]
    assert run("chartable(...args)", cols, rows, "", "How many touchdowns does Bijan Robinson have?")["first"] == 1


def test_a_player_who_changed_teams_still_gets_a_chart():
    teams = ["MIN", "LV", "LV", "NE", "NE", "NE", "TEN/MIN/NE", "SF"]
    assert chartable(["Season", "Team", "Rec yds"], [[str(2004 + i), t, str(500 + i)] for i, t in enumerate(teams)])


def test_unknown_is_not_zero():
    got = chartable(["Season", "Targets"], [["2007", "–"], ["2008", "NULL"], ["2009", "153"], ["2010", "173"], ["2011", "0"]])
    assert [p["y"] for p in got["series"][0]["points"]] == [None, None, 153, 173, 0]


def test_the_season_in_progress_is_marked():
    rows = [["2024", "9"], ["2025", "11"], ["2026", "7"]]
    assert chartable(["Season", "Sacks"], rows, "He has 7 through week 15.")["partial"] == 2026
    assert chartable(["Season", "Sacks"], rows, "He had 7.")["partial"] is None


@pytest.mark.parametrize("cols, rows", [
    (["Rank", "Player", "Sacks"], [["1", "A", "9"], ["2", "B", "8"], ["3", "C", "7"]]),
    (["Season", "Player", "Yards"], [["2021", "A", "9"], ["2022", "B", "8"], ["2023", "C", "7"]]),
    (["Season", "Team", "Points"], [["2021", "Bills", "9"], ["2022", "Lions", "8"], ["2023", "Rams", "7"]]),
    (["Season", "Yards"], [["2021", "9"], ["2021", "8"], ["2023", "7"]]),
    (["Season", "Yards"], [["2021", "9"], ["2022", "8"]]),
    (["Week", "Yards"], [["1", "9"], ["2", "8"], ["Wild Card", "7"]]),
    (["Season", "Result"], [["2021", "W"], ["2022", "L"], ["2023", "W"]]),
])
def test_other_tables_are_left_alone(cols, rows):
    assert chartable(cols, rows) is None


def test_the_scale_covers_the_numbers_in_clean_steps():
    for low, high in ((0, 1964), (0, 0.52), (-12, 40), (0, 5447), (0, 1), (0, 0), (0, 71.4)):
        ticks = run("scale(...args)", low, high)
        assert ticks[0] <= low and ticks[-1] >= high and 2 <= len(ticks) <= 7, (low, high, ticks)
        assert 0 in ticks


def test_a_2x2_places_every_row_and_shows_rates_as_percents():
    d = {"columns": ["player", "team", "games", "completion_percentage", "average_pass_depth", "side"],
         "rows": [["Drake Maye", "NE", "10", "0.656", "9.043", "high on both"], ["Kyle Van Noy", "BAL", "9", "0.6", "NULL", ""]],
         "grid": {"x": {"col": "completion_percentage", "percent": True}, "y": {"col": "average_pass_depth", "percent": False}}}
    assert run("points(...args)", d) == [{"x": 65.6, "y": 9.043, "name": "Drake Maye", "tag": "Maye", "note": "NE, 10 games", "more": []}]


def test_dots_from_a_query():
    axes = {"x": {"col": "epa", "percent": False}, "y": {"col": "win_pct", "percent": True}}
    d = {"columns": ["player", "epa", "win_pct"], "rows": [["Josh Allen", "0.198", "0.763"]], "grid": axes}
    assert run("points(...args)", d) == [{"x": 0.198, "y": 76.3, "name": "Josh Allen", "tag": "Allen", "note": "", "more": []}]
    d = {"columns": ["player", "epa", "win_pct", "starts", "record", "sack_rate"], "grid": axes,
         "rows": [["Josh Allen", "0.198", "0.763", "80", "61-19", "0.041"]]}
    assert run("points(...args)", d)[0]["more"] == [["Starts", "80"], ["Record", "61-19"], ["Sack rate", "4.1%"]]
    d = {"columns": ["player", "season", "epa", "win_pct"], "grid": axes,
         "rows": [["Josh Allen", "2023", "0.1", "0.6"], ["Josh Allen", "2024", "0.3", "0.8"]]}
    assert [(p["name"], p["tag"]) for p in run("points(...args)", d)] == [("Josh Allen, 2023", "Allen ’23"), ("Josh Allen, 2024", "Allen ’24")]


def rankable(cols, rows, asked=""):
    return run("rankable(...args)", cols, rows, asked)


def test_a_ranking_becomes_bars():
    got = rankable(["Rank", "Player", "Team", "Games", "Cap hit"],
                   [["1", "Matthew Stafford", "LA", "14", "$48.3M"], ["2", "Justin Herbert", "LAC", "14", "$46.3M"], ["3", "Josh Allen", "BUF", "13", "–"]])
    assert got["names"] == ["Matthew Stafford", "Justin Herbert", "Josh Allen"] and got["hot"] == -1  # a short list lights up the leader
    assert [p["y"] for p in got["series"][0]["points"]] == [48.3, 46.3, None] and got["notes"][0] == "LA, 14 games"


def test_a_ranking_opens_on_the_stat_it_is_sorted_by():
    cols = ["Player", "Sacks", "Pressures"]
    rows = [["A Bee", "9", "50"], ["C Dee", "12", "44"], ["E Eff", "3", "40"]]
    assert rankable(cols, rows)["first"] == 1
    assert rankable(cols, rows, "who has the most sacks?")["first"] == 1
    mixed = [["A Bee", "9", "50"], ["C Dee", "12", "44"], ["E Eff", "3", "60"]]
    assert rankable(cols, mixed, "who has the most sacks?")["first"] == 0
    third = [["Will Anderson Jr.", "8.5", "11.0"], ["Myles Garrett", "7.0", "14.0"], ["T.J. Watt", "6.5", "11.5"]]
    assert rankable(["Player", "3rd-down sacks", "Total sacks"], third, "Who had the most sacks on third down?")["first"] == 0


def test_the_same_player_twice_is_told_apart_by_season():
    got = rankable(["Rank", "Player", "Season", "Yards"], [["1", "Drew Brees", "2011", "5,476"], ["2", "Drew Brees", "2016", "5,208"]])
    assert got["names"] == ["Drew Brees, 2011", "Drew Brees, 2016"]


def test_the_player_asked_about_stands_out():
    rows = [["17", "Kareem Hunt", "170.1"], ["18", "**D'Andre Swift**", "166.8"], ["19", "Ronald Jones", "163.6"]]
    assert rankable(["Rank", "Player", "Points"], rows)["hot"] == 1


@pytest.mark.parametrize("cols, rows", [
    (["Stat", "Josh Allen", "Joe Burrow"], [["Passing yards", "3,377", "4,016"], ["Touchdowns", "25", "32"]]),  # yards beside touchdowns
    (["Player", "Team"], [["A Bee", "BUF"], ["C Dee", "NYJ"]]),
    (["Player", "Value"], [["A Bee", "45%"], ["C Dee", "12"]]),  # two units
    (["Player", "Yards"], [["A Bee", "45"], ["A Bee", "12"]]),  # which is which?
])
def test_tables_that_are_not_rankings_are_left_alone(cols, rows):
    assert rankable(cols, rows) is None


def test_two_players_share_one_chart():
    rows = [["2024", "3,731", "3,928"], ["2025", "3,668", "3,587"], ["2026", "3,377", "3,550"]]
    assert chartable(["Season", "Josh Allen", "Patrick Mahomes"], rows)["together"]
    assert chartable(["Season", "Cooper Kupp", "A.J. Brown", "Amon-Ra St. Brown"], [r + ["900"] for r in rows])["together"]
    assert "together" not in chartable(["Season", "Yards", "Attempts"], rows)
    assert "together" not in chartable(["Season", "Pass Yds", "Rush Yds"], rows)
