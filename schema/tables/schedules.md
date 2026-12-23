# `schedules`

- **Rows:** 7,276
- **Seasons:** 1999-2025
- **Grain:** one row per game_id
- **Source:** `nflreadpy.load_schedules`
- **Notes:** Carries spread_line, total_line, roof, surface, and old_game_id.

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `game_id` | VARCHAR | 0.0 | 7,276 | e.g. 1999_01_MIN_ATL, 1999_01_KC_CHI, 1999_01_PIT_CLE |
| `season` | INTEGER | 0.0 | 27 | range 1999 .. 2025 |
| `game_type` | VARCHAR | 0.0 | 5 | CON, DIV, REG, SB, WC |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `gameday` | VARCHAR | 0.0 | 1,422 | e.g. 1999-09-12, 1999-09-12, 1999-09-12 |
| `weekday` | VARCHAR | 0.0 | 7 | Friday, Monday, Saturday, Sunday, Thursday, Tuesday, Wednesday |
| `gametime` | VARCHAR | 3.6 | 56 | e.g. 13:00, 13:00, 13:00 |
| `away_team` | VARCHAR | 0.0 | 35 | e.g. MIN, KC, PIT |
| `away_score` | INTEGER | 0.0 | 55 | range 0 .. 59 |
| `home_team` | VARCHAR | 0.0 | 35 | e.g. ATL, CHI, CLE |
| `home_score` | INTEGER | 0.0 | 61 | range 0 .. 70 |
| `location` | VARCHAR | 0.0 | 2 | Home, Neutral |
| `result` | INTEGER | 0.0 | 100 | range -49 .. 59 |
| `total` | INTEGER | 0.0 | 93 | range 3 .. 106 |
| `overtime` | INTEGER | 0.0 | 2 | 0, 1 |
| `old_game_id` | VARCHAR | 0.0 | 7,276 | e.g. 1999091210, 1999091206, 1999091213 |
| `gsis` | INTEGER | 0.0 | 7,276 | range 588 .. 1999101011 |
| `nfl_detail_id` | VARCHAR | 96.3 | 272 | e.g. 10160000-0585-0395-7f87-0c3334b38e2e, 10160000-0585-0480-6b01-c3eef69858d5, 10160000-0585-05c2-6453-a2e392056a4d |
| `pfr` | VARCHAR | 0.0 | 7,276 | e.g. 199909120atl, 199909120chi, 199909120cle |
| `pff` | INTEGER | 37.3 | 4,564 | range 731 .. 28689 |
| `espn` | VARCHAR | 0.0 | 7,264 | e.g. 190912001, 190912003, 190912005 |
| `ftn` | INTEGER | 77.3 | 1,654 | range 5058 .. 7011 |
| `away_rest` | INTEGER | 0.0 | 14 | 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 21 |
| `home_rest` | INTEGER | 0.0 | 12 | 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16 |
| `away_moneyline` | INTEGER | 27.2 | 827 | range -1800 .. 2173 |
| `home_moneyline` | INTEGER | 27.2 | 822 | range -5000 .. 1100 |
| `spread_line` | DOUBLE | 0.0 | 79 | range -19.0 .. 27.0 |
| `away_spread_odds` | INTEGER | 27.2 | 63 | range -137 .. 138 |
| `home_spread_odds` | INTEGER | 27.2 | 63 | range -146 .. 126 |
| `total_line` | DOUBLE | 0.0 | 64 | range 28.5 .. 63.5 |
| `under_odds` | INTEGER | 27.3 | 39 | range -125 .. 113 |
| `over_odds` | INTEGER | 27.3 | 40 | range -125 .. 113 |
| `div_game` | INTEGER | 0.0 | 2 | 0, 1 |
| `roof` | VARCHAR | 0.0 | 4 | closed, dome, open, outdoors |
| `surface` | VARCHAR | 0.0 | 10 | , a_turf, astroplay, astroturf, dessograss, fieldturf, grass, grass , matrixturf, sportturf |
| `temp` | INTEGER | 28.4 | 106 | range -6 .. 109 |
| `wind` | INTEGER | 28.4 | 38 | range 0 .. 71 |
| `away_qb_id` | VARCHAR | 0.0 | 335 | e.g. 00-0003761, 00-0006300, 00-0015700 |
| `home_qb_id` | VARCHAR | 0.0 | 319 | e.g. 00-0002876, 00-0010560, 00-0004230 |
| `away_qb_name` | VARCHAR | 0.0 | 337 | e.g. Randall Cunningham, Elvis Grbac, Kordell Stewart |
| `home_qb_name` | VARCHAR | 0.0 | 322 | e.g. Chris Chandler, Shane Matthews, Ty Detmer |
| `away_coach` | VARCHAR | 0.0 | 173 | e.g. Dennis Green, Gunther Cunningham, Bill Cowher |
| `home_coach` | VARCHAR | 0.0 | 173 | e.g. Dan Reeves, Dick Jauron, Chris Palmer |
| `referee` | VARCHAR | 0.0 | 91 | e.g. Gerry Austin, Phil Luckett, Bob McElwee |
| `stadium_id` | VARCHAR | 0.0 | 62 | e.g. ATL00, CHI98, CLE00 |
| `stadium` | VARCHAR | 0.0 | 99 | e.g. Georgia Dome, Soldier Field, Cleveland Browns Stadium |
