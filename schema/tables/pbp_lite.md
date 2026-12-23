# `pbp_lite`

- **Rows:** 1,279,628
- **Seasons:** 1999-2025
- **Grain:** derived view -- see views.py

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `game_id` | VARCHAR | 0.0 | 7,273 | e.g. 1999_01_ARI_PHI, 1999_01_ARI_PHI, 1999_01_ARI_PHI |
| `play_id` | DOUBLE | 0.0 | 5,909 | range 1.0 .. 41380.0 |
| `season` | INTEGER | 0.0 | 27 | range 1999 .. 2025 |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `season_type` | VARCHAR | 0.0 | 2 | POST, REG |
| `posteam` | VARCHAR | 5.0 | 33 | e.g. PHI, PHI, PHI |
| `defteam` | VARCHAR | 5.0 | 32 | e.g. ARI, ARI, ARI |
| `home_team` | VARCHAR | 0.0 | 32 | e.g. PHI, PHI, PHI |
| `away_team` | VARCHAR | 0.0 | 32 | e.g. ARI, ARI, ARI |
| `qtr` | DOUBLE | 0.0 | 6 | 1.0, 2.0, 3.0, 4.0, 5.0, 6.0 |
| `down` | DOUBLE | 15.6 | 4 | 1.0, 2.0, 3.0, 4.0 |
| `ydstogo` | DOUBLE | 0.0 | 49 | range 0.0 .. 50.0 |
| `yardline_100` | DOUBLE | 6.5 | 99 | range 1.0 .. 99.0 |
| `game_seconds_remaining` | DOUBLE | 0.1 | 3,601 | range 0.0 .. 3600.0 |
| `half_seconds_remaining` | DOUBLE | 0.1 | 1,801 | range 0.0 .. 1800.0 |
| `score_differential` | DOUBLE | 5.0 | 114 | range -59.0 .. 59.0 |
| `posteam_score` | DOUBLE | 5.0 | 65 | range 0.0 .. 70.0 |
| `defteam_score` | DOUBLE | 5.0 | 63 | range 0.0 .. 70.0 |
| `play_type` | VARCHAR | 3.4 | 9 | extra_point, field_goal, kickoff, no_play, pass, punt, qb_kneel, qb_spike, run |
| `play_description` | VARCHAR | 0.0 | 1,165,139 | e.g. C.Jacke kicks 68 yards from ARI 30 to PHI 2. A.Rossum to PHI 23 for 21 yards (P.Sapp)., (15:00) D.Pederson pass incomplete to D.Staley (A.Williams)., (15:0 |
| `yards_gained` | DOUBLE | 3.1 | 132 | range -38.0 .. 99.0 |
| `epa` | DOUBLE | 1.1 | 1,111,933 | range -13.58485902735265 .. 9.579868719680235 |
| `wpa` | DOUBLE | 1.4 | 861,956 | range -0.9999530697241426 .. 0.9998688755877083 |
| `success` | DOUBLE | 1.1 | 2 | 0.0, 1.0 |
| `air_yards` | DOUBLE | 71.1 | 122 | range -93.0 .. 78.0 |
| `yards_after_catch` | DOUBLE | 81.9 | 112 | range -72.0 .. 91.0 |
| `passer_player_id` | VARCHAR | 58.9 | 879 | e.g. 00-0012726, 00-0012726, 00-0013042 |
| `passer_player_name` | VARCHAR | 58.9 | 918 | e.g. D.Pederson, D.Pederson, J.Plummer |
| `rusher_player_id` | VARCHAR | 69.1 | 2,604 | e.g. 00-0015523, 00-0011869, 00-0011869 |
| `rusher_player_name` | VARCHAR | 69.1 | 2,500 | e.g. D.Staley, A.Murrell, A.Murrell |
| `receiver_player_id` | VARCHAR | 65.6 | 3,513 | e.g. 00-0015523, 00-0005231, 00-0014328 |
| `receiver_player_name` | VARCHAR | 65.6 | 3,316 | e.g. D.Staley, B.Finneran, F.Sanders |
| `pass_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `rush_attempt` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `complete_pass` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `incomplete_pass` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `interception` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `sack` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `fumble_lost` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `touchdown` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `pass_touchdown` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `rush_touchdown` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `first_down` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `penalty` | DOUBLE | 3.1 | 2 | 0.0, 1.0 |
| `shotgun` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `no_huddle` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `qb_dropback` | DOUBLE | 3.4 | 2 | 0.0, 1.0 |
| `qb_scramble` | DOUBLE | 0.0 | 2 | 0.0, 1.0 |
| `field_goal_result` | VARCHAR | 97.8 | 3 | blocked, made, missed |
| `kick_distance` | DOUBLE | 84.4 | 90 | range -2.0 .. 90.0 |
| `is_red_zone` | BOOLEAN | 6.5 | 2 | False, True |
| `is_inside_ten` | BOOLEAN | 6.5 | 2 | False, True |
| `is_third_down` | BOOLEAN | 15.6 | 2 | False, True |
| `is_late_down` | BOOLEAN | 15.6 | 2 | False, True |
| `is_two_minute` | BOOLEAN | 0.1 | 2 | False, True |
| `is_clutch` | BOOLEAN | 1.8 | 2 | False, True |
| `is_short_yardage` | BOOLEAN | 0.0 | 2 | False, True |
