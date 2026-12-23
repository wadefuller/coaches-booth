# `officials`

- **Rows:** 21,900
- **Seasons:** 2015-2025
- **Grain:** one row per (game_id, official)
- **Source:** `nflreadpy.load_officials`
- **Notes:** Keys on old_game_id (YYYYMMDD form), not game_id.

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `game_id` | VARCHAR | 0.0 | 3,029 | e.g. 2015091000, 2015091000, 2015091000 |
| `game_key` | VARCHAR | 0.0 | 3,029 | e.g. 56503, 56503, 56503 |
| `official_name` | VARCHAR | 0.0 | 223 | e.g. Brad Freeman, Kent Payne, Terrence Miles |
| `position` | VARCHAR | 0.0 | 130 | e.g. Field Judge, Head Linesman, Back Judge |
| `jersey_number` | INTEGER | 0.0 | 136 | range -1 .. 135 |
| `official_id` | VARCHAR | 0.0 | 310 | e.g. 25, 28, 139 |
| `season` | INTEGER | 0.0 | 11 | 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 |
| `season_type` | VARCHAR | 0.0 | 6 | CON, DIV, POST, REG, SB, WC |
| `week` | INTEGER | 0.0 | 23 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 |
