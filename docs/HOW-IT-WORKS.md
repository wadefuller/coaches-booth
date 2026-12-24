# How Coaches Booth works

The design premise is that the model writes SQL and a real engine computes the
answer, so the model never states a number it didn't get back from a query.
Everything here exists to make that generated SQL likely to be correct.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="views-dark.svg">
  <img src="views-light.svg" alt="The eight views, the nflverse feeds each is built from, and a question each one answers." width="880">
</picture>

`fantasy_weekly` gets each season's roster position through a small helper table,
`player_season_position`. To change a diagram, edit and run `python3 docs/diagrams.py`.

## Tools

| tool | for |
| --- | --- |
| `leaders` | who leads in X, best seasons, team leaders |
| `fantasy_finish` | who was the RB18, where a player finished |
| `streak` | latest or longest run of games at or above a number |
| `run_sql`, `sql_guide`, `describe_table`, `list_tables`, `resolve_player` | everything else |

The first three use fixed query templates (`answers.py`). `toolset.py` defines
every tool once, for both the server and the `ask` agent loop.

## The local page

`web.py` runs the signed-in `claude` command line tool with only the NFL tools
and streams back what it does. It listens on this computer only, and answers only
pages it served itself, so no website can spend your Claude usage. Follow-ups
resume Claude sessions that run in `~/.cache/coaches-booth`.

## The live version

GitHub Pages serves files and can't run Claude, so `coaches-booth export-site`
writes the numbers behind the common questions, and `live/engine.js` answers
those in the browser. It crosses off every word it understands and refuses if any
are left, so "sacks on third down" is never answered as "sacks". It follows the
definitions in `answers.py`, and `tests/test_live_site.py` asks both the same
questions and compares the rows. The saved Claude answers are in
`live/recorded.json`, each with its date.

`.github/workflows/live.yml` rebuilds and republishes it every day. If the data
fails its checks or a test fails, yesterday's site stays up.

## Building safely

A build goes to a staging file and replaces the live one only if every
integrity check, exemplar and metric passes (`warehouse.py`). A rejected build
is kept as `nflverse.rejected.duckdb`. A download that is empty or more than 2%
smaller than the file on disk is refused and the old file kept. Games missing
upstream are a warning, not a rejection.

## What words mean

`src/coaches_booth/schema/metrics.yaml` defines metrics and default readings: half-PPR, regular
season, finishes by total points, and streaks as "at least N in each game".
It is rendered into the prompt and executed on every build. `fantasy_weekly`
and `fantasy_finishes` hold the fantasy definitions, using each season's roster
position because the stats feed stamps one position on a whole career.

It also lists `gaps`: seasons where a column exists but was never really collected,
such as targets in 2003-2008 or air yards before 2009 (2006 for passers). Both
versions say so instead of naming a leader from a few stray values.

```bash
export ANTHROPIC_API_KEY=...                       # required for `ask` only
uv run coaches-booth ask "Who led the NFL in receiving yards in 2024?"
uv run coaches-booth -v ask "..."                    # trace tool calls to stderr
```

```bash
uv run coaches-booth validate                        # integrity and freshness checks
uv run coaches-booth verify-exemplars                # execute all exemplars and metrics
uv run coaches-booth prompt --out prompt.txt         # assemble the system prompt
uv run coaches-booth resolve "josh allen"            # name -> candidates
uv run coaches-booth sql "SELECT ... FROM ..."       # read-only query
uv run coaches-booth docs                            # regenerate data/reference/
uv run coaches-booth build --tables pbp --refresh    # rebuild one feed
```

## What's in it

23 nflverse feeds, 1999 to the current season.

Eight derived views carry most questions, so that a typical question becomes a
single-table SELECT: `player_season_stats`, `player_game_log`,
`team_season_stats`, `game_results`, `pbp_lite`, `contract_years`,
`fantasy_weekly`, `fantasy_finishes`.
Season totals exist nowhere in raw nflverse — only weekly rows — so
`player_season_stats` is doing real work, including averaging rate stats that
must not be summed.

`player_directory` + `player_aliases` (about 26K players, 63K aliases) resolve a
typed name to *candidates*. Aliases are harvested from historical feeds as well
as the current directory, which is what makes a renamed player reachable under
the name he played under.

`team_crosswalk` + the `canon_team()` macro normalize team codes, which are
**not** consistent across feeds.

## Layout

```
src/coaches_booth/
  config.py     paths, season range
  sources.py    the 23-feed registry: loader, season floor, grain, notes
  ingest.py     download -> Parquet (per season) -> DuckDB (union_by_name)
  views.py      derived views
  names.py      name normalization, alias harvest, resolution
  team_ids.py   team abbreviation crosswalk + canon_team() macro
  warehouse.py  staging build, gates, atomic publish
  answers.py    leaders, fantasy_finish, streak
  toolset.py    tool names, schemas and descriptions, defined once
  mcp_server.py stdio server for Claude Code and Claude Desktop
  metrics.py    loads, verifies and renders schema/metrics.yaml
  validate.py   grain / referential / cross-source checks
  docs.py       generates data/reference/tables/*.md from the live warehouse
  exemplars.py  loads and executes the prompt exemplars
  prompt.py     assembles the system prompt; backs describe_table
  tools.py      SQL guard rails, name and table lookup + query log (no LLM dep)
  agent.py      Tool Runner wiring; question -> Answer with provenance
  web.py        the local page: server, setup and updates
  web.html      the whole page, in one file
  site.py       exports the live version as static files
  live/         the live version: its answer engine and saved examples
  schema/
    CONVENTIONS.md   hand-written traps -- the core of the prompt
    metrics.yaml     what each term means, and the defaults
    exemplars.yaml   32 verified question -> SQL pairs
  cli.py
docs/
  diagrams.py      draws the README diagrams
data/reference/   generated on every build: dtypes, null rates, enumerated values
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

Tests: `uv run pytest`.

Spot-checked against known facts: Manning 2013 (5,477 yds / 55 TD), Brady 2007
(50 TD), Barkley 2024 (2,005 yds), Mahomes 2023 (4,183 yds), Super Bowl LII
(PHI 41–33), 2024 standings (DET 15-2, KC 15-2, PHI 14-3).

## Phase 2 — the prompt

`uv run coaches-booth prompt` assembles the text-to-SQL system prompt:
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

`src/coaches_booth/schema/exemplars.yaml` — 28 question→SQL pairs, weighted toward the tier that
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
adaptive thinking at `high` effort. Tools come from `toolset.py`. Tool descriptions come from the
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

`src/coaches_booth/schema/CONVENTIONS.md`. Every trap in it was found by hitting it during these
builds, and it is the highest-value section of the prompt.

## Evaluation

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="evaluation-dark.svg">
  <img src="evaluation-light.svg" alt="Questions with known answers each go to a fresh Claude session. The query result and the written reply are scored separately. Misses are read, the cause is fixed, and every question runs again." width="880">
</picture>

```bash
uv run python evals/run.py                    # all 64 questions, about a minute
uv run python evals/run.py --only phi_third   # one question
```

This needs the `claude` command line tool, signed in. Each question goes to
Claude in a fresh session that has only the `nfl-stats`
tools. `data` checks the tool result; `answer` checks the written reply. They are
scored separately. Runs are logged in `evals/history.csv`; full replies go to
`evals/results/` (not committed).

2026-12-23, claude-opus-5-5: **answer 64/64, data 53/55**. Both `data` misses are
a scorer limit: the query returned the parts (12 and 2, or 16 and 2) and Claude
correctly wrote the total.

How far to trust that number:

- Three earlier runs each had a wrong answer that passed at first.
  Scoring is text matching, so read the replies after any change.
- The set was fixed until it passed. The `heldout` tier (14) is the better guide:
  its questions have no worked example in the prompt. Before any fix it
  scored 14/14, then 13/14 on a repeat: the same question can come out
  differently from run to run. The one that failed was fixed and moved to `teams`.
- `checked:` says how each expected value was verified. `web` was read on an
  outside page, `record` is well known but not looked up, and `data` has no
  outside check.

## Not yet built

The chat UI.

## License

The code is under the [MIT License](LICENSE). The NFL data is not included; it
downloads from [nflverse](https://github.com/nflverse), which has its own terms.
