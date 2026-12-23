# `ngs_receiving`

- **Rows:** 14,731
- **Seasons:** 2016-2025
- **Grain:** one row per (season, week, player_gsis_id); week=0 is the season roll-up
- **Source:** `nflreadpy.load_nextgen_stats(stat_type=receiving)`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `season` | INTEGER | 0.0 | 10 | 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `season_type` | VARCHAR | 0.0 | 2 | POST, REG |
| `week` | INTEGER | 0.0 | 24 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 |
| `player_display_name` | VARCHAR | 0.0 | 701 | e.g. Tyreek Hill, Richard Rodgers, Travis Benjamin |
| `player_position` | VARCHAR | 0.0 | 2 | TE, WR |
| `team_abbr` | VARCHAR | 0.1 | 32 | e.g. KC, GB, LAC |
| `avg_cushion` | DOUBLE | 0.0 | 11,421 | range 1.31 .. 14.4 |
| `avg_separation` | DOUBLE | 0.0 | 14,731 | range 0.5533486254935097 .. 8.686110755467503 |
| `avg_intended_air_yards` | DOUBLE | 0.0 | 13,926 | range -5.258333333333334 .. 38.74399999999999 |
| `percent_share_of_intended_air_yards` | DOUBLE | 0.0 | 14,731 | range -22.306278280542983 .. 149.14824211670899 |
| `receptions` | INTEGER | 0.0 | 128 | range 0 .. 149 |
| `targets` | INTEGER | 0.0 | 154 | range 5 .. 191 |
| `catch_percentage` | DOUBLE | 0.0 | 810 | range 0.0 .. 100.0 |
| `yards` | INTEGER | 0.3 | 932 | range -5 .. 1947 |
| `rec_touchdowns` | INTEGER | 0.0 | 19 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 |
| `avg_yac` | DOUBLE | 0.3 | 13,092 | range -2.6500000000000057 .. 43.19500000000001 |
| `avg_expected_yac` | DOUBLE | 0.4 | 14,673 | range -1.51048111916 .. 23.8703746796 |
| `avg_yac_above_expectation` | DOUBLE | 0.4 | 14,673 | range -17.280374679599998 .. 37.73713886570549 |
| `player_gsis_id` | VARCHAR | 0.0 | 676 | e.g. 00-0033040, 00-0031384, 00-0029269 |
| `player_first_name` | VARCHAR | 0.0 | 461 | e.g. Tyreek, Richard, Travis |
| `player_last_name` | VARCHAR | 0.0 | 516 | e.g. Hill, Rodgers, Benjamin |
| `player_jersey_number` | INTEGER | 0.0 | 38 | range 0 .. 89 |
| `player_short_name` | VARCHAR | 0.1 | 681 | e.g. T.Hill, C.Patterson, D.Jackson |
