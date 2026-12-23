# `players`

- **Rows:** 25,039
- **Seasons:** n/a (not season-scoped)
- **Grain:** one row per gsis_id
- **Source:** `nflreadpy.load_players`
- **Notes:** ID crosswalk: gsis_id, pfr_id, espn_id, pff_id, otc_id, esb_id.

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `gsis_id` | VARCHAR | 0.0 | 25,039 | e.g. 00-0028830, 00-0038389, 00-0024644 |
| `display_name` | VARCHAR | 0.0 | 23,988 | e.g. Isaako Aaitui, Israel Abanikanda, Jon Abbate |
| `common_first_name` | VARCHAR | 0.0 | 4,662 | e.g. Isaako, Israel, Jon |
| `first_name` | VARCHAR | 0.0 | 4,791 | e.g. Isaako, Israel, Jon |
| `last_name` | VARCHAR | 0.0 | 9,557 | e.g. Aaitui, Abanikanda, Abbate |
| `short_name` | VARCHAR | 68.0 | 6,448 | e.g. I.Abanikanda, J.Abbrederis, M.Abdesmad |
| `football_name` | VARCHAR | 66.1 | 2,821 | e.g. Israel, Jared, Mehdi |
| `suffix` | VARCHAR | 99.3 | 9 | , II, III, IV, Jr, Jr., Sindre, Sr., Williams |
| `esb_id` | VARCHAR | 0.0 | 25,038 | e.g. AAI622937, ABA159567, ABB051371 |
| `nfl_id` | VARCHAR | 51.7 | 12,090 | e.g. 56008, 41405, 43927 |
| `pfr_id` | VARCHAR | 9.9 | 22,555 | e.g. AaitIs00, AbanIs00, abbotvin01 |
| `pff_id` | VARCHAR | 55.1 | 11,250 | e.g. 6998, 122999, 8811 |
| `otc_id` | VARCHAR | 62.7 | 9,341 | e.g. 2535, 10967, 3115 |
| `espn_id` | VARCHAR | 33.0 | 16,767 | e.g. 14856, 4429202, 16836 |
| `smart_id` | VARCHAR | 0.0 | 25,038 | e.g. 32004141-4962-2937-61ff-017b1804dec6, 32004142-4115-9567-2e24-0eab29f6a4b9, 32004142-4205-1371-db95-1abc96313b69 |
| `birth_date` | VARCHAR | 0.1 | 14,308 | e.g. 1987-01-25, 2002-10-05, 1985-06-18 |
| `position_group` | VARCHAR | 0.0 | 9 | DB, DL, LB, OL, QB, RB, SPEC, TE, WR |
| `position` | VARCHAR | 0.0 | 25 | C, CB, DB, DE, DL, DT, FB, FS, G, ILB, K, LB, LS, MLB, NT, OL, OLB, OT, P, QB, RB, S, SAF, TE, WR |
| `ngs_position_group` | VARCHAR | 88.3 | 9 | DB, DL, LB, OL, QB, RB, SPEC, TE, WR |
| `ngs_position` | VARCHAR | 88.6 | 17 | C, CB, EDGE, FB, G, HIGH_SAFETY, INTERIOR_LINE, MLB, OLB, QB, RB, SAFETY, SLOT_CB, SLOT_WR, T, TE, WR |
| `height` | INTEGER | 0.0 | 20 | 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83 |
| `weight` | INTEGER | 0.0 | 223 | range 1 .. 449 |
| `headshot` | VARCHAR | 0.9 | 24,811 | e.g. https://static.www.nfl.com/image/private/f_auto,q_auto/league/hwncbbaztu3pc5unqgnj, https://static.www.nfl.com/image/upload/f_auto,q_auto/league/mt7lgg9gbj |
| `college_name` | VARCHAR | 0.0 | 4,071 | e.g. UNLV, Pittsburgh, Wake Forest |
| `college_conference` | VARCHAR | 72.7 | 77 | e.g. Atlantic Coast Conference, Patriot League, Big Ten Conference |
| `jersey_number` | VARCHAR | 3.0 | 100 | e.g. 0, 30, 67 |
| `rookie_season` | INTEGER | 0.0 | 53 | range 1974 .. 2026 |
| `last_season` | INTEGER | 0.0 | 53 | range 1974 .. 2026 |
| `latest_team` | VARCHAR | 0.0 | 33 | e.g. WAS, DAL, HOU |
| `status` | VARCHAR | 0.0 | 13 | ACT, CUT, DEV, EXE, INA, NWT, PUP, RES, RET, RLS, RSN, RSR, SUS |
| `ngs_status` | VARCHAR | 66.1 | 23 | A02, A03, A06, ACT, CUT, DEV, E14, EXE, INA, NWT, PUP, RES, RET, RFA, RSN, RSR, SUS, TRC, TRD, TRT, U01, UFA, W07 |
| `ngs_status_short_description` | VARCHAR | 72.6 | 42 | e.g. Active, Active, Active |
| `years_of_experience` | INTEGER | 0.0 | 27 | range 0 .. 26 |
| `pff_position` | VARCHAR | 70.4 | 17 | C, CB, DI, ED, FB, G, HB, K, LB, LS, P, QB, S, ST, T, TE, WR |
| `pff_status` | VARCHAR | 84.6 | 12 | A, APUP, DNR, I, IR, IRD, P, PINJ, PSUS, RNFI, RPUP, S |
| `draft_year` | INTEGER | 51.2 | 52 | range 1974 .. 2025 |
| `draft_round` | INTEGER | 51.2 | 17 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| `draft_pick` | INTEGER | 51.2 | 387 | range 1 .. 472 |
| `draft_team` | VARCHAR | 51.2 | 32 | e.g. NYJ, GB, DET |
