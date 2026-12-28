"""Ask Claude every question in a fresh session and score what comes back.

    uv run python evals/run.py                 # all questions
    uv run python evals/run.py --only phi_third,josh_allen
    uv run python evals/run.py --tier situational

Two scores, kept apart because they fail for different reasons:
  data    the expected values were in a tool result (tools and SQL are right)
  answer  the expected values were in the final text (Claude read them right)

Scoring is mechanical, so read the transcripts of misses before believing them.
Needs the `claude` CLI signed in. Uses your plan's usage: about 45 short sessions.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import yaml

from coaches_booth import config, tools, web

HERE = Path(__file__).parent
BIN = config.PROJECT_ROOT / ".venv/bin/coaches-booth-mcp"
MCP = {"mcpServers": {"nfl-stats": {"command": str(BIN), "args": []}}}
WORKERS = 12
TIMEOUT = 180
# The answer has to come first. Without this, a wrong answer passes when the right
# name sits further down its table, which happened once.
LEAD = 400
REFERENCE_TOOLS = ("sql_guide", "describe_table", "list_tables")


def load() -> list[dict]:
    items = yaml.safe_load((HERE / "questions.yaml").read_text())["questions"]
    ids = [i["id"] for i in items]
    assert len(ids) == len(set(ids)), "duplicate question ids"
    return items


def _norm(text: str) -> str:
    text = re.sub(r"['\u2019]s\b", "", text)  # "Cam Little's 68-yarder" names Cam Little
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return text.lower().replace("'", "").replace(".", "")


def _numbers(text: str) -> list[tuple[float, int]]:
    """Every number with how many decimals it was written with."""
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", text)
    return [(float(f.replace(",", "")), len(f.partition(".")[2])) for f in found
            if f.strip(",")]


def _has(want, text: str) -> bool:
    if isinstance(want, list):
        return any(_has(w, text) for w in want)
    if isinstance(want, (int, float)):
        # Right if it equals the expected value at the precision it was written
        # with; 0.417 also counts as 41.7%.
        want_places = len(str(want).partition(".")[2]) if isinstance(want, float) else 0
        for n, places in _numbers(text):
            # More precise than the source, but rounds to it (37.13 for 37.1).
            if want_places and places > want_places and abs(n - want) <= 0.5 * 10**-want_places + 1e-9:
                return True
            if places == 0 and float(want) != int(want):
                continue
            if abs(n - want) <= 0.5 * 10**-places * (places > 0) + 1e-9:
                return True
            if places >= 2 and abs(n * 100 - want) <= 0.5 * 10 ** (2 - places) + 1e-9:
                return True
        return False
    return re.search(rf"(?<!\w){re.escape(_norm(want))}(?!\w)", _norm(text)) is not None


def expected(item: dict, wh: tools.Warehouse) -> list:
    if not item.get("live"):
        return item["expect"]
    rows = wh.con.execute(item["sql"]).fetchall()
    return [float(v) if not isinstance(v, str) else v for row in rows for v in row]


def ask(question: str, model: str | None) -> dict:
    """One fresh session with only the NFL tools, away from this repo's CLAUDE.md."""
    cmd = ["claude", "-p", question, "--mcp-config", json.dumps(MCP), "--strict-mcp-config",
           "--tools", "", "--allowedTools", "mcp__nfl-stats",
           "--append-system-prompt", web.PAGE_NOTE, "--output-format", "stream-json",
           "--verbose", "--no-session-persistence"]
    if model:
        cmd += ["--model", model]
    out = {"answer": "", "calls": [], "data": "", "error": None, "model": None}
    with tempfile.TemporaryDirectory() as cwd:
        try:
            proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                                  timeout=TIMEOUT, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return out | {"error": "timed out"}
    names = {}
    for line in proc.stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        content = ev.get("message", {}).get("content") if isinstance(ev.get("message"), dict) else None
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_use":
                name = block["name"].removeprefix("mcp__nfl-stats__")
                names[block["id"]] = name
                out["calls"].append({"tool": name, "input": block["input"]})
            elif block.get("type") == "tool_result":
                body = block.get("content")
                text = body if isinstance(body, str) else " ".join(
                    b.get("text", "") for b in body or [])
                if names.get(block["tool_use_id"]) not in REFERENCE_TOOLS and not text.startswith("ERROR"):
                    # Drop the echoed SQL, which can contain the expected value.
                    out["data"] += text.split("\nSQL:")[0] + "\n"
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            out["model"] = ev.get("model")
        if ev.get("type") == "result":
            out["answer"] = ev.get("result") or ""
            if ev.get("is_error"):
                out["error"] = out["answer"]
    if not out["answer"] and not out["error"]:
        out["error"] = proc.stderr.strip()[-300:] or "no answer"
    return out


def score(item: dict, want: list, got: dict) -> dict:
    kind = item.get("kind", "answer")
    text = got["answer"][:LEAD] if kind == "answer" else got["answer"]
    # A table can sit below the opening; the page charts it wherever it is.
    missing = [w for w in want if not _has(w, got["answer"] if str(w).startswith("|") else text)]
    rejected = [r for r in item.get("reject", []) if re.search(r, got["answer"])]
    ok = not missing and not rejected and not got["error"]
    if item.get("shows", "") not in got["data"]:
        ok = False
        missing.append(item["shows"])
    if item.get("tie") and not re.search(r"\b(tied?|shared?|shares)\b", text, re.I):
        ok = False
        missing.append("tie")
    if kind == "clarify":
        # `either`: answering for every candidate is as good as asking.
        ok = ok and ("?" in text or item.get("either", False))
    data_ok = None
    if kind == "answer":
        data_ok = all(_has(w, got["data"]) for w in want if isinstance(w, (int, float))
                      and not 1999 <= w <= 2100) and bool(got["data"])
        ok = ok and bool(got["data"])  # a right number from memory is a failure
    return {"id": item["id"], "tier": item["tier"], "answer_ok": ok, "data_ok": data_ok,
            "missing": missing, "rejected": rejected}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--tier")
    ap.add_argument("--model", help="defaults to the CLI's own default")
    args = ap.parse_args()
    items = load()
    if args.only:
        items = [i for i in items if i["id"] in args.only.split(",")]
    if args.tier:
        items = [i for i in items if i["tier"] == args.tier]
    if not items:
        ap.error("no questions match")

    wh = tools.open_warehouse()
    wants = {i["id"]: expected(i, wh) for i in items}
    through = str(wh.con.execute("SELECT stats_through FROM warehouse_meta").fetchone()[0])
    wh.con.close()

    started = time.monotonic()
    with ThreadPoolExecutor(WORKERS) as pool:
        answers = list(pool.map(lambda i: ask(i["q"], args.model), items))
    results = [score(i, wants[i["id"]], a) | {"q": i["q"], "expect": wants[i["id"]]} | a
               for i, a in zip(items, answers)]

    tiers: dict[str, list] = {}
    for r in results:
        tiers.setdefault(r["tier"], []).append(r)
    for tier, rs in tiers.items():
        print(f"{tier:12s} {sum(r['answer_ok'] for r in rs)}/{len(rs)}")
    data = [r for r in results if r["data_ok"] is not None]
    n_ok = sum(r["answer_ok"] for r in results)
    n_data = sum(r["data_ok"] for r in data)
    print(f"\nanswer {n_ok}/{len(results)}   data {n_data}/{len(data)}   "
          f"{time.monotonic() - started:.0f}s   {answers[0]['model']}")
    for r in results:
        if not r["answer_ok"] or r["data_ok"] is False:
            print(f"\nMISS {r['id']}: {r['q']}\n  expected {r['expect']}  missing {r['missing']}"
                  f"  rejected {r['rejected']}  data_ok={r['data_ok']}  error={r['error']}")
            print("  tools: " + ", ".join(c["tool"] for c in r["calls"]))
            print("  " + r["answer"][:700].replace("\n", "\n  "))

    out = HERE / "results"
    out.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    (out / f"{stamp}.json").write_text(json.dumps(results, indent=1, default=str))
    if not (args.only or args.tier):
        with open(HERE / "history.csv", "a") as fh:
            if fh.tell() == 0:
                fh.write("run,model,stats_through,answer_ok,answer_n,data_ok,data_n,note\n")
            fh.write(f"{stamp},{answers[0]['model']},{through},{n_ok},{len(results)},{n_data},{len(data)},\n")
    return 0 if n_ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
