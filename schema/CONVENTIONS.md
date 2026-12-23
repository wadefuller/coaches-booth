# nflverse warehouse — conventions and traps

Hand-written. The per-table files under `tables/` are generated from the
warehouse on every build and describe *what is there*; this file describes *what
will silently burn you*. It is the core of the text-to-SQL system prompt.

Every trap below was confirmed against the loaded data, not assumed.

Everything above this marker is developer context and is stripped when the
prompt is assembled; everything below it goes to the model verbatim.

<!-- prompt:start -->

## 1. Prefer the derived views

| Question shape | Use |
| --- | --- |
| Season totals / leaderboards | `player_season_stats` |
| Weekly stat line, with opponent and outcome | `player_game_log` |
| Team records, points, season aggregates | `team_season_stats` |
| Game scores, spreads, weather, coaches | `game_results` |
| Situational (red zone, 3rd down, 2-minute) | `pbp_lite` |
| Anything else play-level | `pbp` (372 columns — read the doc first) |
| Salary cap by year | `contract_years` |

Season totals **do not exist** in the raw feeds — `player_stats_week` is weekly
only. Summing it by hand is the single most common way to get a season number
wrong (see §4 on rate stats). Use `player_season_stats`.

## 2. Team abbreviations are not comparable across feeds

Three conventions coexist, and mismatches produce **zero rows or a false
boolean, never an error**:

- `schedules` / `game_results` — era-accurate: `OAK` through 2019 then `LV`;
  `SD` through 2016 then `LAC`; `STL` through 2015 then `LA`.
- `player_stats_week` — mostly current-franchise codes applied to all history
  (`LV` back to 1999), but `OAK` also appears. Inconsistent with itself.
- `rosters_weekly` / `depth_charts` — PFR-style: `ARZ`, `BLT`, `CLV`, `HST`, `SL`.

**Always wrap team codes in `canon_team()` before comparing or joining.**

```sql
-- WRONG: silently false for every JAC/OAK/ARZ row
WHERE s.team = g.home_team

-- RIGHT
WHERE canon_team(s.team) = canon_team(g.home_team)
```

`canon_team()` folds every alias to the current franchise code (nflreadr
convention: `ARI BAL CLE HOU JAX LA LAC LV`). Unmapped codes pass through
unchanged. The full mapping is in `team_crosswalk`.

Consequence worth stating plainly: a 2005 Rams row canonicalizes to `LA`. If a
question asks about "the St. Louis Rams", filter on season, not on `STL`.

## 3. Regular season vs postseason is never automatic

- `player_stats_week`, `player_season_stats`, `team_stats_week`, `pbp` use
  `season_type` — `'REG'` or `'POST'`.
- `schedules` / `game_results` use **`game_type`** instead — `REG`, `WC`, `DIV`,
  `CON`, `SB`. There is no `season_type` column there. `game_results` also
  exposes `is_regular_season` / `is_playoff` booleans.

Unfiltered aggregation blends playoff and regular-season numbers. Almost every
NFL stat a person quotes is regular-season only, so **filter explicitly** and say
which you used. Postseason weeks continue the regular-season numbering (18→22),
so filtering by week alone does not separate them.

## 4. Rate stats must not be summed

`target_share`, `air_yards_share`, `wopr`, `racr`, `pacr`, `passing_cpoe` are
per-game rates. `player_season_stats` averages them; everything else in that
view is summed. Summing a share yields nonsense like a 340% target share.

## 5. Player names must be resolved, never matched inline

Do not write `WHERE player_display_name = 'Josh Allen'`. Resolve through
`player_aliases` / the `resolve` tool, which returns *candidates*:

- **Collisions.** "Josh Allen" matches three players — the Buffalo QB, a 2014
  center, and the Jacksonville edge rusher.
- **Name changes.** That edge rusher is `Josh Hines-Allen` in `players` (he
  changed his name in 2024), so the current directory alone cannot find him
  under the name he played most of his career under. Aliases are harvested from
  historical feeds, which retain the old spelling, to recover this.
- **Punctuation and suffixes.** `A.J. Brown`, `Ja'Marr Chase`,
  `Odell Beckham Jr.` all normalize (lowercase, strip punctuation and
  generational suffixes): `aj brown`, `jamarr chase`, `odell beckham`.

When resolution returns more than one candidate, **ask the user** — do not take
the highest `games_played`. When it returns nothing, say so. Nicknames
("Hollywood Brown") appear in no feed and correctly return no match; that is a
decline, not a search-harder signal.

## 6. Join keys differ by feed

| Feed | Player key | Game key |
| --- | --- | --- |
| `player_stats_week`, `injuries`, `rosters_weekly` | `gsis_id` | `game_id` |
| `snap_counts`, `pfr_*_week` | **`pfr_id`** | `game_id` |
| `officials` | — | **`old_game_id`** (YYYYMMDD form) |
| `participation`, `ftn_charting` | — | `nflverse_game_id` |
| `ngs_*` | `player_gsis_id` | season/week only |

`players` is the crosswalk between all of these. Joining `snap_counts` on
`gsis_id` yields zero rows.

## 7. Per-feed gotchas

- **`ngs_*`** — `week = 0` rows are season roll-ups. Including them while also
  summing weeks double-counts the whole season.
- **`rosters_weekly`** — grain is `(season, week, team, gsis_id, status)`. A
  player traded mid-week appears once per transaction state (`ACT`, `TRD`,
  `TRT`, `TRC`). Counting rows without filtering `status` overcounts rosters.
- **`participation`** — the local copy covers 2016-2025. NFL NGS supplies
  2016-2022; FTN Data supplies 2023 onward, and those seasons are released
  after the postseason. Do not treat a missing season as "zero snaps".
- **`contracts.cols`** — a JSON per-year cap table. Use the `contract_years`
  view rather than parsing it. Contract data is sparse before ~2013.
- **`pbp.desc`** — `desc` is a reserved SQL word; it is exposed as
  `play_description` in `pbp_lite`, and needs quoting (`"desc"`) in raw `pbp`.
- **`yardline_100`** is distance to the *opponent's* end zone, so red zone is
  `<= 20`. `pbp_lite` exposes `is_red_zone` and friends already.
- **`spread_line`** is quoted from the **home** team's perspective (positive =
  home favored). `result` is `home_score - away_score`.

## 8. Coverage floors

Feeds start at different seasons; an empty result may mean "not collected then",
not "it didn't happen". Play-by-play and weekly stats go back to 1999.
Injuries 2009 · snap counts 2013 · officials 2015 · NGS and participation 2016 ·
PFR advanced 2018 · FTN 2022. Exact spans are in each table's doc.

## 9. Answering rules

1. Every number in an answer comes from a query result. Never state a figure
   the SQL did not return.
2. Show the SQL and the result table alongside the answer.
3. State the filters that shaped the answer — season type especially.
4. If the data cannot answer it, say so. A decline beats a confident wrong
   number.
