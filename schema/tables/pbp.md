# `pbp`

- **Rows:** 1,279,628
- **Seasons:** 1999-2025
- **Grain:** one row per play (game_id, play_id)
- **Source:** `nflreadpy.load_pbp`
- **Notes:** ~400 columns. The base for all situational questions.

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `play_id` | DOUBLE | 0.0 | 5,909 | range 1.0 .. 41380.0 |
| `game_id` | VARCHAR | 0.0 | 7,273 | e.g. 1999_01_ARI_PHI, 1999_01_ARI_PHI, 1999_01_ARI_PHI |
| `old_game_id` | VARCHAR | 0.0 | 7,273 | e.g. 1999091200, 1999091200, 1999091200 |
| `home_team` | VARCHAR | 0.0 | 32 | e.g. PHI, PHI, PHI |
| `away_team` | VARCHAR | 0.0 | 32 | e.g. ARI, ARI, ARI |
| `season_type` | VARCHAR | 0.0 | 2 | POST, REG |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `posteam` | VARCHAR | 5.0 | 33 | e.g. PHI, PHI, PHI |
| `posteam_type` | VARCHAR | 5.0 | 2 | away, home |
| `defteam` | VARCHAR | 5.0 | 32 | e.g. ARI, ARI, ARI |
| `side_of_field` | VARCHAR | 6.5 | 35 | e.g. ARI, PHI, PHI |
| `yardline_100` | DOUBLE | 6.5 | 99 | range 1.0 .. 99.0 |
| `game_date` | VARCHAR | 0.0 | 1,422 | e.g. 1999-09-12, 1999-09-12, 1999-09-12 |
| `quarter_seconds_remaining` | DOUBLE | 0.1 | 901 | range 0.0 .. 900.0 |
| `half_seconds_remaining` | DOUBLE | 0.1 | 1,801 | range 0.0 .. 1800.0 |
| `game_seconds_remaining` | DOUBLE | 0.1 | 3,601 | range 0.0 .. 3600.0 |
| `game_half` | VARCHAR | 0.0 | 3 | Half1, Half2, Overtime |
| `quarter_end` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `drive` | DOUBLE | 1.1 | 38 | range 1.0 .. 38.0 |
| `sp` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `qtr` | DOUBLE | 0.0 | 6 | 1.0, 2.0, 3.0, 4.0, 5.0, 6.0 |
| `down` | DOUBLE | 15.6 | 4 | 1.0, 2.0, 3.0, 4.0 |
| `goal_to_go` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `time` | VARCHAR | 0.1 | 1,502 | e.g. 15:00, 15:00, 15:00 |
| `yrdln` | VARCHAR | 0.7 | 1,569 | e.g. ARI 30, PHI 23, PHI 23 |
| `ydstogo` | DOUBLE | 0.0 | 49 | range 0.0 .. 50.0 |
| `ydsnet` | DOUBLE | 1.1 | 137 | range -39.0 .. 99.0 |
| `desc` | VARCHAR | 0.0 | 1,165,139 | e.g. C.Jacke kicks 68 yards from ARI 30 to PHI 2. A.Rossum to PHI 23 for 21 yards (P.Sapp)., (15:00) D.Pederson pass incomplete to D.Staley (A.Williams)., (15:0 |
| `play_type` | VARCHAR | 3.4 | 9 | extra_point, field_goal, kickoff, no_play, pass, punt, qb_kneel, qb_spike, run |
| `yards_gained` | DOUBLE | 3.1 | 132 | range -38.0 .. 99.0 |
| `shotgun` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `no_huddle` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `qb_dropback` | DOUBLE | 3.4 | 2 | 0.0, 1.0 |
| `qb_kneel` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `qb_spike` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `qb_scramble` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `pass_length` | VARCHAR | 71.3 | 2 | deep, short |
| `pass_location` | VARCHAR | 71.3 | 3 | left, middle, right |
| `air_yards` | DOUBLE | 71.1 | 122 | range -93.0 .. 78.0 |
| `yards_after_catch` | DOUBLE | 81.9 | 112 | range -72.0 .. 91.0 |
| `run_location` | VARCHAR | 70.4 | 3 | left, middle, right |
| `run_gap` | VARCHAR | 78.7 | 3 | end, guard, tackle |
| `field_goal_result` | VARCHAR | 97.8 | 3 | blocked, made, missed |
| `kick_distance` | DOUBLE | 84.4 | 90 | range -2.0 .. 90.0 |
| `extra_point_result` | VARCHAR | 97.4 | 4 | aborted, blocked, failed, good |
| `two_point_conv_result` | VARCHAR | 99.8 | 2 | failure, success |
| `home_timeouts_remaining` | DOUBLE | 0.0 | 5 | -1.0, 0.0, 1.0, 2.0, 3.0 |
| `away_timeouts_remaining` | DOUBLE | 0.0 | 5 | -1.0, 0.0, 1.0, 2.0, 3.0 |
| `timeout` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `timeout_team` | VARCHAR | 95.8 | 32 | e.g. ARI, ARI, PHI |
| `td_team` | VARCHAR | 97.2 | 32 | e.g. PHI, PHI, PHI |
| `td_player_name` | VARCHAR | 97.2 | 3,375 | e.g. D.Staley, D.Staley, L.Broughton |
| `td_player_id` | VARCHAR | 97.2 | 3,739 | e.g. 00-0015523, 00-0015523, 00-0001862 |
| `posteam_timeouts_remaining` | DOUBLE | 5.0 | 5 | -1.0, 0.0, 1.0, 2.0, 3.0 |
| `defteam_timeouts_remaining` | DOUBLE | 5.0 | 5 | -1.0, 0.0, 1.0, 2.0, 3.0 |
| `total_home_score` | DOUBLE | 0.0 | 65 | range 0.0 .. 70.0 |
| `total_away_score` | DOUBLE | 0.0 | 57 | range 0.0 .. 59.0 |
| `posteam_score` | DOUBLE | 5.0 | 65 | range 0.0 .. 70.0 |
| `defteam_score` | DOUBLE | 5.0 | 63 | range 0.0 .. 70.0 |
| `score_differential` | DOUBLE | 5.0 | 114 | range -59.0 .. 59.0 |
| `posteam_score_post` | DOUBLE | 5.0 | 65 | range 0.0 .. 70.0 |
| `defteam_score_post` | DOUBLE | 5.0 | 64 | range 0.0 .. 70.0 |
| `score_differential_post` | DOUBLE | 5.0 | 116 | range -59.0 .. 59.0 |
| `no_score_prob` | DOUBLE | 0.0 | 1,030,119 | range 0.0 .. 1.0 |
| `opp_fg_prob` | DOUBLE | 0.0 | 1,020,580 | range 0.0 .. 0.42820701003074646 |
| `opp_safety_prob` | DOUBLE | 0.0 | 1,024,471 | range 0.0 .. 0.3727701008319855 |
| `opp_td_prob` | DOUBLE | 0.0 | 1,021,501 | range 0.0 .. 0.5410013794898987 |
| `fg_prob` | DOUBLE | 0.0 | 1,011,380 | range 0.0 .. 0.9976794235436336 |
| `safety_prob` | DOUBLE | 0.0 | 1,019,493 | range 0.0 .. 0.3445877730846405 |
| `td_prob` | DOUBLE | 0.0 | 1,002,809 | range 0.0 .. 0.9335877299308777 |
| `extra_point_prob` | DOUBLE | 0.0 | 70 | range 0.0 .. 0.9963630685616458 |
| `two_point_conversion_prob` | DOUBLE | 0.0 | 2 | 0.0, 0.4735 |
| `ep` | DOUBLE | 1.1 | 1,037,897 | range -3.8036762471310794 .. 6.597471827582922 |
| `epa` | DOUBLE | 1.1 | 1,111,933 | range -13.58485902735265 .. 9.579868719680235 |
| `total_home_epa` | DOUBLE | 0.0 | 1,142,787 | range -63.419816149475174 .. 65.34455354430793 |
| `total_away_epa` | DOUBLE | 0.0 | 1,142,792 | range -65.34455354430793 .. 73.00163108553424 |
| `total_home_rush_epa` | DOUBLE | 0.0 | 384,947 | range -43.593984800507315 .. 33.16040635136608 |
| `total_away_rush_epa` | DOUBLE | 0.0 | 384,947 | range -33.16040635136608 .. 43.593984800507315 |
| `total_home_pass_epa` | DOUBLE | 0.0 | 523,550 | range -60.38258939230582 .. 53.98124643588947 |
| `total_away_pass_epa` | DOUBLE | 0.0 | 523,550 | range -53.98124643588947 .. 60.38258939230582 |
| `air_epa` | DOUBLE | 71.2 | 366,529 | range -11.79624876496382 .. 7.454971208120696 |
| `yac_epa` | DOUBLE | 71.2 | 310,543 | range -14.0 .. 9.84822537965374 |
| `comp_air_epa` | DOUBLE | 27.6 | 230,830 | range -11.79624876496382 .. 7.423614024184644 |
| `comp_yac_epa` | DOUBLE | 27.6 | 177,345 | range -10.914922855328768 .. 9.84822537965374 |
| `total_home_comp_air_epa` | DOUBLE | 25.3 | 231,334 | range -34.25704411487095 .. 30.63045173761202 |
| `total_away_comp_air_epa` | DOUBLE | 25.3 | 231,334 | range -30.63045173761202 .. 34.25704411487095 |
| `total_home_comp_yac_epa` | DOUBLE | 25.3 | 177,431 | range -33.75398547947407 .. 35.91268990805838 |
| `total_away_comp_yac_epa` | DOUBLE | 25.3 | 177,431 | range -35.91268990805838 .. 33.75398547947407 |
| `total_home_raw_air_epa` | DOUBLE | 25.3 | 367,522 | range -67.52350579630001 .. 62.42438887554454 |
| `total_away_raw_air_epa` | DOUBLE | 25.3 | 367,522 | range -62.42438887554454 .. 67.52350579630001 |
| `total_home_raw_yac_epa` | DOUBLE | 25.3 | 311,379 | range -66.81326570512063 .. 83.97783688943157 |
| `total_away_raw_yac_epa` | DOUBLE | 25.3 | 311,379 | range -83.97783688943157 .. 66.81326570512063 |
| `wp` | DOUBLE | 0.6 | 601,184 | range 0.0 .. 0.999977398025294 |
| `def_wp` | DOUBLE | 0.6 | 601,184 | range 2.2601974706049077e-05 .. 1.0 |
| `home_wp` | DOUBLE | 0.0 | 608,072 | range 0.0 .. 1.0 |
| `away_wp` | DOUBLE | 0.0 | 608,072 | range 0.0 .. 1.0 |
| `wpa` | DOUBLE | 1.4 | 861,956 | range -0.9999530697241426 .. 0.9998688755877083 |
| `vegas_wpa` | DOUBLE | 1.4 | 1,001,235 | range -0.9999930311805656 .. 0.9999856014665056 |
| `vegas_home_wpa` | DOUBLE | 0.6 | 1,007,296 | range -0.999934196472168 .. 0.9999930311805656 |
| `home_wp_post` | DOUBLE | 6.3 | 601,922 | range 0.0 .. 1.0 |
| `away_wp_post` | DOUBLE | 6.3 | 601,936 | range -0.9994123093201779 .. 1.9977154731750488 |
| `vegas_wp` | DOUBLE | 0.6 | 1,083,083 | range 0.0 .. 0.9999985694885254 |
| `vegas_home_wp` | DOUBLE | 0.0 | 1,097,216 | range 0.0 .. 1.0 |
| `total_home_rush_wpa` | DOUBLE | 0.0 | 377,449 | range -1.180773844011128 .. 1.0827744475655492 |
| `total_away_rush_wpa` | DOUBLE | 0.0 | 377,449 | range -1.0827744475655492 .. 1.180773844011128 |
| `total_home_pass_wpa` | DOUBLE | 0.0 | 516,298 | range -1.8669247376815488 .. 1.7035376865755814 |
| `total_away_pass_wpa` | DOUBLE | 0.0 | 516,298 | range -1.7035376865755814 .. 1.8669247376815488 |
| `air_wpa` | DOUBLE | 71.2 | 72,332 | range -0.9980781078338623 .. 0.9912653528153896 |
| `yac_wpa` | DOUBLE | 71.2 | 269,047 | range -0.99085608497262 .. 1.0 |
| `comp_air_wpa` | DOUBLE | 27.6 | 63,010 | range -0.9961166381835938 .. 0.9882552844937891 |
| `comp_yac_wpa` | DOUBLE | 27.6 | 163,532 | range -0.9883022714639083 .. 1.0 |
| `total_home_comp_air_wpa` | DOUBLE | 25.3 | 64,284 | range -1.9444250103439105 .. 3.0175069247978037 |
| `total_away_comp_air_wpa` | DOUBLE | 25.3 | 64,284 | range -3.0175069247978037 .. 1.9444250103439105 |
| `total_home_comp_yac_wpa` | DOUBLE | 25.3 | 174,787 | range -2.5727565501007907 .. 2.106908860423353 |
| `total_away_comp_yac_wpa` | DOUBLE | 25.3 | 174,787 | range -2.106908860423353 .. 2.5727565501007907 |
| `total_home_raw_air_wpa` | DOUBLE | 25.3 | 74,199 | range -3.0312687436817214 .. 3.905425994589482 |
| `total_away_raw_air_wpa` | DOUBLE | 25.3 | 74,199 | range -3.905425994589482 .. 3.0312687436817214 |
| `total_home_raw_yac_wpa` | DOUBLE | 25.3 | 309,072 | range -3.7097175012884205 .. 3.5685527054755 |
| `total_away_raw_yac_wpa` | DOUBLE | 25.3 | 309,072 | range -3.5685527054755 .. 3.7097175012884205 |
| `punt_blocked` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `first_down_rush` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `first_down_pass` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `first_down_penalty` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `third_down_converted` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `third_down_failed` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `fourth_down_converted` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `fourth_down_failed` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `incomplete_pass` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `touchback` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `interception` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `punt_inside_twenty` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `punt_in_endzone` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `punt_out_of_bounds` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `punt_downed` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `punt_fair_catch` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `kickoff_inside_twenty` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `kickoff_in_endzone` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `kickoff_out_of_bounds` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `kickoff_downed` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `kickoff_fair_catch` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `fumble_forced` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `fumble_not_forced` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `fumble_out_of_bounds` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `solo_tackle` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `safety` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `penalty` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `tackled_for_loss` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `fumble_lost` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `own_kickoff_recovery` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `own_kickoff_recovery_td` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `qb_hit` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `rush_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `pass_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `sack` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `touchdown` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `pass_touchdown` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `rush_touchdown` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `return_touchdown` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `extra_point_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `two_point_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `field_goal_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `kickoff_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `punt_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `fumble` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `complete_pass` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `assist_tackle` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `lateral_reception` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `lateral_rush` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `lateral_return` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `lateral_recovery` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `passer_player_id` | VARCHAR | 58.9 | 879 | e.g. 00-0012726, 00-0012726, 00-0013042 |
| `passer_player_name` | VARCHAR | 58.9 | 918 | e.g. D.Pederson, D.Pederson, J.Plummer |
| `passing_yards` | DOUBLE | 76.3 | 121 | range -24.0 .. 99.0 |
| `receiver_player_id` | VARCHAR | 65.6 | 3,513 | e.g. 00-0015523, 00-0005231, 00-0014328 |
| `receiver_player_name` | VARCHAR | 65.6 | 3,316 | e.g. D.Staley, B.Finneran, F.Sanders |
| `receiving_yards` | DOUBLE | 76.3 | 119 | range -22.0 .. 99.0 |
| `rusher_player_id` | VARCHAR | 69.1 | 2,604 | e.g. 00-0015523, 00-0011869, 00-0011869 |
| `rusher_player_name` | VARCHAR | 69.1 | 2,500 | e.g. D.Staley, A.Murrell, A.Murrell |
| `rushing_yards` | DOUBLE | 69.1 | 126 | range -34.0 .. 99.0 |
| `lateral_receiver_player_id` | VARCHAR | 100.0 | 229 | e.g. 00-0011151, 00-0005883, 00-0002721 |
| `lateral_receiver_player_name` | VARCHAR | 100.0 | 227 | e.g. E.Metcalf, E.George, C.Carter |
| `lateral_receiving_yards` | DOUBLE | 100.0 | 51 | range -23.0 .. 62.0 |
| `lateral_rusher_player_id` | VARCHAR | 100.0 | 47 | e.g. 00-0004640, 00-0019649, 00-0010442 |
| `lateral_rusher_player_name` | VARCHAR | 100.0 | 47 | e.g. W.Dunn, T.Canidate, C.Martin |
| `lateral_rushing_yards` | DOUBLE | 100.0 | 25 | -20.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 17.0, 18.0, 19.0, 21.0, 32.0, 34.0, 37.0, 44.0 |
| `lateral_sack_player_id` | VARCHAR | 100.0 | 0 | e.g.  |
| `lateral_sack_player_name` | VARCHAR | 100.0 | 0 | e.g.  |
| `interception_player_id` | VARCHAR | 99.0 | 2,281 | e.g. 00-0017710, 00-0006915, 00-0004073 |
| `interception_player_name` | VARCHAR | 99.0 | 2,159 | e.g. A.Williams, A.Harris, B.Dawkins |
| `lateral_interception_player_id` | VARCHAR | 100.0 | 75 | e.g. 00-0016549, 00-0016549, 00-0010699 |
| `lateral_interception_player_name` | VARCHAR | 100.0 | 75 | e.g. R.Tongue, R.Tongue, D.McCleon |
| `punt_returner_player_id` | VARCHAR | 96.4 | 1,062 | e.g. 00-0013013, 00-0014071, 00-0014071 |
| `punt_returner_player_name` | VARCHAR | 96.4 | 1,028 | e.g. M.Pittman, A.Rossum, A.Rossum |
| `lateral_punt_returner_player_id` | VARCHAR | 100.0 | 57 | e.g. 00-0000585, 00-0010173, 00-0012321 |
| `lateral_punt_returner_player_name` | VARCHAR | 100.0 | 57 | e.g. C.Bailey, T.Lyght, J.Ogden |
| `kickoff_returner_player_name` | VARCHAR | 96.5 | 2,269 | e.g. A.Rossum, M.Pittman, M.Bates |
| `kickoff_returner_player_id` | VARCHAR | 96.5 | 2,459 | e.g. 00-0014071, 00-0013013, 00-0000871 |
| `lateral_kickoff_returner_player_id` | VARCHAR | 100.0 | 141 | e.g. 00-0012946, 00-0015420, 00-0015152 |
| `lateral_kickoff_returner_player_name` | VARCHAR | 100.0 | 141 | e.g. D.Philyaw, J.Sowell, D.Smith |
| `punter_player_id` | VARCHAR | 94.8 | 248 | e.g. 00-0009584, 00-0013028, 00-0013028 |
| `punter_player_name` | VARCHAR | 94.8 | 270 | e.g. S.Landeta, S.Player, S.Player |
| `kicker_player_name` | VARCHAR | 89.5 | 382 | e.g. C.Jacke, N.Johnson, D.Akers |
| `kicker_player_id` | VARCHAR | 89.5 | 358 | e.g. 00-0008080, 00-0008593, 00-0000108 |
| `own_kickoff_recovery_player_id` | VARCHAR | 100.0 | 251 | e.g. 00-0012085, 00-0006722, 00-0018036 |
| `own_kickoff_recovery_player_name` | VARCHAR | 100.0 | 249 | e.g. D.Nguyen, M.Hamilton, J.Wilson |
| `blocked_player_id` | VARCHAR | 99.9 | 721 | e.g. 00-0006795, 00-0011407, 00-0001811 |
| `blocked_player_name` | VARCHAR | 99.9 | 691 | e.g. P.Hansen, D.Mitchell, L.Bromell |
| `tackle_for_loss_1_player_id` | VARCHAR | 95.7 | 3,783 | e.g. 00-0016976, 00-0004514, 00-0003902 |
| `tackle_for_loss_1_player_name` | VARCHAR | 95.7 | 3,462 | e.g. A.Wadsworth, J.Drake, J.Darling |
| `tackle_for_loss_2_player_id` | VARCHAR | 100.0 | 10 | 00-0003597, 00-0015106, 00-0015795, 00-0018168, 00-0019669, 00-0020528, 00-0024235, 00-0027866, 00-0029529, 00-0030382 |
| `tackle_for_loss_2_player_name` | VARCHAR | 100.0 | 10 | B.Short, B.Smith, C.Sensabaugh, E.Thomas, J.Craft, K.Minter, K.Wong, M. Strahan, S.Rogers, T.Hali |
| `qb_hit_1_player_id` | VARCHAR | 95.4 | 3,389 | e.g. 00-0016976, 00-0004514, 00-0004470 |
| `qb_hit_1_player_name` | VARCHAR | 95.4 | 3,117 | e.g. A.Wadsworth, J.Drake, H.Douglas |
| `qb_hit_2_player_id` | VARCHAR | 99.8 | 1,146 | e.g. 00-0006373, 00-0017585, 00-0015106 |
| `qb_hit_2_player_name` | VARCHAR | 99.8 | 1,106 | e.g. K.Greene, W.Whitehead, B.Smith |
| `forced_fumble_player_1_team` | VARCHAR | 99.0 | 32 | e.g. PHI, ARI, ARI |
| `forced_fumble_player_1_player_id` | VARCHAR | 99.0 | 3,435 | e.g. 00-0007108, 00-0013644, 00-0013644 |
| `forced_fumble_player_1_player_name` | VARCHAR | 99.0 | 3,101 | e.g. T.Hauck, S.Rice, S.Rice |
| `forced_fumble_player_2_team` | VARCHAR | 100.0 | 30 | e.g. DAL, CHI, SEA |
| `forced_fumble_player_2_player_id` | VARCHAR | 100.0 | 79 | e.g. 00-0000045, 00-0004915, 00-0017399 |
| `forced_fumble_player_2_player_name` | VARCHAR | 100.0 | 79 | e.g. F.Adams, B.Engram, T.Weiner |
| `solo_tackle_1_team` | VARCHAR | 54.6 | 32 | e.g. ARI, ARI, ARI |
| `solo_tackle_2_team` | VARCHAR | 99.5 | 32 | e.g. IND, CAR, TEN |
| `solo_tackle_1_player_id` | VARCHAR | 54.6 | 9,462 | e.g. 00-0014357, 00-0013644, 00-0009360 |
| `solo_tackle_2_player_id` | VARCHAR | 99.5 | 3,275 | e.g. 00-0010966, 00-0013675, 00-0007719 |
| `solo_tackle_1_player_name` | VARCHAR | 54.6 | 8,215 | e.g. P.Sapp, S.Rice, T.Knight |
| `solo_tackle_2_player_name` | VARCHAR | 99.5 | 2,981 | e.g. S.McKinney, D.Richardson, B.Hopkins |
| `assist_tackle_1_player_id` | VARCHAR | 86.2 | 6,636 | e.g. 00-0001233, 00-0016271, 00-0002919 |
| `assist_tackle_1_player_name` | VARCHAR | 86.2 | 5,883 | e.g. E.Bieniemy, H.Thomas, C.Chavous |
| `assist_tackle_1_team` | VARCHAR | 86.2 | 32 | e.g. PHI, PHI, ARI |
| `assist_tackle_2_player_id` | VARCHAR | 93.5 | 5,587 | e.g. 00-0006373, 00-0017585, 00-0015106 |
| `assist_tackle_2_player_name` | VARCHAR | 93.5 | 4,897 | e.g. K.Greene, W.Whitehead, B.Smith |
| `assist_tackle_2_team` | VARCHAR | 93.5 | 32 | e.g. CAR, NO, NO |
| `assist_tackle_3_player_id` | VARCHAR | 100.0 | 7 | 00-0028039, 00-0031285, 00-0031585, 00-0033697, 00-0038720, 00-0039309, 00-0039884 |
| `assist_tackle_3_player_name` | VARCHAR | 100.0 | 7 | B.Murphy, C.Boling, D.Freeman, J.Hill, M.Davis, M.Pruitt, T.Washington |
| `assist_tackle_3_team` | VARCHAR | 100.0 | 6 | ATL, CIN, MIA, SEA, TEN, WAS |
| `assist_tackle_4_player_id` | VARCHAR | 100.0 | 7 | 00-0027942, 00-0032141, 00-0032392, 00-0036613, 00-0036994, 00-0037252, 00-0039898 |
| `assist_tackle_4_player_name` | VARCHAR | 100.0 | 7 | A.Green, A.Hooper, E.Jones, G.Dulcich, G.Swaim, J.Waddle, M.Sainristil |
| `assist_tackle_4_team` | VARCHAR | 100.0 | 6 | ATL, CIN, MIA, SEA, TEN, WAS |
| `tackle_with_assist` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `tackle_with_assist_1_player_id` | VARCHAR | 92.7 | 5,354 | e.g. 00-0014071, 00-0004073, 00-0004514 |
| `tackle_with_assist_1_player_name` | VARCHAR | 92.7 | 4,863 | e.g. A.Rossum, B.Dawkins, J.Drake |
| `tackle_with_assist_1_team` | VARCHAR | 92.7 | 32 | e.g. PHI, PHI, ARI |
| `tackle_with_assist_2_player_id` | VARCHAR | 100.0 | 1 | 00-0035208 |
| `tackle_with_assist_2_player_name` | VARCHAR | 100.0 | 1 | O.Zaccheaus |
| `tackle_with_assist_2_team` | VARCHAR | 100.0 | 1 | ATL |
| `pass_defense_1_player_id` | VARCHAR | 94.9 | 3,905 | e.g. 00-0017710, 00-0016340, 00-0010970 |
| `pass_defense_1_player_name` | VARCHAR | 94.9 | 3,615 | e.g. A.Williams, W.Thomas, R.McKinnon |
| `pass_defense_2_player_id` | VARCHAR | 99.8 | 1,210 | e.g. 00-0014111, 00-0011413, 00-0015030 |
| `pass_defense_2_player_name` | VARCHAR | 99.8 | 1,149 | e.g. A.Royal, K.Mitchell, C.Slade |
| `fumbled_1_team` | VARCHAR | 98.5 | 32 | e.g. ARI, PHI, PHI |
| `fumbled_1_player_id` | VARCHAR | 98.5 | 3,082 | e.g. 00-0010292, 00-0012726, 00-0015523 |
| `fumbled_1_player_name` | VARCHAR | 98.5 | 2,842 | e.g. J.Makovicka, D.Pederson, D.Staley |
| `fumbled_2_player_id` | VARCHAR | 100.0 | 137 | e.g. 00-0001361, 00-0001707, 00-0017948 |
| `fumbled_2_player_name` | VARCHAR | 100.0 | 136 | e.g. D.Bledsoe, C.Bratzke, T.Williams |
| `fumbled_2_team` | VARCHAR | 100.0 | 31 | e.g. NE, IND, GB |
| `fumble_recovery_1_team` | VARCHAR | 98.6 | 32 | e.g. PHI, PHI, ARI |
| `fumble_recovery_1_yards` | DOUBLE | 98.6 | 118 | range -100.0 .. 104.0 |
| `fumble_recovery_1_player_id` | VARCHAR | 98.6 | 5,761 | e.g. 00-0008306, 00-0016334, 00-0010970 |
| `fumble_recovery_1_player_name` | VARCHAR | 98.6 | 4,967 | e.g. G.Jefferson, T.Thomas, R.McKinnon |
| `fumble_recovery_2_team` | VARCHAR | 100.0 | 32 | e.g. KC, DEN, IND |
| `fumble_recovery_2_yards` | DOUBLE | 100.0 | 31 | range -16.0 .. 77.0 |
| `fumble_recovery_2_player_id` | VARCHAR | 100.0 | 144 | e.g. 00-0010874, 00-0002493, 00-0000740 |
| `fumble_recovery_2_player_name` | VARCHAR | 100.0 | 142 | e.g. C.McGlockton, G.Cadrez, M.Barber |
| `sack_player_id` | VARCHAR | 97.6 | 2,981 | e.g. 00-0013644, 00-0013644, 00-0016976 |
| `sack_player_name` | VARCHAR | 97.6 | 2,834 | e.g. S.Rice, S.Rice, A.Wadsworth |
| `half_sack_1_player_id` | VARCHAR | 99.8 | 1,331 | e.g. 00-0012842, 00-0010479, 00-0006051 |
| `half_sack_1_player_name` | VARCHAR | 99.8 | 1,271 | e.g. J.Peter, W.Martin, L.Glover |
| `half_sack_2_player_id` | VARCHAR | 99.8 | 1,293 | e.g. 00-0006373, 00-0017585, 00-0015106 |
| `half_sack_2_player_name` | VARCHAR | 99.8 | 1,248 | e.g. K.Greene, W.Whitehead, B.Smith |
| `return_team` | VARCHAR | 88.3 | 32 | e.g. PHI, ARI, PHI |
| `return_yards` | DOUBLE | 3.1 | 133 | range -100.0 .. 109.0 |
| `penalty_team` | VARCHAR | 92.9 | 32 | e.g. PHI, ARI, ARI |
| `penalty_player_id` | VARCHAR | 93.2 | 8,903 | e.g. 00-0016723, 00-0008950, 00-0002919 |
| `penalty_player_name` | VARCHAR | 93.3 | 7,716 | e.g. K.Turner, M.Joyce, C.Chavous |
| `penalty_yards` | DOUBLE | 92.9 | 61 | range 0.0 .. 66.0 |
| `replay_or_challenge` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `replay_or_challenge_result` | VARCHAR | 99.3 | 3 | denied, reversed, upheld |
| `penalty_type` | VARCHAR | 92.9 | 73 | e.g. False Start, False Start, Unnecessary Roughness |
| `defensive_two_point_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `defensive_two_point_conv` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `defensive_extra_point_attempt` | DOUBLE | 3.1 | 1 | 0.0 |
| `defensive_extra_point_conv` | DOUBLE | 3.1 | 1 | 0.0 |
| `safety_player_name` | VARCHAR | 100.0 | 248 | e.g. D.Mitchell, J.Smeenge, C.Johnson |
| `safety_player_id` | VARCHAR | 100.0 | 254 | e.g. 00-0011407, 0, 0 |
| `season` | INTEGER | 0.0 | 27 | range 1999 .. 2025 |
| `cp` | DOUBLE | 72.0 | 212,134 | range 0.09544014185667038 .. 0.926070511341095 |
| `cpoe` | DOUBLE | 72.0 | 238,725 | range -92.34400391578674 .. 85.26444137096405 |
| `series` | DOUBLE | 0.0 | 83 | range 1.0 .. 83.0 |
| `series_success` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `series_result` | VARCHAR | 0.0 | 11 | End of half, Field goal, First down, Missed field goal, Opp touchdown, Punt, QB kneel, Safety, Touchdown, Turnover, Turnover on downs |
| `order_sequence` | DOUBLE | 7.2 | 5,558 | range 1.0 .. 5921.0 |
| `start_time` | VARCHAR | 7.2 | 6,012 | e.g. 16:15:00, 16:15:00, 16:15:00 |
| `time_of_day` | VARCHAR | 12.6 | 1,042,318 | e.g. 13:17:35, 13:18:15, 13:18:55 |
| `stadium` | VARCHAR | 7.2 | 108 | e.g. 3COM Park, 3COM Park, 3COM Park |
| `weather` | VARCHAR | 8.0 | 5,962 | e.g. partly cloudy Temp: 68° F, Humidity: 63%, Wind: Southwest 12 MPH mph, partly cloudy Temp: 68° F, Humidity: 63%, Wind: Southwest 12 MPH mph, partly cloudy T |
| `nfl_api_id` | VARCHAR | 7.2 | 6,758 | e.g. 10160000-0176-70be-1375-299d463343f1, 10160000-0176-70be-1375-299d463343f1, 10160000-0176-70be-1375-299d463343f1 |
| `play_clock` | VARCHAR | 7.2 | 1 | 0 |
| `play_deleted` | DOUBLE | 7.2 | 2 | 0.0, 1.0 |
| `play_type_nfl` | VARCHAR | 7.2 | 18 | COMMENT, END_GAME, END_QUARTER, FIELD_GOAL, FREE_KICK, FUMBLE_RECOVERED_BY_OPPONENT, GAME_START, INTERCEPTION, KICK_OFF, PASS, PAT2, PENALTY, PUNT, RUSH, SACK,  |
| `special_teams_play` | DOUBLE | 7.2 | 2 | 0.0, 1.0 |
| `st_play_type` | VARCHAR | 100.0 | 1 | PENALTY |
| `end_clock_time` | VARCHAR | 86.2 | 161,819 | e.g. 11:28, 09:54, 08:12 |
| `end_yard_line` | VARCHAR | 93.8 | 1,739 | e.g. SF 27, SF 33, SF 35 |
| `fixed_drive` | DOUBLE | 0.0 | 38 | range 1.0 .. 38.0 |
| `fixed_drive_result` | VARCHAR | 0.0 | 9 | End of half, Field goal, Missed field goal, Opp touchdown, Punt, Safety, Touchdown, Turnover, Turnover on downs |
| `drive_real_start_time` | VARCHAR | 17.3 | 138,677 | e.g. 2003-09-07T13:06:08Z, 2003-09-07T13:06:08Z, 2003-09-07T13:06:08Z |
| `drive_play_count` | DOUBLE | 1.1 | 24 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 24.0 |
| `drive_time_of_possession` | VARCHAR | 1.1 | 683 | e.g. 1:53, 1:53, 1:53 |
| `drive_first_downs` | DOUBLE | 1.1 | 10 | 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0 |
| `drive_inside20` | DOUBLE | 1.1 | 2 | 0.0, 1.0 |
| `drive_ended_with_score` | DOUBLE | 1.1 | 2 | 0.0, 1.0 |
| `drive_quarter_start` | DOUBLE | 1.1 | 5 | 1.0, 2.0, 3.0, 4.0, 5.0 |
| `drive_quarter_end` | DOUBLE | 1.1 | 6 | 1.0, 2.0, 3.0, 4.0, 5.0, 6.0 |
| `drive_yards_penalized` | DOUBLE | 8.2 | 107 | range -50.0 .. 77.0 |
| `drive_start_transition` | VARCHAR | 1.4 | 32 | e.g. Punt, Punt, Punt |
| `drive_end_transition` | VARCHAR | 1.4 | 35 | e.g. Punt, Punt, Punt |
| `drive_game_clock_start` | VARCHAR | 1.1 | 1,500 | e.g. 15:00, 15:00, 15:00 |
| `drive_game_clock_end` | VARCHAR | 1.1 | 1,500 | e.g. 13:07, 13:07, 13:07 |
| `drive_start_yard_line` | VARCHAR | 1.2 | 1,600 | e.g. PHI 23, PHI 23, PHI 23 |
| `drive_end_yard_line` | VARCHAR | 1.2 | 1,601 | e.g. PHI 29, PHI 29, PHI 29 |
| `drive_play_id_started` | DOUBLE | 1.1 | 5,038 | range 10.0 .. 40540.0 |
| `drive_play_id_ended` | DOUBLE | 1.1 | 5,163 | range 34.0 .. 41380.0 |
| `away_score` | INTEGER | 0.0 | 55 | range 0 .. 59 |
| `home_score` | INTEGER | 0.0 | 61 | range 0 .. 70 |
| `location` | VARCHAR | 0.0 | 2 | Home, Neutral |
| `result` | INTEGER | 0.0 | 100 | range -49 .. 59 |
| `total` | INTEGER | 0.0 | 93 | range 3 .. 106 |
| `spread_line` | DOUBLE | 0.0 | 79 | range -19.0 .. 27.0 |
| `total_line` | DOUBLE | 0.0 | 64 | range 28.5 .. 63.5 |
| `div_game` | INTEGER | 0.0 | 2 | 0, 1 |
| `roof` | VARCHAR | 0.0 | 4 | closed, dome, open, outdoors |
| `surface` | VARCHAR | 0.0 | 10 | , a_turf, astroplay, astroturf, dessograss, fieldturf, grass, grass , matrixturf, sportturf |
| `temp` | INTEGER | 28.4 | 106 | range -6 .. 109 |
| `wind` | INTEGER | 28.4 | 38 | range 0 .. 71 |
| `home_coach` | VARCHAR | 0.0 | 173 | e.g. Andy Reid, Andy Reid, Andy Reid |
| `away_coach` | VARCHAR | 0.0 | 173 | e.g. Vince Tobin, Vince Tobin, Vince Tobin |
| `stadium_id` | VARCHAR | 0.0 | 62 | e.g. PHI99, PHI99, PHI99 |
| `game_stadium` | VARCHAR | 0.0 | 99 | e.g. Veterans Stadium, Veterans Stadium, Veterans Stadium |
| `aborted_play` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `success` | DOUBLE | 1.1 | 2 | 0.0, 1.0 |
| `passer` | VARCHAR | 55.4 | 845 | e.g. D.Pederson, D.Pederson, J.Plummer |
| `passer_jersey_number` | INTEGER | 58.5 | 64 | range 0 .. 92 |
| `rusher` | VARCHAR | 69.8 | 2,561 | e.g. D.Staley, A.Murrell, A.Murrell |
| `rusher_jersey_number` | INTEGER | 71.5 | 98 | range 0 .. 99 |
| `receiver` | VARCHAR | 60.5 | 3,071 | e.g. D.Staley, B.Finneran, F.Sanders |
| `receiver_jersey_number` | INTEGER | 63.1 | 99 | range 0 .. 99 |
| `pass` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `rush` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `first_down` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `special` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `play` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `passer_id` | VARCHAR | 55.4 | 877 | e.g. 00-0012726, 00-0012726, 00-0013042 |
| `rusher_id` | VARCHAR | 69.8 | 2,820 | e.g. 00-0015523, 00-0011869, 00-0011869 |
| `receiver_id` | VARCHAR | 60.5 | 3,513 | e.g. 00-0015523, 00-0005231, 00-0014328 |
| `name` | VARCHAR | 25.2 | 2,646 | e.g. D.Pederson, D.Staley, D.Pederson |
| `jersey_number` | INTEGER | 31.4 | 97 | range 0 .. 99 |
| `id` | VARCHAR | 25.2 | 2,909 | e.g. 00-0012726, 00-0015523, 00-0012726 |
| `fantasy_player_name` | VARCHAR | 34.6 | 3,845 | e.g. D.Staley, D.Staley, B.Finneran |
| `fantasy_player_id` | VARCHAR | 34.6 | 4,086 | e.g. 00-0015523, 00-0015523, 00-0005231 |
| `fantasy` | VARCHAR | 28.8 | 3,771 | e.g. D.Staley, D.Staley, B.Finneran |
| `fantasy_id` | VARCHAR | 28.8 | 4,287 | e.g. 00-0015523, 00-0015523, 00-0005231 |
| `out_of_bounds` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `home_opening_kickoff` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `qb_epa` | DOUBLE | 1.1 | 1,111,929 | range -13.58485902735265 .. 9.579868719680235 |
| `xyac_epa` | DOUBLE | 73.9 | 333,597 | range -3.1816879600764634 .. 13.028142577118448 |
| `xyac_mean_yardage` | DOUBLE | 73.9 | 242,729 | range 0.21028878977813292 .. 32.64060694776708 |
| `xyac_median_yardage` | DOUBLE | 73.9 | 38 | range 0.0 .. 48.0 |
| `xyac_success` | DOUBLE | 73.9 | 175,349 | range 0.0 .. 1.0 |
| `xyac_fd` | DOUBLE | 73.9 | 176,574 | range 0.0 .. 1.0 |
| `xpass` | DOUBLE | 43.2 | 692,298 | range 0.01067630760371685 .. 0.998187243938446 |
| `pass_oe` | DOUBLE | 44.8 | 682,616 | range -99.53818917274475 .. 97.99505732953548 |
