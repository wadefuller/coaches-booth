# `rosters_weekly`

- **Rows:** 905,930
- **Seasons:** 2002-2025
- **Grain:** one row per (season, week, team, gsis_id, status)
- **Source:** `nflreadpy.load_rosters_weekly`
- **Notes:** `status` is part of the key -- a player traded mid-week appears once per transaction state (ACT/TRD/TRT/TRC). Upstream also emits ~450 near-duplicate rows differing only in external IDs; the loader keeps the most-populated row. Uses PFR-style team codes (ARZ/BLT/CLV/HST) -- normalize with canon_team() before joining.

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `season` | INTEGER | 0.0 | 24 | 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `team` | VARCHAR | 0.0 | 39 | e.g. DAL, DAL, DAL |
| `position` | VARCHAR | 0.0 | 27 | e.g. T, T, T |
| `depth_chart_position` | VARCHAR | 48.5 | 30 | e.g. K, K, K |
| `jersey_number` | VARCHAR | 0.1 | 108 | e.g. 76, 76, 76 |
| `status` | VARCHAR | 0.0 | 20 | ACT, CUT, DEV, E01, E14, EXE, INA, NWT, PUP, RES, RET, RFA, RSN, RSR, SUS, TRC, TRD, TRT, UDF, UFA |
| `full_name` | VARCHAR | 0.0 | 14,619 | e.g. Flozell Adams, Flozell Adams, Flozell Adams |
| `first_name` | VARCHAR | 0.0 | 4,071 | e.g. Flozell, Flozell, Flozell |
| `last_name` | VARCHAR | 0.0 | 6,468 | e.g. Adams, Adams, Adams |
| `birth_date` | DATE | 2.9 | 7,678 | range 1959-07-16 .. 2004-09-14 |
| `height` | DOUBLE | 0.0 | 19 | 65.0, 66.0, 67.0, 68.0, 69.0, 70.0, 71.0, 72.0, 73.0, 74.0, 75.0, 76.0, 77.0, 78.0, 79.0, 80.0, 81.0, 82.0, 83.0 |
| `weight` | INTEGER | 0.0 | 229 | range 0 .. 1794 |
| `college` | VARCHAR | 33.6 | 1,168 | e.g. Texas, Texas, Texas |
| `gsis_id` | VARCHAR | 0.0 | 14,661 | e.g. 00-0000045, 00-0000045, 00-0000045 |
| `espn_id` | VARCHAR | 54.0 | 4,984 | e.g. 1490, 1490, 1490 |
| `sportradar_id` | VARCHAR | 53.0 | 5,010 | e.g. a725e7c5-86df-4b5b-abe0-71b809be988d, a725e7c5-86df-4b5b-abe0-71b809be988d, a725e7c5-86df-4b5b-abe0-71b809be988d |
| `yahoo_id` | VARCHAR | 57.6 | 4,138 | e.g. 4269, 4269, 4269 |
| `rotowire_id` | VARCHAR | 52.7 | 5,096 | e.g. 945, 945, 945 |
| `pff_id` | VARCHAR | 56.5 | 4,836 | e.g. 367, 367, 367 |
| `pfr_id` | VARCHAR | 64.2 | 3,990 | e.g. BatcCh00, BatcCh00, BatcCh00 |
| `fantasy_data_id` | VARCHAR | 59.3 | 4,511 | e.g. 5714, 5714, 5714 |
| `sleeper_id` | VARCHAR | 54.4 | 4,875 | e.g. 229, 229, 229 |
| `years_exp` | INTEGER | 0.3 | 36 | range 0 .. 60 |
| `headshot_url` | VARCHAR | 1.2 | 25,303 | e.g. https://static.www.nfl.com/image/private/f_auto,q_auto/league/tvzbhead7hjhqpcbilgc, https://static.www.nfl.com/image/private/f_auto,q_auto/league/tvzbhead7 |
| `ngs_position` | VARCHAR | 77.2 | 17 | C, CB, EDGE, EXTRA_OL, FB, G, INTERIOR_LINE, MLB, OLB, QB, RB, SAFETY, SLOT_CB, SLOT_WR, T, TE, WR |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `game_type` | VARCHAR | 0.0 | 5 | CON, DIV, REG, SB, WC |
| `status_description_abbr` | VARCHAR | 10.2 | 47 | e.g. A01, A01, A01 |
| `football_name` | VARCHAR | 0.0 | 3,897 | e.g. Flozell, Flozell, Flozell |
| `esb_id` | VARCHAR | 0.0 | 14,583 | e.g. ADA280969, ADA280969, ADA280969 |
| `gsis_it_id` | VARCHAR | 33.4 | 9,494 | e.g. 23860, 23860, 23860 |
| `smart_id` | VARCHAR | 0.1 | 14,540 | e.g. 32004144-4128-0969-9390-de3ae33872eb, 32004144-4128-0969-9390-de3ae33872eb, 32004144-4128-0969-9390-de3ae33872eb |
| `entry_year` | INTEGER | 0.3 | 48 | range 1965 .. 2025 |
| `rookie_year` | INTEGER | 0.3 | 49 | range 1900 .. 2025 |
| `draft_club` | VARCHAR | 33.4 | 44 | e.g. DAL, DAL, DAL |
| `draft_number` | VARCHAR | 37.0 | 269 | e.g. 38, 38, 38 |
