/* The live version's answers, worked out in the visitor's browser.

   It reads a question by crossing off every word it understands. If any word is
   left over it says so and stops: "sacks on third down" must never be answered
   as "sacks". Definitions follow metrics.yaml and answers.py, and
   tests/test_live_site.py checks that both give the same answers. */
globalThis.BOOTH_LIVE = (() => {
"use strict";

// -- loading ----------------------------------------------------------------
const base = globalThis.BOOTH_DATA || "";
let read = async name => {
  const r = await fetch(base + name);
  if (!r.ok) throw new Error(r.status === 404 ? "The numbers were just updated. Reload the page and ask again." : "The numbers didn't load. Check your connection and ask again.");
  return r.json();
};
const kept = new Map();
const load = name => {
  if (!kept.has(name)) kept.set(name, read(name).catch(e => { kept.delete(name); throw e; }));
  return kept.get(name);
};
// A column stored as gaps and values, spread back over every row.
async function column(name, rows, empty) {
  const key = name + "|" + empty;
  if (!kept.has(key)) kept.set(key, load(name).then(({ i, v }) => {
    const out = new Array(rows).fill(empty); let at = 0;
    i.forEach((gap, k) => { at += gap; out[at] = v[k]; });
    return out;
  }).catch(e => { kept.delete(key); throw e; }));
  return kept.get(key);
}

// -- what words mean --------------------------------------------------------
const sum = (...cols) => ({ cols, value: a => a.reduce((x, y) => x + y, 0) });
const rate = (a, b, volume, minimum) => ({ cols: [a, b], value: ([x, y]) => (y ? x / y : null), volume, minimum, rate: true });
// A rate the export already worked out, with the count that says who qualifies.
const ready = (col, volume, minimum, family) => ({ cols: [col, volume], value: ([x]) => x, volume: 1, minimum, rate: true, top: "highest", family, blank: true });
// A stat only a whole offense or defense has.
const squad = col => ({ cols: [col], value: ([x]) => x, rate: true, top: "highest", family: "team", blank: true, squad: true });
const UNITS = { coverage_targets: "throws in coverage", dropbacks_vs_blitz: "dropbacks against the blitz", dropbacks_vs_man: "dropbacks against man coverage", dropbacks_vs_zone: "dropbacks against zone coverage", routes_vs_man: "routes against man coverage", routes_vs_zone: "routes against zone coverage", contested_targets: "contested targets", carries: "carries", attempts: "attempts", targets: "targets", routes: "routes", dropbacks: "dropbacks", offense_snaps: "snaps", receptions: "catches", tackle_tries: "tackle tries" };
// Order matters: the longer phrase must be crossed off before the shorter one.
const METRICS = [
  { id: "play_action_rate", ...ready("play_action_rate", "attempts", 200, "QB"), pct: true, name: "play-action rate", re: /play action (?:rate|percentage|percent|pct|%)/ },
  { id: "epa_vs_blitz", ...ready("epa_vs_blitz", "dropbacks_vs_blitz", 50, "QB"), name: "EPA per dropback against the blitz", re: /epa (?:per (?:dropback|play|pass) )?(?:vs|versus|against|when)(?: the)? blitz(?:ed)?(?! (?:rate|percentage|percent|pct|%))/ },
  { id: "epa_vs_man", ...ready("epa_vs_man", "dropbacks_vs_man", 50, "QB"), name: "EPA per dropback against man coverage", re: /epa (?:per (?:dropback|play|pass) )?(?:vs|versus|against|when)(?: the)? man(?: to man)?(?: coverage| defense)?/ },
  { id: "epa_vs_zone", ...ready("epa_vs_zone", "dropbacks_vs_zone", 100, "QB"), name: "EPA per dropback against zone coverage", re: /epa (?:per (?:dropback|play|pass) )?(?:vs|versus|against|when)(?: the)? zone(?: coverage| defense)?/ },
  { id: "yards_per_route_vs_man", ...ready("yards_per_route_vs_man", "routes_vs_man", 75, "WR/TE"), name: "yards per route run against man coverage", re: /(?:yards per route(?: run)?|yprr) (?:vs|versus|against|when)(?: the)? man(?: to man)?(?: coverage| defense)?/ },
  { id: "yards_per_route_vs_zone", ...ready("yards_per_route_vs_zone", "routes_vs_zone", 150, "WR/TE"), name: "yards per route run against zone coverage", re: /(?:yards per route(?: run)?|yprr) (?:vs|versus|against|when)(?: the)? zone(?: coverage| defense)?/ },
  { id: "blitz_rate_faced", ...ready("blitz_rate_faced", "attempts", 200, "QB"), pct: true, name: "blitz rate faced", re: /blitz(?:ed)? (?:rate|percentage|percent|pct|%) (?:faced|against)|blitzed(?: (?:rate|percentage|percent|pct|%))?/ },
  { id: "pressure_rate_faced", ...ready("pressure_rate_faced", "attempts", 200, "QB"), pct: true, low: true, name: "pressure rate faced", re: /pressured? (?:rate|percentage|percent|pct|%)(?: (?:faced|allowed))?|pressured/ },
  { id: "drop_rate", ...ready("drop_rate", "targets", 50, "WR/TE"), pct: true, low: true, name: "drop rate", re: /drop(?:s|ped)?(?: pass)? (?:rate|percentage|percent|pct|%)/ },
  { id: "drops", ...sum("drops"), family: "WR/TE", name: "drops", re: /drops|dropped (?:passes|balls)/ },
  { id: "contested_catch_rate", ...ready("contested_catch_rate", "contested_targets", 12, "WR/TE"), pct: true, name: "contested catch rate", re: /contested (?:catch|target) (?:rate|percentage|percent|pct|%)/ },
  { id: "points_allowed_per_drive", ...squad("points_allowed_per_drive"), low: true, defense: true, name: "points allowed per drive", re: /points (?:allowed|against|given up|surrendered) (?:per|a) drive|points per drive (?:allowed|against)/ },
  { id: "points_per_drive", ...squad("points_per_drive"), name: "points per drive", re: /points(?: scored)? (?:per|a) drive/ },
  { id: "three_and_out_rate", ...squad("three_and_out_rate"), pct: true, low: true, name: "three-and-out rate", re: /(?:three|3) and outs?(?: (?:rate|percentage|percent|pct|%))?/ },
  { id: "blitz_rate", ...squad("blitz_rate"), pct: true, defense: true, name: "blitz rate", re: /blitz (?:rate|percentage|percent|pct|%)|blitzes|(?<=(?:teams?|defenses?|does|do) )blitz/ },
  { id: "passer_rating_allowed", ...ready("passer_rating_allowed", "coverage_targets", 50, "DEF"), low: true, places: 1, name: "passer rating allowed", re: /(?:passer|quarterback|qb) rating (?:allowed|against|given up)/ },
  { id: "yards_allowed_per_target", ...ready("yards_allowed_per_target", "coverage_targets", 50, "DEF"), low: true, name: "yards allowed per target", re: /yards allowed (?:per|a) target|yards per target allowed/ },
  { id: "completion_rate_allowed", ...ready("completion_rate_allowed", "coverage_targets", 50, "DEF"), pct: true, low: true, name: "completion rate allowed", re: /completion (?:rate|percentage|percent|pct|%) allowed/ },
  { id: "field_goals_over_expected", ...sum("field_goals_over_expected"), family: "other", name: "field goals over expected", re: /(?:field goals?|fgs?|kicks) (?:made )?(?:over|above) (?:expected|expectation)|fgoe/ },
  { id: "cap_hit", cols: ["cap_hit"], value: ([x]) => x, rate: true, blank: true, money: true, top: "highest", family: "other", name: "cap hit", re: /(?:salary )?cap (?:hits?|numbers?|charges?)/ },
  { id: "third_down_rate_allowed", ...squad("third_down_rate_allowed"), pct: true, low: true, defense: true, name: "third down rate allowed", re: /(?:third|3rd) down (?:conversion )?(?:rate|percentage|percent|pct|%) (?:allowed|against)|(?:third|3rd) down defenses?/ },
  { id: "third_down_rate", ...squad("third_down_rate"), pct: true, name: "third down rate", re: /(?:third|3rd) down (?:conversion )?(?:rate|percentage|percent|pct|%)|(?:third|3rd) down offenses?/ },
  { id: "red_zone_td_rate", ...squad("red_zone_td_rate"), pct: true, name: "red zone touchdown rate", re: /red ?zone (?:touchdown|td|scoring) (?:rate|percentage|percent|pct|%)|red ?zone (?:offense|efficiency)/ },
  { id: "starting_field_position", ...squad("starting_field_position"), places: 1, name: "average starting field position", re: /(?:average )?(?:starting )?field position/ },
  { id: "pass_rate_over_expected", ...squad("pass_rate_over_expected"), pct: true, name: "pass rate over expected", re: /pass(?:ing)? (?:rate|percentage|percent|pct|%) (?:over|above) (?:expected|expectation)|proe/ },
  { id: "screen_rate", ...squad("screen_rate"), pct: true, name: "screen rate", re: /screen(?: pass)? (?:rate|percentage|percent|pct|%)/ },
  { id: "no_huddle_rate", ...squad("no_huddle_rate"), pct: true, name: "no-huddle rate", re: /(?:no ?huddle|hurry ?up)(?: (?:rate|percentage|percent|pct|%))?/ },
  { id: "motion_rate", ...squad("motion_rate"), pct: true, name: "motion rate", re: /(?:pre ?snap )?motion(?: (?:rate|percentage|percent|pct|%))?/ },
  { id: "time_to_throw", ...ready("time_to_throw", "attempts", 200, "QB"), unit: " seconds", name: "average time to throw", re: /(?:average )?(?:time to throw|release time)/ },
  { id: "sack_rate", cols: ["sacks_suffered", "attempts"], value: ([s, a]) => (a + s ? s / (a + s) : null), volume: 1, minimum: 200, rate: true, top: "highest", family: "QB", pct: true, low: true, name: "sack rate", re: /sack (?:rate|percentage|percent|pct|%)/ },
  { id: "bad_throw_rate", ...ready("bad_throw_rate", "attempts", 200, "QB"), pct: true, low: true, name: "bad throw rate", re: /(?:bad|poor|off ?target) (?:throw|pass) (?:rate|percentage|percent|pct|%)/ },
  { id: "turnover_worthy_rate", ...ready("turnover_worthy_rate", "attempts", 200, "QB"), pct: true, low: true, name: "turnover-worthy throw rate", re: /(?:turnover|interception) worthy (?:(?:throw|pass|play) )?(?:rate|percentage|percent|pct|%)/ },
  { id: "separation", ...ready("separation", "targets", 50, "WR/TE"), unit: " yards", name: "average separation", re: /(?:average )?separation/ },
  { id: "yac_over_expected", ...ready("yac_over_expected", "receptions", 40, "WR/TE"), name: "yards after catch over expected", re: /(?:yards after (?:the )?catch|yac) (?:over|above) (?:expected|expectation)(?: per (?:catch|reception))?|yacoe/ },
  { id: "rushing_yards_over_expected_per_carry", ...ready("rushing_yards_over_expected_per_carry", "carries", 100, "RB"), name: "rushing yards over expected per carry", re: /(?:rush(?:ing)? )?yards (?:over|above) (?:expected|expectation)(?: per (?:carry|attempt|rush))?|ryoe(?: per (?:carry|attempt|rush))?/ },
  { id: "yards_after_contact_per_carry", ...ready("yards_after_contact_per_carry", "carries", 100, "RB"), name: "yards after contact per carry", re: /(?:rushing )?yards after (?:first )?contact(?: per (?:carry|attempt|rush))?/ },
  { id: "broken_tackles", ...sum("broken_tackles"), family: "RB", name: "broken tackles", re: /broken tackles|tackles broken/ },
  { id: "missed_tackle_rate", ...ready("missed_tackle_rate", "tackle_tries", 50, "DEF"), pct: true, low: true, name: "missed tackle rate", re: /missed tackle (?:rate|percentage|percent|pct|%)/ },
  { id: "pressures", ...sum("pressures"), family: "DEF", name: "pressures", re: /(?:(?:qb|quarterback) )?pressures/ },
  { id: "target_share", ...ready("target_share", "targets", 50, "WR/TE"), pct: true, name: "target share", re: /targets? share|share of (?:the |their |his )?(?:teams? )?targets/ },
  { id: "snap_share", ...ready("snap_share", "offense_snaps", 300, "other"), pct: true, name: "snap share", re: /(?:offensive )?snap (?:share|percentage|percent|pct|rate|%)|share of (?:the |their |his )?(?:teams? )?(?:offensive )?snaps/ },
  { id: "yards_per_route_run", ...ready("yards_per_route_run", "routes", 200, "WR/TE"), name: "yards per route run", re: /(?:receiving )?yards (?:per|a) route(?: run)?|yprr/ },
  { id: "targets_per_route_run", ...ready("targets_per_route_run", "routes", 200, "WR/TE"), pct: true, name: "targets per route run", re: /targets? (?:rate )?(?:per|a) route(?: run)?|tprr/ },
  { id: "red_zone_targets", ...sum("red_zone_targets"), family: "WR/TE", name: "red zone targets", re: /red ?zone targets|targets (?:in|inside) the (?:red ?zone|20)/ },
  { id: "carries_inside_5", ...sum("carries_inside_5"), family: "RB", name: "carries inside the 5", re: /(?:carries|rushes|rushing attempts) inside (?:the )?(?:5|five)(?: yard line)?|inside (?:the )?(?:5|five) (?:carries|rushes)|goal ?line (?:carries|rushes)/ },
  { id: "rushing_success_rate", ...ready("rushing_success_rate", "carries", 100, "RB"), pct: true, name: "rushing success rate", re: /(?:rush(?:ing)?|run(?:ning)?) success rate/ },
  { id: "passing_cpoe", ...ready("passing_cpoe", "attempts", 200, "QB"), name: "completion rate over expected", re: /completion (?:percentage|percent|pct|rate|%) (?:over|above) (?:expected|expectation)|cpoe/ },
  { id: "epa_per_dropback", ...ready("epa_per_dropback", "dropbacks", 200, "QB"), name: "EPA per dropback", re: /epa (?:per|a) (?:dropback|drop back)/ },
  { id: "takeaways", ...sum("def_interceptions", "fumble_recovery_opp"), name: "takeaways", re: /takeaways|turnovers forced|forced turnovers/ },
  { id: "turnovers", ...sum("passing_interceptions", "fumbles_lost_total"), name: "turnovers", re: /turnovers|giveaways/ },
  { id: "average_depth_of_target", ...rate("receiving_air_yards", "targets", 1, 50), top: "highest", name: "average depth of target", re: /(?:average )?(?:depth of target|target depth)|adot|(?:receiving )?air (?:yards|yds) (?:per|a) target/ },
  { id: "average_pass_depth", ...rate("passing_air_yards", "attempts", 1, 200), top: "highest", name: "average pass depth", re: /average (?:depth of (?:throw|pass)|(?:throw|pass) depth)|(?:passing )?air (?:yards|yds) (?:per|an) (?:pass )?attempt/ },
  { id: "passing_air_yards", ...sum("passing_air_yards"), name: "passing air yards", re: /pass(?:ing)? air (?:yards|yardage|yds)|air (?:yards|yds) (?:thrown|passing)/ },
  { id: "receiving_air_yards", ...sum("receiving_air_yards"), name: "receiving air yards", re: /(?:receiving )?air (?:yards|yardage|yds)/ },
  { id: "deep_throw_rate", ...rate("passing_deep_attempts", "attempts", 1, 200), pct: true, top: "highest", name: "deep throw rate", re: /deep (?:throw|ball|pass|passing|shot|attempt) (?:rate|percentage|percent|pct|%)/ },
  { id: "deep_throws", ...sum("passing_deep_attempts"), name: "deep throws", re: /deep (?:throws?|balls?|pass(?:es)?|shots?|attempts?)/ },
  { id: "long_run_rate", ...rate("rushing_10", "carries", 1, 100), pct: true, top: "highest", name: "long run rate", re: /(?:long|explosive|big) (?:run|rush|rushing|carry) (?:rate|percentage|percent|pct|%)/ },
  { id: "long_runs", ...sum("rushing_10"), name: "long runs", re: /(?:long|explosive|big) (?:runs?|rushes|carries)/ },
  { id: "longest_field_goal", ...sum("fg_long"), max: true, name: "longest field goal", re: /longest (?:made )?(?:field goals?|fgs?)/ },
  { id: "field_goals", ...sum("fg_made"), name: "field goals", re: /(?:made )?(?:field goals?|fgs?)(?: made)?/ },
  { id: "completion_percentage", ...rate("completions", "attempts", 1, 200), pct: true, name: "completion percentage", re: /completion (?:percentage|percent|pct|rate|%)/ },
  { id: "catch_rate", ...rate("receptions", "targets", 1, 50), pct: true, name: "catch rate", re: /catch (?:percentage|percent|pct|rate|%)/ },
  { id: "yards_per_carry", ...rate("rushing_yards", "carries", 1, 100), name: "yards per carry", re: /(?:rushing )?yards (?:per|a|an) (?:carry|rush|rushing attempt|rush attempt)|ypc/ },
  { id: "yards_per_attempt", ...rate("passing_yards", "attempts", 1, 200), name: "yards per attempt", re: /(?:passing )?yards (?:per|a|an) (?:pass )?attempt|ypa/ },
  { id: "scrimmage_yards", ...sum("rushing_yards", "receiving_yards"), name: "scrimmage yards", re: /yards from scrimmage|(?:total )?scrimmage yards|total yards/ },
  { id: "punt_return_yards", ...sum("punt_return_yards"), name: "punt return yards", re: /punt return(?:ing)? yards/ },
  { id: "kickoff_return_yards", ...sum("kickoff_return_yards"), name: "kick return yards", re: /kick(?:off)? return(?:ing)? yards/ },
  { id: "passing_yards", ...sum("passing_yards"), name: "passing yards", re: /pass(?:ing)? (?:yards|yardage|yds)|yards passing|leading passers?/ },
  { id: "rushing_yards", ...sum("rushing_yards"), name: "rushing yards", re: /rush(?:ing)? (?:yards|yardage|yds)|yards rushing|(?:leading )?rushers?|in rushing(?! (?:yards|yds|yardage|touchdowns?|tds?|attempts) )/ },
  { id: "receiving_yards", ...sum("receiving_yards"), name: "receiving yards", re: /receiving (?:yards|yardage|yds)|yards receiving|leading receivers?|in receiving(?! (?:yards|yds|yardage|touchdowns?|tds?) )/ },
  { id: "passing_tds", ...sum("passing_tds"), name: "passing touchdowns", re: /pass(?:ing)? (?:touchdown|td)(?: pass(?:es)?)?s?|(?:touchdown|td) (?:passes|throws)|(?:touchdowns|tds) thrown/ },
  { id: "rushing_tds", ...sum("rushing_tds"), name: "rushing touchdowns", re: /rush(?:ing)? (?:touchdown|td)s?/ },
  { id: "receiving_tds", ...sum("receiving_tds"), name: "receiving touchdowns", re: /receiving (?:touchdown|td)s?|(?:touchdown|td) (?:catches|receptions)/ },
  { id: "total_touchdowns", ...sum("rushing_tds", "receiving_tds", "special_teams_tds", "def_tds", "fumble_recovery_tds"), name: "touchdowns scored", re: /(?:total )?(?:touchdown|td)s?(?: scored)?/ },
  { id: "interceptions_thrown", ...sum("passing_interceptions"), name: "interceptions thrown", re: /(?:interceptions?|ints?|picks?) thrown|thrown interceptions/ },
  { id: "defensive_interceptions", ...sum("def_interceptions"), name: "interceptions", re: /(?:defensive )?(?:interceptions?|ints?|picks?)/ },
  { id: "passing_epa", ...sum("passing_epa"), name: "passing EPA", re: /passing epa/ },
  { id: "sacks_taken", ...sum("sacks_suffered"), name: "sacks taken", re: /sacks? taken|(?:been |gotten |got )?sacked/ },
  { id: "sacks", ...sum("def_sacks"), name: "sacks", re: /sacks?(?: leaders?)?/ },
  { id: "tackles_for_loss", ...sum("def_tackles_for_loss"), name: "tackles for loss", re: /tackles? for (?:a )?loss|tfls?/ },
  { id: "tackles", ...sum("def_tackles_solo", "def_tackles_with_assist", "def_tackle_assists"), name: "tackles", re: /(?:total |combined )?(?:tackles?|tacklers?)/ },
  { id: "forced_fumbles", ...sum("def_fumbles_forced"), name: "forced fumbles", re: /forced fumbles?|fumbles? forced/ },
  { id: "passes_defended", ...sum("def_pass_defended"), name: "passes defended", re: /pass(?:es)? (?:defended|defensed|broken up|breakups?|deflections?|deflected)/ },
  { id: "qb_hits", ...sum("def_qb_hits"), name: "quarterback hits", re: /(?:qb|quarterback) hits?/ },
  { id: "completions", ...sum("completions"), name: "completions", re: /(?:pass )?completions|completed passes/ },
  { id: "carries", ...sum("carries"), name: "carries", re: /carries|rush(?:ing)? attempts/ },
  { id: "attempts", ...sum("attempts"), name: "pass attempts", re: /pass(?:ing)? attempts/ },
  { id: "receptions", ...sum("receptions"), name: "catches", re: /receptions|catches|passes caught/ },
  { id: "targets", ...sum("targets"), name: "targets", re: /targets/ },
  { id: "fantasy_ppg", fantasy: true, name: "fantasy points per game", re: /fantasy (?:points|pts|ppg)? ?(?:per|a) game|fantasy ppg|ppg/ },
  { id: "fantasy_points", fantasy: true, name: "fantasy points", re: /fantasy (?:points|pts|scoring|scorers?|leaders?)|(?:points|pts) in fantasy/ },
];
const METRIC = Object.fromEntries(METRICS.map(m => [m.id, m]));
const ROUTES = "A route here is a pass play the player was on the field for, so sites that chart every route may run a little higher.";
const MAN = "Man coverage was charted more often from 2023, so compare players within a season.";
const EXPLAIN = {
  play_action_rate: "That's how often he faked a handoff first, charted by FTN.",
  blitz_rate_faced: "That's how often a defense sent an extra rusher at him, charted by FTN.",
  epa_vs_blitz: "EPA is how many points a play was worth to the team. FTN charts the blitzes.",
  pressure_rate_faced: "Pro Football Reference charts pressures. Lower is better, and other sites count more.",
  epa_vs_man: `EPA is how many points a play was worth to the team. ${MAN}`,
  epa_vs_zone: "EPA is how many points a play was worth to the team.",
  yards_per_route_vs_man: MAN,
  drops: "Pro Football Reference charts drops. They're a judgment call, so other sites may differ.",
  drop_rate: "That's drops per target, charted by Pro Football Reference. Lower is better.",
  contested_catch_rate: "FTN charts contested catches: how often he came down with the ball when a defender was right there.",
  points_per_drive: "Kneel-downs and return touchdowns don't count.",
  points_allowed_per_drive: "Lower is better. Kneel-downs and return touchdowns don't count.",
  three_and_out_rate: "That's how often a drive went three plays without a first down and ended in a punt. Lower is better.",
  blitz_rate: "That's how often a defense sent an extra rusher on a pass play, charted by FTN.",
  motion_rate: "That's how often a player was in motion on a run or pass play, charted by FTN.",
  passer_rating_allowed: "That's the passer rating on throws at him, charted by Pro Football Reference. Lower is better, and picking the nearest defender is a judgment call.",
  yards_allowed_per_target: "Pro Football Reference charts who was covering. Lower is better.",
  completion_rate_allowed: "Pro Football Reference charts who was covering. Lower is better.",
  field_goals_over_expected: "That's how many more he made than an average kicker would from the same spots.",
  cap_hit: "Cap hits are from Over The Cap, for players who got into a game. They count what the team was charged that year, so a big contract can start small.",
  third_down_rate_allowed: "Lower is better.",
  red_zone_td_rate: "That's how often a drive inside the 20 ended in a touchdown.",
  starting_field_position: "That's yards from their own goal line when a drive began, so 30 is their own 30.",
  pass_rate_over_expected: "That's how much more often a team passed than the down, distance and score called for.",
  screen_rate: "That's how many pass plays were screens, charted by FTN.",
  time_to_throw: "That's seconds from snap to throw, by the league's player tracking. Longer isn't better or worse: scramblers hold the ball longest.",
  sack_rate: "Sack rate is sacks per pass play, so lower is better.",
  bad_throw_rate: "Pro Football Reference charts bad throws. Lower is better.",
  turnover_worthy_rate: "FTN charts throws that deserved to be picked, caught or not. Lower is better. It flagged far more in 2022, so compare players within a season.",
  separation: "Separation is the distance to the nearest defender when the ball arrives, by the league's player tracking.",
  yac_over_expected: "That's yards per catch beyond what an average player would add after the same catch.",
  rushing_yards_over_expected_per_carry: "That's yards per carry beyond what the blocking and defenders allowed for, by the league's player tracking.",
  yards_after_contact_per_carry: "Pro Football Reference charts where first contact happened, starting in 2018.",
  broken_tackles: "Pro Football Reference charts broken tackles, on runs and catches.",
  pressures: "Pressures are sacks, hits and hurries, charted by Pro Football Reference. Other sites chart their own and often count more.",
  missed_tackle_rate: "Pro Football Reference charts missed tackles. Lower is better.",
  target_share: "Target share is the slice of a team's passes thrown to one player, in the games he played.",
  snap_share: "Snap share is how much of the offense's playing time a player got, in the games he was active. Backs, receivers and tight ends only.",
  yards_per_route_run: ROUTES, targets_per_route_run: ROUTES,
  rushing_success_rate: "A run is a success if it left the team better placed to score: 4 yards on 3rd and 3 counts, 4 yards on 3rd and 8 doesn't.",
  passing_cpoe: "That's in percentage points: how much more often he completes passes than an average quarterback would on the same throws.",
  epa_per_dropback: "EPA is how many points a play was worth to the team. This averages it over every throw, sack and scramble.",
  turnovers: "Turnovers are interceptions thrown plus fumbles lost.",
  takeaways: "Takeaways are interceptions plus fumbles recovered from the other team.",
};
const SCORING = { half: "half-PPR", ppr: "full PPR", std: "standard" };
const POSITIONS = [["QB", /quarterbacks?|qbs?/], ["RB", /running ?backs?|rbs?/], ["WR", /wide receivers?|wide ?outs?|receivers?|wrs?/], ["TE", /tight ends?|tes?/],
  ["LB", /linebackers?|lbs?/], ["DB", /defensive backs?|dbs?/], ["DL", /defensive line(?:men|man)?|dls?/], ["K", /(?:place)?kickers?/]];
const PLURAL = { QB: "quarterbacks", RB: "running backs", WR: "wide receivers", TE: "tight ends", LB: "linebackers", DB: "defensive backs", DL: "defensive linemen", K: "kickers" };
const TEAMS = { ARI: ["Arizona", "Cardinals", "Cards"], ATL: ["Atlanta", "Falcons"], BAL: ["Baltimore", "Ravens"], BUF: ["Buffalo", "Bills"], CAR: ["Carolina", "Panthers"], CHI: ["Chicago", "Bears"],
  CIN: ["Cincinnati", "Bengals"], CLE: ["Cleveland", "Browns"], DAL: ["Dallas", "Cowboys"], DEN: ["Denver", "Broncos"], DET: ["Detroit", "Lions"], GB: ["Green Bay", "Packers"], HOU: ["Houston", "Texans"],
  IND: ["Indianapolis", "Colts"], JAX: ["Jacksonville", "Jaguars", "Jags"], KC: ["Kansas City", "Chiefs"], LA: ["Los Angeles|St Louis", "Rams"], LAC: ["Los Angeles|San Diego", "Chargers"], LV: ["Las Vegas|Oakland", "Raiders"],
  MIA: ["Miami", "Dolphins"], MIN: ["Minnesota", "Vikings"], NE: ["New England", "Patriots", "Pats"], NO: ["New Orleans", "Saints"], NYG: ["New York", "Giants"], NYJ: ["New York", "Jets"], PHI: ["Philadelphia|Philly", "Eagles"],
  PIT: ["Pittsburgh", "Steelers"], SEA: ["Seattle", "Seahawks"], SF: ["San Francisco", "49ers", "Niners"], TB: ["Tampa Bay|Tampa", "Buccaneers", "Bucs"], TEN: ["Tennessee", "Titans"], WAS: ["Washington", "Commanders", "Redskins", "Football Team"] };
const COUNTS = { two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, twelve: 12, fifteen: 15, twenty: 20 };
const N = "(\\d+|" + Object.keys(COUNTS).join("|") + ")";
const count = s => COUNTS[s] || +s;

const set = s => new Set(s.split(" "));
const FILLER = {
  any: set("who whos what whats which is are was were the a an in on for of to by with has have had did do does nfl season seasons year years his their and s please tell me show give list"),
  leaders: set("league leagues player players that lead leads led leading leader leaders top most highest best ranked ranking ranks ranking number get gets got gotten recorded record records made make caught catch threw throw thrown passed rushed run ran gained gain posted scored score all total any anyone during among finished finish"),
  finish: set("fantasy league player finish finished finishes finishing as at end ended up overall final football scoring how rank ranked top highest best leaders was year where place placed did get"),
  streak: set("when last time someone somebody anyone any player players most recent recently latest had scored score scores scoring put up went go gone game games week weeks at least or more than each every fantasy straight consecutive row that longest streak streaks run runs ever how long there been since it nfl league record gained gain gaining made make caught catch threw throw"),
  versus: set("how many much who whos has had have did stats stat better best more most"),
  player: set("how many much going doing play played playing perform performed passed good season seasons stats stat statistics numbers line look looking looked been so well get got gotten throw thrown threw run ran rush rushed score scored gain gained catch caught made make record recorded finish finished finishes rank ranked fantasy where overall total this far about as"),
};

const plain = s => s.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[\u2018\u2019]/g, "'");
const nameKey = s => { const p = plain(s).replace(/[.']/g, "").replace(/[^a-z0-9]+/g, " ").trim().split(" "); while (p.length > 1 && /^(jr|sr|ii|iii|iv|v)$/.test(p.at(-1))) p.pop(); return p.join(" "); };

let people = null;
async function index() {
  if (people) return people;
  const c = await load("core.json"), full = new Map(), last = new Map();
  const add = (map, key, i) => { const at = map.get(key); at ? at.push(i) : map.set(key, [i]); };
  c.players.forEach((name, i) => { const k = nameKey(name); if (k.includes(" ")) { add(full, k, i); add(last, k.slice(k.indexOf(" ") + 1), i); } });
  const rows = c.players.map(() => []);
  c.p.forEach((p, r) => rows[p].push(r));
  return people = { c, full, last, rows };
}

// -- reading a question -----------------------------------------------------
// Returns what was understood, and any words that were not.
function understand(question, P) {
  const got = {}, { c } = P;
  let text = " " + plain(question).replace(/'s\b/g, " ").replace(/s'(?=\s|$)/g, "s ").replace(/[.'](?!\d)/g, "").replace(/[^a-z0-9.+%]+/g, " ") + " ";
  const cross = re => { const m = new RegExp(`(?<= )(?:${re.source || re})(?= )`).exec(text); if (m) text = text.slice(0, m.index) + "|" + text.slice(m.index + m[0].length); return m; };

  if (cross(/(?:and )?(?:what|how) about/) || /^ and /.test(text)) got.more = true;
  // Names first: they can contain anything.
  const words = text.split(" ").filter(Boolean), named = [];
  for (let len = 4; len > 1; len--) for (let i = 0; i + len <= words.length; i++) {
    const key = words.slice(i, i + len).join(" ");
    if (P.full.has(key) && text.includes(` ${key} `)) { named.push(P.full.get(key)); cross(key.replace(/[.+]/g, "\\$&") + "(?: (?:jr|sr|ii|iii|iv))?"); }
  }
  if (named.length) got.who = named[0];
  if (named.length > 1) {
    // The page draws up to three lines, in the order the names were said.
    const said = " " + words.join(" ") + " ", at = ids => Math.min(...ids.map(i => { const k = said.indexOf(` ${nameKey(c.players[i])} `); return k < 0 ? Infinity : k; }));
    if (named.length > 3) got.several = true; else got.versus = named.sort((a, b) => at(a) - at(b));
    while (cross(/(?:compared?|comparison)(?: (?:to|with|between))?|vs|versus|side by side|better|between|or/));
  }

  let m;
  if (cross(/(?:in )?(?:half ppr|half point ppr|0?\.5 ppr)(?: scoring| leagues?)?/)) got.scoring = "half";
  else if (cross(/(?:in )?(?:non ppr|standard)(?: scoring| leagues?)?/)) got.scoring = "std";
  else if (cross(/(?:in )?(?:full )?ppr(?: scoring| leagues?)?/)) got.scoring = "ppr";

  // Seasons
  if ((m = cross(/(?:from |between )?((?:19|20)\d\d) (?:to|through|thru|and|until) ((?:19|20)\d\d)/))) got.when = { from: +m[1], to: +m[2] };
  else if ((m = cross(/since ((?:19|20)\d\d)/))) got.when = +m[1] === c.meta.first ? { every: true } : { from: +m[1], to: c.meta.season };
  else if ((m = cross(/(?:19|20)\d\d/))) got.when = { season: +m[0] };
  else if (cross(/last (?:year|season)/)) got.when = { season: c.meta.season - 1 };
  else if (cross(/(?:this|the current) (?:year|season)|right now|currently|today/)) got.when = { season: c.meta.season };
  if (cross(/(?:in )?(?:a|one|any|a single|single) (?:regular )?season|single season/)) { got.single = true; cross(/(?:of )?all time|(?:in )?(?:nfl )?history|ever/); got.when ||= { every: true }; }
  if (cross(/(?:in (?:his|their) |over (?:his|their) |over a |in a )?career/)) { got.career = true; got.when ||= { every: true }; }
  if (cross(/(?:of )?all time|(?:in )?(?:nfl )?history|ever/)) got.when ||= { every: true };
  cross(/so far/);
  if (cross(/(?:by|each|every|per) (?:season|year)|(?:season|year) (?:by|over) (?:season|year)|over (?:the|his|their) (?:years|career)/)) got.trend = true;
  if (cross(/(?:in the |during the )?(?:playoffs?|postseason)/)) got.post = true;
  cross(/(?:in the )?regular season/);

  // Runs of games
  const unit = "(?: regular season)?(?: nfl)?(?: games?| weeks?)?";
  if ((m = cross(`${N} (?:straight|consecutive)${unit}`) || cross(`${N} (?:games?|weeks?) (?:in a row|straight)`) || cross(`${N} in a row`))) got.games = count(m[1]);
  if (cross(/longest (?:active )?(?:streaks?|runs?)/)) got.longest = true;
  else if (!got.games && /longest/.test(text) && /straight|consecutive|streak/.test(text) && cross(/longest/)) got.longest = true;
  if (got.games || got.longest) {
    if (/ (?:per game|a game|averaged?|averaging|on average) /.test(text)) { cross(/per game|a game|on average/); cross(/averaged?|averaging/); got.average = true; }
    const need = "(?:at least )?(\\d+(?:\\.\\d+)?)\\+?(?: or more)?";
    const what = [["points", "(?:(?:fantasy )?(?:points|pts)|(?:point|pt) fantasy)"], ["passing_yards", "(?:pass(?:ing)? (?:yards?|yds)|yards? passing)"], ["rushing_yards", "(?:rush(?:ing)? (?:yards?|yds)|yards? rushing)"],
      ["receiving_yards", "(?:receiving (?:yards?|yds)|yards? receiving)"], ["passing_tds", "(?:pass(?:ing)? (?:touchdown|td)s?|(?:touchdown|td) passes)"], ["rushing_tds", "rush(?:ing)? (?:touchdown|td)s?"],
      ["receiving_tds", "(?:receiving (?:touchdown|td)s?|(?:touchdown|td) catch(?:es)?)"], ["receptions", "(?:receptions?|catch(?:es)?)"]];
    for (const [stat, re] of what) if ((m = cross(`${need} ${re}`) || cross(`(?:an? )()${re}`))) { got.stat = stat; got.need = m[1] ? +m[1] : 1; break; }
    if (!got.stat && (m = cross(need)) ) { got.stat = "points"; got.need = +m[1]; got.assumedPoints = true; }
    if (cross(/fantasy(?: points)?/) && got.stat !== "points") got.odd = true;
  }

  if (!got.games && !got.longest && cross(/game by game|week by week|(?:by|each|every) (?:week|game)|weekly(?: stats)?|game logs?/)) got.weekly = true;
  while (cross(/2 ?x? ?2|2 by 2|two by two|scatter ?plots?|scatter|quadrants?|matrix/)) got.grid = true;
  while (cross(/(?:charts?|graphs?|plot|plots)(?: of)?/));  // the page charts what it can without being asked
  if ((m = cross(/(?:the )?(qb|rb|wr|te) ?#?(\d{1,2})(?: overall)?/))) { got.pos = m[1].toUpperCase(); got.rank = +m[2]; }
  if ((m = cross(`top ${N}`))) got.top = count(m[1]);
  if (!got.games && !got.longest) for (const k of METRICS) if (cross(k.re)) { got.metric = k.id; break; }
  // "Best receiver against man coverage" leaves the stat to us.
  let loose = "";
  if (!got.metric && !got.games && !got.longest && (m = cross(/(?:perform(?:s|ed)? |good )?(?:vs|versus|against)(?: the)? (blitz|man|zone)(?: to man)?(?: coverage| defense)?/))) { loose = m[1]; got.metric = "epa_vs_" + loose; }
  // "The best sack rate" is the lowest one. A count has no lowest: everyone on the bench ties at zero.
  const asked = METRIC[got.metric];
  if (asked?.pct) cross(/how often/);
  if (asked?.rate) {
    if (cross(/(?:the )?(?:lowest|least|smallest|fewest)/) || (asked.id === "time_to_throw" && cross(/(?:the )?(?:quickest|fastest|shortest)/))) got.asc = true;
    else if (asked.id === "time_to_throw" && / (?:best|worst) /.test(text)) got.unclear = "best";
    else if (cross(/(?:the )?worst/)) got.asc = !asked.low;
    else if (cross(/(?:the )?best/)) got.asc = !!asked.low;
  }
  if (got.metric && !got.who) pairUp(got, cross, () => text, question);
  if (cross(/(?:on a |by |in )?(?:points )?per game(?: basis)?/) || (got.rank && got.metric === "fantasy_ppg")) got.perGame = true;
  // "Threw the most touchdowns" and "rushed for the most yards" name the stat with the verb.
  const verb = / (?:threw|throw|throws|thrown|passed) /.test(text) ? "passing" : / (?:rushed|ran|run|runs) /.test(text) ? "rushing" : / (?:caught|catch|catches) /.test(text) ? "receiving" : "";
  if (verb && got.metric === "total_touchdowns") got.metric = verb + "_tds";
  if (verb === "passing" && got.metric === "defensive_interceptions") got.metric = "interceptions_thrown";
  if (verb === "passing" && got.metric === "receiving_air_yards") got.metric = "passing_air_yards";
  if (verb && !got.metric && !got.games && !got.longest && cross(/yards|yds/)) got.metric = verb + "_yards";
  if (got.perGame) { if (got.metric === "fantasy_points") got.metric = "fantasy_ppg"; else if (got.metric !== "fantasy_ppg" && !got.rank) got.odd = "per game"; }
  if (!got.pos) for (const [pos, re] of POSITIONS) if (cross(re)) { got.pos = pos; break; }
  if (got.pos === "QB") got.metric = { defensive_interceptions: "interceptions_thrown", total_touchdowns: "passing_tds", receiving_air_yards: "passing_air_yards", average_depth_of_target: "average_pass_depth" }[got.metric] || got.metric;
  const his = got.pos || (got.who?.length === 1 && posOf(c, P.rows[got.who[0]].at(-1)));
  if (/^(?:man|zone)$/.test(loose) && /^(?:WR|TE|RB)$/.test(his)) got.metric = "yards_per_route_vs_" + loose;
  if (got.metric === "blitz_rate" && (got.who || got.pos === "QB")) got.metric = "blitz_rate_faced";
  if (got.pair) settle(got);
  for (const [code, [city, ...nick]] of Object.entries(TEAMS)) if (cross(plain(`(?:(?:${city}) )?(?:${nick.join("|")})`)) || (!/Los Angeles$|New York/.test(city) && cross(plain(city.replace("Los Angeles|", ""))))) { got.team = code; break; }
  if (got.metric && !got.pair && !got.who && !got.pos) {
    const k = METRIC[got.metric], own = family(k) === "DEF" || k.defense || k.id === "takeaways";
    const given = { points_per_drive: "points_allowed_per_drive", third_down_rate: "third_down_rate_allowed" }[got.metric];
    if (given && (cross(/allow(?:s|ed|ing)?|(?:gives?|gave|given) up/) || (got.metric === "third_down_rate" && / defenses? /.test(text)))) { got.metric = given; if (got.asc != null && !/ (?:lowest|least|fewest) /.test(plain(question))) got.asc = !got.asc; }
    // "Which defense has the most rushing yards" asks what it allowed, which we don't have.
    const side = given === got.metric || own ? "defenses?" : "offenses?";
    if ((k.squad || !got.team) && cross(`(?:(?:which|what|for|each|every|all|by|among|per) )*(?:the )?(?:nfl )?(?:teams?(?: ${side})?|${side})`)) got.byTeam = true;
    if (k.squad) { got.byTeam = true; cross(/scores?|scored|averages?|averaged|goes|went|uses?|used/); }
    if (got.byTeam && !asked?.rate && cross(/(?:the )?(?:lowest|least|fewest)/)) got.asc = true;
  }

  const intent = got.games || got.longest ? "streak" : got.versus ? "versus" : got.who ? "player" : got.rank || (got.pos && !got.metric && / (?:finish|finished|fantasy) /.test(text)) ? "finish" : "leaders";
  got.fantasy = / (?:fantasy|finish|finished|finishes|rank|ranked) /.test(text);
  if (/ (?:how many|how much) /.test(text)) got.howMany = true;
  const over = kind => text.split(/[ |]+/).filter(w => w && !FILLER.any.has(w) && !FILLER[kind].has(w));
  let left = over(intent);
  if (got.howMany) left = left.filter(w => !/^(how|many|much)$/.test(w));
  if (got.trend && !got.who && !got.team) left.push("by season");
  // A surname on its own counts as a name when nothing else is unexplained.
  if (left.length && !got.who && (intent === "leaders" || intent === "streak")) {
    const alone = over(intent === "streak" ? "streak" : "player"), key = alone.join(" ");
    if (key.length > 3 && P.last.has(key)) { got.who = P.last.get(key); got.surname = alone.map(w => w[0].toUpperCase() + w.slice(1)).join(" "); left = []; }
  }
  if (got.unclear && !got.pair && !got.who) left.push(`${got.unclear} time to throw`);
  got.left = left;
  return got;
}

// Two stats in one question make a 2x2: "air yards and fantasy points".
const PASSING = /^(?:epa_per_dropback|epa_vs|play_action|blitz_rate_faced|pressure_rate|time_to_throw|sack_rate|bad_throw|turnover_worthy|completion_percentage|yards_per_attempt|average_pass_depth|deep_|passing_|completions|attempts|interceptions_thrown|sacks_taken)/;
function pairUp(got, cross, text, question) {
  const second = METRICS.find(k => k.id !== got.metric && new RegExp(`(?<= )(?:${k.re.source})(?= )`).test(text()));
  if (!second) return;
  cross(second.re); while (cross(/vs|versus|against|compared (?:to|with)|compare|by|plotted|relationship between|between|or|both/));
  if (cross(/(?:(?:for|each|every|all|per|across|among|which) )*(?:the )?teams?(?: offenses?)?|offenses?/)) got.byTeam = true;
  // The first stat named goes across the bottom.
  const said = " " + plain(question).replace(/[^a-z0-9.+%]+/g, " ") + " ", at = m => said.search(new RegExp(m.re.source));
  let pair = [METRIC[got.metric], second].sort((a, b) => at(a) - at(b)).map(m => m.id);
  got.pair = pair; delete got.metric;
}
// "Air yards" and "interceptions" mean the passer's when the other stat is a passer's.
function settle(got) {
  let pair = got.pair; const passing = pair.some(id => PASSING.test(id)) || got.pos === "QB";
  if (passing) pair = pair.map(id => ({ receiving_air_yards: "passing_air_yards", total_touchdowns: "passing_tds", defensive_interceptions: "interceptions_thrown", average_depth_of_target: "average_pass_depth" })[id] || id);
  // A rate beside a season total mostly shows who played more, so match it with a rate.
  if (pair.includes("passing_air_yards") && pair.some(id => METRIC[id].rate)) { pair = pair.map(id => id === "passing_air_yards" ? "average_pass_depth" : id); got.perThrow = true; }
  got.pair = pair;
}

// A follow-up such as "and in 2020?" keeps what the last question was about.
const SAYS = ["versus", "who", "metric", "rank", "games", "longest", "stat", "weekly", "pair"];
function follow(before, now) {
  const says = SAYS.some(k => now[k]);
  if (!before || (says && !now.more) || !(says || now.when || now.pos || now.team || now.scoring || now.post || now.top)) return now;
  const out = { ...before, ...now, left: now.left, fantasy: before.fantasy || now.fantasy };
  if (now.when && !now.career) { delete out.career; if (!now.single) delete out.single; }
  if (now.metric && now.asc == null) delete out.asc;
  if (now.metric) for (const k of ["rank", "games", "longest", "stat", "need"]) delete out[k];
  if (now.games || now.longest || now.rank) delete out.weekly;
  if (now.metric || now.who || now.rank || now.games || now.longest) delete out.pair;
  if (now.pair) for (const k of ["metric", "who", "rank", "games", "longest", "stat", "weekly"]) delete out[k];
  if (now.pos || now.who) delete out.byTeam;
  if (!now.trend) delete out.trend;
  if (now.who && !now.versus || now.rank || now.games || now.longest || now.pair || now.pos) delete out.versus;
  if (now.rank) { delete out.metric; delete out.who; }
  if (now.who) { delete out.top; if (!now.pos) delete out.pos; if (!now.team) delete out.team; }
  if (before.rank && now.pos && !now.rank) out.rank = before.rank;
  return out;
}

// -- working out the answer -------------------------------------------------
class Stop extends Error { constructor(text, offer = true) { super(text); this.offer = offer; } }
const DATE = d => { const [y, m, day] = d.split("-").map(Number); return new Date(y, m - 1, day).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }); };
const round = (v, n = 3) => (v == null ? null : +(Math.round(+(v + "e" + n)) + "e-" + n) || +v.toFixed(n));
const fmt = (v, m) => v == null ? "–" : m?.money ? `$${v.toFixed(1)}M` : m?.pct ? (v * 100).toFixed(1) + "%" : m?.rate ? v.toFixed(m.places ?? 2) : v.toLocaleString("en-US", { maximumFractionDigits: 1 });
const nth = n => n + (n % 100 > 10 && n % 100 < 14 ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th");
const join = a => a.length < 3 ? a.join(" and ") : a.slice(0, -1).join(", ") + " and " + a.at(-1);
const ranked = (rows, limit, up) => {
  rows.sort((a, b) => (up ? a.value - b.value : b.value - a.value) || (a.player < b.player ? -1 : a.player > b.player ? 1 : 0));
  let rank = 0; rows.forEach((r, i) => { if (!i || r.value !== rows[i - 1].value) rank = i + 1; r.rank = rank; });
  return rows.filter(r => r.rank <= limit);
};
const md = (cols, rows) => [`| ${cols.join(" | ")} |`, `|${cols.map(() => "---").join("|")}|`, ...rows.map(r => `| ${r.join(" | ")} |`)].join("\n");
const inSeason = (c, s) => s === c.meta.season && !c.meta.done ? `through week ${c.meta.week} of ${s}` : `in ${s}`;
const checkSeason = (c, s) => { if (s < c.meta.first || s > c.meta.season) throw new Stop(`Our stats run from ${c.meta.first} to ${c.meta.season}, so there's nothing for ${s}.`, false); return s; };

// Seasons a stat was never really collected for, from the columns it uses.
const gapOf = (c, m) => { const g = (m.cols || []).map(x => c.meta.gaps[x]).filter(Boolean); return g.length ? [Math.min(...g.map(x => x[0])), Math.max(...g.map(x => x[1]))] : null; };
const inGap = (gap, s) => !!gap && s >= gap[0] && s <= gap[1];
// Routes for a season are published once it is over.
const notYet = (c, ...ms) => { const m = ms.find(m => latest(c, m) < c.meta.season); return `${plural(m)} for ${c.meta.season} come out after the season ends.`; };
const latest = (c, ...ms) => Math.min(c.meta.season, ...ms.flatMap(m => (m.cols || []).map(x => c.meta.late[x] ?? Infinity)));
const checkLate = (c, m, from, to) => { const last = Math.min(...(m.cols || []).map(x => c.meta.late[x] ?? Infinity)); if (from > last) throw new Stop(`${plural(m)} come out after the season ends, so there's nothing for ${from} yet. The latest is ${last}.`, false); return Math.min(to, last); };
const gapSays = (c, gap) => gap[0] === c.meta.first ? `only go back to ${gap[1] + 1}` : `are missing for ${gap[0]} through ${gap[1]}`;
const plural = m => m.rate ? `${m.name[0].toUpperCase() + m.name.slice(1)} numbers` : m.name[0].toUpperCase() + m.name.slice(1);
const checkGap = (c, m, from, to) => { const gap = gapOf(c, m); if (inGap(gap, from) && inGap(gap, to)) throw new Stop(`${plural(m)} ${gapSays(c, gap)}, so there's nothing for ${from === to ? from : `${from} through ${to}`}.`, false); return gap && from <= gap[1] && to >= gap[0] ? gap : null; };

const statColumn = (c, name, empty = 0) => column(`season/${name}.json`, c.p.length, empty);
async function values(c, m, scoring) {
  if (m.fantasy) {
    const pts = await column(`season/points_${scoring}.json`, c.p.length, null);
    return { at: r => pts[r] == null ? null : m.id === "fantasy_ppg" ? pts[r] / c.g[r] : pts[r], pts };
  }
  const cols = await Promise.all(m.cols.map((n, i) => statColumn(c, n, m.blank && !i ? null : 0))), gap = gapOf(c, m);
  return { at: r => inGap(gap, c.s[r]) ? null : m.value(cols.map(x => x[r])), volume: m.volume != null ? cols[m.volume] : null, cols };
}
const fitsPosition = (c, r, pos) => !pos || (["QB", "RB", "WR", "TE"].includes(pos) ? c.fposs[c.fpos[r]] === pos : c.poss[c.pos[r]] === pos || c.groups[c.group[r]] === pos);
const fitsTeam = (c, r, team) => !team || (c.teams[c.team[r]] || "").split("/").includes(team);
const posOf = (c, r) => c.fposs[c.fpos[r]] || c.poss[c.pos[r]] || "";

// Every team counts, so there is no minimum and the fewest means something.
async function teamLeaders(P, q) {
  const { c } = P, m = METRIC[q.metric], post = q.post ? 1 : 0, t = await load("teams.json"), when = q.when || { season: latest(c, m) };
  const has = m.cols && m.cols.filter((_, i) => i !== m.volume);
  if (m.fantasy || !has.every(x => t.stats[x])) throw new Stop(`We don't have ${m.name} for teams here.`);
  if (when.season == null && !q.single) throw new Stop(`We can only rank teams one season at a time here. Add a year, or ask for the best "in a season".`);
  const from = when.season ?? when.from ?? c.meta.first, to = when.season ?? when.to ?? c.meta.season;
  checkSeason(c, from); checkSeason(c, to); checkLate(c, m, from, to);
  const gap = checkGap(c, m, from, to), start = gap && from >= gap[0] ? gap[1] + 1 : from, one = when.season != null;
  let rows = [];
  if (q.trend && q.team) {
    const nick = teamName(q.team).replace(/^the /, "");
    t.team.forEach((code, i) => { if (code !== q.team || t.post[i] !== post || inGap(gapOf(c, m), t.s[i])) return; const x = m.value(m.cols.map((k, n) => t.stats[k]?.[i] ?? (m.blank && !n ? null : 0))); if (x != null) rows.push({ team: code, season: t.s[i], games: t.g[i], value: round(x) }); });
    if (!rows.length) throw new Stop(`We don't have ${m.name} for the ${nick}.`, false);
    const best = rows.reduce((a, r) => (m.low ? r.value < a.value : r.value > a.value) ? r : a), last = rows.at(-1), live = last.season === c.meta.season && !c.meta.done, own = gapOf(c, m);
    return { step: `Looking up the ${nick}`, rows, assumed: [m.name, `the ${nick}`, q.post ? "playoffs only" : "regular season only"], text: [`The **${nick}** ${live ? "are" : "were"} at **${fmt(last.value, m)}** for ${m.name} ${inSeason(c, last.season)}. Their best year was ${best.season}, at **${fmt(best.value, m)}**.`,
      md(["Season", "Games", m.name[0].toUpperCase() + m.name.slice(1)], rows.map(r => [r.season, r.games, fmt(r.value, m)])), own ? `${plural(m)} ${gapSays(c, own)}.` : "", (EXPLAIN[m.id] || "").replace(/\bhim\b/g, "the quarterback").replace(/\bhe\b/g, "the player")].filter(Boolean).join("\n\n") };
  }
  t.team.forEach((code, i) => {
    if (t.post[i] !== post || t.s[i] < from || t.s[i] > to || inGap(gap, t.s[i])) return;
    const x = m.value(m.cols.map((k, n) => t.stats[k]?.[i] ?? (m.blank && !n ? null : 0)));
    if (x != null) rows.push({ player: code, team: code, season: t.s[i], games: t.g[i], value: round(x) });
  });
  const up = q.asc ?? (q.team && m.low), all = ranked(rows, Infinity, up), scope = one ? inSeason(c, when.season) : `in a season, going back to ${start}`, po = q.post ? " in the playoffs" : "";
  rows = q.team ? all.filter(r => r.team === q.team) : all.filter(r => r.rank <= Math.min(q.top || 10, 32));
  if (!rows.length) throw new Stop(`${q.team ? teamName(q.team).replace("the", "The") : "Nobody"} ${q.team ? "don't show" : "shows"} up for ${m.name}${po} ${scope}.`, false);
  const now = one && when.season === c.meta.season && !c.meta.done, first = rows.filter(r => r.rank === rows[0].rank), say = fmt(rows[0].value, m) + (m.unit || ""), most = up ? (m.rate ? "lowest" : "fewest") : m.rate ? "highest" : "most";
  const nick = r => `**${teamName(r.team).replace(/^the /, "")}**${one ? "" : ` (${r.season})`}`;
  const text = [q.team
    ? `The ${nick(rows[0])} ${now ? "have" : "had"} ${m.rate ? `${/^[aeiou]/i.test(m.name) ? "an" : "a"} ${m.name} of **${say}**`.replace("a points", "**points").replace(/\*\*(points.*) of \*\*(.*)\*\*/, "**$2** $1") : `**${say}** ${m.name}`}${po} ${scope}, ${rows[0].rank === 1 ? "" : nth(rows[0].rank) + " "}${most}${one ? " in the league" : ""}.`
    : `The ${join(first.slice(0, 6).map(nick))}${first.length > 6 ? ` and ${first.length - 6} others` : ""} ${first.length > 1 ? `${now ? "are" : "were"} tied for` : now ? "have" : "had"} the ${most} ${m.name}${po} ${scope}, with **${say}**${first.length > 1 ? " each" : ""}.`,
    md(["Rank", "Team", ...(one ? [] : ["Season"]), "Games", m.name[0].toUpperCase() + m.name.slice(1)], rows.map(r => [r.rank, teamName(r.team).replace(/^the /, ""), ...(one ? [] : [r.season]), r.games, fmt(r.value, m)]))];
  if (gap) text.push(`${plural(m)} ${gapSays(c, gap)}.`);
  if (!q.when && latest(c, m) < c.meta.season) text.push(notYet(c, m));
  if (EXPLAIN[m.id]) text.push(EXPLAIN[m.id].replace("at him", "at the quarterback").replace(/\bhe\b/g, "the player"));
  return { step: `Ranking teams by ${m.name}`, text: text.join("\n\n"), rows: rows.map(({ player, ...r }) => r), assumed: [m.name, "teams", q.post ? "playoffs only" : "regular season only", scope.replace(/^in /, "")] };
}

async function leaders(P, q) {
  const { c } = P, m = METRIC[q.metric], scoring = q.scoring || "half", post = q.post ? 1 : 0, limit = Math.min(q.top || 10, 25);
  const when = q.when || { season: latest(c, m) }, v = await values(c, m, scoring);
  const label = m.fantasy ? `${SCORING[scoring]} ${m.name}` : m.name, notes = [], assumed = [label];
  const totals = when.season == null && !q.single;
  const from = when.season ?? when.from ?? c.meta.first, to = when.season ?? when.to ?? c.meta.season;
  checkSeason(c, from); checkSeason(c, to);
  if (from > to) throw new Stop("Those years are backwards. Put the earlier one first.", false);
  // "Since 1999" for a stat that starts in 2009 has to say 2009.
  checkLate(c, m, from, to);
  const gap = checkGap(c, m, from, to), start = gap && from >= gap[0] ? gap[1] + 1 : from;
  let rows = [], minimum = 0, scope;

  if (totals) {
    if (m.rate || m.max || m.id === "fantasy_ppg") throw new Stop(`We can only rank ${m.name} one season at a time here. Add a year, or ask for the best "in a season".`);
    const by = new Map();
    for (let r = 0; r < c.p.length; r++) {
      if (c.post[r] !== post || c.s[r] < from || c.s[r] > to || !fitsPosition(c, r, q.pos) || !fitsTeam(c, r, q.team)) continue;
      const x = v.at(r); if (x == null) continue;
      const t = by.get(c.p[r]) || { p: c.p[r], player: c.players[c.p[r]], games: 0, value: 0, years: [c.s[r], c.s[r]] };
      t.games += c.g[r]; t.value += x; t.years[1] = c.s[r]; by.set(c.p[r], t);
    }
    rows = [...by.values()].map(t => ({ ...t, value: round(t.value) }));
    scope = to === c.meta.season && (start > from || from === c.meta.first) ? `since ${start}` : `from ${start} through ${to}`;
    if (from === c.meta.first && !gap) notes.push(`Our stats start in ${c.meta.first}, so anything before that is missing.`);
    if (q.team) notes.push("If a player changed teams midseason, the whole season counts.");
  } else {
    if (m.volume != null || m.id === "fantasy_ppg") {
      const weeks = when.season != null ? c.meta.weeks[q.post ? "POST" : "REG"][when.season] || 0 : 17;
      minimum = m.id === "fantasy_ppg" ? Math.max(1, Math.floor(weeks / 2)) : Math.ceil(m.minimum * Math.min(1, weeks / 17));
      assumed.push(`minimum ${minimum} ${m.id === "fantasy_ppg" ? "games" : UNITS[m.cols[1]]}`);
    }
    for (let r = 0; r < c.p.length; r++) {
      if (c.post[r] !== post || c.s[r] < from || c.s[r] > to || !fitsPosition(c, r, q.pos) || !fitsTeam(c, r, q.team)) continue;
      if (minimum && (m.fantasy ? c.g[r] : v.volume[r]) < minimum) continue;
      const x = v.at(r); if (x == null) continue;
      rows.push({ p: c.p[r], player: c.players[c.p[r]], pos: posOf(c, r), team: c.teams[c.team[r]] || "", season: c.s[r], games: c.g[r], value: round(x) });
    }
    scope = when.season != null ? (m.money ? `in ${when.season}` : inSeason(c, when.season)) : `in a season${from > c.meta.first ? ` from ${start} through ${to}` : `, going back to ${start}`}`;
    if (q.team) notes.push("If a player changed teams midseason, the whole season counts.");
  }
  rows = ranked(rows.filter(r => m.rate || r.value > 0), limit, q.asc);
  if (!rows.length) throw new Stop(`Nobody shows up for ${label}${q.post ? " in the playoffs" : ""} ${scope}.`, false);
  assumed.push(q.post ? "playoffs only" : "regular season only", scope.replace(/^in /, ""));
  if (minimum) notes.push(`Minimum ${assumed[1].replace("minimum ", "")}.`);
  if (m.id === "defensive_interceptions" && !q.pos) notes.push("That's picks by defenders. For quarterbacks, ask about interceptions thrown.");
  if (m.id === "total_touchdowns") notes.push("Passing touchdowns don't count here.");
  if (m.id === "tackles") notes.push("Tackles are a judgment call by each stadium's scorer, so other sites may be off by a few.");
  if (m.id === "scrimmage_yards") notes.push("That's rushing plus receiving.");
  if (gap) notes.push(`${plural(m)} ${gapSays(c, gap)}${totals && start === from ? ", so anyone who played then is shortchanged here" : ""}.`);
  if (m.id === "receiving_air_yards") notes.push("Air yards are how far a pass travels past the line of scrimmage. Every target counts, caught or not.");
  if (m.id === "passing_air_yards") notes.push("Air yards are how far a pass travels past the line of scrimmage. Every throw counts, complete or not.");
  if (m.id === "average_depth_of_target") notes.push("That's air yards per target: how far downfield a player's passes are thrown.");
  if (m.id === "average_pass_depth") notes.push("That's air yards per attempt. Throwaways count, so some sites run a little higher.");
  if (/^deep/.test(m.id)) notes.push("A deep throw travels 20 or more yards past the line of scrimmage.");
  if (/^long_run/.test(m.id)) notes.push("A long run gains 10 or more yards.");
  if (!q.when && latest(c, m) < c.meta.season) notes.push(notYet(c, m));
  if (EXPLAIN[m.id]) notes.push(EXPLAIN[m.id]);
  if (m.fantasy) notes.push("No kickers or team defenses.");

  const first = rows.filter(r => r.rank === 1), top = first[0], where = q.team ? ` for ${teamName(q.team)}` : "", among = q.pos ? ` among ${PLURAL[q.pos]}` : "", po = q.post ? " in the playoffs" : "";
  const say = m.max ? `${fmt(top.value, m)} yards` : m.rate ? fmt(top.value, m) + (m.unit || "") : `${fmt(top.value, m)}`;
  const year = r => when.season == null && !totals ? ` (${r.season})` : "";
  const live = when.season === c.meta.season && !c.meta.done;
  const lead = first.length > 1
    ? `${join(first.slice(0, 6).map(r => `**${r.player}**${year(r)}`))}${first.length > 6 ? ` and ${first.length - 6} others` : ""} ${live ? "are" : "were"} tied for the ${q.asc ? "lowest" : m.rate ? "highest" : "most"} ${label}${among}${where}${po} ${scope}, with **${say}** each.`
    : `**${top.player}** ${totals || live ? "has" : "had"} the ${q.asc ? "lowest" : m.rate ? m.top || "best" : m.max ? "" : "most"} ${label}${among}${where}${po} ${scope}, with **${say}**${year(top)}.`.replace("the  ", "the ");
  // "Leads the league in sacks" reads better than "has the most sacks", where it fits.
  const field = q.pos && !q.team ? `all ${PLURAL[q.pos]}` : q.team && !q.pos ? teamName(q.team) : !q.team ? "the league" : "";
  const simple = first.length === 1 && !totals && when.season != null && !m.rate && !m.max && !q.post && field;
  const opening = simple ? `**${top.player}** ${live ? "leads" : "led"} ${field} in ${label}${live ? "" : ` ${scope}`} with **${say}**${live ? ` ${scope}` : ""}.` : lead;
  const cols = ["Rank", "Player", ...(totals ? ["Seasons"] : ["Team", ...(when.season == null ? ["Season"] : [])]), "Games", label[0].toUpperCase() + label.slice(1)];
  const line = r => [r.rank, r.player, ...(totals ? [r.years[0] === r.years[1] ? r.years[0] : `${r.years[0]}–${r.years[1]}`] : [r.team, ...(when.season == null ? [r.season] : [])]), r.games, fmt(r.value, m)];
  return { step: `Ranking players by ${m.name}`, text: [opening, md(cols, rows.map(line)), ...notes].join("\n\n"), rows, assumed };
}
const GROUPS = { QB: ["quarterbacks", ["QB"], "attempts", 200], RB: ["running backs", ["RB"], "carries", 100], "WR/TE": ["wide receivers and tight ends", ["WR", "TE"], "targets", 50],
  WR: ["wide receivers", ["WR"], "targets", 50], TE: ["tight ends", ["TE"], "targets", 50], DEF: ["defenders", ["DL", "LB", "DB"], "tackles", 20] };
const SHORT_NAME = { average_pass_depth: "air yards per attempt", average_depth_of_target: "air yards per target", completion_percentage: "completion rate" };
const family = m => { if (m.family) return m.family; if (m.fantasy) return "fantasy"; const c = m.cols.join(" "); if (/def_/.test(c) && !/tds/.test(c)) return "DEF"; if (/passing_|attempts|completions|sacks_suffered/.test(c)) return "QB";
  const rush = /rushing_|carries/.test(c), rec = /receiv|targets|recept/.test(c); return rush && rec ? "both" : rush ? "RB" : rec ? "WR/TE" : "other"; };
const middle = a => { const s = [...a].sort((x, y) => x - y), n = s.length; return (s[(n - 1) >> 1] + s[n >> 1]) / 2; };

// Two stats for everyone who qualifies, split at the middle of the group.
async function compare(P, q) {
  const { c } = P, ms = q.pair.map(id => METRIC[id]), scoring = q.scoring || "half", post = q.post ? 1 : 0;
  if (q.when && q.when.season == null) throw new Stop("A 2x2 works one season at a time. Which year?", false);
  if (q.team) throw new Stop("A 2x2 needs the whole league to compare against, so leave the team out.", false);
  if (q.top) throw new Stop("A 2x2 shows everyone who qualifies, so leave out the number.", false);
  const season = checkSeason(c, q.when?.season ?? latest(c, ...ms)), kinds = new Set(ms.map(family));
  for (const m of ms) { checkGap(c, m, season, season); checkLate(c, m, season, season); }
  const weeks = c.meta.weeks[post ? "POST" : "REG"][season] || 0, share = Math.min(1, weeks / 17), rows = [], notes = [];
  const teams = q.byTeam || kinds.has("team") || (!q.pos && kinds.has("QB") && (kinds.has("RB") || kinds.has("WR/TE")));
  let who = "teams", floor = 0, unit = "";
  if (teams) {
    if (q.pos) throw new Stop(`${plural(ms.find(m => m.squad) || ms[0])} are kept for teams, so leave the position out.`, false);
    const t = await load("teams.json");
    for (const m of ms) if (m.fantasy || !m.cols.every(x => t.stats[x])) throw new Stop(`We don't have ${m.name} for teams here.`);
    t.team.forEach((code, i) => { if (t.s[i] !== season || t.post[i] !== post) return; const [x, y] = ms.map(m => m.value(m.cols.map((k, n) => t.stats[k][i] ?? (m.blank && !n ? null : 0)))); if (x == null || y == null) return;
      const more = {}; for (const m of ms) { const k = m.volume != null && m.cols[m.volume]; if (k && t.stats[k] && !q.pair.includes(k)) more[k] = t.stats[k][i]; }
      if (!post) more.record = [t.stats.wins[i], t.stats.losses[i], t.stats.ties[i]].filter((n, j) => j < 2 || n > 0).join("-");
      rows.push({ team: code, games: t.g[i], x: round(x), y: round(y), more }); });
  } else {
    const known = [...kinds].filter(k => k !== "fantasy" && k !== "other"), key = q.pos || (kinds.has("both") || (kinds.has("RB") && kinds.has("WR/TE")) ? "RB" : known.length === 1 ? known[0] : "");
    if (!key) throw new Stop("For which position? Quarterbacks, running backs, receivers or tight ends?", false);
    let spots, need, min; [who, spots, need, min] = GROUPS[key] || [PLURAL[key] || key, [key], "tackles", 20];
    if (need === "targets" && inGap(c.meta.gaps.targets, season)) [need, min] = ["receptions", 30];
    floor = Math.max(1, Math.ceil(min * share)); unit = need === "receptions" ? "catches" : need;
    const vs = await Promise.all(ms.map(m => values(c, m, scoring))), vol = await values(c, METRIC[need], scoring), side = m => Math.max(1, Math.ceil(Math.min(30, m.minimum) * share)), half = Math.max(1, Math.floor(weeks / 2));
    const extra = ms.map((m, i) => m.volume != null && m.cols[m.volume] !== need ? [vs[i].volume, UNITS[m.cols[m.volume]], side(m)] : null).filter(Boolean);
    // What's behind each dot: the chances each rate is made of, then the year's main total.
    const main = { QB: "passing_yards", RB: "rushing_yards", "WR/TE": "receiving_yards", WR: "receiving_yards", TE: "receiving_yards" }[key], total = main && await values(c, METRIC[main], scoring);
    const behind = [[need, r => vol.at(r)], ...ms.map((m, i) => m.volume != null && [m.cols[m.volume], r => vs[i].volume[r]]), main && [main, r => total.at(r)]].filter(b => b && !q.pair.includes(b[0]));
    for (let r = 0; r < c.p.length; r++) {
      if (c.s[r] !== season || c.post[r] !== post || !spots.some(p => fitsPosition(c, r, p)) || !(vol.at(r) >= floor) || extra.some(([v, , need]) => v[r] < need) || (q.pair.includes("fantasy_ppg") && c.g[r] < half)) continue;
      const x = vs[0].at(r), y = vs[1].at(r); if (x == null || y == null) continue;
      rows.push({ player: c.players[c.p[r]], team: c.teams[c.team[r]] || "", games: c.g[r], x: round(x), y: round(y), more: Object.fromEntries(behind.map(([k, at]) => [k, at(r)])) });
    }
    for (const say of new Set(extra.map(([, u, n]) => ` and ${n} ${u}`))) unit += say;
  }
  // Hundreds of defenders have half a sack; the chart is about the ones who stand out.
  const place = k => { const s = rows.map(r => r[k]).sort((a, b) => a - b); return r => s.indexOf(r[k]) / (s.length - 1 || 1); };
  const crowd = rows.length > 100 && unit.startsWith("tackles");
  if (crowd) { const x = place("x"), y = place("y"), at = new Map(rows.map(r => [r, x(r) + y(r)])); rows.sort((a, b) => at.get(b) - at.get(a) || (a.player < b.player ? -1 : 1)); rows.length = 100; }
  if (rows.length < 4) throw new Stop(`Not enough ${who} qualify yet to split them four ways.`, false);
  const names = ms.map(m => SHORT_NAME[m.id] || (m.fantasy ? `${SCORING[scoring]} ${m.name}` : m.name)), mid = [middle(rows.map(r => r.x)), middle(rows.map(r => r.y))];
  const px = place("x"), py = place("y");
  const called = r => `**${r.player || teamName(r.team).replace(/^the /, "")}**`, order = f => [...rows].sort((a, b) => f(b) - f(a) || ((a.player || a.team) < (b.player || b.team) ? -1 : 1));
  const both = order(r => px(r) + py(r)), top = both.filter(r => r.x >= mid[0] && r.y >= mid[1]).slice(0, 3), a = order(r => px(r) - py(r))[0], b = order(r => py(r) - px(r))[0];
  const when = inSeason(c, season), The = teams ? "The " : "", out = [`${top.length ? `${The}${join(top.map(called))} ${ms.some(m => m.low || /^(?:turnovers|interceptions_thrown|sacks_taken|time_to_throw)$/.test(m.id)) ? `${top.length > 1 ? "are" : "is"} high in` : `${top.length > 1 ? "stand" : "stands"} out for`} both ${names[0]} and ${names[1]}` : `Nobody is in the top half for both ${names[0]} and ${names[1]}`} ${when}${post ? ", playoffs only" : ""}.`];
  if (a.x >= mid[0] && a.y < mid[1] && b.y >= mid[1] && b.x < mid[0]) out.push(`${The}${called(a)} ${teams ? "have" : "has"} the biggest gap the other way: high ${names[0]}, low ${names[1]}. ${teams ? "The " : ""}${called(b)} ${teams ? "are" : "is"} the reverse.`);
  if (!teams) out.push(crowd ? `That's the top 100 ${who} in the two stats combined.` : `That's ${rows.length} ${who} with at least ${floor} ${unit}.`);
  if (q.perThrow) notes.push("Air yards here are per attempt, so throwing more often doesn't help. They count every throw, complete or not.");
  else if (ms.some(m => m.id === "receiving_air_yards")) notes.push("Air yards are how far a pass travels past the line of scrimmage, caught or not.");
  if (ms.some(m => /^deep/.test(m.id))) notes.push("A deep throw travels 20 or more yards past the line.");
  if (ms.some(m => /^long_run/.test(m.id))) notes.push("A long run gains 10 or more.");
  if (!q.when && season < c.meta.season) notes.push(notYet(c, ...ms));
  // Two explanations can share a sentence; "lower is better" is unclear beside two stats.
  notes.push(...new Set(ms.flatMap(m => (EXPLAIN[m.id] || "").match(/[^.]+\.(?= |$)/g) || []).map(x => x.trim()).filter(x => x !== "Lower is better.")));
  const axis = i => ({ col: ms[i].id, name: names[i], percent: !!ms[i].pct, rate: (!!ms[i].rate && !ms[i].money) || ms[i].id === "fantasy_ppg", middle: mid[i] });
  return { step: `Comparing ${names[0]} and ${names[1]}`, rows: both.map(({ x, y, more, ...r }) => ({ ...r, [ms[0].id]: x, [ms[1].id]: y, ...more })), grid: { x: axis(0), y: axis(1), who, season }, table: true,
    assumed: [`${names[0]} and ${names[1]}`, who, ...(floor ? [`at least ${floor} ${unit}`] : []), post ? "playoffs" : "regular season", when.replace(/^in /, "")], text: [...out, notes.join(" ")].filter(Boolean).join("\n\n") };
}
const teamName = code => "the " + TEAMS[code][1];

async function finish(P, q) {
  const { c } = P, f = await load("finishes.json"), scoring = q.scoring || "half";
  const season = checkSeason(c, q.when ? q.when.season ?? bad() : c.meta.season);
  function bad() { throw new Stop("Pick one season for a fantasy finish, like 2023.", false); }
  if (q.post) throw new Stop("Fantasy finishes are regular season only.", false);
  if (!["QB", "RB", "WR", "TE"].includes(q.pos)) throw new Stop("We only have fantasy finishes for quarterbacks, running backs, receivers and tight ends.", false);
  if (q.team) throw new Stop("We can't split fantasy finishes by team here.");
  const basis = q.perGame ? "ppg_rank" : "rank", key = `${basis}_${scoring}`, rows = [];
  for (let i = 0; i < f.p.length; i++) if (f.season[i] === season && f.position[i] === q.pos && f[key][i] != null) rows.push(i);
  const say = i => ({ rank: f[key][i], player: c.players[f.p[i]], team: f.team[i], games: f.games[i], points: f[`points_${scoring}`][i], ppg: round(f[`points_${scoring}`][i] / f.games[i], 2) });
  const byRank = (a, b) => f[key][a] - f[key][b] || (c.players[f.p[a]] < c.players[f.p[b]] ? -1 : 1);
  rows.sort(byRank);
  const how = q.perGame ? "points per game" : "total points", live = season === c.meta.season && !c.meta.done;
  const assumed = [`${SCORING[scoring]} scoring`, `ranked by ${how}`, live ? `${season} so far, through week ${c.meta.week}` : `${season} regular season`];
  const table = (list, mark) => md(["Rank", "Player", "Team", "Games", ...(q.perGame ? ["Points", "Per game"] : ["Per game", "Points"])], list.map(i => { const r = say(i); return [r.rank, mark && r.rank === q.rank ? `**${r.player}**` : r.player, r.team, r.games, ...(q.perGame ? [fmt(r.points), fmt(r.ppg)] : [fmt(r.ppg), fmt(r.points)])]; }));
  if (!q.rank) {
    const list = rows.filter(i => f[key][i] <= Math.min(q.top || 12, 36)), top = say(list[0]);
    return { step: "Checking fantasy finishes", rows: list.map(say), assumed, text: [`**${top.player}** ${live ? "is" : "was"} the top fantasy ${PLURAL[q.pos].slice(0, -1)} ${inSeason(c, season)}, with **${fmt(q.perGame ? top.ppg : top.points)}** ${SCORING[scoring]} ${q.perGame ? "points per game" : "points"}.`, table(list)].join("\n\n") };
  }
  const hits = rows.filter(i => f[key][i] === q.rank), label = `${q.pos}${q.rank}`;
  const near = rows.filter(i => Math.abs(f[key][i] - q.rank) <= 2), out = [];
  if (!hits.length) {
    if (!near.length) throw new Stop(`${season} only had ${rows.length} ranked ${PLURAL[q.pos]}, so there's no ${label}.`, false);
    out.push(`Nobody was the ${label} ${inSeason(c, season)}. There was a tie just above that spot.`);
  } else {
    const who = join(hits.map(i => `**${say(i).player}**`)), r = say(hits[0]);
    out.push(`${who} ${live ? (hits.length > 1 ? "are" : "is") : "finished as"} the ${label} ${inSeason(c, season)}, with **${fmt(q.perGame ? r.ppg : r.points)}** ${SCORING[scoring]} ${q.perGame ? "points per game" : "points"}.`);
  }
  out.push(table(near, true));
  // "RB18" has several fair readings, so say when they disagree.
  const others = {};
  for (const [b, say2] of [["rank", "total points"], ["ppg_rank", "points per game"]]) for (const s of Object.keys(SCORING)) {
    if (`${b}_${s}` === key) continue;
    const names = f.p.map((_, i) => i).filter(i => f.season[i] === season && f.position[i] === q.pos && f[`${b}_${s}`][i] === q.rank).map(i => c.players[f.p[i]]).sort();
    others[`${SCORING[s]}, ${say2}`] = names.length ? join(names) : "nobody exactly";
  }
  const same = hits.length && new Set([join(hits.map(i => c.players[f.p[i]]).sort()), ...Object.values(others)]).size === 1;
  if (same) out.push("Same answer in every scoring format, and per game too.");
  else out.push(`The ${label} in other formats:`, Object.entries(others).map(([k, v]) => `- ${k[0].toUpperCase() + k.slice(1)}: ${v}`).join("\n"));
  return { step: "Checking fantasy finishes", text: out.join("\n\n"), rows: near.map(say), others, assumed };
}

async function streak(P, q) {
  const { c } = P;
  if (!q.stat) throw new Stop("A streak of what? Try \"18 fantasy points\" or \"100 rushing yards\".", false);
  if (q.post) throw new Stop("Streaks are regular season only here.");
  if (q.team) throw new Stop("We can't search streaks by team here.");
  if (q.pos && !["QB", "RB", "WR", "TE"].includes(q.pos)) throw new Stop("We can only search streaks for quarterbacks, running backs, receivers and tight ends here.");
  if (q.games && (q.games < 2 || q.games > 17)) throw new Stop("Pick a streak between 2 and 17 games. We don't carry them over from one season to the next.", false);
  if (!(q.need > 0)) throw new Stop("That number has to be more than zero.", false);
  const scoring = q.scoring || "half", w = await load("weeks.json"), file = q.stat === "points" ? `points_${scoring}` : q.stat;
  const v = await column(`week/${file}.json`, w.week.length, 0);
  const one = q.when && q.when.season != null ? checkSeason(c, q.when.season) : null, from = one ?? q.when?.from ?? c.meta.first, to = one ?? q.when?.to ?? c.meta.season;
  const only = q.who ? await person(P, { ...q, when: one != null ? q.when : undefined }) : null;
  const label = q.stat === "points" ? `${SCORING[scoring]} fantasy points` : METRIC[q.stat].name, need = fmt(q.need), goal = q.need === 1 ? `a ${label.replace(/ches$/, "ch").replace(/s$/, "")}` : `${need} or more ${label}`;
  const assumed = [`at least ${need} ${label} in every game`, "all in one season, skipping byes and missed games", "regular season", one ?? `${from} to ${to}`, `stats through ${DATE(c.meta.through)}`];
  const seasons = function* () { let at = 0; for (let k = 0; k < w.p.length; k++) { const start = at; at += w.n[k]; if (w.s[k] >= from && w.s[k] <= to && (!q.pos || w.pos[k] === q.pos) && (only == null || w.p[k] === only)) yield [k, start, at]; } };
  const span = r => r.first === r.last ? `${r.season} week ${r.first}` : `${r.season} weeks ${r.first}–${r.last}`;
  const chart = (k, first, last) => { let a = 0; for (let i = 0; i < k; i++) a += w.n[i]; return { player: c.players[w.p[k]], season: w.s[k], label, target: q.need, first, last, weeks: Array.from({ length: w.n[k] }, (_, i) => [w.week[a + i], round(v[a + i], 1)]) }; };
  const whose = only != null ? c.players[only] : "anyone";
  if (only != null) assumed.unshift(whose);

  if (!q.games) {
    const rows = [];
    for (const [k, a, b] of seasons()) for (let i = a; i < b;) {
      if (v[i] < q.need) { i++; continue; }
      let j = i, total = 0; while (j < b && v[j] >= q.need) total += v[j++];
      rows.push({ k, player: c.players[w.p[k]], pos: w.pos[k], season: w.s[k], first: w.week[i], last: w.week[j - 1], value: j - i, average: round(total / (j - i), 1) }); i = j;
    }
    rows.sort((x, y) => y.value - x.value || y.season * 100 + y.last - x.season * 100 - x.last || (x.player < y.player ? -1 : 1));
    let rank = 0; rows.forEach((r, i) => { if (!i || r.value !== rows[i - 1].value) rank = i + 1; r.rank = rank; });
    const list = rows.filter(r => r.rank <= 10), first = list.filter(r => r.rank === 1);
    if (!list.length) throw new Stop(`Nobody has had a game with ${need} ${label}.`, false);
    const held = first.length > 4 ? `${first.length} players share` : `${join(first.map(r => `**${r.player}** (${r.season})`))} ${first.length > 1 ? "share" : "had"}`;
    return { step: "Searching game logs for streaks", rows: list, games: chart(first[0].k, first[0].first, first[0].last), assumed, text: [`${held} the longest streak with ${goal}: **${first[0].value} straight games**.`,
      md(["Rank", "Player", "When", "Average", "Games in a row"], list.slice(0, 15).map(r => [r.rank, r.player, span(r), fmt(r.average), r.value])), "Streaks don't carry over between seasons. Byes and missed games don't end one."].join("\n\n") };
  }
  const find = test => {
    let best = 0, hits = [];
    for (const [k, a, b] of seasons()) for (let i = a + q.games - 1; i < b; i++) {
      const key = w.s[k] * 100 + w.week[i]; if (key < best) continue;
      let low = Infinity, total = 0; for (let j = i - q.games + 1; j <= i; j++) { low = Math.min(low, v[j]); total += v[j]; }
      if (test(low, total / q.games) < q.need) continue;
      if (key > best) { best = key; hits = []; }
      hits.push({ k, player: c.players[w.p[k]], pos: w.pos[k], season: w.s[k], first: w.week[i - q.games + 1], last: w.week[i], lowest: round(low, 1), average: round(total / q.games, 1), games: [...v.slice(i - q.games + 1, i + 1)] });
    }
    return hits.sort((x, y) => y.average - x.average || (x.player < y.player ? -1 : 1));
  };
  const rows = find(low => low), avg = find((_, mean) => mean);
  const table = list => md(["Player", "When", "Game by game", "Lowest", "Average"], list.slice(0, 12).map(r => [r.player, span(r), r.games.map(x => fmt(x)).join(", "), fmt(r.lowest), fmt(r.average)]));
  const out = [];
  if (!rows.length) out.push(`${only != null ? `**${whose}** has never had` : "Nobody has had"} ${goal} in ${q.games} straight games ${one ? `in ${one}` : `since ${from}`}.`);
  else {
    const r = rows[0];
    if (only != null) out.push(`**${whose}** last had ${goal} in ${q.games} straight games in **${r.first === r.last ? "week" : "weeks"} ${r.first}–${r.last} of ${r.season}**.`, table(rows));
    else out.push(`${join(rows.slice(0, 5).map(x => `**${x.player}**`))}${rows.length > 5 ? ` and ${rows.length - 5} more` : ""} did it most recently, with ${goal} in ${q.games} straight games through **week ${r.last} of ${r.season}**.`, table(rows));
  }
  const extra = avg.filter(x => !rows.some(r => r.player === x.player && r.season === x.season && r.last === x.last));
  if (extra.length) out.push(`If an *average* of ${need} over ${q.games} games is good enough, ${rows.length && extra[0].season === rows[0].season && extra[0].last === rows[0].last ? "add" : `it last happened in week ${extra[0].last} of ${extra[0].season}:`} ${join([...extra.slice(0, 5).map(x => `${x.player} (${fmt(x.average)})`), ...(extra.length > 5 ? [`${extra.length - 5} more`] : [])])}.`);
  if (q.assumedPoints) out.push("That's fantasy points. For yards or catches, say so in your question.");
  return { step: "Searching game logs for streaks", text: out.join("\n\n"), rows, games: rows.length ? chart(rows[0].k, rows[0].first, rows[0].last) : undefined, extra, assumed };
}

// Never guess between two players with the same name: ask.
async function person(P, q) {
  const { c } = P; let who = q.who;
  const season = q.when?.season, match = (p, s) => P.rows[p].some(r => (s == null || c.s[r] === s) && (!(q.games || q.longest || q.fantasy) || c.fpos[r] >= 0) && fitsPosition(c, r, q.pos) && fitsTeam(c, r, q.team));
  const narrow = list => { if (list.length) who = list; };
  if (who.length > 1) narrow(who.filter(p => match(p, null)));
  if (who.length > 1 && PASSING.test(q.metric || "")) narrow(who.filter(p => posOf(c, P.rows[p].at(-1)) === "QB"));
  if (who.length > 1 && season != null) narrow(who.filter(p => match(p, season)));
  else if (who.length > 1 && q.surname) narrow(who.filter(p => match(p, c.meta.season)));
  if (who.length === 1) return who[0];
  const about = p => { const r = P.rows[p], teams = [...new Set(r.flatMap(x => (c.teams[c.team[x]] || "").split("/")))].filter(Boolean); return { p, g: r.reduce((n, x) => n + c.g[x], 0), text: `${c.players[p]} (${posOf(c, r.at(-1))}, ${teams.slice(-3).join("/")}, ${c.s[r[0]]}–${c.s[r.at(-1)]})` }; };
  const list = who.map(about).sort((a, b) => b.g - a.g);
  // Nobody asking about Josh Allen means the center who played one game in 2014.
  if (list[0].g >= 40 && list[1].g <= 2) return list[0].p;
  throw new Stop(`Which ${q.surname || c.players[list[0].p]}?\n\n${list.slice(0, 8).map(x => "- " + x.text).join("\n")}\n\nAdd ${q.surname ? "a first name, " : ""}a team, a position or a year.`, false);
}

const WEEKLY = { QB: ["passing_yards", "passing_tds", "rushing_yards", "rushing_tds", "points"], RB: ["rushing_yards", "rushing_tds", "receptions", "receiving_yards", "points"], WR: ["receptions", "receiving_yards", "receiving_tds", "points"] };
WEEKLY.TE = WEEKLY.WR;

// One player's season, a row for every game.
async function weekly(P, q) {
  const { c } = P;
  if (q.several) throw new Stop("One player at a time here, please.");
  if (q.post) throw new Stop("Game by game is regular season only here.");
  if (q.when && q.when.season == null) throw new Stop("Game by game works one season at a time. Which year?", false);
  if (q.when) checkSeason(c, q.when.season);
  const p = await person(P, { ...q, fantasy: true }), w = await load("weeks.json"), name = c.players[p], runs = []; let start = 0;
  w.p.forEach((x, k) => { if (x === p) runs.push({ s: w.s[k], pos: w.pos[k], a: start, b: start + w.n[k] }); start += w.n[k]; });
  if (!runs.length) throw new Stop("We only have game-by-game numbers for quarterbacks, running backs, receivers and tight ends here.");
  const run = q.when ? runs.find(r => r.s === q.when.season) : runs.at(-1);
  if (!run) throw new Stop(`${name} has no games in ${q.when.season}. We have ${runs[0].s} through ${runs.at(-1).s}.`, false);
  const scoring = q.scoring || "half", all = ["passing_yards", "passing_tds", "rushing_yards", "rushing_tds", "receptions", "receiving_yards", "receiving_tds", "points"];
  const want = { fantasy_points: "points", total_touchdowns: run.pos === "QB" ? "passing_tds" : "" }[q.metric] ?? q.metric;
  if (q.metric && !all.includes(want)) throw new Stop("Game by game, we only have yards, catches, fantasy points, and passing, rushing or receiving touchdowns here.");
  const ids = q.metric ? [want] : q.fantasy ? ["points"] : WEEKLY[run.pos], v = await Promise.all(ids.map(id => column(`week/${id === "points" ? `points_${scoring}` : id}.json`, w.week.length, 0)));
  const rows = []; for (let i = run.a; i < run.b; i++) rows.push({ week: w.week[i], ...Object.fromEntries(ids.map((id, k) => [id, round(v[k][i], 2)])) });
  const main = q.metric || q.fantasy ? ids[0] : ids.find(id => /yards/.test(id)), label = main === "points" ? `${SCORING[scoring]} points` : METRIC[main].name, total = round(rows.reduce((n, r) => n + r[main], 0), 2), best = rows.reduce((a, r) => r[main] > a[main] ? r : a);
  const now = run.s === c.meta.season && !c.meta.done, out = [`**${name}** ${now ? "has" : "had"} **${fmt(total)}** ${label} in ${rows.length} ${rows.length === 1 ? "game" : "games"} ${inSeason(c, run.s)}.${best[main] > 0 && rows.length > 1 ? ` The biggest game was ${fmt(best[main])} in week ${best.week}.` : ""}`,
    md(["Week", ...ids.map(id => id === "points" ? "Fantasy pts" : SHORT[id])], rows.map(r => [r.week, ...ids.map(id => fmt(r[id]))]))];
  if (ids.includes("points") && main !== "points") out.push(`Fantasy points are ${SCORING[scoring]}.`);
  return { step: `Looking up ${name}`, rows, total, assumed: [name, `${run.s} regular season`, "byes and missed games aren't listed"], text: out.join("\n\n") };
}

const LINES = {
  QB: ["passing_yards", "passing_tds", "interceptions_thrown", "rushing_yards", "rushing_tds", "passing_air_yards"], RB: ["carries", "rushing_yards", "rushing_tds", "receptions", "receiving_yards", "receiving_tds"],
  WR: ["targets", "receptions", "receiving_yards", "receiving_tds", "receiving_air_yards"], TE: ["targets", "receptions", "receiving_yards", "receiving_tds", "receiving_air_yards"], K: ["field_goals", "longest_field_goal"],
  other: ["tackles", "sacks", "tackles_for_loss", "defensive_interceptions", "passes_defended", "forced_fumbles"],
};
const SHORT = { passing_yards: "Pass yds", passing_tds: "Pass TD", interceptions_thrown: "INT", rushing_yards: "Rush yds", rushing_tds: "Rush TD", carries: "Carries", receptions: "Catches", receiving_yards: "Rec yds", receiving_tds: "Rec TD", targets: "Targets", receiving_air_yards: "Air yds", passing_air_yards: "Air yds",
  field_goals: "FG made", longest_field_goal: "Longest", tackles: "Tackles", sacks: "Sacks", tackles_for_loss: "TFL", defensive_interceptions: "INT", passes_defended: "Passes def.", forced_fumbles: "Forced fum." };

async function player(P, q) {
  const { c } = P;
  if (q.several) throw new Stop("One player at a time here, please.");
  const p = await person(P, q), post = q.post ? 1 : 0, all = P.rows[p].filter(r => c.post[r] === post).sort((a, b) => c.s[a] - c.s[b]), name = c.players[p], scoring = q.scoring || "half", po = q.post ? " playoff" : "";
  if (!all.length) throw new Stop(`We don't have any${po} stats for ${name}.`, false);
  const pos = posOf(c, all.at(-1)), f = q.post ? null : await load("finishes.json");
  if (q.when?.season != null) checkSeason(c, q.when.season);
  const wants = q.when?.season, range = q.when && wants == null && !q.when.every ? all.filter(r => c.s[r] >= q.when.from && c.s[r] <= q.when.to) : all;
  const pick = wants != null ? all.find(r => c.s[r] === wants) : null;
  if ((wants != null && pick == null) || !range.length) throw new Stop(`${name} has no${po} stats for ${wants ?? `${q.when.from} through ${q.when.to}`}. We have ${c.s[all[0]] === c.s[all.at(-1)] ? `only ${c.s[all[0]]}` : `${c.s[all[0]]} through ${c.s[all.at(-1)]}`}.`, false);
  const place = s => { const i = f ? f.p.findIndex((x, k) => x === p && f.season[k] === s) : -1; return i < 0 ? null : { pos: f.position[i], rank: f[`rank_${scoring}`][i], points: f[`points_${scoring}`][i], games: f.games[i] }; };
  const assumed = [name, q.post ? "playoffs" : "regular season"];

  // One number: "how many passing yards did X have in 2023?"
  const fid = { sacks: pos === "QB" ? "sacks_taken" : "sacks", defensive_interceptions: pos === "QB" ? "interceptions_thrown" : "defensive_interceptions",
    receiving_air_yards: pos === "QB" ? "passing_air_yards" : "receiving_air_yards", average_depth_of_target: pos === "QB" ? "average_pass_depth" : "average_depth_of_target" }[q.metric] || q.metric;
  const m = METRIC[pos === "QB" && fid === "total_touchdowns" ? "passing_tds" : fid];
  if (m) {
    const v = await values(c, m, scoring), label = m.fantasy ? `${SCORING[scoring]} ${m.name}` : m.name;
    if (m.fantasy && v.at(all.at(-1)) == null && all.every(r => v.at(r) == null)) throw new Stop("We only have fantasy points for quarterbacks, running backs, receivers and tight ends.", false);
    const gap = wants != null ? checkGap(c, m, wants, wants) : checkGap(c, m, c.s[range[0]], c.s[range.at(-1)]), held = range.filter(r => !inGap(gap, c.s[r]) && (!m.blank || v.at(r) != null));
    if (!held.length) throw new Stop(gap ? `${plural(m)} ${gapSays(c, gap)}, so there's nothing for ${name} then.` : `We don't have ${m.name} for ${name}${wants != null ? ` in ${wants}` : ""}.`, false);
    const rows = held.map(r => ({ season: c.s[r], team: c.teams[c.team[r]] || "", games: c.g[r], value: round(v.at(r)) })), total = m.rate || m.max || m.id === "fantasy_ppg" ? null : round(rows.reduce((n, r) => n + (r.value || 0), 0));
    const last = pick != null ? pick : held.at(-1), lastValue = round(v.at(last)), now = c.s[last] === c.meta.season && !c.meta.done;
    const rest = total == null ? "" : `**${fmt(total)}** in ${rows.reduce((n, r) => n + r.games, 0)}${po} games from ${rows[0].season} through ${rows.at(-1).season}`;
    const unit = m.max ? `a ${m.name} of **${fmt(lastValue)}** yards` : m.rate ? /^(?:rushing )?yards|^targets/.test(m.name) ? `**${fmt(lastValue, m)}** ${m.name}` : `${/^[aeiou]/i.test(m.name) ? "an" : "a"} ${m.name} of **${fmt(lastValue, m)}${m.unit || ""}**` : `**${fmt(lastValue)}** ${label}`;
    const lead = wants != null || total == null ? `**${name}** ${now ? "has" : "had"} ${unit} in ${c.g[last]}${po} games ${inSeason(c, c.s[last])}.` : `**${name}** has ${rest.replace("** in", `** ${label} in`)}.${now ? ` ${fmt(lastValue)} of those came this season, through week ${c.meta.week}.` : ""}`;
    const notes = []; if (gap) notes.push(`${plural(m)} ${gapSays(c, gap)}.`); else if (c.s[all[0]] === c.meta.first && wants == null) notes.push(`Our stats start in ${c.meta.first}, so any earlier seasons are missing.`);
    if (m.id !== q.metric) notes.push(`That's ${m.name}, since we're talking about a quarterback.`);
    assumed.push(label);
    return { step: `Looking up ${name}`, rows, total, value: lastValue, assumed, text: [lead, md(["Season", "Team", "Games", label[0].toUpperCase() + label.slice(1)], [...rows].reverse().map(r => [wants === r.season ? `**${r.season}**` : r.season, r.team, r.games, fmt(r.value, m)])), ...notes].join("\n\n") };
  }
  if (q.odd) throw new Stop("");

  // Where a player finished, or the season as a whole.
  const kind = LINES[pos] ? pos : "other", ms = LINES[kind].map(id => METRIC[id]), vs = await Promise.all(ms.map(x => values(c, x, scoring)));
  const main = pick ?? range.at(-1), s = c.s[main], g = c.g[main], now = s === c.meta.season && !c.meta.done, got = Object.fromEntries(ms.map((x, i) => [x.id, round(vs[i].at(main))])), fp = place(s);
  const n = id => fmt(got[id]), many = (id, one, more) => `${n(id)} ${got[id] === 1 ? one : more}`;
  const what = { QB: () => `${n("passing_yards")} passing yards, ${many("passing_tds", "touchdown pass", "touchdown passes")} and ${many("interceptions_thrown", "interception", "interceptions")}`,
    RB: () => `${n("rushing_yards")} rushing yards on ${n("carries")} carries, plus ${many("receptions", "catch", "catches")} for ${n("receiving_yards")} yards, and ${fmt(got.rushing_tds + got.receiving_tds)} touchdowns`,
    WR: () => `${many("receptions", "catch", "catches")} for ${n("receiving_yards")} yards and ${many("receiving_tds", "touchdown", "touchdowns")}`, K: () => `${many("field_goals", "field goal", "field goals")}, the longest from ${n("longest_field_goal")} yards`,
    other: () => `${many("tackles", "tackle", "tackles")}, ${many("sacks", "sack", "sacks")} and ${many("defensive_interceptions", "interception", "interceptions")}` };
  what.TE = what.WR;
  const out = [], finished = fp && (now ? `ranks as the **${fp.pos}${fp.rank}**` : `finished as the **${fp.pos}${fp.rank}**`);
  if (q.fantasy && fp) out.push(`**${name}** ${finished} ${inSeason(c, s)}, with **${fmt(fp.points)}** ${SCORING[scoring]} points in ${g} games.`);
  else out.push(`**${name}** ${now ? "has" : "had"} ${what[kind]()} in ${g}${po} ${g === 1 ? "game" : "games"} ${inSeason(c, s)}.${fp ? ` That${now ? "'s" : " was"} good for ${fp.pos}${fp.rank} in ${SCORING[scoring]}.` : ""}`);
  // Where the headline number stands in the league.
  const headline = { QB: "passing_yards", RB: "rushing_yards", WR: "receiving_yards", TE: "receiving_yards", K: "field_goals" }[pos] || (got.sacks >= 3 ? "sacks" : got.defensive_interceptions >= 2 ? "defensive_interceptions" : "tackles"), h = vs[ms.findIndex(x => x.id === headline)];
  if (!q.fantasy && got[headline] > 0) {
    let better = 0; for (let r = 0; r < c.p.length; r++) if (c.s[r] === s && c.post[r] === post && round(h.at(r)) > got[headline]) better++;
    if (better < 50) out.push(`${METRIC[headline].name[0].toUpperCase() + METRIC[headline].name.slice(1)} rank${po ? " in the playoffs" : ""}: ${nth(better + 1)}.`);
  }
  const shown = (wants == null && q.when ? range : all.filter(r => c.s[r] <= s)).slice(-8).reverse();
  out.push(md(["Season", "Team", "Games", ...ms.map(x => SHORT[x.id]), ...(f && fp ? ["Finish"] : [])], shown.map(r => { const at = place(c.s[r]); return [c.s[r], c.teams[c.team[r]] || "", c.g[r], ...vs.map((v, i) => fmt(round(v.at(r)), ms[i])), ...(f && fp ? [at ? at.pos + at.rank : "–"] : [])]; })));
  if (shown.some(r => ms.some(x => inGap(gapOf(c, x), c.s[r])))) out.push("A dash means there are no numbers for that stat that year.");
  if (all.length > shown.length && wants == null) out.push(`Showing the last ${shown.length} seasons.`);
  if (fp) assumed.push(`finishes by ${SCORING[scoring]} total points`);
  return { step: `Looking up ${name}`, rows: shown.map(r => ({ season: c.s[r], team: c.teams[c.team[r]] || "", games: c.g[r], ...Object.fromEntries(ms.map((x, i) => [x.id, round(vs[i].at(r))])) })), finish: fp, assumed, text: out.join("\n\n") };
}

// Two or three players side by side: season by season, or one season's lines.
const HEADLINE = { QB: "passing_yards", RB: "rushing_yards", WR: "receiving_yards", TE: "receiving_yards", K: "field_goals", DL: "sacks", LB: "tackles", DB: "tackles" };
const spot = (c, r) => ({ QB: "QB", RB: "RB", WR: "WR", TE: "TE" })[c.fposs[c.fpos[r]]] || (c.poss[c.pos[r]] === "K" ? "K" : c.groups[c.group[r]]) || "";
// The stat a player is known for. Pass rushers are listed as linebackers half the time.
async function headline(c, lists) {
  const spots = lists.map(l => spot(c, l.at(-1))), kinds = new Set(spots.map(s => s === "TE" ? "WR" : /^(?:DL|LB|DB)$/.test(s) ? "D" : s));
  if (kinds.has("D") && kinds.size === 1) { const v = await values(c, METRIC.sacks, "half"); return lists.every(l => Math.max(...l.map(r => v.at(r) || 0)) >= 5) ? "sacks" : "tackles"; }
  return kinds.size === 1 ? HEADLINE[spots[0]] : [...kinds].every(k => /^(?:QB|RB|WR)$/.test(k)) ? "fantasy_points" : null;
}
async function versus(P, q) {
  const { c } = P; if (q.weekly) throw new Stop("Week by week works one player at a time here.", false);
  if (q.trend === undefined && q.when && q.when.season == null && !q.when.every) q.trend = true;
  const post = q.post ? 1 : 0, scoring = q.scoring || "half", ids = [];
  // Beside two quarterbacks, Lamar Jackson is the quarterback and not the cornerback.
  const known = new Set(q.versus.filter(w => w.length === 1).map(w => spot(c, P.rows[w[0]].at(-1))));
  for (const who of q.versus) { const like = who.filter(p => known.has(spot(c, P.rows[p].at(-1)))); ids.push(await person(P, { ...q, who: known.size === 1 && like.length ? like : who })); }
  if (new Set(ids).size < ids.length) throw new Stop("That's the same player twice.", false);
  const names = ids.map(p => c.players[p]), rows = ids.map(p => P.rows[p].filter(r => c.post[r] === post && (q.when?.from == null || (c.s[r] >= q.when.from && c.s[r] <= q.when.to))).sort((a, b) => c.s[a] - c.s[b]));
  names.forEach((n, i) => { if (!rows[i].length) throw new Stop(`We don't have any${post ? " playoff" : ""} stats for ${n}${q.when?.from ? " then" : ""}.`, false); });
  const spots = rows.map(r => spot(c, r.at(-1))), kinds = new Set(spots.map(s => s === "TE" ? "WR" : s)), po = post ? " playoff" : "", one = q.when?.season;
  if (one != null) checkSeason(c, one);
  let id = q.metric || await headline(c, rows);
  if (!id) throw new Stop(`${join(names)} play different positions. Which stat should we compare?`, false);
  if (spots.every(s => s === "QB")) id = { sacks: "sacks_taken", defensive_interceptions: "interceptions_thrown", total_touchdowns: "passing_tds", receiving_air_yards: "passing_air_yards", average_depth_of_target: "average_pass_depth" }[id] || id;
  const m = METRIC[id], label = m.fantasy ? `${SCORING[scoring]} ${m.name}` : m.name, bold = names.map(n => `**${n}**`);
  if (one != null) {
    const ms = q.metric ? [m] : kinds.size === 1 && LINES[spots[0]] ? LINES[spots[0]].map(x => METRIC[x]) : [m], vs = await Promise.all(ms.map(x => values(c, x, scoring)));
    checkGap(c, ms[0], one, one); checkLate(c, ms[0], one, one);
    const got = rows.map(list => list.find(r => c.s[r] === one)); names.forEach((n, i) => { if (got[i] == null) throw new Stop(`${n} has no${po} stats for ${one}.`, false); });
    const k = Math.max(0, ms.indexOf(m)), line = got.map((r, i) => ({ player: names[i], team: c.teams[c.team[r]] || "", games: c.g[r], ...Object.fromEntries(ms.map((x, j) => [x.id, round(vs[j].at(r))])) })), top = line.reduce((a, r) => (r[ms[k].id] ?? -Infinity) > (a[ms[k].id] ?? -Infinity) ? r : a);
    return { step: `Comparing ${names.length} players`, rows: line, metric: id, assumed: [label, join(names), `${one}${po || " regular season"}`], text: [`**${top.player}** ${top[id] === null ? "has no number" : `had the ${m.rate ? "highest" : "most"} ${label}`} ${inSeason(c, one)}, with **${fmt(top[id], m)}**${line.length === 2 ? ` to ${line.find(r => r !== top).player}'s **${fmt(line.find(r => r !== top)[id], m)}**` : ""}.`,
      md(["Player", "Team", "Games", ...ms.map(x => SHORT[x.id] || x.name[0].toUpperCase() + x.name.slice(1))], line.map(r => [r.player, r.team, r.games, ...ms.map(x => fmt(r[x.id], x))])), EXPLAIN[id] || ""].filter(Boolean).join("\n\n") };
  }
  const v = await values(c, m, scoring), gap = gapOf(c, m), held = rows.map(list => list.filter(r => !inGap(gap, c.s[r]) && v.at(r) != null));
  names.forEach((n, i) => { if (!held[i].length) throw new Stop(`We don't have ${m.name} for ${n}.`, false); });
  const years = [...new Set(held.flat().map(r => c.s[r]))].sort((a, b) => a - b), at = (i, s) => { const r = held[i].find(r => c.s[r] === s); return r == null ? null : round(v.at(r)); };
  const shared = years.filter(s => names.every((_, i) => at(i, s) != null)).at(-1), out = [], counts = !m.rate && !m.max && id !== "fantasy_ppg";
  if (counts) { const sums = names.map((n, i) => ({ n, v: round(held[i].reduce((x, r) => x + v.at(r), 0)), g: held[i].reduce((x, r) => x + c.g[r], 0) })).sort((a, b) => b.v - a.v);
    out.push(`${join(sums.map((x, i) => `**${x.n}** has **${fmt(x.v)}**${i ? "" : ` ${label}`} in ${x.g}${i ? "" : po} games`))}${q.when?.from ? "" : ", career"}.`); }
  if (shared != null) { const top = names.map((n, i) => ({ n, v: at(i, shared) })).sort((a, b) => b.v - a.v), live = shared === c.meta.season && !c.meta.done;
    out.push(`${counts ? (live ? "This season" : `In ${shared}`) : `${live ? `Through week ${c.meta.week} of ${shared}` : `In ${shared}`}`}, it's ${join(top.map(x => `${x.n} at **${fmt(x.v, m)}**`))}${counts ? "" : ` for ${label}`}${counts && live ? `, through week ${c.meta.week}` : ""}.`); }
  else out.push("They never overlapped, so this lines up their careers by year.");
  return { step: `Comparing ${names.length} players`, metric: id, rows: years.map(s => ({ season: s, ...Object.fromEntries(names.map((n, i) => [n, at(i, s)])) })), assumed: [label, join(names), post ? "playoffs" : "regular season"],
    text: [out.join(" "), md(["Season", ...names], years.map(s => [s, ...names.map((_, i) => fmt(at(i, s), m))])), gap && rows.some(l => l.some(r => inGap(gap, c.s[r]))) ? `${plural(m)} ${gapSays(c, gap)}.` : "", EXPLAIN[id] || ""].filter(Boolean).join("\n\n") };
}

const CAN = "Try a league leader, a player's stats, a fantasy finish, a streak or a 2x2 of two stats.";
async function answer(question, before = []) {
  return (await work(question, before)).a;
}
async function work(question, before = []) {
  const P = await index();
  let q = null, prev = null;
  for (const past of before) { const u = understand(past, P); if (!u.left.length) prev = follow(prev, u); }
  const now = understand(question, P); q = follow(prev, now);
  if (/^(yards|yds)$/.test(q.left.join(" "))) throw new Stop("Which yards: passing, rushing, receiving or scrimmage?", false);
  if (/^(points|pts)$/.test(q.left.join(" "))) throw new Stop('Fantasy points? If so, ask again with "fantasy points".', false);
  if (q.left.length) {
    // Words that sat side by side are quoted as one phrase: "third down".
    const phrases = [], asked = plain(question).replace(/[^a-z0-9.+%]+/g, " ");
    for (const w of q.left) { const was = phrases.at(-1); if (was && ` ${asked} `.includes(` ${was} ${w} `)) phrases[phrases.length - 1] = `${was} ${w}`; else phrases.push(w); }
    const said = join(phrases.slice(0, 3).map(w => `"${w}"`));
    throw new Stop(`Sorry, we can't look up ${said} here.\n\n${CAN}`);
  }
  return { P, q, a: await route(P, q) };
}
async function route(P, q) {
  if (q.odd) throw new Stop(`Sorry, we can't look up ${q.odd === true ? "that mix of stats" : `that stat ${q.odd}`} here.\n\n${CAN}`);
  if (q.games || q.longest) return streak(P, q);
  if (q.pair) return compare(P, q);
  if (q.grid) throw new Stop('Which two stats? Try "air yards and fantasy points" or "deep throw rate and long run rate".', false);
  if (METRIC[q.metric]?.squad && (q.who || q.pos)) throw new Stop(`${plural(METRIC[q.metric])} are kept for teams, not players.`, false);
  if (q.weekly && !q.who) throw new Stop("Whose games? Add a player's full name.", false);
  if (q.versus) return versus(P, q);
  if (q.who) return q.weekly ? weekly(P, q) : player(P, q);
  if (q.byTeam && q.metric) return teamLeaders(P, q);
  if (q.howMany) throw new Stop(`Whose? Add a player's full name. We don't have team totals here.\n\n${CAN}`);
  if (q.rank || (q.pos && !q.metric && q.fantasy)) return finish(P, q);
  if (q.metric) return leaders(P, q);
  throw new Stop(`Which stat? Try "passing yards", "sacks" or "fantasy points".`);
}

// -- what to ask next -------------------------------------------------------
// The other half of a telling 2x2 for each stat.
const PARTNER = { passing_yards: "epa_per_dropback", passing_tds: "interceptions_thrown", interceptions_thrown: "deep_throw_rate", completion_percentage: "average_pass_depth", average_pass_depth: "completion_percentage", epa_per_dropback: "time_to_throw", time_to_throw: "pressure_rate_faced", pressure_rate_faced: "sack_rate", sack_rate: "time_to_throw", passing_cpoe: "average_pass_depth", bad_throw_rate: "average_pass_depth", turnover_worthy_rate: "interceptions_thrown", deep_throw_rate: "completion_percentage", play_action_rate: "yards_per_attempt", yards_per_attempt: "play_action_rate", blitz_rate_faced: "epa_vs_blitz", epa_vs_blitz: "blitz_rate_faced", epa_vs_man: "epa_vs_zone", epa_vs_zone: "epa_vs_man", passing_air_yards: "completion_percentage",
  rushing_yards: "yards_after_contact_per_carry", rushing_tds: "carries_inside_5", yards_per_carry: "rushing_success_rate", carries: "yards_per_carry", yards_after_contact_per_carry: "broken_tackles", broken_tackles: "yards_per_carry", rushing_success_rate: "long_run_rate", long_run_rate: "rushing_success_rate", long_runs: "carries", carries_inside_5: "rushing_tds", rushing_yards_over_expected_per_carry: "yards_after_contact_per_carry", scrimmage_yards: "total_touchdowns",
  receiving_yards: "targets", receiving_tds: "red_zone_targets", receptions: "average_depth_of_target", targets: "catch_rate", catch_rate: "average_depth_of_target", yards_per_route_run: "separation", separation: "average_depth_of_target", drops: "targets", drop_rate: "average_depth_of_target", red_zone_targets: "receiving_tds", target_share: "yards_per_route_run", receiving_air_yards: "receiving_yards", average_depth_of_target: "catch_rate", yards_per_route_vs_man: "yards_per_route_vs_zone", yards_per_route_vs_zone: "yards_per_route_vs_man", contested_catch_rate: "separation", yac_over_expected: "average_depth_of_target", targets_per_route_run: "yards_per_route_run",
  sacks: "pressures", pressures: "sacks", qb_hits: "sacks", tackles: "missed_tackle_rate", missed_tackle_rate: "tackles", tackles_for_loss: "tackles", passes_defended: "passer_rating_allowed", defensive_interceptions: "passes_defended", passer_rating_allowed: "passes_defended", yards_allowed_per_target: "completion_rate_allowed", completion_rate_allowed: "yards_allowed_per_target",
  points_per_drive: "points_allowed_per_drive", points_allowed_per_drive: "takeaways", third_down_rate: "red_zone_td_rate", third_down_rate_allowed: "blitz_rate", red_zone_td_rate: "points_per_drive", three_and_out_rate: "points_per_drive", blitz_rate: "third_down_rate_allowed", motion_rate: "points_per_drive", starting_field_position: "points_per_drive", pass_rate_over_expected: "points_per_drive", screen_rate: "points_per_drive", no_huddle_rate: "points_per_drive", takeaways: "points_allowed_per_drive", turnovers: "points_per_drive" };
const WITH = { fantasy_points: { QB: "rushing_yards", RB: "carries", WR: "targets", TE: "targets" }, fantasy_ppg: { RB: "carries", WR: "target_share", TE: "target_share" }, cap_hit: { QB: "epa_per_dropback", WR: "receiving_yards", RB: "rushing_yards", TE: "receiving_yards" } };

// Whoever sits right next to a player in a stat that season.
async function rival(P, p, id, season) {
  const { c } = P, m = METRIC[id], mine = P.rows[p].find(r => c.s[r] === season && !c.post[r]); if (mine == null || !m) return null;
  const v = await values(c, m, "half"), at = spot(c, mine), list = [];
  for (let r = 0; r < c.p.length; r++) if (c.s[r] === season && !c.post[r] && spot(c, r) === at && (m.volume == null || v.volume[r] >= m.minimum / 2 || r === mine)) { const x = v.at(r); if (x != null) list.push([r, x]); }
  list.sort((a, b) => b[1] - a[1]); const i = list.findIndex(([r]) => r === mine), near = list[i - 1] || list[i + 1];
  return i < 0 || !near ? null : c.players[c.p[near[0]]];
}

// Up to three questions that follow from an answer. Each one is worked out first,
// so nothing is suggested that we would then refuse.
async function next(question, before = []) {
  const ask = []; let done; try { if ((await load("recorded.json")).some(r => r.q === question.trim())) return []; done = await work(question, before); } catch { return []; }
  try { await propose(done, ask); } catch (e) { if (!(e instanceof Stop)) throw e; }
  const seen = new Set([question, ...before].map(x => plain(x).replace(/[^a-z0-9]+/g, " ").trim())), out = [];
  for (const some of ask) for (const x of [some].flat()) {
    const key = plain(x).replace(/[^a-z0-9]+/g, " ").trim(); if (seen.has(key) || out.length === 3) continue;
    try { await answer(x); seen.add(key); out.push(x); break; } catch {}
  }
  return out;
}
const peak = m => m.low ? "lowest" : m.rate ? "highest" : "most";
async function propose({ P, q, a }, ask) {
  const { c } = P, m = METRIC[a.metric || q.metric], now = c.meta.season, year = q.when?.season ?? null, inYear = year != null && year !== now ? ` in ${year}` : "", top = a.rows[0] || {};
  const name = q.who && !q.versus ? c.players[await person(P, { ...q, fantasy: q.fantasy || q.weekly })] : top.player, skill = p => c.players.some((n, i) => n === p && P.rows[i].some(r => /^(?:QB|RB|WR|TE)$/.test(c.fposs[c.fpos[r]])));
  const pair = (x, y, tail = inYear) => x && y && ask.push(`Compare ${METRIC[x].name} and ${METRIC[y].name}${tail}`), of = p => p + (/s$/.test(p) ? "'" : "'s"), weekBy = (p, s) => p && skill(p) && ask.push(`Show ${p} week by week${s && s !== now ? ` in ${s}` : ""}`), both = (x, y, stat) => { const all = [y].flat().filter(y => y && y !== x).map(y => `Compare ${x} and ${y}${stat ? ` in ${stat}` : ""}`); if (x && all.length) ask.push(all); }, rest = a.rows.slice(1, 6).map(r => r.player);
  const own = m && (PARTNER[m.id] || WITH[m.id]?.[q.pos || top.pos]), tail = m && WITH[m.id] && !PARTNER[m.id] ? ` for ${PLURAL[q.pos || top.pos]}${inYear}` : inYear;
  if (q.games || q.longest) { weekBy(top.player, top.season); ask.push(`Show ${of(top.player)} stats by season`); both(top.player, rest); }
  else if (q.pair) { const [x, y] = q.pair; if (top.player) { weekBy(top.player, year); both(top.player, rest, METRIC[x].name); } else { const nick = teamName(top.team); ask.push(`Show ${nick}' ${METRIC[x].name} by season`, `Which team had the ${peak(METRIC[y])} ${METRIC[y].name}${inYear || " this year"}?`); } pair(x, y, ` in ${(year ?? now) - 1}`); if (PARTNER[y] !== x) pair(y, PARTNER[y]); }
  else if (q.versus) { for (const p of q.versus.slice(0, 1)) weekBy(c.players[p[0]], year); ask.push(`Who had the ${peak(m)} ${m.name}${inYear || " this year"}?`); pair(m.id, own, ""); }
  else if (q.weekly) { const p = await person(P, { ...q, fantasy: true }), s = year ?? now, id = HEADLINE[spot(c, P.rows[p].at(-1))]; both(name, await rival(P, p, id, s)); ask.push(`Show ${of(name)} stats by season`, `Who had the most ${METRIC[id].name}${inYear || " this year"}?`); }
  else if (q.who) { const p = await person(P, { ...q }), rows = P.rows[p].filter(r => !c.post[r]), last = rows.length ? Math.max(...rows.map(r => c.s[r])) : now, s = year ?? last, id = m?.id || await headline(c, [P.rows[p]]); if (!m || year != null) weekBy(name, s); both(name, await rival(P, p, id, s), m?.name); if (m) pair(m.id, own, s === now ? "" : ` in ${s}`); if (!q.post) ask.push(`How did ${name} do in the playoffs?`); ask.push(`Who had the ${peak(METRIC[id])} ${METRIC[id].name} ${s === now ? "this year" : `in ${s}`}?`); }
  else if (q.byTeam) { if (!q.trend) ask.push(`Show ${teamName(top.team)}' ${m.name} by season`); pair(m.id, own); if (!q.single) ask.push(`Which team had the ${peak(m)} ${m.name} in a season?`); if (q.trend) ask.push(`Which team had the ${peak(m)} ${m.name} this year?`); }
  else if (q.rank || !m) { const hit = a.rows.find(r => r.rank === q.rank) || top, near = a.rows.find(r => r !== hit) || {}; weekBy(hit.player, year); both(hit.player, near.player); if (q.rank) ask.push(`Top 12 fantasy ${PLURAL[q.pos]}${inYear}`); pair("fantasy_points", WITH.fantasy_points[q.pos], ` for ${PLURAL[q.pos]}${inYear}`); }
  else { const s = top.season ?? year; if (!m.rate && top.pos) weekBy(top.player, s); both(top.player, rest, m.name); pair(m.id, own, tail); ask.push([top.player, ...rest].filter(Boolean).map(p => `Show ${of(p)} ${m.name} by season`)); if (!q.single && q.when?.from == null && !q.when?.every) ask.push(`Who had the ${peak(m)} ${m.name} in a season?`); }
}

const TRIES = ["Who leads the league in sacks this year?", "Who finished as the RB18 in 2020?", "When did someone last score 18 fantasy points in 4 straight games?", "Who has the most rushing yards since 1999?", "Compare deep throw rate and long run rate", "Compare Josh Allen and Patrick Mahomes"];
return {
  tries: TRIES, load, answer, next,
  from(reader) { read = reader; kept.clear(); people = null; },  // for the tests
  async *ask(question, before) {
    try {
      const saved = (await load("recorded.json")).find(r => r.q === question.trim());
      if (saved) {
        yield { type: "note", text: `From ${DATE(saved.recorded)}. We don't update this one.` };
        for (const d of saved.data) yield { type: "data", ...d };
        yield { type: "done", text: saved.a }; return;
      }
      const a = await answer(question, before);
      yield { type: "step", text: a.step };
      const keys = Object.keys(a.rows[0] || {}).filter(k => k !== "p" && k !== "k" && k !== "years" && k !== "games" || (k === "games" && typeof a.rows[0].games === "number"));
      yield { type: "data", columns: keys, rows: a.rows.map(r => keys.map(k => (r[k] == null ? "NULL" : String(r[k])))), how: !a.table, assumed: a.assumed.map((x, i) => i ? x : String(x)[0].toUpperCase() + String(x).slice(1)).join(", ") + ".", sql: "", truncated: false, games: a.games, grid: a.grid };
      yield { type: "done", text: a.text };
    } catch (e) {
      if (e instanceof Stop) { if (e.offer) yield { type: "offer" }; yield { type: "done", text: e.message }; }
      else yield { type: "error", text: e.message };
    }
  },
};
})();
