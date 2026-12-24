# Coaches Booth

**Ask anything about the NFL since 1999, in plain English.**

[**Try it live**](https://wadefuller.github.io/coaches-booth/) · [Install](#install) · [How it works](docs/HOW-IT-WORKS.md)

[![Coaches Booth: a stadium at dusk with a question box](docs/home.png)](https://wadefuller.github.io/coaches-booth/)

Coaches Booth downloads every season of open NFL data to your computer. You ask a
question, Claude queries that data, and you get the answer with the numbers and
the query behind it. Claude is told to answer from the data, never from memory.

- *Who leads the league in sacks this year?*
- *Who finished as the RB18 in 2020?*
- *When did someone last score 18 fantasy points in 4 straight games?*
- *How often do teams go for it on 4th-and-1 now compared with 1999?*

![The answer to "Who finished as the RB18 in 2020?", with a table and other ways to count it](docs/answer.png)

## Live or installed?

| | [Live version](https://wadefuller.github.io/coaches-booth/) | Your own copy |
| --- | --- | --- |
| Setup | None | One command, a few minutes |
| League leaders, player stats, fantasy finishes, streaks | Yes | Yes |
| Charts for rankings, seasons, weeks and streaks | Yes | Yes |
| Two or three players side by side | Yes | Yes |
| Suggests what to ask next | Yes | Yes |
| 2x2 charts of two stats, like deep throw rate and long run rate | Common stats | Most stats |
| Advanced stats: target share, snap share, yards per route run, EPA, separation, time to throw, pressures, passer rating allowed, salary cap hits | Yes | Yes |
| Anything else: play-by-play, situations, more about teams | No, it says so | Yes, with Claude |
| Shows the query | No | Yes |
| Cost | Free | Uses your Claude plan |

## Install

You need a Mac or Linux computer, 3 GB of free space,
[uv](https://docs.astral.sh/uv/getting-started/installation/), and
[Claude Code](https://claude.com/claude-code), signed in. Then run:

```bash
uv tool install git+https://github.com/wadefuller/coaches-booth
```

```bash
coaches-booth
```

Your browser opens, and the page downloads the data the first time (about 400 MB).
To try it without installing:

```bash
uvx --from git+https://github.com/wadefuller/coaches-booth coaches-booth
```

### Use it inside Claude

This adds the NFL tools to Claude Code, and prints the setting for the Claude
desktop app:

```bash
coaches-booth connect
```

### Keep it current

Press **Get the latest games** on the page, or run `coaches-booth refresh`. It
takes under a minute. New data replaces the old only if it passes every check.

### Update or remove

```bash
uv tool upgrade coaches-booth
```

```bash
uv tool uninstall coaches-booth
```

The data stays in `~/Library/Application Support/coaches-booth` on a Mac or
`~/.local/share/coaches-booth` on Linux until you delete that folder.

## What the words mean

Unless you say otherwise, fantasy scoring is **half-PPR**, seasons are **regular
season**, "finished as the RB18" ranks by **total points**, and "18 points in 4
straight games" means **at least 18 in each**. Answers say which reading they used.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/how-it-works-dark.svg">
  <img src="docs/how-it-works-light.svg" alt="A question goes to Claude, which uses a ready-made tool or reads the SQL guide and writes a query. Both run against a local DuckDB warehouse, and Claude answers from the rows returned. The data is refreshed and checked every morning." width="880">
</picture>

On a test set of 64 questions with known answers, Claude got **64 right** (December
23, 2026). The same questions helped tune it, so expect a little less on new ones.
[Details](docs/HOW-IT-WORKS.md#evaluation).

## Working on it

```bash
git clone https://github.com/wadefuller/coaches-booth && cd coaches-booth
```

```bash
uv run coaches-booth
```

In a clone the data lives in `data/`. Run the tests with `uv run pytest`, and build
the live site with `uv run coaches-booth export-site`. To refresh every morning at
08:00 on a Mac:

```bash
mkdir -p data/logs && sed "s#__REPO__#$PWD#g" schedule/coaches-booth.refresh.plist > ~/Library/LaunchAgents/com.coaches-booth.refresh.plist && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.coaches-booth.refresh.plist
```

## Credits

Data from [nflverse](https://github.com/nflverse). Not affiliated with the NFL or
Anthropic. Code is [MIT licensed](LICENSE).
