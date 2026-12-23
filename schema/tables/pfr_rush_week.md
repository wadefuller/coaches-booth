# `pfr_rush_week`

- **Rows:** 18,461
- **Seasons:** 2018-2025
- **Grain:** one row per (game_id, pfr_id)
- **Source:** `nflreadpy.load_pfr_advstats(stat_type=rush,summary_level=week)`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `game_id` | VARCHAR | 0.0 | 2,227 | e.g. 2018_01_ATL_PHI, 2018_01_ATL_PHI, 2018_01_ATL_PHI |
| `pfr_game_id` | VARCHAR | 0.0 | 2,227 | e.g. 201809060phi, 201809060phi, 201809060phi |
| `season` | INTEGER | 0.0 | 8 | 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `game_type` | VARCHAR | 0.0 | 5 | CON, DIV, REG, SB, WC |
| `team` | VARCHAR | 0.0 | 33 | e.g. PHI, PHI, PHI |
| `opponent` | VARCHAR | 0.0 | 33 | e.g. ATL, ATL, ATL |
| `pfr_player_name` | VARCHAR | 0.0 | 1,028 | e.g. Jay Ajayi, Corey Clement, Darren Sproles |
| `pfr_player_id` | VARCHAR | 0.0 | 1,024 | e.g. AjayJa00, ClemCo00, SproDa00 |
| `carries` | DOUBLE | 0.0 | 38 | range 0.0 .. 37.0 |
| `rushing_yards_before_contact` | DOUBLE | 0.0 | 168 | range -34.0 .. 191.0 |
| `rushing_yards_before_contact_avg` | DOUBLE | 0.0 | 225 | range -34.0 .. 71.0 |
| `rushing_yards_after_contact` | DOUBLE | 0.0 | 124 | range -4.0 .. 127.0 |
| `rushing_yards_after_contact_avg` | DOUBLE | 0.0 | 142 | range -2.0 .. 57.0 |
| `rushing_broken_tackles` | DOUBLE | 0.0 | 13 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0 |
| `receiving_broken_tackles` | DOUBLE | 100.0 | 0 | range None .. None |
