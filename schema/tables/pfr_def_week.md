# `pfr_def_week`

- **Rows:** 62,345
- **Seasons:** 2018-2025
- **Grain:** one row per (game_id, pfr_id)
- **Source:** `nflreadpy.load_pfr_advstats(stat_type=def,summary_level=week)`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `game_id` | VARCHAR | 0.0 | 2,227 | e.g. 2018_01_ATL_PHI, 2018_01_ATL_PHI, 2018_01_ATL_PHI |
| `pfr_game_id` | VARCHAR | 0.0 | 2,227 | e.g. 201809060phi, 201809060phi, 201809060phi |
| `season` | INTEGER | 0.0 | 8 | 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `game_type` | VARCHAR | 0.0 | 5 | CON, DIV, REG, SB, WC |
| `team` | VARCHAR | 0.0 | 33 | e.g. PHI, PHI, PHI |
| `opponent` | VARCHAR | 0.0 | 33 | e.g. ATL, ATL, ATL |
| `pfr_player_name` | VARCHAR | 0.0 | 2,317 | e.g. Ronald Darby, Jalen Mills, Corey Graham |
| `pfr_player_id` | VARCHAR | 0.0 | 2,320 | e.g. DarbRo00, MillJa02, GrahCo99 |
| `def_ints` | DOUBLE | 0.0 | 4 | 0.0, 1.0, 2.0, 3.0 |
| `def_targets` | DOUBLE | 0.0 | 20 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0 |
| `def_completions_allowed` | DOUBLE | 0.0 | 16 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 17.0 |
| `def_completion_pct` | DOUBLE | 32.7 | 75 | range 0.0 .. 1.2 |
| `def_yards_allowed` | DOUBLE | 39.5 | 199 | range -13.0 .. 227.0 |
| `def_yards_allowed_per_cmp` | DOUBLE | 39.8 | 393 | range -13.0 .. 110.0 |
| `def_yards_allowed_per_tgt` | DOUBLE | 32.7 | 371 | range -13.0 .. 86.0 |
| `def_receiving_td_allowed` | DOUBLE | 39.5 | 4 | 0.0, 1.0, 2.0, 3.0 |
| `def_passer_rating_allowed` | DOUBLE | 32.7 | 1,146 | range 0.0 .. 158.3 |
| `def_adot` | DOUBLE | 32.8 | 403 | range -54.0 .. 60.0 |
| `def_air_yards_completed` | DOUBLE | 39.5 | 168 | range -31.0 .. 172.0 |
| `def_yards_after_catch` | DOUBLE | 39.5 | 127 | range -10.0 .. 153.0 |
| `def_times_blitzed` | DOUBLE | 0.0 | 33 | range 0.0 .. 35.0 |
| `def_times_hurried` | DOUBLE | 0.0 | 10 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0 |
| `def_times_hitqb` | DOUBLE | 0.0 | 7 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0 |
| `def_sacks` | DOUBLE | 0.0 | 12 | 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0 |
| `def_pressures` | DOUBLE | 0.0 | 11 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0 |
| `def_tackles_combined` | DOUBLE | 0.0 | 22 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0 |
| `def_missed_tackles` | DOUBLE | 0.0 | 8 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0 |
| `def_missed_tackle_pct` | DOUBLE | 5.0 | 62 | range 0.0 .. 1.0 |
