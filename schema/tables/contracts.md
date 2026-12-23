# `contracts`

- **Rows:** 51,793
- **Seasons:** n/a (not season-scoped)
- **Grain:** one row per player-contract
- **Source:** `nflreadpy.load_contracts`
- **Notes:** OverTheCap sourced; sparse before ~2013.

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `player` | VARCHAR | 0.0 | 12,602 | e.g. Joe Burrow, Aaron Rodgers, Josh Allen |
| `position` | VARCHAR | 0.0 | 18 | C, CB, ED, FB, IDL, K, LB, LG, LS, LT, P, QB, RB, RG, RT, S, TE, WR |
| `team` | VARCHAR | 0.0 | 901 | e.g. Bengals, GB/NYJ, Bills |
| `is_active` | BOOLEAN | 0.0 | 2 | False, True |
| `year_signed` | INTEGER | 0.0 | 44 | range 0 .. 2026 |
| `years` | INTEGER | 0.1 | 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `value` | DOUBLE | 0.0 | 7,211 | range 0.0 .. 450.0 |
| `apy` | DOUBLE | 0.0 | 7,292 | range 0.0 .. 64.0 |
| `guaranteed` | DOUBLE | 0.0 | 5,333 | range 0.0 .. 230.0 |
| `apy_cap_pct` | DOUBLE | 0.0 | 193 | range 0.0 .. 0.245 |
| `inflated_value` | DOUBLE | 0.0 | 10,554 | range 0.0 .. 683.854692 |
| `inflated_apy` | DOUBLE | 0.0 | 10,164 | range 0.0 .. 73.692171 |
| `inflated_guaranteed` | DOUBLE | 0.0 | 8,716 | range 0.0 .. 332.737752 |
| `player_page` | VARCHAR | 0.0 | 12,861 | e.g. https://overthecap.com/player/joe-burrow/8741/, https://overthecap.com/player/aaron-rodgers/1085/, https://overthecap.com/player/josh-allen/6892/ |
| `otc_id` | INTEGER | 0.0 | 12,861 | range 1 .. 13856 |
| `gsis_id` | VARCHAR | 8.1 | 10,393 | e.g. 00-0036442, 00-0023459, 00-0034857 |
| `date_of_birth` | VARCHAR | 27.7 | 4,721 | e.g. November 29, 1988, March 28, 1991, October 10, 1969 |
| `height` | VARCHAR | 3.6 | 43 | e.g. 6'4", 6'2", 6'5" |
| `weight` | VARCHAR | 3.7 | 225 | e.g. 215, 225, 233 |
| `college` | VARCHAR | 2.5 | 665 | e.g. LSU, California, Wyoming |
| `draft_year` | INTEGER | 1.7 | 42 | range 1983 .. 20211 |
| `draft_round` | INTEGER | 57.2 | 7 | 1, 2, 3, 4, 5, 6, 7 |
| `draft_overall` | INTEGER | 57.2 | 263 | range 0 .. 262 |
| `draft_team` | VARCHAR | 3.2 | 32 | e.g. Bengals, Packers, Bills |
| `cols` | VARCHAR | 11.4 | 8,590 | e.g. "shape: (14,)\nSeries: '' [struct[13]]\n[\n\t{\"2020\",\"Bengals\",0.61,5.970025,0.0,0.61,6.580025,0.032,24.4901,null,null,null,0.0}\n\t{\"2021\",\"Bengals |
