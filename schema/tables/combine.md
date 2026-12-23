# `combine`

- **Rows:** 8,649
- **Seasons:** 2000-2025
- **Grain:** one row per (season, player)
- **Source:** `nflreadpy.load_combine`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `season` | INTEGER | 0.0 | 26 | range 2000 .. 2025 |
| `draft_year` | DOUBLE | 35.8 | 26 | range 2000.0 .. 2025.0 |
| `draft_team` | VARCHAR | 35.8 | 37 | e.g. New York Jets, Seattle Seahawks, Kansas City Chiefs |
| `draft_round` | DOUBLE | 35.8 | 7 | 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0 |
| `draft_ovr` | DOUBLE | 35.8 | 261 | range 1.0 .. 262.0 |
| `pfr_id` | VARCHAR | 17.1 | 7,155 | e.g. AbraJo00, AlexSh00, AlfoDa20 |
| `cfb_id` | VARCHAR | 17.5 | 7,128 | e.g. shaun-alexander-1, lavar-arrington-1, john-baker-3 |
| `player_name` | VARCHAR | 0.0 | 8,503 | e.g. John Abraham, Shaun Alexander, Darnell Alford |
| `pos` | VARCHAR | 0.0 | 25 | C, CB, CB/WR, DB, DE, DL, DT, EDGE, FB, G, ILB, K, LB, LS, OG, OL, OLB, OT, P, QB, RB, S, SAF, TE, WR |
| `school` | VARCHAR | 0.0 | 356 | e.g. South Carolina, Alabama, Boston Col. |
| `ht` | VARCHAR | 0.3 | 19 | 5-10, 5-11, 5-4, 5-5, 5-6, 5-7, 5-8, 5-9, 6-0, 6-1, 6-10, 6-2, 6-3, 6-4, 6-5, 6-6, 6-7, 6-8, 6-9 |
| `wt` | DOUBLE | 0.3 | 210 | range 144.0 .. 384.0 |
| `forty` | DOUBLE | 9.2 | 161 | range 4.21 .. 6.05 |
| `bench` | DOUBLE | 38.3 | 45 | range 2.0 .. 49.0 |
| `vertical` | DOUBLE | 23.7 | 58 | range 17.5 .. 46.5 |
| `broad_jump` | DOUBLE | 24.8 | 64 | range 74.0 .. 147.0 |
| `cone` | DOUBLE | 41.9 | 229 | range 6.28 .. 9.12 |
| `shuttle` | DOUBLE | 40.2 | 154 | range 3.73 .. 5.56 |
