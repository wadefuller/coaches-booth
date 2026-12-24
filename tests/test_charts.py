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
    assert run("points(...args)", d) == [{"x": 65.6, "y": 9.043, "name": "Drake Maye", "tag": "Maye", "note": "NE, 10 games"}]
