# `pfr_rec_week`

- **Rows:** 35,724
- **Seasons:** 2018-2025
- **Grain:** one row per (game_id, pfr_id)
- **Source:** `nflreadpy.load_pfr_advstats(stat_type=rec,summary_level=week)`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `game_id` | VARCHAR | 0.0 | 2,227 | e.g. 2018_01_ATL_PHI, 2018_01_ATL_PHI, 2018_01_ATL_PHI |
| `pfr_game_id` | VARCHAR | 0.0 | 2,227 | e.g. 201809060phi, 201809060phi, 201809060phi |
| `season` | INTEGER | 0.0 | 8 | 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `game_type` | VARCHAR | 0.0 | 5 | CON, DIV, REG, SB, WC |
| `team` | VARCHAR | 0.0 | 33 | e.g. PHI, PHI, PHI |
| `opponent` | VARCHAR | 0.0 | 33 | e.g. ATL, ATL, ATL |
| `pfr_player_name` | VARCHAR | 0.0 | 1,396 | e.g. Nelson Agholor, Zach Ertz, Darren Sproles |
| `pfr_player_id` | VARCHAR | 0.0 | 1,389 | e.g. AghoNe00, ErtzZa00, SproDa00 |
| `rushing_broken_tackles` | DOUBLE | 100.0 | 0 | range None .. None |
| `receiving_broken_tackles` | DOUBLE | 0.0 | 9 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 11.0 |
| `passing_drops` | DOUBLE | 100.0 | 0 | range None .. None |
| `passing_drop_pct` | DOUBLE | 100.0 | 0 | range None .. None |
| `receiving_drop` | DOUBLE | 0.0 | 7 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0 |
| `receiving_drop_pct` | DOUBLE | 0.0 | 45 | range 0.0 .. 1.0 |
| `receiving_int` | DOUBLE | 0.0 | 5 | 0.0, 1.0, 2.0, 3.0, 4.0 |
| `receiving_rat` | DOUBLE | 0.0 | 1,248 | range 0.0 .. 158.3 |
