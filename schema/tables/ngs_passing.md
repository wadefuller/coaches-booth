# `ngs_passing`

- **Rows:** 5,933
- **Seasons:** 2016-2025
- **Grain:** one row per (season, week, player_gsis_id); week=0 is the season roll-up
- **Source:** `nflreadpy.load_nextgen_stats(stat_type=passing)`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `season` | INTEGER | 0.0 | 10 | 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `season_type` | VARCHAR | 0.0 | 2 | POST, REG |
| `week` | INTEGER | 0.0 | 24 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 |
| `player_display_name` | VARCHAR | 0.0 | 170 | e.g. Drew Brees, Joe Flacco, Russell Wilson |
| `player_position` | VARCHAR | 0.0 | 1 | QB |
| `team_abbr` | VARCHAR | 0.1 | 32 | e.g. NO, BAL, SEA |
| `avg_time_to_throw` | DOUBLE | 0.0 | 5,920 | range 1.8314375000000003 .. 4.242111111111111 |
| `avg_completed_air_yards` | DOUBLE | 0.0 | 5,884 | range -2.836 .. 18.251666666666665 |
| `avg_intended_air_yards` | DOUBLE | 0.0 | 5,910 | range 0.0974999999999997 .. 19.33777777777778 |
| `avg_air_yards_differential` | DOUBLE | 0.0 | 5,933 | range -10.03166666666667 .. 3.2281720430107512 |
| `aggressiveness` | DOUBLE | 0.0 | 677 | range 0.0 .. 48.38709677419355 |
| `max_completed_air_distance` | DOUBLE | 0.0 | 5,531 | range 16.43657202703775 .. 67.58298380509697 |
| `avg_air_yards_to_sticks` | DOUBLE | 0.0 | 5,925 | range -9.456666666666665 .. 8.563157894736841 |
| `attempts` | INTEGER | 0.0 | 329 | range 15 .. 733 |
| `pass_yards` | INTEGER | 0.0 | 814 | range 24 .. 5316 |
| `pass_touchdowns` | INTEGER | 0.0 | 46 | range 0 .. 50 |
| `interceptions` | INTEGER | 0.0 | 23 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 30 |
| `passer_rating` | DOUBLE | 0.0 | 4,961 | range 0.0 .. 158.33333333333331 |
| `completions` | INTEGER | 0.0 | 288 | range 4 .. 490 |
| `completion_percentage` | DOUBLE | 0.0 | 786 | range 23.809523809523807 .. 100.0 |
| `expected_completion_percentage` | DOUBLE | 0.0 | 5,931 | range 37.54689452859263 .. 83.31957265086795 |
| `completion_percentage_above_expectation` | DOUBLE | 0.0 | 5,931 | range -40.331045644623885 .. 31.381315869443547 |
| `avg_air_distance` | DOUBLE | 0.0 | 5,932 | range 13.823585922781957 .. 30.988540249977625 |
| `max_air_distance` | DOUBLE | 0.0 | 5,533 | range 23.449488267337514 .. 72.39160517629098 |
| `player_gsis_id` | VARCHAR | 0.0 | 167 | e.g. 00-0020531, 00-0026158, 00-0029263 |
| `player_first_name` | VARCHAR | 0.0 | 137 | e.g. Drew, Joe, Russell |
| `player_last_name` | VARCHAR | 0.0 | 159 | e.g. Brees, Flacco, Wilson |
| `player_jersey_number` | INTEGER | 0.0 | 19 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19 |
| `player_short_name` | VARCHAR | 0.1 | 172 | e.g. D.Brees, J.Flacco, R.Wilson |
