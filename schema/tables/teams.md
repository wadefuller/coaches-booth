# `teams`

- **Rows:** 36
- **Seasons:** n/a (not season-scoped)
- **Grain:** one row per team abbreviation
- **Source:** `nflreadpy.load_teams`
- **Notes:** Includes relocated franchises under multiple abbreviations.

| column | type | null % | distinct | values |
| --- | --- | ---: | ---: | --- |
| `team_abbr` | VARCHAR | 0.0 | 36 | e.g. ARI, ATL, BAL |
| `team_name` | VARCHAR | 0.0 | 35 | e.g. Arizona Cardinals, Atlanta Falcons, Baltimore Ravens |
| `team_id` | VARCHAR | 0.0 | 32 | e.g. 3800, 0200, 0325 |
| `team_nick` | VARCHAR | 0.0 | 32 | e.g. Cardinals, Falcons, Ravens |
| `team_conf` | VARCHAR | 0.0 | 2 | AFC, NFC |
| `team_division` | VARCHAR | 0.0 | 8 | AFC East, AFC North, AFC South, AFC West, NFC East, NFC North, NFC South, NFC West |
| `team_color` | VARCHAR | 0.0 | 27 | e.g. #97233F, #A71930, #241773 |
| `team_color2` | VARCHAR | 0.0 | 19 | #000000, #311D00, #322F2B, #69be28, #9E7C0C, #A5ACAF, #A71930, #B0B7BC, #B3995D, #C60C30, #D50A0A, #E64100, #F58220, #FB4F14, #FFB612, #FFC62F, #FFD100, #a5acaf |
| `team_color3` | VARCHAR | 5.6 | 20 | #000000, #00071c, #001532, #00234c, #005778, #013369, #0b162a, #0c2e82, #1c2d25, #9e7c0c, #9f792c, #9f8958, #a5acaf, #a6aeb0, #acc0c6, #b0b7bc, #bfc0bf, #c60c30 |
| `team_color4` | VARCHAR | 5.6 | 21 | #000000, #001532, #004e89, #00539b, #0085ca, #008e97, #012352, #5b2b2f, #9ba1a2, #E64100, #a30d2d, #a5acaf, #af925d, #c60c30, #d32f1e, #d50a0a, #d7a22a, #e31837 |
| `team_logo_wikipedia` | VARCHAR | 0.0 | 32 | e.g. https://upload.wikimedia.org/wikipedia/en/thumb/7/72/Arizona_Cardinals_logo.svg/179px-Arizona_Cardinals_logo.svg.png, https://upload.wikimedia.org/wikipedi |
| `team_logo_espn` | VARCHAR | 0.0 | 32 | e.g. https://a.espncdn.com/i/teamlogos/nfl/500/ari.png, https://a.espncdn.com/i/teamlogos/nfl/500/atl.png, https://a.espncdn.com/i/teamlogos/nfl/500/bal.png |
| `team_wordmark` | VARCHAR | 0.0 | 36 | e.g. https://github.com/nflverse/nflverse-pbp/raw/master/wordmarks/ARI.png, https://github.com/nflverse/nflverse-pbp/raw/master/wordmarks/ATL.png, https://githu |
| `team_conference_logo` | VARCHAR | 0.0 | 2 | https://github.com/nflverse/nflverse-pbp/raw/master/AFC.png, https://github.com/nflverse/nflverse-pbp/raw/master/NFC.png |
| `team_league_logo` | VARCHAR | 0.0 | 1 | https://raw.githubusercontent.com/nflverse/nflverse-pbp/master/NFL.png |
| `team_logo_squared` | VARCHAR | 0.0 | 36 | e.g. https://github.com/nflverse/nflverse-pbp/raw/master/squared_logos/ARI.png, https://github.com/nflverse/nflverse-pbp/raw/master/squared_logos/ATL.png, https |
