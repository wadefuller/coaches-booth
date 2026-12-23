# `depth_charts`

- **Rows:** 1,423,400
- **Seasons:** 2001-2024
- **Grain:** one row per (season, week, team, position, depth slot)
- **Source:** `nflreadpy.load_depth_charts`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `season` | INTEGER | 38.9 | 24 | 2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024 |
| `club_code` | VARCHAR | 38.9 | 35 | e.g. ATL, ATL, ATL |
| `week` | INTEGER | 39.3 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `game_type` | VARCHAR | 38.9 | 6 | CON, DIV, REG, SB, SBBYE, WC |
| `depth_team` | VARCHAR | 38.9 | 3 | 1, 2, 3 |
| `last_name` | VARCHAR | 38.9 | 5,045 | e.g. Ambrose, Ambrose, Ambrose |
| `first_name` | VARCHAR | 38.9 | 3,049 | e.g. Ashley, Ashley, Ashley |
| `football_name` | VARCHAR | 38.9 | 2,974 | e.g. Ashley, Ashley, Ashley |
| `formation` | VARCHAR | 38.9 | 3 | Defense, Offense, Special Teams |
| `gsis_id` | VARCHAR | 0.4 | 11,678 | e.g. 00-0000261, 00-0000261, 00-0000261 |
| `jersey_number` | VARCHAR | 39.0 | 100 | e.g. 43, 43, 43 |
| `position` | VARCHAR | 38.9 | 26 | e.g. CB, CB, CB |
| `elias_id` | VARCHAR | 38.9 | 10,869 | e.g. AMB266360, AMB266360, AMB266360 |
| `depth_position` | VARCHAR | 38.9 | 179 | e.g. RCB, RCB, RCB |
| `full_name` | VARCHAR | 38.9 | 10,657 | e.g. Ashley Ambrose, Ashley Ambrose, Ashley Ambrose |
| `dt` | VARCHAR | 61.1 | 221 | e.g. 2026-03-14T07:32:09Z, 2026-03-14T07:32:09Z, 2026-03-14T07:32:09Z |
| `team` | VARCHAR | 61.1 | 32 | e.g. ARI, ARI, ARI |
| `player_name` | VARCHAR | 61.1 | 3,220 | e.g. Josh Sweat, Roy Lopez, Walter Nolen III |
| `espn_id` | VARCHAR | 61.1 | 3,189 | e.g. 3693166, 4040805, 4685503 |
| `pos_grp_id` | VARCHAR | 61.1 | 4 | 15, 16, 18, 21 |
| `pos_grp` | VARCHAR | 61.1 | 4 | 3WR 1TE, Base 3-4 D, Base 4-3 D, Special Teams |
| `pos_id` | VARCHAR | 61.1 | 31 | e.g. 11, 24, 25 |
| `pos_name` | VARCHAR | 61.1 | 31 | e.g. Left Defensive End, Left Defensive Tackle, Right Defensive Tackle |
| `pos_abb` | VARCHAR | 61.1 | 31 | e.g. LDE, LDT, RDT |
| `pos_slot` | INTEGER | 61.1 | 12 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `pos_rank` | INTEGER | 61.1 | 15 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 |
