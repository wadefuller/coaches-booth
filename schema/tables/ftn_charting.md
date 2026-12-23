# `ftn_charting`

- **Rows:** 185,215
- **Seasons:** 2022-2025
- **Grain:** one row per (nflverse_game_id, nflverse_play_id)
- **Source:** `nflreadpy.load_ftn_charting`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `ftn_game_id` | INTEGER | 0.0 | 1,139 | range 5879 .. 7018 |
| `nflverse_game_id` | VARCHAR | 0.0 | 1,139 | e.g. 2022_01_BUF_LA, 2022_01_BUF_LA, 2022_01_BUF_LA |
| `season` | INTEGER | 0.0 | 4 | 2022, 2023, 2024, 2025 |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `ftn_play_id` | INTEGER | 0.0 | 185,215 | range 963918 .. 1153341 |
| `nflverse_play_id` | INTEGER | 0.0 | 5,055 | range 38 .. 5504 |
| `starting_hash` | VARCHAR | 2.6 | 4 | 0, L, M, R |
| `qb_location` | VARCHAR | 2.6 | 5 |  S, 0, P, S, U |
| `n_offense_backfield` | INTEGER | 2.0 | 8 | 0, 1, 2, 3, 4, 5, 8, 9 |
| `n_defense_box` | INTEGER | 0.0 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `is_no_huddle` | BOOLEAN | 0.0 | 2 | False, True |
| `is_motion` | BOOLEAN | 0.0 | 2 | False, True |
| `is_play_action` | BOOLEAN | 0.0 | 2 | False, True |
| `is_screen_pass` | BOOLEAN | 0.0 | 2 | False, True |
| `is_rpo` | BOOLEAN | 0.0 | 2 | False, True |
| `is_trick_play` | BOOLEAN | 0.0 | 2 | False, True |
| `is_qb_out_of_pocket` | BOOLEAN | 0.0 | 2 | False, True |
| `is_interception_worthy` | BOOLEAN | 0.0 | 2 | False, True |
| `is_throw_away` | BOOLEAN | 0.0 | 2 | False, True |
| `read_thrown` | VARCHAR | 11.9 | 7 |  CHK, 0, 1, 2, CHK, DES, SD |
| `is_catchable_ball` | BOOLEAN | 0.0 | 2 | False, True |
| `is_contested_ball` | BOOLEAN | 0.0 | 2 | False, True |
| `is_created_reception` | BOOLEAN | 0.0 | 2 | False, True |
| `is_drop` | BOOLEAN | 0.0 | 2 | False, True |
| `is_qb_sneak` | BOOLEAN | 0.0 | 2 | False, True |
| `n_blitzers` | INTEGER | 0.0 | 7 | 0, 1, 2, 3, 4, 5, 6 |
| `n_pass_rushers` | INTEGER | 0.8 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 44, 45 |
| `is_qb_fault_sack` | BOOLEAN | 0.0 | 2 | False, True |
| `date_pulled` | TIMESTAMP WITH TIME ZONE | 0.0 | 31 | e.g. 2024-09-06 16:50:14.696374-07:00, 2024-09-06 16:50:14.696374-07:00, 2024-09-06 16:50:14.696374-07:00 |
