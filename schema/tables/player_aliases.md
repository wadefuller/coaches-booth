# `player_aliases`

- **Rows:** 59,656
- **Seasons:** n/a (not season-scoped)
- **Grain:** derived view -- see views.py

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `alias` | VARCHAR | 0.0 | 49,373 | e.g. a adams, a adams, a adams |
| `gsis_id` | VARCHAR | 0.0 | 25,039 | e.g. 00-0032637, 00-0029271, 00-0029831 |
| `is_primary` | BOOLEAN | 0.0 | 2 | False, True |
| `display_name` | VARCHAR | 0.0 | 23,988 | e.g. Andrew Adams, Joe Adams, Aaron Adams |
| `position` | VARCHAR | 0.0 | 25 | C, CB, DB, DE, DL, DT, FB, FS, G, ILB, K, LB, LS, MLB, NT, OL, OLB, OT, P, QB, RB, S, SAF, TE, WR |
| `first_season` | INTEGER | 55.8 | 27 | range 1999 .. 2025 |
| `last_season` | INTEGER | 55.8 | 27 | range 1999 .. 2025 |
| `games_played` | BIGINT | 0.0 | 261 | range 0 .. 383 |
| `alias_share_count` | BIGINT | 0.0 | 41 | range 1 .. 56 |
