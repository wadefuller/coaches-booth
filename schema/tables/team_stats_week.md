# `team_stats_week`

- **Rows:** 14,531
- **Seasons:** 1999-2025
- **Grain:** one row per (team, season, week, season_type)
- **Source:** `nflreadpy.load_team_stats(summary_level=week)`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `season` | INTEGER | 0.0 | 27 | range 1999 .. 2025 |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `team` | VARCHAR | 0.0 | 36 | e.g. ARI, ATL, BUF |
| `season_type` | VARCHAR | 0.0 | 2 | POST, REG |
| `game_id` | VARCHAR | 0.0 | 7,273 | e.g. 1999_01_ARI_PHI, 1999_01_MIN_ATL, 1999_01_BUF_IND |
| `opponent_team` | VARCHAR | 0.0 | 32 | e.g. PHI, MIN, IND |
| `completions` | INTEGER | 0.0 | 50 | range 0 .. 50 |
| `attempts` | INTEGER | 0.0 | 71 | range 1 .. 87 |
| `passing_yards` | INTEGER | 0.0 | 472 | range -7 .. 673 |
| `passing_tds` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `passing_interceptions` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `sacks_suffered` | INTEGER | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `sack_yards_lost` | INTEGER | 0.0 | 79 | range -91 .. 0 |
| `sack_fumbles` | INTEGER | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `sack_fumbles_lost` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `passing_air_yards` | INTEGER | 0.0 | 623 | range -29 .. 795 |
| `passing_yards_after_catch` | INTEGER | 0.0 | 438 | range -38 .. 673 |
| `passing_first_downs` | INTEGER | 0.0 | 31 | range 0 .. 31 |
| `passing_epa` | DOUBLE | 1.5 | 14,310 | range -43.89020543268998 .. 41.58278359117685 |
| `passing_cpoe` | DOUBLE | 25.3 | 10,851 | range -45.80273189965416 .. 49.40307140350342 |
| `passing_2pt_conversions` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `passing_10` | INTEGER | 0.0 | 28 | range 0 .. 27 |
| `passing_16` | INTEGER | 0.0 | 16 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16 |
| `passing_20` | INTEGER | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `passing_40` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `carries` | INTEGER | 0.0 | 60 | range 2 .. 64 |
| `rushing_yards` | INTEGER | 0.0 | 332 | range -18 .. 407 |
| `rushing_tds` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `rushing_fumbles` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `rushing_fumbles_lost` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 5 |
| `rushing_first_downs` | INTEGER | 0.0 | 23 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `rushing_epa` | DOUBLE | 1.5 | 14,310 | range -28.19052938860841 .. 27.39087613564334 |
| `rushing_2pt_conversions` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `rushing_10` | INTEGER | 0.0 | 15 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14 |
| `rushing_12` | INTEGER | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `rushing_20` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `rushing_40` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `receptions` | INTEGER | 0.0 | 50 | range 0 .. 50 |
| `targets` | INTEGER | 0.0 | 70 | range 0 .. 86 |
| `receiving_yards` | INTEGER | 0.0 | 472 | range -7 .. 673 |
| `receiving_tds` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `receiving_fumbles` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `receiving_fumbles_lost` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `receiving_air_yards` | INTEGER | 0.0 | 623 | range -29 .. 795 |
| `receiving_yards_after_catch` | INTEGER | 0.0 | 274 | range -38 .. 312 |
| `receiving_first_downs` | INTEGER | 0.0 | 31 | range 0 .. 31 |
| `receiving_epa` | DOUBLE | 1.5 | 14,310 | range -30.217596042901278 .. 47.2688910413417 |
| `receiving_2pt_conversions` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `receiving_10` | INTEGER | 0.0 | 28 | range 0 .. 27 |
| `receiving_16` | INTEGER | 0.0 | 16 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16 |
| `receiving_20` | INTEGER | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `receiving_40` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `special_teams_tds` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `def_tackles_solo` | INTEGER | 0.0 | 74 | range 0 .. 121 |
| `def_tackles_with_assist` | INTEGER | 0.0 | 42 | range 0 .. 41 |
| `def_tackle_assists` | INTEGER | 0.0 | 59 | range 0 .. 60 |
| `def_tackles_for_loss` | INTEGER | 0.0 | 17 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 |
| `def_tackles_for_loss_yards` | INTEGER | 0.0 | 76 | range 0 .. 85 |
| `def_fumbles_forced` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `def_sacks` | DOUBLE | 0.0 | 13 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0 |
| `def_sack_yards` | DOUBLE | 0.0 | 79 | range 0.0 .. 91.0 |
| `def_qb_hits` | INTEGER | 0.0 | 21 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20 |
| `def_interceptions` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `def_interception_yards` | INTEGER | 0.0 | 170 | range -59 .. 186 |
| `def_pass_defended` | INTEGER | 0.0 | 21 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20 |
| `def_tds` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `def_fumbles` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `def_safeties` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `misc_yards` | INTEGER | 0.0 | 86 | range -8 .. 109 |
| `fumble_recovery_own` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `fumble_recovery_yards_own` | INTEGER | 0.0 | 77 | range -51 .. 64 |
| `fumble_recovery_opp` | INTEGER | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `fumble_recovery_yards_opp` | INTEGER | 0.0 | 115 | range -91 .. 169 |
| `fumble_recovery_tds` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `penalties` | INTEGER | 0.0 | 24 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 |
| `penalty_yards` | INTEGER | 0.0 | 170 | range 0 .. 212 |
| `timeouts` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `fumbles_forced_by_opp` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `fumbles_not_forced` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `fumbles_out_of_bounds` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `fumbles_total` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `fumbles_lost_total` | INTEGER | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `punt_returns` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `punt_return_yards` | INTEGER | 0.0 | 172 | range -16 .. 199 |
| `kickoff_returns` | INTEGER | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `kickoff_return_yards` | INTEGER | 0.0 | 270 | range -2 .. 299 |
| `fg_made` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `fg_att` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `fg_missed` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `fg_blocked` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `fg_long` | INTEGER | 19.3 | 51 | range 18 .. 68 |
| `fg_pct` | DOUBLE | 13.2 | 16 | 0.0, 0.2, 0.25, 0.3333333333333333, 0.4, 0.5, 0.5714285714285714, 0.6, 0.6666666666666666, 0.7142857142857143, 0.75, 0.8, 0.8333333333333334, 0.8571428571428571 |
| `fg_made_0_19` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `fg_made_20_29` | INTEGER | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `fg_made_30_39` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `fg_made_40_49` | INTEGER | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `fg_made_50_59` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `fg_made_60_` | INTEGER | 0.0 | 2 | 0, 1 |
| `fg_missed_0_19` | INTEGER | 0.0 | 1 | 0 |
| `fg_missed_20_29` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `fg_missed_30_39` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `fg_missed_40_49` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `fg_missed_50_59` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `fg_missed_60_` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `fg_made_list` | VARCHAR | 19.3 | 4,372 | e.g. 31;25;32;31, 36;29, 52 |
| `fg_missed_list` | VARCHAR | 74.8 | 430 | e.g. 35;39, 53, 41 |
| `fg_blocked_list` | VARCHAR | 96.1 | 65 | e.g. 44, 45, 26 |
| `fg_made_distance` | INTEGER | 0.0 | 229 | range 0 .. 274 |
| `fg_missed_distance` | INTEGER | 0.0 | 129 | range 0 .. 210 |
| `fg_blocked_distance` | INTEGER | 0.0 | 64 | range 0 .. 133 |
| `pat_made` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `pat_att` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `pat_missed` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `pat_blocked` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `pat_pct` | DOUBLE | 9.7 | 14 | 0.0, 0.2, 0.25, 0.3333333333333333, 0.4, 0.5, 0.6, 0.6666666666666666, 0.7142857142857143, 0.75, 0.8, 0.8333333333333334, 0.8571428571428571, 1.0 |
| `gwfg_made` | INTEGER | 0.0 | 2 | 0, 1 |
| `gwfg_att` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `gwfg_missed` | INTEGER | 0.0 | 2 | 0, 1 |
| `gwfg_blocked` | INTEGER | 0.0 | 2 | 0, 1 |
| `gwfg_distance` | INTEGER | 0.0 | 52 | range 0 .. 68 |
| `pt_att` | INTEGER | 0.0 | 16 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 |
| `pt_blocked` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `pt_long` | INTEGER | 0.9 | 68 | range 13 .. 90 |
| `pt_yards` | INTEGER | 0.0 | 490 | range 0 .. 686 |
| `pt_inside_20` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `pt_out_of_bounds` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `pt_downed` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `pt_touchback` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `pt_fair_caught` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `pt_returned` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `pt_return_yards` | INTEGER | 0.0 | 172 | range -16 .. 199 |
| `pt_return_tds` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `pt_net_yards` | INTEGER | 0.0 | 462 | range -46 .. 606 |
