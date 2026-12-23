# `team_season_stats`

- **Rows:** 1,198
- **Seasons:** 1999-2025
- **Grain:** derived view -- see views.py

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `team` | VARCHAR | 0.1 | 36 | e.g. TEN, MIA, JAX |
| `season` | INTEGER | 0.0 | 27 | range 1999 .. 2025 |
| `season_type` | VARCHAR | 0.0 | 2 | POST, REG |
| `games` | BIGINT | 0.0 | 8 | 1, 2, 3, 4, 8, 15, 16, 17 |
| `wins` | BIGINT | 0.1 | 17 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 |
| `losses` | BIGINT | 0.1 | 17 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 |
| `ties` | BIGINT | 0.1 | 2 | 0, 1 |
| `points_for` | HUGEINT | 0.1 | 387 | e.g. 392, 27, 76 |
| `points_against` | HUGEINT | 0.1 | 324 | e.g. 324, 79, 40 |
| `completions` | HUGEINT | 0.0 | 299 | e.g. 404, 326, 284 |
| `attempts` | HUGEINT | 0.0 | 352 | e.g. 684, 557, 475 |
| `passing_yards` | HUGEINT | 0.0 | 983 | e.g. 3622, 337, 503 |
| `passing_tds` | HUGEINT | 0.0 | 49 | e.g. 23, 2, 5 |
| `passing_interceptions` | HUGEINT | 0.0 | 32 | e.g. 16, 14, 19 |
| `sacks_suffered` | HUGEINT | 0.0 | 73 | e.g. 25, 6, 5 |
| `sack_yards_lost` | HUGEINT | 0.0 | 360 | e.g. -137, -36, -24 |
| `sack_fumbles` | HUGEINT | 0.0 | 17 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 |
| `sack_fumbles_lost` | HUGEINT | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `passing_air_yards` | HUGEINT | 0.0 | 891 | e.g. 287, 30, 31 |
| `passing_yards_after_catch` | HUGEINT | 0.0 | 935 | e.g. 3001, 3767, 2992 |
| `passing_first_downs` | HUGEINT | 0.0 | 202 | e.g. 167, 16, 22 |
| `passing_epa` | DOUBLE | 1.8 | 1,177 | range -187.4283778195968 .. 257.50396518622523 |
| `passing_cpoe` | DOUBLE | 25.5 | 892 | range -24.915062056647407 .. 20.169017244787778 |
| `passing_2pt_conversions` | HUGEINT | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 8 |
| `passing_10` | HUGEINT | 0.0 | 170 | e.g. 146, 15, 19 |
| `passing_16` | HUGEINT | 0.0 | 110 | e.g. 76, 8, 10 |
| `passing_20` | HUGEINT | 0.0 | 79 | e.g. 39, 52, 35 |
| `passing_40` | HUGEINT | 0.0 | 21 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21 |
| `carries` | HUGEINT | 0.0 | 320 | e.g. 459, 56, 69 |
| `rushing_yards` | HUGEINT | 0.0 | 857 | e.g. 1811, 131, 401 |
| `rushing_tds` | HUGEINT | 0.0 | 32 | e.g. 19, 1, 4 |
| `rushing_fumbles` | HUGEINT | 0.0 | 21 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21 |
| `rushing_fumbles_lost` | HUGEINT | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `rushing_first_downs` | HUGEINT | 0.0 | 144 | e.g. 109, 7, 15 |
| `rushing_epa` | DOUBLE | 1.8 | 1,177 | range -108.03529003849879 .. 68.92409544312156 |
| `rushing_2pt_conversions` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `rushing_10` | HUGEINT | 0.0 | 86 | e.g. 53, 3, 10 |
| `rushing_12` | HUGEINT | 0.0 | 66 | e.g. 33, 2, 8 |
| `rushing_20` | HUGEINT | 0.0 | 30 | e.g. 2, 10, 20 |
| `rushing_40` | HUGEINT | 0.0 | 10 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 |
| `receptions` | HUGEINT | 0.0 | 299 | e.g. 304, 33, 31 |
| `targets` | HUGEINT | 0.0 | 327 | e.g. 673, 542, 464 |
| `receiving_yards` | HUGEINT | 0.0 | 981 | e.g. 3622, 337, 503 |
| `receiving_tds` | HUGEINT | 0.0 | 49 | e.g. 25, 22, 28 |
| `receiving_fumbles` | HUGEINT | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14 |
| `receiving_fumbles_lost` | HUGEINT | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `receiving_air_yards` | HUGEINT | 0.0 | 891 | e.g. 287, 30, 31 |
| `receiving_yards_after_catch` | HUGEINT | 0.0 | 680 | e.g. 32, 0, 4 |
| `receiving_first_downs` | HUGEINT | 0.0 | 202 | e.g. 167, 16, 22 |
| `receiving_epa` | DOUBLE | 1.8 | 1,177 | range -85.18928602623049 .. 446.77563810648223 |
| `receiving_2pt_conversions` | HUGEINT | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 8 |
| `receiving_10` | HUGEINT | 0.0 | 170 | e.g. 146, 15, 19 |
| `receiving_16` | HUGEINT | 0.0 | 109 | e.g. 62, 90, 55 |
| `receiving_20` | HUGEINT | 0.0 | 79 | e.g. 53, 54, 42 |
| `receiving_40` | HUGEINT | 0.0 | 21 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21 |
| `special_teams_tds` | HUGEINT | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `def_tackles_solo` | HUGEINT | 0.0 | 351 | e.g. 639, 91, 80 |
| `def_tackles_with_assist` | HUGEINT | 0.0 | 243 | e.g. 111, 12, 6 |
| `def_tackle_assists` | HUGEINT | 0.0 | 415 | e.g. 213, 16, 26 |
| `def_tackles_for_loss` | HUGEINT | 0.0 | 91 | e.g. 69, 14, 8 |
| `def_tackles_for_loss_yards` | HUGEINT | 0.0 | 300 | e.g. 268, 60, 24 |
| `def_fumbles_forced` | HUGEINT | 0.0 | 32 | e.g. 27, 1, 7 |
| `def_sacks` | DOUBLE | 0.0 | 65 | range 0.0 .. 69.0 |
| `def_sack_yards` | DOUBLE | 0.0 | 335 | range 0.0 .. 480.0 |
| `def_qb_hits` | HUGEINT | 0.0 | 132 | e.g. 21, 42, 25 |
| `def_interceptions` | HUGEINT | 0.0 | 33 | e.g. 24, 20, 25 |
| `def_interception_yards` | HUGEINT | 0.0 | 391 | e.g. 257, 37, 6 |
| `def_pass_defended` | HUGEINT | 0.0 | 109 | e.g. 68, 88, 92 |
| `def_tds` | HUGEINT | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `def_fumbles` | HUGEINT | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12 |
| `def_safeties` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `misc_yards` | HUGEINT | 0.0 | 93 | e.g. 0, 0, 0 |
| `fumble_recovery_own` | HUGEINT | 0.0 | 24 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24 |
| `fumble_recovery_yards_own` | HUGEINT | 0.0 | 95 | e.g. -24, -9, 3 |
| `fumble_recovery_opp` | HUGEINT | 0.0 | 26 | e.g. 24, 1, 8 |
| `fumble_recovery_yards_opp` | HUGEINT | 0.0 | 163 | e.g. 54, 104, 83 |
| `fumble_recovery_tds` | HUGEINT | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 7 |
| `penalties` | HUGEINT | 0.0 | 118 | e.g. 114, 15, 16 |
| `penalty_yards` | HUGEINT | 0.0 | 567 | e.g. 1069, 154, 152 |
| `timeouts` | HUGEINT | 0.0 | 70 | e.g. 51, 3, 4 |
| `fumbles_forced_by_opp` | HUGEINT | 0.0 | 29 | e.g. 11, 3, 5 |
| `fumbles_not_forced` | HUGEINT | 0.0 | 23 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23 |
| `fumbles_out_of_bounds` | HUGEINT | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `fumbles_total` | HUGEINT | 0.0 | 42 | e.g. 17, 6, 6 |
| `fumbles_lost_total` | HUGEINT | 0.0 | 24 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 26 |
| `punt_returns` | HUGEINT | 0.0 | 59 | e.g. 40, 9, 8 |
| `punt_return_yards` | HUGEINT | 0.0 | 465 | e.g. 358, 133, 50 |
| `kickoff_returns` | HUGEINT | 0.0 | 90 | e.g. 67, 61, 69 |
| `kickoff_return_yards` | HUGEINT | 0.0 | 836 | e.g. 1042, 294, 104 |
| `fg_made` | HUGEINT | 0.0 | 45 | e.g. 21, 2, 2 |
| `fg_att` | HUGEINT | 0.0 | 49 | e.g. 25, 2, 3 |
| `fg_missed` | HUGEINT | 0.0 | 15 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15 |
| `fg_blocked` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `fg_long` | HUGEINT | 3.5 | 449 | e.g. 394, 492, 492 |
| `fg_pct` | DOUBLE | 2.3 | 343 | range 0.0 .. 16.166666666666668 |
| `fg_made_0_19` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `fg_made_20_29` | HUGEINT | 0.0 | 19 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 |
| `fg_made_30_39` | HUGEINT | 0.0 | 19 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19 |
| `fg_made_40_49` | HUGEINT | 0.0 | 19 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 |
| `fg_made_50_59` | HUGEINT | 0.0 | 14 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| `fg_made_60_` | HUGEINT | 0.0 | 4 | 0, 1, 2, 3 |
| `fg_missed_0_19` | HUGEINT | 0.0 | 1 | 0 |
| `fg_missed_20_29` | HUGEINT | 0.0 | 4 | 0, 1, 2, 3 |
| `fg_missed_30_39` | HUGEINT | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `fg_missed_40_49` | HUGEINT | 0.0 | 10 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 |
| `fg_missed_50_59` | HUGEINT | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `fg_missed_60_` | HUGEINT | 0.0 | 3 | 0, 1, 2 |
| `fg_made_distance` | HUGEINT | 0.0 | 694 | e.g. 634, 1018, 786 |
| `fg_missed_distance` | HUGEINT | 0.0 | 357 | e.g. 256, 578, 150 |
| `fg_blocked_distance` | HUGEINT | 0.0 | 110 | e.g. 0, 0, 72 |
| `pat_made` | HUGEINT | 0.0 | 70 | e.g. 43, 3, 10 |
| `pat_att` | HUGEINT | 0.0 | 71 | e.g. 43, 3, 10 |
| `pat_missed` | HUGEINT | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `pat_blocked` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 5 |
| `pat_pct` | DOUBLE | 2.8 | 163 | range 0.0 .. 17.0 |
| `gwfg_made` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `gwfg_att` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `gwfg_missed` | HUGEINT | 0.0 | 3 | 0, 1, 2 |
| `gwfg_blocked` | HUGEINT | 0.0 | 3 | 0, 1, 2 |
| `gwfg_distance` | HUGEINT | 0.0 | 114 | e.g. 33, 0, 0 |
| `pt_att` | HUGEINT | 0.0 | 98 | e.g. 90, 16, 8 |
| `pt_blocked` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `pt_long` | HUGEINT | 0.3 | 382 | e.g. 865, 115, 97 |
| `pt_yards` | HUGEINT | 0.0 | 991 | e.g. 3824, 686, 331 |
| `pt_inside_20` | HUGEINT | 0.0 | 46 | e.g. 20, 27, 24 |
| `pt_out_of_bounds` | HUGEINT | 0.0 | 23 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23 |
| `pt_downed` | HUGEINT | 0.0 | 25 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 30 |
| `pt_touchback` | HUGEINT | 0.0 | 19 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19 |
| `pt_fair_caught` | HUGEINT | 0.0 | 39 | e.g. 22, 2, 0 |
| `pt_returned` | HUGEINT | 0.0 | 67 | e.g. 45, 8, 5 |
| `pt_return_yards` | HUGEINT | 0.0 | 473 | e.g. 266, 402, 279 |
| `pt_return_tds` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `pt_net_yards` | HUGEINT | 0.0 | 936 | e.g. 3429, 618, 227 |
