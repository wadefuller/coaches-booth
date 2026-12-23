# `injuries`

- **Rows:** 90,752
- **Seasons:** 2009.0-2025.0
- **Grain:** one row per (season, week, team, gsis_id)
- **Source:** `nflreadpy.load_injuries`

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `season` | DOUBLE | 0.0 | 17 | 2009.0, 2010.0, 2011.0, 2012.0, 2013.0, 2014.0, 2015.0, 2016.0, 2017.0, 2018.0, 2019.0, 2020.0, 2021.0, 2022.0, 2023.0, 2024.0, 2025.0 |
| `game_type` | VARCHAR | 0.0 | 5 | CON, DIV, REG, SB, WC |
| `team` | VARCHAR | 0.0 | 35 | e.g. ARI, ARI, ARI |
| `week` | DOUBLE | 0.0 | 22 | 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0 |
| `gsis_id` | VARCHAR | 0.0 | 6,764 | e.g. 00-0022084, 00-0026221, 00-0022101 |
| `position` | VARCHAR | 0.0 | 19 | 
    , C, CB, DE, DT, FB, G, K, KR, LB, LS, P, PR, QB, RB, S, T, TE, WR |
| `full_name` | VARCHAR | 0.0 | 6,763 | e.g. Anquan Boldin, Early Doucet, Brian St. Pierre |
| `first_name` | VARCHAR | 0.0 | 2,315 | e.g. Anquan, Early, Brian |
| `last_name` | VARCHAR | 0.0 | 3,511 | e.g. Boldin, Doucet, St. Pierre |
| `report_primary_injury` | VARCHAR | 33.3 | 235 | e.g. Hamstring, Ribs, Back |
| `report_secondary_injury` | VARCHAR | 96.2 | 145 | e.g. Chest, Concussion, Head |
| `report_status` | VARCHAR | 33.3 | 5 | Doubtful, Note, Out, Probable, Questionable |
| `practice_primary_injury` | VARCHAR | 0.3 | 285 | e.g. Hamstring, Ribs, Back |
| `practice_secondary_injury` | VARCHAR | 94.1 | 201 | e.g. Chest, Concussion, Head |
| `practice_status` | VARCHAR | 0.0 | 6 | 
    , Did Not Participate In Practice, Full Participation in Practice, Limited Participation in Practice, Note, Out (Definitely Will Not Play) |
| `date_modified` | TIMESTAMP WITH TIME ZONE | 12.0 | 50,264 | e.g. 2010-01-01 01:23:14-08:00, 2010-01-01 01:23:14-08:00, 2010-01-01 01:23:14-08:00 |
| `season_type` | VARCHAR | 93.3 | 2 | POST, REG |
