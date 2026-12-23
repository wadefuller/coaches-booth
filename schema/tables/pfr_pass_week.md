# `pfr_pass_week`

- **Rows:** 5,424
- **Seasons:** 2018-2025
- **Grain:** one row per (game_id, pfr_id)
- **Source:** `nflreadpy.load_pfr_advstats(stat_type=pass,summary_level=week)`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `game_id` | VARCHAR | 0.0 | 2,227 | e.g. 2018_01_ATL_PHI, 2018_01_ATL_PHI, 2018_01_ATL_PHI |
| `pfr_game_id` | VARCHAR | 0.0 | 2,227 | e.g. 201809060phi, 201809060phi, 201809060phi |
| `season` | INTEGER | 0.0 | 8 | 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `game_type` | VARCHAR | 0.0 | 5 | CON, DIV, REG, SB, WC |
| `team` | VARCHAR | 0.0 | 33 | e.g. PHI, PHI, ATL |
| `opponent` | VARCHAR | 0.0 | 33 | e.g. ATL, ATL, PHI |
| `pfr_player_name` | VARCHAR | 0.0 | 315 | e.g. Nick Foles, Nelson Agholor, Matt Ryan |
| `pfr_player_id` | VARCHAR | 0.0 | 315 | e.g. FoleNi00, AghoNe00, RyanMa00 |
| `passing_drops` | DOUBLE | 0.0 | 10 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0 |
| `passing_drop_pct` | DOUBLE | 0.0 | 151 | range 0.0 .. 1.0 |
| `receiving_drop` | DOUBLE | 100.0 | 0 | range None .. None |
| `receiving_drop_pct` | DOUBLE | 100.0 | 0 | range None .. None |
| `passing_bad_throws` | DOUBLE | 0.0 | 20 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0 |
| `passing_bad_throw_pct` | DOUBLE | 0.0 | 282 | range 0.0 .. 1.0 |
| `times_sacked` | DOUBLE | 0.0 | 12 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0 |
| `times_blitzed` | DOUBLE | 0.0 | 36 | range 0.0 .. 39.0 |
| `times_hurried` | DOUBLE | 0.0 | 20 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 20.0 |
| `times_hit` | DOUBLE | 0.0 | 13 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0 |
| `times_pressured` | DOUBLE | 0.0 | 28 | range 0.0 .. 28.0 |
| `times_pressured_pct` | DOUBLE | 0.0 | 391 | range 0.0 .. 1.5 |
| `def_times_blitzed` | DOUBLE | 100.0 | 0 | range None .. None |
| `def_times_hurried` | DOUBLE | 100.0 | 0 | range None .. None |
| `def_times_hitqb` | DOUBLE | 100.0 | 0 | range None .. None |
