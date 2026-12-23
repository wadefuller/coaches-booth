# `game_results`

- **Rows:** 7,276
- **Seasons:** 1999-2025
- **Grain:** derived view -- see views.py

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `game_id` | VARCHAR | 0.0 | 7,276 | e.g. 1999_01_MIN_ATL, 1999_01_KC_CHI, 1999_01_PIT_CLE |
| `season` | INTEGER | 0.0 | 27 | range 1999 .. 2025 |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `game_type` | VARCHAR | 0.0 | 5 | CON, DIV, REG, SB, WC |
| `is_regular_season` | BOOLEAN | 0.0 | 2 | False, True |
| `is_playoff` | BOOLEAN | 0.0 | 2 | False, True |
| `game_date` | DATE | 0.0 | 1,422 | range 1999-09-12 .. 2026-02-08 |
| `weekday` | VARCHAR | 0.0 | 7 | Friday, Monday, Saturday, Sunday, Thursday, Tuesday, Wednesday |
| `gametime` | VARCHAR | 3.6 | 56 | e.g. 13:00, 13:00, 13:00 |
| `home_team` | VARCHAR | 0.0 | 35 | e.g. ATL, CHI, CLE |
| `away_team` | VARCHAR | 0.0 | 35 | e.g. MIN, KC, PIT |
| `home_score` | INTEGER | 0.0 | 61 | range 0 .. 70 |
| `away_score` | INTEGER | 0.0 | 55 | range 0 .. 59 |
| `home_margin` | INTEGER | 0.0 | 100 | range -49 .. 59 |
| `margin` | INTEGER | 0.0 | 54 | range 0 .. 59 |
| `winning_team` | VARCHAR | 0.2 | 35 | e.g. MIN, CHI, PIT |
| `losing_team` | VARCHAR | 0.2 | 35 | e.g. ATL, KC, CLE |
| `is_tie` | BOOLEAN | 0.0 | 2 | False, True |
| `total_points` | INTEGER | 0.0 | 93 | range 3 .. 106 |
| `spread_line` | DOUBLE | 0.0 | 79 | range -19.0 .. 27.0 |
| `total_line` | DOUBLE | 0.0 | 64 | range 28.5 .. 63.5 |
| `home_moneyline` | INTEGER | 27.2 | 822 | range -5000 .. 1100 |
| `away_moneyline` | INTEGER | 27.2 | 827 | range -1800 .. 2173 |
| `home_covered` | BOOLEAN | 0.0 | 2 | False, True |
| `went_over` | BOOLEAN | 0.0 | 2 | False, True |
| `is_division_game` | BOOLEAN | 0.0 | 2 | False, True |
| `went_to_overtime` | BOOLEAN | 0.0 | 2 | False, True |
| `roof` | VARCHAR | 0.0 | 4 | closed, dome, open, outdoors |
| `surface` | VARCHAR | 0.0 | 10 | , a_turf, astroplay, astroturf, dessograss, fieldturf, grass, grass , matrixturf, sportturf |
| `temp` | INTEGER | 28.4 | 106 | range -6 .. 109 |
| `wind` | INTEGER | 28.4 | 38 | range 0 .. 71 |
| `stadium` | VARCHAR | 0.0 | 99 | e.g. Georgia Dome, Soldier Field, Cleveland Browns Stadium |
| `location` | VARCHAR | 0.0 | 2 | Home, Neutral |
| `home_rest` | INTEGER | 0.0 | 12 | 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16 |
| `away_rest` | INTEGER | 0.0 | 14 | 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 21 |
| `home_coach` | VARCHAR | 0.0 | 173 | e.g. Dan Reeves, Dick Jauron, Chris Palmer |
| `away_coach` | VARCHAR | 0.0 | 173 | e.g. Dennis Green, Gunther Cunningham, Bill Cowher |
| `referee` | VARCHAR | 0.0 | 91 | e.g. Gerry Austin, Phil Luckett, Bob McElwee |
| `home_qb_id` | VARCHAR | 0.0 | 319 | e.g. 00-0002876, 00-0010560, 00-0004230 |
| `home_qb_name` | VARCHAR | 0.0 | 322 | e.g. Chris Chandler, Shane Matthews, Ty Detmer |
| `away_qb_id` | VARCHAR | 0.0 | 335 | e.g. 00-0003761, 00-0006300, 00-0015700 |
| `away_qb_name` | VARCHAR | 0.0 | 337 | e.g. Randall Cunningham, Elvis Grbac, Kordell Stewart |
| `old_game_id` | VARCHAR | 0.0 | 7,276 | e.g. 1999091210, 1999091206, 1999091213 |
