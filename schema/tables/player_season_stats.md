# `player_season_stats`

- **Rows:** 61,588
- **Seasons:** 1999-2025
- **Grain:** derived view -- see views.py

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `player_id` | VARCHAR | 0.1 | 11,372 | e.g. 00-0025580, 00-0025825, 00-0027869 |
| `player_display_name` | VARCHAR | 0.1 | 11,135 | e.g. Kris Brown, Phillip Daniels, Jason Fisk |
| `position` | VARCHAR | 0.1 | 25 | C, CB, DB, DE, DL, DT, FB, FS, G, ILB, K, LB, LS, MLB, NT, OL, OLB, OT, P, QB, RB, S, SAF, TE, WR |
| `position_group` | VARCHAR | 0.1 | 9 | DB, DL, LB, OL, QB, RB, SPEC, TE, WR |
| `season` | INTEGER | 0.0 | 27 | range 1999 .. 2025 |
| `season_type` | VARCHAR | 0.0 | 2 | POST, REG |
| `games` | BIGINT | 0.0 | 18 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 |
| `teams` | VARCHAR[] | 0.0 | 870 | e.g. ['TB'], ['SEA'], ['OAK'] |
| `completions` | HUGEINT | 0.0 | 416 | e.g. 0, 0, 0 |
| `attempts` | HUGEINT | 0.0 | 594 | e.g. 0, 1, 0 |
| `passing_yards` | HUGEINT | 0.0 | 1,568 | e.g. 0, 0, 0 |
| `passing_tds` | HUGEINT | 0.0 | 49 | e.g. 0, 0, 0 |
| `passing_interceptions` | HUGEINT | 0.0 | 30 | e.g. 0, 0, 0 |
| `sacks_suffered` | HUGEINT | 0.0 | 63 | e.g. 0, 0, 0 |
| `sack_yards_lost` | HUGEINT | 0.0 | 346 | e.g. 0, 0, 0 |
| `sack_fumbles` | HUGEINT | 0.0 | 15 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14 |
| `sack_fumbles_lost` | HUGEINT | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `passing_air_yards` | HUGEINT | 0.0 | 1,373 | e.g. 0, 0, 0 |
| `passing_yards_after_catch` | HUGEINT | 0.0 | 1,313 | e.g. 0, 0, 0 |
| `passing_first_downs` | HUGEINT | 0.0 | 257 | e.g. 0, 0, 0 |
| `passing_epa` | DOUBLE | 94.6 | 3,257 | range -159.27344187473716 .. 262.2390975704832 |
| `passing_cpoe` | DOUBLE | 96.3 | 2,265 | range -89.39933776855469 .. 78.55167984962463 |
| `passing_2pt_conversions` | HUGEINT | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 8 |
| `pacr` | DOUBLE | 95.1 | 2,069 | range -0.04576976421636615 .. 71.66964285714286 |
| `passing_10` | HUGEINT | 0.0 | 213 | e.g. 0, 0, 0 |
| `passing_16` | HUGEINT | 0.0 | 114 | e.g. 0, 0, 0 |
| `passing_20` | HUGEINT | 0.0 | 76 | e.g. 0, 0, 0 |
| `passing_40` | HUGEINT | 0.0 | 20 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20 |
| `carries` | HUGEINT | 0.0 | 360 | e.g. 0, 0, 0 |
| `rushing_yards` | HUGEINT | 0.0 | 1,178 | e.g. 0, 0, 0 |
| `rushing_tds` | HUGEINT | 0.0 | 23 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 27, 28 |
| `rushing_fumbles` | HUGEINT | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13 |
| `rushing_fumbles_lost` | HUGEINT | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `rushing_first_downs` | HUGEINT | 0.0 | 98 | e.g. 0, 0, 1 |
| `rushing_epa` | DOUBLE | 83.2 | 10,263 | range -93.86265756603683 .. 65.18292775351817 |
| `rushing_2pt_conversions` | HUGEINT | 0.0 | 4 | 0, 1, 2, 3 |
| `rushing_10` | HUGEINT | 0.0 | 57 | e.g. 0, 0, 0 |
| `rushing_12` | HUGEINT | 0.0 | 44 | e.g. 0, 8, 0 |
| `rushing_20` | HUGEINT | 0.0 | 22 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 22, 27 |
| `rushing_40` | HUGEINT | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `receptions` | HUGEINT | 0.0 | 132 | e.g. 0, 0, 0 |
| `targets` | HUGEINT | 0.0 | 192 | e.g. 0, 0, 0 |
| `receiving_yards` | HUGEINT | 0.0 | 1,321 | e.g. 0, 0, 0 |
| `receiving_tds` | HUGEINT | 0.0 | 20 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 23 |
| `receiving_fumbles` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `receiving_fumbles_lost` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `receiving_air_yards` | HUGEINT | 0.0 | 1,540 | e.g. 0, 0, 0 |
| `receiving_yards_after_catch` | HUGEINT | 0.0 | 625 | e.g. 0, 0, 0 |
| `receiving_first_downs` | HUGEINT | 0.0 | 90 | e.g. 0, 0, 0 |
| `receiving_epa` | DOUBLE | 74.6 | 15,624 | range -53.09827388064945 .. 160.5883995716899 |
| `receiving_2pt_conversions` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `receiving_10` | HUGEINT | 0.0 | 80 | e.g. 0, 0, 0 |
| `receiving_16` | HUGEINT | 0.0 | 49 | e.g. 0, 0, 0 |
| `receiving_20` | HUGEINT | 0.0 | 34 | e.g. 0, 0, 0 |
| `receiving_40` | HUGEINT | 0.0 | 12 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13 |
| `racr` | DOUBLE | 74.9 | 8,413 | range -52.0 .. 27.0 |
| `target_share` | DOUBLE | 0.0 | 10,261 | range 0.0 .. nan |
| `air_yards_share` | DOUBLE | 0.0 | 10,093 | range -0.12195121951219512 .. nan |
| `wopr` | DOUBLE | 0.0 | 10,557 | range -0.014419521204485216 .. nan |
| `special_teams_tds` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 6 |
| `def_tackles_solo` | HUGEINT | 0.0 | 111 | e.g. 1, 0, 0 |
| `def_tackles_with_assist` | HUGEINT | 0.0 | 45 | e.g. 1, 0, 0 |
| `def_tackle_assists` | HUGEINT | 0.0 | 85 | e.g. 48, 0, 11 |
| `def_tackles_for_loss` | HUGEINT | 0.0 | 29 | e.g. 0, 0, 0 |
| `def_tackles_for_loss_yards` | HUGEINT | 0.0 | 133 | e.g. 3, 11, 12 |
| `def_fumbles_forced` | HUGEINT | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `def_sacks` | DOUBLE | 0.0 | 45 | range 0.0 .. 23.0 |
| `def_sack_yards` | DOUBLE | 0.0 | 255 | range 0.0 .. 183.5 |
| `def_qb_hits` | HUGEINT | 0.0 | 47 | e.g. 0, 0, 0 |
| `def_interceptions` | HUGEINT | 0.0 | 12 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 |
| `def_interception_yards` | HUGEINT | 0.0 | 210 | e.g. 0, 0, 0 |
| `def_pass_defended` | HUGEINT | 0.0 | 29 | e.g. 0, 0, 0 |
| `def_tds` | HUGEINT | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 10 |
| `def_fumbles` | HUGEINT | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 9 |
| `def_safeties` | HUGEINT | 0.0 | 10 | 0, 1, 2, 3, 4, 5, 6, 7, 9, 11 |
| `misc_yards` | HUGEINT | 0.0 | 88 | e.g. 0, 0, 29 |
| `fumble_recovery_own` | HUGEINT | 0.0 | 12 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13 |
| `fumble_recovery_yards_own` | HUGEINT | 0.0 | 83 | e.g. 0, 0, 0 |
| `fumble_recovery_opp` | HUGEINT | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `fumble_recovery_yards_opp` | HUGEINT | 0.0 | 119 | e.g. 0, 0, 0 |
| `fumble_recovery_tds` | HUGEINT | 0.0 | 3 | 0, 1, 2 |
| `penalties` | HUGEINT | 0.0 | 43 | e.g. 2, 0, 0 |
| `penalty_yards` | HUGEINT | 0.0 | 183 | e.g. 15, 10, 10 |
| `fumbles_forced_by_opp` | HUGEINT | 0.0 | 16 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 |
| `fumbles_not_forced` | HUGEINT | 0.0 | 14 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| `fumbles_out_of_bounds` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `fumbles_total` | HUGEINT | 0.0 | 21 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 21, 23 |
| `fumbles_lost_total` | HUGEINT | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11 |
| `punt_returns` | HUGEINT | 0.0 | 55 | e.g. 0, 0, 0 |
| `punt_return_yards` | HUGEINT | 0.0 | 439 | e.g. 0, 0, 0 |
| `kickoff_returns` | HUGEINT | 0.0 | 72 | e.g. 0, 0, 0 |
| `kickoff_return_yards` | HUGEINT | 0.0 | 932 | e.g. 0, 0, 0 |
| `fg_made` | HUGEINT | 0.0 | 43 | e.g. 3, 0, 0 |
| `fg_att` | HUGEINT | 0.0 | 49 | e.g. 28, 0, 0 |
| `fg_missed` | HUGEINT | 0.0 | 14 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14 |
| `fg_blocked` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `fg_long` | HUGEINT | 97.8 | 536 | e.g. 536, 513, 444 |
| `fg_pct` | DOUBLE | 97.7 | 391 | range 0.0 .. 16.166666666666668 |
| `fg_made_0_19` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `fg_made_20_29` | HUGEINT | 0.0 | 19 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 |
| `fg_made_30_39` | HUGEINT | 0.0 | 18 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| `fg_made_40_49` | HUGEINT | 0.0 | 18 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| `fg_made_50_59` | HUGEINT | 0.0 | 14 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| `fg_made_60_` | HUGEINT | 0.0 | 4 | 0, 1, 2, 3 |
| `fg_missed_0_19` | HUGEINT | 0.0 | 1 | 0 |
| `fg_missed_20_29` | HUGEINT | 0.0 | 4 | 0, 1, 2, 3 |
| `fg_missed_30_39` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `fg_missed_40_49` | HUGEINT | 0.0 | 10 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 |
| `fg_missed_50_59` | HUGEINT | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `fg_missed_60_` | HUGEINT | 0.0 | 3 | 0, 1, 2 |
| `fg_made_distance` | HUGEINT | 0.0 | 790 | e.g. 721, 0, 0 |
| `fg_missed_distance` | HUGEINT | 0.0 | 352 | e.g. 264, 0, 0 |
| `fg_blocked_distance` | HUGEINT | 0.0 | 109 | e.g. 0, 0, 71 |
| `pat_made` | HUGEINT | 0.0 | 69 | e.g. 6, 0, 0 |
| `pat_att` | HUGEINT | 0.0 | 70 | e.g. 0, 0, 0 |
| `pat_missed` | HUGEINT | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `pat_blocked` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 5 |
| `pat_pct` | DOUBLE | 97.7 | 196 | range 0.0 .. 17.0 |
| `gwfg_made` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `gwfg_att` | HUGEINT | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `gwfg_missed` | HUGEINT | 0.0 | 3 | 0, 1, 2 |
| `gwfg_blocked` | HUGEINT | 0.0 | 3 | 0, 1, 2 |
| `gwfg_distance` | HUGEINT | 0.0 | 111 | e.g. 0, 0, 0 |
| `pt_att` | HUGEINT | 0.0 | 108 | e.g. 0, 0, 0 |
| `pt_blocked` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `pt_long` | HUGEINT | 97.7 | 531 | e.g. 915, 910, 397 |
| `pt_yards` | HUGEINT | 0.0 | 1,136 | e.g. 0, 0, 0 |
| `pt_inside_20` | HUGEINT | 0.0 | 46 | e.g. 0, 0, 0 |
| `pt_out_of_bounds` | HUGEINT | 0.0 | 23 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23 |
| `pt_downed` | HUGEINT | 0.0 | 25 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 28 |
| `pt_touchback` | HUGEINT | 0.0 | 19 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19 |
| `pt_fair_caught` | HUGEINT | 0.0 | 40 | e.g. 0, 0, 0 |
| `pt_returned` | HUGEINT | 0.0 | 66 | e.g. 0, 0, 0 |
| `pt_return_yards` | HUGEINT | 0.0 | 480 | e.g. 0, 0, 0 |
| `pt_return_tds` | HUGEINT | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `pt_net_yards` | HUGEINT | 0.0 | 1,109 | e.g. 0, 2166, 0 |
| `fantasy_points` | DOUBLE | 0.0 | 6,096 | range -7.279999999999999 .. 430.38000000000005 |
| `fantasy_points_ppr` | DOUBLE | 0.0 | 6,861 | range -7.279999999999999 .. 481.1000000000001 |
