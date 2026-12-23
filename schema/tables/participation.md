# `participation`

- **Rows:** 478,989
- **Seasons:** n/a (not season-scoped)
- **Grain:** one row per (nflverse_game_id, play_id)
- **Source:** `nflreadpy.load_participation`
- **Notes:** Local coverage is 2016-2025; sourced from NFL NGS through 2022 and FTN Data from 2023 onward, with post-season availability.

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `nflverse_game_id` | VARCHAR | 0.0 | 2,761 | e.g. 2016_01_CAR_DEN, 2016_01_CAR_DEN, 2016_01_CAR_DEN |
| `old_game_id` | VARCHAR | 0.0 | 2,761 | e.g. 2016090800, 2016090800, 2016090800 |
| `play_id` | DOUBLE | 0.0 | 5,354 | range 1.0 .. 5921.0 |
| `possession_team` | VARCHAR | 0.0 | 35 | e.g. , CAR, DEN |
| `offense_formation` | VARCHAR | 25.2 | 8 | EMPTY, I_FORM, JUMBO, PISTOL, SHOTGUN, SINGLEBACK, UNDER CENTER, WILDCAT |
| `offense_personnel` | VARCHAR | 17.1 | 4,002 | e.g. 1 RB, 1 TE, 3 WR, 6 OL, 2 RB, 0 TE, 2 WR, 1 RB, 1 TE, 3 WR |
| `defenders_in_box` | INTEGER | 18.5 | 12 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 |
| `defense_personnel` | VARCHAR | 17.1 | 7,638 | e.g. 4 DL, 2 LB, 5 DB, 4 DL, 3 LB, 4 DB, 4 DL, 2 LB, 5 DB |
| `number_of_pass_rushers` | INTEGER | 41.2 | 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 44, 45 |
| `players_on_play` | VARCHAR | 0.0 | 381,286 | e.g. , 41285;42728;39857;43366;35656;42512;41916;40096;44017;34659;36494;41915;37841;35638;35102;43465;41471;43508;35685;42727;43387;37265, 35521;42593;41377;35 |
| `offense_players` | VARCHAR | 0.0 | 168,792 | e.g. , 00-0029731;00-0032891;00-0031596;00-0030463;00-0032994;00-0027853;00-0028339;00-0027796;00-0026858;00-0027835;00-0028128, 00-0027685;00-0032156;00-002787 |
| `defense_players` | VARCHAR | 0.0 | 205,352 | e.g. , 00-0031344;00-0031697;00-0027812;00-0031102;00-0027139;00-0031101;00-0032956;00-0031350;00-0032958;00-0031696;00-0032971, 00-0031262;00-0027835;00-003133 |
| `n_offense` | INTEGER | 0.0 | 14 | 0, 5, 8, 9, 10, 11, 12, 13, 14, 16, 18, 19, 20, 21 |
| `n_defense` | INTEGER | 0.0 | 14 | 0, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 21, 22 |
| `ngs_air_yards` | DOUBLE | 73.1 | 10,671 | range -17.549999999999997 .. 65.0 |
| `time_to_throw` | DOUBLE | 60.1 | 5,673 | range 0.033 .. 15.0 |
| `was_pressure` | BOOLEAN | 43.9 | 2 | False, True |
| `route` | VARCHAR | 44.7 | 20 | , ANGLE, CORNER, CROSS, DEEP OUT, FLAT, GO, HITCH, HITCH/CURL, IN, IN/DIG, OUT, POST, QUICK OUT, SCREEN, SHALLOW CROSS/DRAG, SLANT, SWING, TEXAS/ANGLE, WHEEL |
| `defense_man_zone_type` | VARCHAR | 51.6 | 3 | , MAN_COVERAGE, ZONE_COVERAGE |
| `defense_coverage_type` | VARCHAR | 66.2 | 11 | 2_MAN, BLOWN, COMBO, COVER_0, COVER_1, COVER_2, COVER_3, COVER_4, COVER_6, COVER_9, PREVENT |
| `offense_names` | VARCHAR | 71.3 | 40,970 | e.g. Christian Holmes;Jartavius Martin;Casey Toohill;Andre Jones;Jeremy Reaves;David Mayo;Khaleke Hudson;Jamin Davis;Antonio Gibson;Chris Rodriguez;John Bates,  |
| `defense_names` | VARCHAR | 71.3 | 52,430 | e.g. Antonio Hamilton;Andre Chachere;Kris Boyd;Christian Matthew;Ezekiel Turner;Krys Barnes;Matt Prater;Victor Dimukeje;Jesse Luketa;K'Von Wallace;Zach Pascal,  |
| `offense_positions` | VARCHAR | 71.3 | 3,726 | e.g. CB;CB;DE;DE;FS;MLB;MLB;OLB;RB;RB;TE, C;G;QB;RB;T;T;T;TE;TE;WR;WR, C;G;QB;RB;T;T;T;TE;WR;WR;WR |
| `defense_positions` | VARCHAR | 71.3 | 7,367 | e.g. CB;CB;CB;CB;ILB;ILB;K;OLB;OLB;SS;WR, CB;CB;DE;DE;DT;FS;ILB;ILB;OLB;OLB;SS, CB;CB;DE;DE;FS;ILB;ILB;OLB;OLB;SS;SS |
| `offense_numbers` | VARCHAR | 71.3 | 40,884 | e.g. 34;20;95;50;39;51;47;52;24;23;87, 63;71;14;8;72;77;76;82;87;17;1, 63;71;14;8;72;77;76;82;4;17;1 |
| `defense_numbers` | VARCHAR | 71.3 | 52,371 | e.g. 33;36;29;35;47;51;5;52;43;22;0, 20;13;91;93;95;34;7;10;25;52;3, 20;13;91;93;34;7;10;25;97;3;22 |
