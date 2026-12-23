# `draft_picks`

- **Rows:** 6,897
- **Seasons:** 1999-2025
- **Grain:** one row per (season, pick)
- **Source:** `nflreadpy.load_draft_picks`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `season` | INTEGER | 0.0 | 27 | range 1999 .. 2025 |
| `round` | INTEGER | 0.0 | 7 | 1, 2, 3, 4, 5, 6, 7 |
| `pick` | INTEGER | 0.0 | 262 | range 1 .. 262 |
| `team` | VARCHAR | 0.0 | 35 | e.g. CLE, PHI, CIN |
| `gsis_id` | VARCHAR | 4.5 | 6,584 | e.g. 00-0003535, 00-0011022, 00-0015082 |
| `pfr_player_id` | VARCHAR | 4.1 | 6,613 | e.g. CoucTi00, McNaDo00, SmitAk00 |
| `cfb_player_id` | VARCHAR | 16.8 | 5,735 | e.g. tim-couch-1, donovan-mcnabb-1, akili-smith-1 |
| `pfr_player_name` | VARCHAR | 0.0 | 6,799 | e.g. Tim Couch, Donovan McNabb, Akili Smith |
| `hof` | BOOLEAN | 0.0 | 2 | False, True |
| `position` | VARCHAR | 0.0 | 25 | C, CB, DB, DE, DL, DT, FB, FS, G, ILB, K, LB, LS, NT, OL, OLB, OT, P, QB, RB, S, SAF, T, TE, WR |
| `category` | VARCHAR | 0.0 | 12 | DB, DL, FS, K, LB, LS, OL, P, QB, RB, TE, WR |
| `side` | VARCHAR | 0.0 | 3 | D, O, S |
| `college` | VARCHAR | 0.0 | 325 | e.g. Kentucky, Syracuse, Oregon |
| `age` | INTEGER | 4.2 | 10 | 20, 21, 22, 23, 24, 25, 26, 27, 28, 29 |
| `to` | INTEGER | 8.9 | 27 | range 1999 .. 2025 |
| `allpro` | INTEGER | 0.0 | 9 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| `probowls` | INTEGER | 0.0 | 15 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15 |
| `seasons_started` | INTEGER | 0.0 | 20 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 21 |
| `w_av` | INTEGER | 8.9 | 131 | range -4 .. 184 |
| `car_av` | BOOLEAN | 100.0 | 0 | e.g.  |
| `dr_av` | INTEGER | 15.2 | 119 | range -4 .. 168 |
| `games` | INTEGER | 8.9 | 246 | range 0 .. 335 |
| `pass_completions` | INTEGER | 8.9 | 215 | range 0 .. 7753 |
| `pass_attempts` | INTEGER | 8.9 | 228 | range 0 .. 12050 |
| `pass_yards` | INTEGER | 8.9 | 303 | range -8 .. 89214 |
| `pass_tds` | INTEGER | 8.9 | 113 | range 0 .. 649 |
| `pass_ints` | INTEGER | 8.9 | 89 | range 0 .. 244 |
| `rush_atts` | INTEGER | 8.9 | 431 | range 0 .. 3735 |
| `rush_yards` | INTEGER | 8.9 | 688 | range -30 .. 16000 |
| `rush_tds` | INTEGER | 8.9 | 73 | range 0 .. 145 |
| `receptions` | INTEGER | 8.9 | 432 | range 0 .. 1432 |
| `rec_yards` | INTEGER | 8.9 | 1,114 | range -20 .. 17492 |
| `rec_tds` | INTEGER | 8.9 | 78 | range 0 .. 121 |
| `def_solo_tackles` | INTEGER | 36.5 | 553 | range 1 .. 1172 |
| `def_ints` | INTEGER | 78.9 | 44 | range 1 .. 64 |
| `def_sacks` | DOUBLE | 71.3 | 168 | range 0.5 .. 159.5 |
