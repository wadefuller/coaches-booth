# `snap_counts`

- **Rows:** 324,611
- **Seasons:** 2013-2025
- **Grain:** one row per (game_id, pfr_player_id)
- **Source:** `nflreadpy.load_snap_counts`
- **Notes:** Joins to players via pfr_id, NOT gsis_id.

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `game_id` | VARCHAR | 0.0 | 3,562 | e.g. 2013_01_ARI_STL, 2013_01_ARI_STL, 2013_01_ARI_STL |
| `pfr_game_id` | VARCHAR | 0.0 | 3,562 | e.g. 201309080ram, 201309080ram, 201309080ram |
| `season` | INTEGER | 0.0 | 13 | 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `game_type` | VARCHAR | 0.0 | 5 | CON, DIV, REG, SB, WC |
| `week` | INTEGER | 0.0 | 22 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 |
| `player` | VARCHAR | 0.0 | 7,010 | e.g. Chris Williams, Harvey Dahl, Jake Long |
| `pfr_player_id` | VARCHAR | 0.0 | 7,095 | e.g. WillCh03, DahlHa20, LongJa20 |
| `position` | VARCHAR | 0.0 | 48 | e.g. G, G, T |
| `team` | VARCHAR | 0.0 | 35 | e.g. STL, STL, STL |
| `opponent` | VARCHAR | 0.0 | 35 | e.g. ARI, ARI, ARI |
| `offense_snaps` | DOUBLE | 0.0 | 101 | range 0.0 .. 100.0 |
| `offense_pct` | DOUBLE | 0.0 | 101 | range 0.0 .. 1.0 |
| `defense_snaps` | DOUBLE | 0.0 | 101 | range 0.0 .. 100.0 |
| `defense_pct` | DOUBLE | 0.0 | 101 | range 0.0 .. 1.0 |
| `st_snaps` | DOUBLE | 0.0 | 41 | range 0.0 .. 41.0 |
| `st_pct` | DOUBLE | 0.0 | 99 | range 0.0 .. 1.01 |
