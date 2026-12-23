# `player_game_log`

- **Rows:** 476,156
- **Seasons:** 1999-2025
- **Grain:** derived view -- see views.py

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `player_id` | VARCHAR | 0.1 | 11,372 | e.g. 00-0000045, 00-0000065, 00-0000108 |
| `player_name` | VARCHAR | 0.1 | 9,903 | e.g. F.Adams, S.Adams, D.Akers |
| `player_display_name` | VARCHAR | 0.1 | 11,135 | e.g. David Akers, Phil Dawson, London Fletcher |
| `position` | VARCHAR | 0.1 | 25 | C, CB, DB, DE, DL, DT, FB, FS, G, ILB, K, LB, LS, MLB, NT, OL, OLB, OT, P, QB, RB, S, SAF, TE, WR |
| `position_group` | VARCHAR | 0.1 | 9 | DB, DL, LB, OL, QB, RB, SPEC, TE, WR |
| `headshot_url` | VARCHAR | 0.1 | 11,353 | e.g. https://static.www.nfl.com/image/private/f_auto,q_auto/league/tvzbhead7hjhqpcbilgc, https://static.www.nfl.com/image/private/f_auto,q_auto/league/pqwbc18lk |
| `season` | INTEGER | 0.0 | 27 | range 1999 .. 2025 |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `season_type` | VARCHAR | 0.0 | 2 | POST, REG |
| `game_id` | VARCHAR | 0.0 | 7,273 | e.g. 2020_01_TB_NO, 2020_01_TB_NO, 2020_01_LV_CAR |
| `team` | VARCHAR | 0.0 | 36 | e.g. DAL, CIN, PHI |
| `opponent_team` | VARCHAR | 0.0 | 32 | e.g. JAX, KC, HOU |
| `completions` | INTEGER | 0.0 | 47 | range 0 .. 47 |
| `attempts` | INTEGER | 0.0 | 70 | range 0 .. 69 |
| `passing_yards` | INTEGER | 0.0 | 502 | range -16 .. 527 |
| `passing_tds` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `passing_interceptions` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `sacks_suffered` | INTEGER | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `sack_yards_lost` | INTEGER | 0.0 | 79 | range -91 .. 0 |
| `sack_fumbles` | INTEGER | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `sack_fumbles_lost` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `passing_air_yards` | INTEGER | 0.0 | 620 | range -29 .. 770 |
| `passing_yards_after_catch` | INTEGER | 0.0 | 438 | range -38 .. 504 |
| `passing_first_downs` | INTEGER | 0.0 | 30 | range 0 .. 29 |
| `passing_epa` | DOUBLE | 96.2 | 17,867 | range -38.89660964750549 .. 41.58278359117685 |
| `passing_cpoe` | DOUBLE | 97.3 | 12,988 | range -89.49617743492126 .. 78.55167984962463 |
| `passing_2pt_conversions` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `pacr` | DOUBLE | 96.3 | 10,750 | range -0.2857142857142857 .. 363.0 |
| `passing_10` | INTEGER | 0.0 | 26 | range 0 .. 26 |
| `passing_16` | INTEGER | 0.0 | 16 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16 |
| `passing_20` | INTEGER | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `passing_40` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `carries` | INTEGER | 0.0 | 43 | range 0 .. 43 |
| `rushing_yards` | INTEGER | 0.0 | 270 | range -34 .. 296 |
| `rushing_tds` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `rushing_fumbles` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `rushing_fumbles_lost` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `rushing_first_downs` | INTEGER | 0.0 | 16 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 |
| `rushing_epa` | DOUBLE | 87.8 | 57,136 | range -38.9608935174183 .. 19.179658052977175 |
| `rushing_2pt_conversions` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `rushing_10` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `rushing_12` | INTEGER | 0.0 | 10 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 |
| `rushing_20` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 7 |
| `rushing_40` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `receptions` | INTEGER | 0.0 | 21 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21 |
| `targets` | INTEGER | 0.0 | 25 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 28 |
| `receiving_yards` | INTEGER | 0.0 | 270 | range -22 .. 329 |
| `receiving_tds` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `receiving_fumbles` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `receiving_fumbles_lost` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `receiving_air_yards` | INTEGER | 0.0 | 336 | range -92 .. 414 |
| `receiving_yards_after_catch` | INTEGER | 0.0 | 163 | range -56 .. 189 |
| `receiving_first_downs` | INTEGER | 0.0 | 16 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16 |
| `receiving_epa` | DOUBLE | 76.5 | 111,537 | range -23.278264012238036 .. 25.490832702227635 |
| `receiving_2pt_conversions` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `receiving_10` | INTEGER | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 15 |
| `receiving_16` | INTEGER | 0.0 | 10 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 |
| `receiving_20` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `receiving_40` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `racr` | DOUBLE | 77.1 | 9,591 | range -102.0 .. 150.0 |
| `target_share` | DOUBLE | 0.0 | 628 | range 0.0 .. nan |
| `air_yards_share` | DOUBLE | 0.0 | 24,176 | range -inf .. nan |
| `wopr` | DOUBLE | 0.0 | 68,832 | range -inf .. nan |
| `special_teams_tds` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `def_tackles_solo` | INTEGER | 0.0 | 18 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| `def_tackles_with_assist` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `def_tackle_assists` | INTEGER | 0.0 | 15 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15 |
| `def_tackles_for_loss` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `def_tackles_for_loss_yards` | INTEGER | 0.0 | 40 | range 0 .. 44 |
| `def_fumbles_forced` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `def_sacks` | DOUBLE | 0.0 | 13 | 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0 |
| `def_sack_yards` | DOUBLE | 0.0 | 78 | range -2.0 .. 46.0 |
| `def_qb_hits` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `def_interceptions` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `def_interception_yards` | INTEGER | 0.0 | 138 | range -100 .. 151 |
| `def_pass_defended` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `def_tds` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `def_fumbles` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `def_safeties` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `misc_yards` | INTEGER | 0.0 | 87 | range -8 .. 109 |
| `fumble_recovery_own` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `fumble_recovery_yards_own` | INTEGER | 0.0 | 73 | range -41 .. 64 |
| `fumble_recovery_opp` | INTEGER | 0.0 | 4 | 0, 1, 2, 3 |
| `fumble_recovery_yards_opp` | INTEGER | 0.0 | 111 | range -100 .. 104 |
| `fumble_recovery_tds` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `penalties` | INTEGER | 0.0 | 26 | range 0 .. 29 |
| `penalty_yards` | INTEGER | 0.0 | 127 | range 0 .. 195 |
| `fumbles_forced_by_opp` | INTEGER | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `fumbles_not_forced` | INTEGER | 0.0 | 6 | 0, 1, 2, 3, 4, 5 |
| `fumbles_out_of_bounds` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `fumbles_total` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `fumbles_lost_total` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `punt_returns` | INTEGER | 0.0 | 10 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 |
| `punt_return_yards` | INTEGER | 0.0 | 166 | range -16 .. 199 |
| `kickoff_returns` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `kickoff_return_yards` | INTEGER | 0.0 | 263 | range -19 .. 299 |
| `fg_made` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `fg_att` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `fg_missed` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `fg_blocked` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `fg_long` | INTEGER | 97.5 | 51 | range 18 .. 68 |
| `fg_pct` | DOUBLE | 97.3 | 16 | 0.0, 0.2, 0.25, 0.3333333333333333, 0.4, 0.5, 0.5714285714285714, 0.6, 0.6666666666666666, 0.7142857142857143, 0.75, 0.8, 0.8333333333333334, 0.8571428571428571 |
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
| `fg_made_list` | VARCHAR | 97.5 | 4,364 | e.g. 36, 46;21, 19;28;19 |
| `fg_missed_list` | VARCHAR | 99.2 | 427 | e.g. 55, 47;42, 45 |
| `fg_blocked_list` | VARCHAR | 99.9 | 65 | e.g. 26, 44, 45 |
| `fg_made_distance` | INTEGER | 0.0 | 228 | range 0 .. 274 |
| `fg_missed_distance` | INTEGER | 0.0 | 128 | range 0 .. 210 |
| `fg_blocked_distance` | INTEGER | 0.0 | 64 | range 0 .. 133 |
| `pat_made` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `pat_att` | INTEGER | 0.0 | 11 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `pat_missed` | INTEGER | 0.0 | 4 | 0, 1, 2, 4 |
| `pat_blocked` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `pat_pct` | DOUBLE | 97.2 | 13 | 0.0, 0.2, 0.3333333333333333, 0.4, 0.5, 0.6, 0.6666666666666666, 0.7142857142857143, 0.75, 0.8, 0.8333333333333334, 0.8571428571428571, 1.0 |
| `gwfg_made` | INTEGER | 0.0 | 2 | 0, 1 |
| `gwfg_att` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `gwfg_missed` | INTEGER | 0.0 | 2 | 0, 1 |
| `gwfg_blocked` | INTEGER | 0.0 | 2 | 0, 1 |
| `gwfg_distance` | INTEGER | 0.0 | 52 | range 0 .. 68 |
| `pt_att` | INTEGER | 0.0 | 14 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| `pt_blocked` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `pt_long` | INTEGER | 96.9 | 74 | range 8 .. 90 |
| `pt_yards` | INTEGER | 0.0 | 492 | range -2 .. 564 |
| `pt_inside_20` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `pt_out_of_bounds` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `pt_downed` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `pt_touchback` | INTEGER | 0.0 | 5 | 0, 1, 2, 3, 4 |
| `pt_fair_caught` | INTEGER | 0.0 | 8 | 0, 1, 2, 3, 4, 5, 6, 7 |
| `pt_returned` | INTEGER | 0.0 | 10 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 |
| `pt_return_yards` | INTEGER | 0.0 | 172 | range -16 .. 199 |
| `pt_return_tds` | INTEGER | 0.0 | 3 | 0, 1, 2 |
| `pt_net_yards` | INTEGER | 0.0 | 464 | range -66 .. 529 |
| `fantasy_points` | DOUBLE | 0.0 | 4,121 | range -7.34 .. 55.400000000000006 |
| `fantasy_points_ppr` | DOUBLE | 0.0 | 4,207 | range -7.34 .. 62.1 |
| `team_std` | VARCHAR | 0.0 | 32 | e.g. ATL, MIA, TB |
| `opponent_std` | VARCHAR | 0.0 | 32 | e.g. MIN, DEN, NYG |
| `game_date` | DATE | 0.0 | 1,422 | range 1999-09-12 .. 2026-02-08 |
| `weekday` | VARCHAR | 0.0 | 7 | Friday, Monday, Saturday, Sunday, Thursday, Tuesday, Wednesday |
| `home_team` | VARCHAR | 0.0 | 35 | e.g. ATL, DEN, TB |
| `away_team` | VARCHAR | 0.0 | 35 | e.g. MIN, GB, PHI |
| `is_home` | BOOLEAN | 0.0 | 2 | False, True |
| `venue` | VARCHAR | 0.0 | 2 | away, home |
| `team_won` | BOOLEAN | 0.2 | 2 | False, True |
| `team_margin` | INTEGER | 0.0 | 107 | range -59 .. 59 |
| `roof` | VARCHAR | 0.0 | 4 | closed, dome, open, outdoors |
| `surface` | VARCHAR | 0.0 | 10 | , a_turf, astroplay, astroturf, dessograss, fieldturf, grass, grass , matrixturf, sportturf |
| `temp` | INTEGER | 28.4 | 106 | range -6 .. 109 |
| `wind` | INTEGER | 28.4 | 38 | range 0 .. 71 |
| `stadium` | VARCHAR | 0.0 | 99 | e.g. Alltel Stadium, Arrowhead Stadium, Reliant Stadium |
| `is_playoff` | BOOLEAN | 0.0 | 2 | False, True |
| `is_division_game` | BOOLEAN | 0.0 | 2 | False, True |
