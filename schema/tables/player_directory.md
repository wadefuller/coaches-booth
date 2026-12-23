# `player_directory`

- **Rows:** 25,039
- **Seasons:** n/a (not season-scoped)
- **Grain:** derived view -- see views.py

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `gsis_id` | VARCHAR | 0.0 | 25,039 | e.g. 00-0028830, 00-0038389, 00-0031021 |
| `display_name` | VARCHAR | 0.0 | 23,988 | e.g. Isaako Aaitui, Israel Abanikanda, Jared Abbrederis |
| `position` | VARCHAR | 0.0 | 25 | C, CB, DB, DE, DL, DT, FB, FS, G, ILB, K, LB, LS, MLB, NT, OL, OLB, OT, P, QB, RB, S, SAF, TE, WR |
| `status` | VARCHAR | 0.0 | 13 | ACT, CUT, DEV, EXE, INA, NWT, PUP, RES, RET, RLS, RSN, RSR, SUS |
| `college_name` | VARCHAR | 0.0 | 4,071 | e.g. UNLV, Pittsburgh, Wisconsin |
| `birth_date` | VARCHAR | 0.1 | 14,308 | e.g. 1987-01-25, 2002-10-05, 1990-12-17 |
| `first_season` | INTEGER | 54.6 | 27 | range 1999 .. 2025 |
| `last_season` | INTEGER | 54.6 | 27 | range 1999 .. 2025 |
| `games_played` | BIGINT | 0.0 | 261 | range 0 .. 383 |
| `teams` | VARCHAR[] | 0.0 | 3,787 | e.g. ['MIA'], ['NYJ'], ['DET', 'GB'] |
| `pfr_id` | VARCHAR | 9.9 | 22,555 | e.g. AaitIs00, AbanIs00, AbbrJa00 |
| `espn_id` | VARCHAR | 33.0 | 16,767 | e.g. 14856, 4429202, 16836 |
| `pff_id` | VARCHAR | 55.1 | 11,250 | e.g. 6998, 122999, 8811 |
| `otc_id` | VARCHAR | 62.7 | 9,341 | e.g. 2535, 10967, 3115 |
| `esb_id` | VARCHAR | 0.0 | 25,038 | e.g. AAI622937, ABA159567, ABB650964 |
