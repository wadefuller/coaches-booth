# nflverse-qa — natural-language questions over NFL data

Ask NFL questions in English; get answers computed by SQL against a local
nflverse warehouse, with the queries shown. **Phases 1–3 are complete**
(warehouse, prompt, agent loop). Evaluation is not built yet.

The design premise is that the model writes SQL and a real engine computes the
answer, so the model never states a number it didn't get back from a query.
Everything here exists to make that generated SQL likely to be correct.

## Quick start

```bash
uv sync
uv run nflverse-qa build
```

First build downloads ~380 MB of Parquet and produces a ~900 MB database
(~4 min). Re-running skips seasons already on disk; `--refresh` re-downloads.

```bash
export ANTHROPIC_API_KEY=...                       # required for `ask` only
uv run nflverse-qa ask "Who led the NFL in receiving yards in 2024?"
uv run nflverse-qa -v ask "..."                    # trace tool calls to stderr
```

```bash
uv run nflverse-qa validate                        # 18 integrity checks
uv run nflverse-qa verify-exemplars                # execute all 28 prompt exemplars
uv run nflverse-qa prompt --out prompt.txt         # assemble the system prompt
uv run nflverse-qa resolve "josh allen"            # name -> candidates
uv run nflverse-qa sql "SELECT ... FROM ..."       # read-only query
uv run nflverse-qa docs                            # regenerate schema/
uv run nflverse-qa build --tables pbp --refresh    # rebuild one feed
```

## What's in it

23 nflverse feeds, 1999–2025 — 1.28M plays, 476K weekly player stat lines,
906K weekly roster rows, 7,276 games.

Six derived views carry most questions, so that a typical question becomes a
single-table SELECT: `player_season_stats`, `player_game_log`,
`team_season_stats`, `game_results`, `pbp_lite`, `contract_years`.
Season totals exist nowhere in raw nflverse — only weekly rows — so
`player_season_stats` is doing real work, including averaging rate stats that
must not be summed.

`player_directory` + `player_aliases` (25K players, 59.7K aliases) resolve a
typed name to *candidates*. Aliases are harvested from historical feeds as well
as the current directory, which is what makes a renamed player reachable under
the name he played under.

`team_crosswalk` + the `canon_team()` macro normalize team codes, which are
**not** consistent across feeds.

## Layout

```
src/nflverse_qa/
  config.py     paths, season range
  sources.py    the 23-feed registry: loader, season floor, grain, notes
  ingest.py     download -> Parquet (per season) -> DuckDB (union_by_name)
  views.py      derived views
  names.py      name normalization, alias harvest, resolution
  team_ids.py   team abbreviation crosswalk + canon_team() macro
  validate.py   grain / referential / cross-source checks
  docs.py       generates schema/tables/*.md from the live warehouse
  exemplars.py  loads and executes the prompt exemplars
  prompt.py     assembles the system prompt; backs describe_table
  tools.py      the four tools + SQL guard rails + query log (no LLM dep)
  agent.py      Tool Runner wiring; question -> Answer with provenance
  cli.py
schema/
  CONVENTIONS.md   hand-written traps -- the core of the prompt
  exemplars.yaml   28 verified question -> SQL pairs
  INDEX.md         generated
  tables/*.md      generated: dtypes, null rates, enumerated values
```

Ingest is two stages on purpose. Parquet lands per season, so a failed run
resumes and peak memory stays bounded; DuckDB then reads the set with
`union_by_name`, which absorbs real across-season schema drift (`depth_charts`
gains a column in 2025).

## Validation

`validate` runs three families of check. The third is the one that matters:

- **Grain** — declared primary keys are actually unique.
- **Referential** — IDs join across feeds.
- **Cross-source agreement** — the same quantity derived two independent ways
  agrees. Passing yards computed from raw play-by-play vs. the pre-aggregated
  weekly feed match exactly for every passer in 2003, 2013 and 2023.

That last family exists because a gold eval set built from this warehouse would
inherit any loading bug the warehouse has. Two independent derivations is the
only check here that can catch an error the eval set and the agent would
otherwise share.

Also checked: every team's game log is ~50% home. That blunt assertion is what
caught the team-abbreviation bug — `JAC` rows were 0% home and `LV` 13%, because
`team = home_team` silently evaluates false across feeds.

Current status: **18/18 passing**.

Spot-checked against known facts: Manning 2013 (5,477 yds / 55 TD), Brady 2007
(50 TD), Barkley 2024 (2,005 yds), Mahomes 2023 (4,183 yds), Super Bowl LII
(PHI 41–33), 2024 standings (DET 15-2, KC 15-2, PHI 14-3).

## Phase 2 — the prompt

`uv run nflverse-qa prompt` assembles the text-to-SQL system prompt:
**~31K chars (~7.7K tokens)**, against ~34K tokens if the whole generated schema
were pasted in. The reduction is the point — 372 columns of play-by-play would
crowd out the conventions that actually prevent wrong answers.

Tiered by design:

- **Always inline** — `CONVENTIONS.md` verbatim (hand-written, never
  truncated), a one-line catalog of all 32 relations, column *names only* for
  the eight relations that answer most questions, and the exemplars.
- **On demand** — `describe_table(name)` serves the full generated per-table
  doc (dtypes, null rates, enumerated values). Wide tables like `pbp` live
  here. Inline and on-demand detail come from the same build, so they cannot
  disagree.

The prompt is static, so it caches cleanly across turns.

### Exemplars

`schema/exemplars.yaml` — 28 question→SQL pairs, weighted toward the tier that
decides accuracy:

| T1 lookup | T2 aggregate | T3 join | T4 situational | T5 temporal | T6 ambiguous | T7 unanswerable |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 4 | 4 | **10** | 4 | 2 | 1 |

**Every exemplar is executed on each build, and the build fails if any don't.**
An exemplar with a stale column or a join that returns nothing still looks
authoritative to the model and teaches the broken pattern. `min_rows` catches
silent empty joins; `expect` pins known answers so a warehouse regression
surfaces here rather than in the eval set.

That gate earned itself immediately — it caught two bad exemplars on first run:
`play_action` doesn't exist in `pbp` (it's `ftn_charting.is_play_action`, 2022+
only), and the `canon_team()` macro raised *"more than one row returned"* once
DuckDB decorrelated its scalar subquery inside a grouped view. The macro is now
a literal `CASE`, which is both correct and faster.

## Phase 3 — the agent

`claude-opus-5` on the SDK's Tool Runner (`client.beta.messages.tool_runner`),
adaptive thinking at `high` effort. Four tools: `list_tables`,
`describe_table`, `resolve_player`, `run_sql`. Tool descriptions come from the
Python docstrings and are written to say *when* to call, not just what the tool
does.

**Tools are separated from the Anthropic wiring on purpose.** `tools.py` has no
LLM dependency, so the entire tool surface — guard rails, truncation, timeouts,
name resolution — is testable without an API key. `agent.py` is only the loop.

### `run_sql` safety — three independent layers

A prompt instruction is not a security boundary, so none of these rely on the
model cooperating:

1. **Read-only connection.** DDL/DML fails in the engine
   (`Cannot execute statement of type "CREATE"`) even if the check above it
   were bypassed.
2. **Statement check.** Single SELECT/WITH only; comments stripped first, so
   `SELECT 1; DROP TABLE pbp` is rejected as multi-statement rather than
   sneaking past a naive prefix match.
3. **Result cap and deadline.** 200 rows, fetched one past the cap so
   truncation is *reported* rather than silently returned as a whole answer.
   DuckDB has no per-query timeout, so a watchdog thread calls
   `con.interrupt()` at 30s — verified against a self-join that would never
   finish.

### Provenance

Every query — successful or failed — is recorded in a `QueryLog` and printed
under the answer. `Answer.grounded` is False when no query succeeded, and the
CLI prints a warning and exits non-zero in that case: an ungrounded answer came
from the model's memory of NFL statistics, which is the exact failure this
design exists to prevent.

The system prompt is byte-stable across questions and cached
(`cache_control: ephemeral`), with the question after it so the prefix is never
disturbed.

## Read next

`schema/CONVENTIONS.md`. Every trap in it was found by hitting it during these
builds, and it is the highest-value section of the prompt.

## Not yet built

The eval harness and the chat UI. The gold set should be written against T4
(situational play-by-play) first — that is where accuracy actually lives or
dies, and T1 hitting 90% early gives a false sense of progress.
