# `ngs_rushing`

- **Rows:** 6,059
- **Seasons:** 2016-2025
- **Grain:** one row per (season, week, player_gsis_id); week=0 is the season roll-up
- **Source:** `nflreadpy.load_nextgen_stats(stat_type=rushing)`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `season` | INTEGER | 0.0 | 10 | 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `season_type` | VARCHAR | 0.0 | 2 | POST, REG |
| `week` | INTEGER | 0.0 | 24 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 |
| `player_display_name` | VARCHAR | 0.0 | 308 | e.g. David Johnson, Latavius Murray, Jonathan Stewart |
| `player_position` | VARCHAR | 0.0 | 3 | FB, HB, RB |
| `team_abbr` | VARCHAR | 0.1 | 32 | e.g. ARI, LV, CAR |
| `efficiency` | DOUBLE | 0.0 | 6,049 | range 0.7434693877551022 .. 145.57999999999998 |
| `percent_attempts_gte_eight_defenders` | DOUBLE | 0.0 | 637 | range 0.0 .. 100.0 |
| `avg_time_to_los` | DOUBLE | 0.0 | 5,936 | range 1.8743076923076922 .. 4.041222222222222 |
| `rush_attempts` | INTEGER | 0.0 | 232 | range 10 .. 378 |
| `rush_yards` | INTEGER | 0.0 | 613 | range 1 .. 2027 |
| `avg_rush_yards` | DOUBLE | 0.0 | 1,701 | range 0.07692307692307693 .. 14.6 |
| `rush_touchdowns` | INTEGER | 0.0 | 19 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 |
| `player_gsis_id` | VARCHAR | 0.0 | 301 | e.g. 00-0032187, 00-0030513, 00-0026153 |
| `player_first_name` | VARCHAR | 0.0 | 253 | e.g. David, Latavius, Jonathan |
| `player_last_name` | VARCHAR | 0.0 | 236 | e.g. Johnson, Murray, Stewart |
| `player_jersey_number` | INTEGER | 0.0 | 46 | range 0 .. 88 |
| `player_short_name` | VARCHAR | 0.1 | 302 | e.g. D.Johnson, L.Murray, J.Stewart |
| `expected_rush_yards` | DOUBLE | 19.4 | 4,885 | range 13.181747931140292 .. 1623.9206287903678 |
| `rush_yards_over_expected` | DOUBLE | 19.4 | 4,885 | range -218.77376293862403 .. 561.8529275640208 |
| `rush_yards_over_expected_per_att` | DOUBLE | 19.4 | 4,885 | range -4.220497815280862 .. 10.34644589316994 |
| `rush_pct_over_expected` | DOUBLE | 19.4 | 519 | range 0.0 .. 0.8181818181818182 |
