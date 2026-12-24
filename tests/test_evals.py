"""The eval's own scoring and reference answers. No Claude calls."""

import sys

import pytest

from coaches_booth import config, tools

sys.path.insert(0, str(config.PROJECT_ROOT / "evals"))
import run  # noqa: E402


@pytest.mark.parametrize("want,text,ok", [
    (2027, "He ran for 2,027 yards", True),
    (2027, "He ran for 2,026 yards", False),
    (41.7, "converted 41.7% (98 of 235)", True),
    (41.7, "a rate of 0.417", True),
    (41.7, "about 44.2%", False),
    (41.7, "42 of them", False),
    (7.8, "7.77 yards per carry", True),
    (7.8, "7.71 yards per carry", False),
    (37.1, "$37.13 million", True),
    (7.8, "7.8 yards", True),
    (8, "8 straight", True),
    (8, "18 straight", False),
    ("Gardner-Johnson", "C.J. Gardner-Johnson had 6", True),
    ("Hill", "Phillips led", False),
    (["Eagles", "Philadelphia"], "Philadelphia won", True),
])
def test_matching(want, text, ok):
    assert run._has(want, text) is ok


def _got(answer, data="x"):
    return {"answer": answer, "data": data, "error": None}


def test_scoring_rules():
    item = {"id": "a", "tier": "t"}
    assert run.score(item, ["Watt"], _got("Watt"))["answer_ok"]
    assert not run.score(item, ["Watt"], _got("Watt", data=""))["answer_ok"], "from memory"
    want = [["Steelers", "PIT"], ["Vikings", "MIN"], 33]
    wrong = "The Vikings had the most takeaways, 33.\n| 1 | MIN | 33 |\n| 3 | PIT | 30 |"
    assert not run.score(item | {"tie": True}, want, _got(wrong))["answer_ok"]
    assert run.score(item | {"tie": True}, want, _got("The Steelers and Vikings tied with 33."))["answer_ok"]
    assert not run.score(item, ["Swift"], _got("It was Hunt." + " " * 400 + "Swift"))["answer_ok"]
    clar = item | {"kind": "clarify"}
    assert not run.score(clar, ["Bills"], _got("The Bills QB took 20."))["answer_ok"]
    dec = item | {"kind": "decline", "reject": ["1,?773"]}
    assert not run.score(dec, ["1999"], _got("Data starts in 1999, but it was 1,773."))["answer_ok"]


@pytest.mark.skipif(not config.DB_PATH.exists(), reason="no warehouse")
def test_reference_queries_run_and_agree():
    wh = tools.open_warehouse()
    for item in run.load():
        if sql := item.get("sql"):
            rows = wh.con.execute(sql).fetchall()
            assert rows and rows[0][0] is not None, item["id"]
    fg = wh.con.execute("SELECT max(kick_distance) FROM pbp WHERE field_goal_result='made'").fetchone()[0]
    want = next(i for i in run.load() if i["id"] == "long_fg")["expect"]
    assert fg in want, "record broken: update long_fg from an outside source"


def test_a_possessive_still_names_the_player():
    assert run._has("Little", "Cam Little's 68-yarder")
    assert run._has("Henry", "Derrick Henry\u2019s 99-yard run")
    assert not run._has("Henry", "Henrys Fork")
