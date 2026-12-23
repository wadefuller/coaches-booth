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
// Order matters: the longer phrase must be crossed off before the shorter one.
const METRICS = [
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
  leaders: set("league leagues player players that lead leads led leading leader leaders top most highest best ranked ranking ranks ranking number get got gotten recorded record records made make caught catch threw throw thrown passed rushed run ran gained gain posted scored score all total any anyone during among finished finish"),
  finish: set("fantasy league player finish finished finishes finishing as at end ended up overall final football scoring how rank ranked top highest best leaders was year where place placed did get"),
  streak: set("when last time someone somebody anyone any player players most recent recently latest had scored score scores scoring put up went go gone game games week weeks at least or more than each every fantasy straight consecutive row that longest streak streaks run runs ever how long there been since it nfl league record gained gain gaining made make caught catch threw throw"),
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
  if (named.length > 1) got.several = true;
  if (named.length) got.who = named[0];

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

  if ((m = cross(/(?:the )?(qb|rb|wr|te) ?#?(\d{1,2})(?: overall)?/))) { got.pos = m[1].toUpperCase(); got.rank = +m[2]; }
  if ((m = cross(`top ${N}`))) got.top = count(m[1]);
  if (!got.games && !got.longest) for (const k of METRICS) if (cross(k.re)) { got.metric = k.id; break; }
  if (cross(/(?:on a |by |in )?(?:points )?per game(?: basis)?/) || (got.rank && got.metric === "fantasy_ppg")) got.perGame = true;
  // "Threw the most touchdowns" and "rushed for the most yards" name the stat with the verb.
  const verb = / (?:threw|throw|throws|thrown|passed) /.test(text) ? "passing" : / (?:rushed|ran|run|runs) /.test(text) ? "rushing" : / (?:caught|catch|catches) /.test(text) ? "receiving" : "";
  if (verb && got.metric === "total_touchdowns") got.metric = verb + "_tds";
  if (verb === "passing" && got.metric === "defensive_interceptions") got.metric = "interceptions_thrown";
  if (verb && !got.metric && !got.games && !got.longest && cross(/yards|yds/)) got.metric = verb + "_yards";
  if (got.perGame) { if (got.metric === "fantasy_points") got.metric = "fantasy_ppg"; else if (got.metric !== "fantasy_ppg" && !got.rank) got.odd = "per game"; }
  if (!got.pos) for (const [pos, re] of POSITIONS) if (cross(re)) { got.pos = pos; break; }
  if (got.pos === "QB") got.metric = { defensive_interceptions: "interceptions_thrown", total_touchdowns: "passing_tds" }[got.metric] || got.metric;
  for (const [code, [city, ...nick]] of Object.entries(TEAMS)) if (cross(plain(`(?:(?:${city}) )?(?:${nick.join("|")})`)) || (!/Los Angeles$|New York/.test(city) && cross(plain(city.replace("Los Angeles|", ""))))) { got.team = code; break; }

  const intent = got.games || got.longest ? "streak" : got.who ? "player" : got.rank || (got.pos && !got.metric && / (?:finish|finished|fantasy) /.test(text)) ? "finish" : "leaders";
  got.fantasy = / (?:fantasy|finish|finished|finishes|rank|ranked) /.test(text);
  if (/ (?:how many|how much) /.test(text)) got.howMany = true;
  const over = kind => text.split(/[ |]+/).filter(w => w && !FILLER.any.has(w) && !FILLER[kind].has(w));
  let left = over(intent);
  if (got.howMany) left = left.filter(w => !/^(how|many|much)$/.test(w));
  if (/ by (?:year|season) /.test(text)) left.push("by season");
  // A surname on its own counts as a name when nothing else is unexplained.
  if (left.length && !got.who && (intent === "leaders" || intent === "streak")) {
    const alone = over(intent === "streak" ? "streak" : "player"), key = alone.join(" ");
    if (key.length > 3 && P.last.has(key)) { got.who = P.last.get(key); got.surname = alone.map(w => w[0].toUpperCase() + w.slice(1)).join(" "); left = []; }
  }
  got.left = left;
  return got;
}

// A follow-up such as "and in 2020?" keeps what the last question was about.
const SAYS = ["who", "metric", "rank", "games", "longest", "stat"];
function follow(before, now) {
  const says = SAYS.some(k => now[k]);
  if (!before || (says && !now.more) || !(says || now.when || now.pos || now.team || now.scoring || now.post || now.top)) return now;
  const out = { ...before, ...now, left: now.left, fantasy: before.fantasy || now.fantasy };
  if (now.when && !now.career) { delete out.career; if (!now.single) delete out.single; }
  if (now.metric) for (const k of ["rank", "games", "longest", "stat", "need"]) delete out[k];
  if (now.rank) { delete out.metric; delete out.who; }
  if (now.who) { delete out.top; if (!now.pos) delete out.pos; if (!now.team) delete out.team; }
  if (before.rank && now.pos && !now.rank) out.rank = before.rank;
  return out;
}

// -- working out the answer -------------------------------------------------
class Stop extends Error { constructor(text, offer = true) { super(text); this.offer = offer; } }
const DATE = d => { const [y, m, day] = d.split("-").map(Number); return new Date(y, m - 1, day).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }); };
const round = (v, n = 3) => (v == null ? null : +(Math.round(+(v + "e" + n)) + "e-" + n) || +v.toFixed(n));
const fmt = (v, m) => v == null ? "–" : m?.pct ? (v * 100).toFixed(1) + "%" : m?.rate ? v.toFixed(2) : v.toLocaleString("en-US", { maximumFractionDigits: 1 });
const join = a => a.length < 3 ? a.join(" and ") : a.slice(0, -1).join(", ") + " and " + a.at(-1);
const ranked = (rows, limit) => {
  rows.sort((a, b) => b.value - a.value || (a.player < b.player ? -1 : a.player > b.player ? 1 : 0));
  let rank = 0; rows.forEach((r, i) => { if (!i || r.value !== rows[i - 1].value) rank = i + 1; r.rank = rank; });
  return rows.filter(r => r.rank <= limit);
};
const md = (cols, rows) => [`| ${cols.join(" | ")} |`, `|${cols.map(() => "---").join("|")}|`, ...rows.map(r => `| ${r.join(" | ")} |`)].join("\n");
const inSeason = (c, s) => s === c.meta.season && !c.meta.done ? `in ${s}, through week ${c.meta.week}` : `in ${s}`;
const checkSeason = (c, s) => { if (s < c.meta.first || s > c.meta.season) throw new Stop(`I have the ${c.meta.first} through ${c.meta.season} seasons, so nothing for ${s}.`, false); return s; };

const statColumn = (c, name) => column(`season/${name}.json`, c.p.length, 0);
async function values(c, m, scoring) {
  if (m.fantasy) {
    const pts = await column(`season/points_${scoring}.json`, c.p.length, null);
    return { at: r => pts[r] == null ? null : m.id === "fantasy_ppg" ? pts[r] / c.g[r] : pts[r], pts };
  }
  const cols = await Promise.all(m.cols.map(n => statColumn(c, n)));
  return { at: r => m.value(cols.map(x => x[r])), volume: m.volume != null ? cols[m.volume] : null, cols };
}
const fitsPosition = (c, r, pos) => !pos || (["QB", "RB", "WR", "TE"].includes(pos) ? c.fposs[c.fpos[r]] === pos : c.poss[c.pos[r]] === pos || c.groups[c.group[r]] === pos);
const fitsTeam = (c, r, team) => !team || (c.teams[c.team[r]] || "").split("/").includes(team);
const posOf = (c, r) => c.fposs[c.fpos[r]] || c.poss[c.pos[r]] || "";

async function leaders(P, q) {
  const { c } = P, m = METRIC[q.metric], scoring = q.scoring || "half", post = q.post ? 1 : 0, limit = Math.min(q.top || 10, 25);
  const when = q.when || { season: c.meta.season }, v = await values(c, m, scoring);
  const label = m.fantasy ? `${SCORING[scoring]} ${m.name}` : m.name, notes = [], assumed = [label];
  const totals = when.season == null && !q.single;
  const from = when.season ?? when.from ?? c.meta.first, to = when.season ?? when.to ?? c.meta.season;
  checkSeason(c, from); checkSeason(c, to);
  if (from > to) throw new Stop("Those years are the wrong way round.", false);
  let rows = [], minimum = 0, scope;

  if (totals) {
    if (m.rate || m.max || m.id === "fantasy_ppg") throw new Stop(`The live version ranks ${m.name} one season at a time. Try adding a year, or "in a season".`);
    const by = new Map();
    for (let r = 0; r < c.p.length; r++) {
      if (c.post[r] !== post || c.s[r] < from || c.s[r] > to || !fitsPosition(c, r, q.pos) || !fitsTeam(c, r, q.team)) continue;
      const x = v.at(r); if (x == null) continue;
      const t = by.get(c.p[r]) || { p: c.p[r], player: c.players[c.p[r]], games: 0, value: 0, years: [c.s[r], c.s[r]] };
      t.games += c.g[r]; t.value += x; t.years[1] = c.s[r]; by.set(c.p[r], t);
    }
    rows = [...by.values()].map(t => ({ ...t, value: round(t.value) }));
    scope = from === c.meta.first && to === c.meta.season ? `since ${c.meta.first}` : `from ${from} through ${to}`;
    if (from === c.meta.first) notes.push(`The data starts in ${c.meta.first}, so anything a player did before then isn't counted.`);
    if (q.team) notes.push("Every game in a season a player appeared for the team is counted, including any for another team that year.");
  } else {
    if (m.volume != null || m.id === "fantasy_ppg") {
      const weeks = when.season != null ? c.meta.weeks[q.post ? "POST" : "REG"][when.season] || 0 : 17;
      minimum = m.id === "fantasy_ppg" ? Math.max(1, Math.floor(weeks / 2)) : Math.ceil(m.minimum * Math.min(1, weeks / 17));
      assumed.push(`minimum ${minimum} ${m.id === "fantasy_ppg" ? "games" : { carries: "carries", attempts: "attempts", targets: "targets" }[m.cols[1]]}`);
    }
    for (let r = 0; r < c.p.length; r++) {
      if (c.post[r] !== post || c.s[r] < from || c.s[r] > to || !fitsPosition(c, r, q.pos) || !fitsTeam(c, r, q.team)) continue;
      if (minimum && (m.fantasy ? c.g[r] : v.volume[r]) < minimum) continue;
      const x = v.at(r); if (x == null) continue;
      rows.push({ p: c.p[r], player: c.players[c.p[r]], pos: posOf(c, r), team: c.teams[c.team[r]] || "", season: c.s[r], games: c.g[r], value: round(x) });
    }
    scope = when.season != null ? inSeason(c, when.season) : `in a season${from > c.meta.first ? ` from ${from} through ${to}` : `, going back to ${c.meta.first}`}`;
    if (q.team) notes.push("A traded player's total includes games for other teams.");
  }
  rows = ranked(rows.filter(r => r.value > 0), limit);
  if (!rows.length) throw new Stop(`I found no ${label} ${scope}${q.post ? " in the playoffs" : ""} for that.`, false);
  assumed.push(q.post ? "playoffs only" : "regular season only", scope.replace(/^in /, ""));
  if (minimum) notes.push(`Players needed at least ${assumed[1].replace("minimum ", "")} to count.`);
  if (m.id === "defensive_interceptions" && !q.pos) notes.push("These are interceptions made by defenders. For passers, ask about interceptions thrown.");
  if (m.id === "total_touchdowns") notes.push("Passing touchdowns are counted separately.");
  if (m.id === "tackles") notes.push("Tackle counts depend on the scorer, so other sites can differ a little.");
  if (m.id === "scrimmage_yards") notes.push("Scrimmage yards are rushing plus receiving.");
  if (m.fantasy) notes.push("Kickers and team defenses aren't included.");

  const first = rows.filter(r => r.rank === 1), top = first[0], where = q.team ? ` for ${teamName(q.team)}` : "", among = q.pos ? ` among ${PLURAL[q.pos]}` : "", po = q.post ? " in the playoffs" : "";
  const say = m.max ? `${fmt(top.value, m)} yards` : m.rate ? fmt(top.value, m) : `${fmt(top.value, m)}`;
  const year = r => when.season == null && !totals ? ` (${r.season})` : "";
  const live = when.season === c.meta.season && !c.meta.done;
  const lead = first.length > 1
    ? `${join(first.slice(0, 6).map(r => `**${r.player}**${year(r)}`))}${first.length > 6 ? ` and ${first.length - 6} others` : ""} ${live ? "are" : "were"} tied for the most ${label}${among}${where}${po} ${scope}, with **${say}** each.`
    : `**${top.player}** ${totals || live ? "has" : "had"} the ${m.rate ? "best" : m.max ? "" : "most"} ${label}${among}${where}${po} ${scope}: **${say}**${year(top)}.`.replace("the  ", "the ");
  const cols = ["Rank", "Player", ...(totals ? ["Seasons"] : ["Team", ...(when.season == null ? ["Season"] : [])]), "Games", label[0].toUpperCase() + label.slice(1)];
  const line = r => [r.rank, r.player, ...(totals ? [r.years[0] === r.years[1] ? r.years[0] : `${r.years[0]}–${r.years[1]}`] : [r.team, ...(when.season == null ? [r.season] : [])]), r.games, fmt(r.value, m)];
  return { step: `Ranking players by ${m.name}`, text: [lead, md(cols, rows.map(line)), ...notes].join("\n\n"), rows, assumed };
}
const teamName = code => "the " + TEAMS[code][1];

async function finish(P, q) {
  const { c } = P, f = await load("finishes.json"), scoring = q.scoring || "half";
  const season = checkSeason(c, q.when ? q.when.season ?? bad() : c.meta.season);
  function bad() { throw new Stop("Fantasy finishes work one season at a time. Try adding a year.", false); }
  if (q.post) throw new Stop("Fantasy finishes cover the regular season only.", false);
  if (!["QB", "RB", "WR", "TE"].includes(q.pos)) throw new Stop("Fantasy finishes cover quarterbacks, running backs, wide receivers and tight ends.", false);
  if (q.team) throw new Stop("The live version can't narrow a fantasy finish to one team.");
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
    if (!near.length) throw new Stop(`${inSeason(c, season).replace("in ", "")} had only ${rows.length} ranked ${PLURAL[q.pos]}, so there is no ${label}.`, false);
    out.push(`Nobody was exactly the ${label} ${inSeason(c, season)}, because of a tie just above.`);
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
  if (same) out.push("Every other way of counting, by scoring or per game, gives the same answer.");
  else out.push(`Other ways to count the ${label}:`, Object.entries(others).map(([k, v]) => `- ${k[0].toUpperCase() + k.slice(1)}: ${v}`).join("\n"));
  return { step: "Checking fantasy finishes", text: out.join("\n\n"), rows: near.map(say), others, assumed };
}

async function streak(P, q) {
  const { c } = P;
  if (!q.stat) throw new Stop("Tell me what each game needs, such as \"18 fantasy points\" or \"100 rushing yards\".", false);
  if (q.post) throw new Stop("The live version looks for streaks in the regular season only.");
  if (q.team) throw new Stop("The live version can't narrow a streak to one team.");
  if (q.pos && !["QB", "RB", "WR", "TE"].includes(q.pos)) throw new Stop("Streaks here cover quarterbacks, running backs, wide receivers and tight ends.");
  if (q.games && (q.games < 2 || q.games > 17)) throw new Stop("A streak within one season runs from 2 to 17 games.", false);
  if (!(q.need > 0)) throw new Stop("The number each game needs has to be above zero.", false);
  const scoring = q.scoring || "half", w = await load("weeks.json"), file = q.stat === "points" ? `points_${scoring}` : q.stat;
  const v = await column(`week/${file}.json`, w.week.length, 0);
  const one = q.when && q.when.season != null ? checkSeason(c, q.when.season) : null, from = one ?? q.when?.from ?? c.meta.first, to = one ?? q.when?.to ?? c.meta.season;
  const only = q.who ? await person(P, { ...q, when: one != null ? q.when : undefined }) : null;
  const label = q.stat === "points" ? `${SCORING[scoring]} fantasy points` : METRIC[q.stat].name, need = fmt(q.need), unit = q.need === 1 ? label.replace(/s$/, "") : label;
  const assumed = [`at least ${need} ${label} in every game`, "games played in a row within one season, so byes and missed games don't break it", "regular season", one ?? `${from} to ${to}`, `stats through ${DATE(c.meta.through)}`];
  const seasons = function* () { let at = 0; for (let k = 0; k < w.p.length; k++) { const start = at; at += w.n[k]; if (w.s[k] >= from && w.s[k] <= to && (!q.pos || w.pos[k] === q.pos) && (only == null || w.p[k] === only)) yield [k, start, at]; } };
  const span = r => r.first === r.last ? `${r.season} week ${r.first}` : `${r.season} weeks ${r.first}–${r.last}`;
  const whose = only != null ? c.players[only] : "anyone";
  if (only != null) assumed.unshift(whose);

  if (!q.games) {
    const rows = [];
    for (const [k, a, b] of seasons()) for (let i = a; i < b;) {
      if (v[i] < q.need) { i++; continue; }
      let j = i, total = 0; while (j < b && v[j] >= q.need) total += v[j++];
      rows.push({ player: c.players[w.p[k]], pos: w.pos[k], season: w.s[k], first: w.week[i], last: w.week[j - 1], value: j - i, average: round(total / (j - i), 1) }); i = j;
    }
    rows.sort((x, y) => y.value - x.value || y.season * 100 + y.last - x.season * 100 - x.last || (x.player < y.player ? -1 : 1));
    let rank = 0; rows.forEach((r, i) => { if (!i || r.value !== rows[i - 1].value) rank = i + 1; r.rank = rank; });
    const list = rows.filter(r => r.rank <= 10), first = list.filter(r => r.rank === 1);
    if (!list.length) throw new Stop(`I found no games with at least ${need} ${label} for that.`, false);
    const held = first.length > 4 ? `${first.length} players share` : `${join(first.map(r => `**${r.player}** (${r.season})`))} ${first.length > 1 ? "share" : "had"}`;
    return { step: "Searching game logs for streaks", rows: list, assumed, text: [`${held} the longest run of games with at least ${need} ${unit}: **${first[0].value} in a row**.`,
      md(["Rank", "Player", "When", "Average", "Games in a row"], list.slice(0, 15).map(r => [r.rank, r.player, span(r), fmt(r.average), r.value])), "Only games within one season count, and byes or missed games don't break a run."].join("\n\n") };
  }
  const find = test => {
    let best = 0, hits = [];
    for (const [k, a, b] of seasons()) for (let i = a + q.games - 1; i < b; i++) {
      const key = w.s[k] * 100 + w.week[i]; if (key < best) continue;
      let low = Infinity, total = 0; for (let j = i - q.games + 1; j <= i; j++) { low = Math.min(low, v[j]); total += v[j]; }
      if (test(low, total / q.games) < q.need) continue;
      if (key > best) { best = key; hits = []; }
      hits.push({ player: c.players[w.p[k]], pos: w.pos[k], season: w.s[k], first: w.week[i - q.games + 1], last: w.week[i], lowest: round(low, 1), average: round(total / q.games, 1), games: [...v.slice(i - q.games + 1, i + 1)] });
    }
    return hits.sort((x, y) => y.average - x.average || (x.player < y.player ? -1 : 1));
  };
  const rows = find(low => low), avg = find((_, mean) => mean);
  const table = list => md(["Player", "When", "Game by game", "Lowest", "Average"], list.slice(0, 12).map(r => [r.player, span(r), r.games.map(x => fmt(x)).join(", "), fmt(r.lowest), fmt(r.average)]));
  const out = [];
  if (!rows.length) out.push(`${only != null ? `**${whose}** has never had` : "Nobody has had"} at least ${need} ${label} in ${q.games} straight games ${one ? `in ${one}` : `since ${from}`}.`);
  else {
    const r = rows[0];
    out.push(`${join(rows.slice(0, 5).map(x => `**${x.player}**`))}${rows.length > 5 ? ` and ${rows.length - 5} more` : ""} most recently had at least ${need} ${unit} in ${q.games} straight games, in the run ending **week ${r.last} of ${r.season}**.`, table(rows));
  }
  const extra = avg.filter(x => !rows.some(r => r.player === x.player && r.season === x.season && r.last === x.last));
  if (extra.length) out.push(`If you mean *averaging* ${need} over ${q.games} games, the latest is week ${extra[0].last} of ${extra[0].season}${rows.length && extra[0].season === rows[0].season && extra[0].last === rows[0].last ? ", which adds" : ":"} ${join(extra.slice(0, 5).map(x => `${x.player} (${fmt(x.average)})`))}${extra.length > 5 ? ` and ${extra.length - 5} more` : ""}.`);
  if (q.assumedPoints) out.push("I took that number to mean fantasy points.");
  return { step: "Searching game logs for streaks", text: out.join("\n\n"), rows, extra, assumed };
}

// Never guess between two players with the same name: ask.
async function person(P, q) {
  const { c } = P; let who = q.who;
  const season = q.when?.season, match = (p, s) => P.rows[p].some(r => (s == null || c.s[r] === s) && (!(q.games || q.longest || q.fantasy) || c.fpos[r] >= 0) && fitsPosition(c, r, q.pos) && fitsTeam(c, r, q.team));
  const narrow = list => { if (list.length) who = list; };
  if (who.length > 1) narrow(who.filter(p => match(p, null)));
  if (who.length > 1 && season != null) narrow(who.filter(p => match(p, season)));
  else if (who.length > 1 && q.surname) narrow(who.filter(p => match(p, c.meta.season)));
  if (who.length === 1) return who[0];
  const about = p => { const r = P.rows[p], teams = [...new Set(r.flatMap(x => (c.teams[c.team[x]] || "").split("/")))].filter(Boolean); return { p, g: r.reduce((n, x) => n + c.g[x], 0), text: `${c.players[p]} (${posOf(c, r.at(-1))}, ${teams.slice(-3).join("/")}, ${c.s[r[0]]}–${c.s[r.at(-1)]})` }; };
  const list = who.map(about).sort((a, b) => b.g - a.g);
  throw new Stop(`More than one player fits${q.surname ? ` "${q.surname}"` : " that name"}:\n\n${list.slice(0, 8).map(x => "- " + x.text).join("\n")}\n\nAsk again with ${q.surname ? "the full name, " : ""}a team, a position or a year.`, false);
}

const LINES = {
  QB: ["passing_yards", "passing_tds", "interceptions_thrown", "rushing_yards", "rushing_tds"], RB: ["carries", "rushing_yards", "rushing_tds", "receptions", "receiving_yards", "receiving_tds"],
  WR: ["targets", "receptions", "receiving_yards", "receiving_tds"], TE: ["targets", "receptions", "receiving_yards", "receiving_tds"], K: ["field_goals", "longest_field_goal"],
  other: ["tackles", "sacks", "tackles_for_loss", "defensive_interceptions", "passes_defended", "forced_fumbles"],
};
const SHORT = { passing_yards: "Pass yds", passing_tds: "Pass TD", interceptions_thrown: "INT", rushing_yards: "Rush yds", rushing_tds: "Rush TD", carries: "Carries", receptions: "Catches", receiving_yards: "Rec yds", receiving_tds: "Rec TD", targets: "Targets",
  field_goals: "FG made", longest_field_goal: "Longest", tackles: "Tackles", sacks: "Sacks", tackles_for_loss: "TFL", defensive_interceptions: "INT", passes_defended: "Passes def.", forced_fumbles: "Forced fum." };

async function player(P, q) {
  const { c } = P;
  if (q.several) throw new Stop("The live version looks at one player at a time.");
  const p = await person(P, q), post = q.post ? 1 : 0, all = P.rows[p].filter(r => c.post[r] === post).sort((a, b) => c.s[a] - c.s[b]), name = c.players[p], scoring = q.scoring || "half", po = q.post ? " playoff" : "";
  if (!all.length) throw new Stop(`I have no${po} stats for ${name}.`, false);
  const pos = posOf(c, all.at(-1)), f = q.post ? null : await load("finishes.json");
  if (q.when?.season != null) checkSeason(c, q.when.season);
  const wants = q.when?.season, range = q.when && wants == null && !q.when.every ? all.filter(r => c.s[r] >= q.when.from && c.s[r] <= q.when.to) : all;
  const pick = wants != null ? all.find(r => c.s[r] === wants) : null;
  if ((wants != null && pick == null) || !range.length) throw new Stop(`${name} has no${po} stats for ${wants ?? `${q.when.from} through ${q.when.to}`}. I have ${c.s[all[0]] === c.s[all.at(-1)] ? `only ${c.s[all[0]]}` : `${c.s[all[0]]} through ${c.s[all.at(-1)]}`}.`, false);
  const place = s => { const i = f ? f.p.findIndex((x, k) => x === p && f.season[k] === s) : -1; return i < 0 ? null : { pos: f.position[i], rank: f[`rank_${scoring}`][i], points: f[`points_${scoring}`][i], games: f.games[i] }; };
  const assumed = [name, q.post ? "playoffs" : "regular season"];

  // One number: "how many passing yards did X have in 2023?"
  const fid = { sacks: pos === "QB" ? "sacks_taken" : "sacks", defensive_interceptions: pos === "QB" ? "interceptions_thrown" : "defensive_interceptions" }[q.metric] || q.metric;
  const m = METRIC[pos === "QB" && fid === "total_touchdowns" ? "passing_tds" : fid];
  if (m) {
    const v = await values(c, m, scoring), label = m.fantasy ? `${SCORING[scoring]} ${m.name}` : m.name;
    if (m.fantasy && v.at(all.at(-1)) == null && all.every(r => v.at(r) == null)) throw new Stop("Fantasy points cover quarterbacks, running backs, wide receivers and tight ends.", false);
    const rows = range.map(r => ({ season: c.s[r], team: c.teams[c.team[r]] || "", games: c.g[r], value: round(v.at(r)) })), total = m.rate || m.max || m.id === "fantasy_ppg" ? null : round(rows.reduce((n, r) => n + (r.value || 0), 0));
    const last = pick != null ? pick : range.at(-1), lastValue = round(v.at(last)), now = c.s[last] === c.meta.season && !c.meta.done;
    const rest = total == null ? "" : `**${fmt(total)}** in ${rows.reduce((n, r) => n + r.games, 0)}${po} games from ${rows[0].season} through ${rows.at(-1).season}`;
    const unit = m.max ? `a ${m.name} of **${fmt(lastValue)}** yards` : m.rate ? `a ${m.name} of **${fmt(lastValue, m)}**`.replace("a yards", "**").replace(/\*\*\s*per (\w+) of \*\*([\d.]+)\*\*/, "**$2** yards per $1") : `**${fmt(lastValue)}** ${label}`;
    const lead = wants != null || total == null ? `**${name}** ${now ? "has" : "had"} ${unit} in ${c.g[last]}${po} games ${inSeason(c, c.s[last])}.` : `**${name}** has ${rest.replace("** in", `** ${label} in`)}.${now ? ` That includes ${fmt(lastValue)} this season, through week ${c.meta.week}.` : ""}`;
    const notes = []; if (c.s[all[0]] === c.meta.first && wants == null) notes.push(`The data starts in ${c.meta.first}, so earlier seasons aren't counted.`);
    if (m.id !== q.metric) notes.push(`For a quarterback I took that to mean ${m.name}.`);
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
  else out.push(`**${name}** ${now ? "has" : "had"} ${what[kind]()} in ${g}${po} ${g === 1 ? "game" : "games"} ${inSeason(c, s)}.${fp ? ` That ${now ? "ranks" : "ranked"} ${fp.pos}${fp.rank} in ${SCORING[scoring]} points.` : ""}`);
  // Where the headline number stands in the league.
  const headline = { QB: "passing_yards", RB: "rushing_yards", WR: "receiving_yards", TE: "receiving_yards", K: "field_goals" }[pos] || (got.sacks >= 3 ? "sacks" : got.defensive_interceptions >= 2 ? "defensive_interceptions" : "tackles"), h = vs[ms.findIndex(x => x.id === headline)];
  if (!q.fantasy && got[headline] > 0) {
    let better = 0; for (let r = 0; r < c.p.length; r++) if (c.s[r] === s && c.post[r] === post && round(h.at(r)) > got[headline]) better++;
    if (better < 50) out.push(`That ${now ? "is" : "was"} ${better ? `number ${better + 1}` : "the most"} in the league in ${METRIC[headline].name}${po ? " in the playoffs" : ""}.`);
  }
  const shown = (wants == null && q.when ? range : all.filter(r => c.s[r] <= s)).slice(-8).reverse();
  out.push(md(["Season", "Team", "Games", ...ms.map(x => SHORT[x.id]), ...(f && fp ? ["Finish"] : [])], shown.map(r => { const at = place(c.s[r]); return [c.s[r], c.teams[c.team[r]] || "", c.g[r], ...vs.map((v, i) => fmt(round(v.at(r)), ms[i])), ...(f && fp ? [at ? at.pos + at.rank : "–"] : [])]; })));
  if (all.length > shown.length && wants == null) out.push(`Showing the last ${shown.length} seasons.`);
  if (fp) assumed.push(`finishes by ${SCORING[scoring]} total points`);
  return { step: `Looking up ${name}`, rows: shown.map(r => ({ season: c.s[r], team: c.teams[c.team[r]] || "", games: c.g[r], ...Object.fromEntries(ms.map((x, i) => [x.id, round(vs[i].at(r))])) })), finish: fp, assumed, text: out.join("\n\n") };
}

const CAN = "The live version answers common questions: league leaders by season or since 1999, a player's stats, fantasy finishes and streaks.";
async function answer(question, before = []) {
  const P = await index();
  let q = null, prev = null;
  for (const past of before) { const u = understand(past, P); if (!u.left.length) prev = follow(prev, u); }
  const now = understand(question, P); q = follow(prev, now);
  if (/^(yards|yds)$/.test(q.left.join(" "))) throw new Stop("Which yards do you mean: passing, rushing, receiving or scrimmage?", false);
  if (/^(points|pts)$/.test(q.left.join(" "))) throw new Stop('Do you mean fantasy points? Ask again with "fantasy points".', false);
  if (q.left.length) {
    // Words that sat side by side are quoted as one phrase: "third down".
    const phrases = [], asked = plain(question).replace(/[^a-z0-9.+%]+/g, " ");
    for (const w of q.left) { const was = phrases.at(-1); if (was && ` ${asked} `.includes(` ${was} ${w} `)) phrases[phrases.length - 1] = `${was} ${w}`; else phrases.push(w); }
    const said = join(phrases.slice(0, 3).map(w => `"${w}"`));
    throw new Stop(`I can't answer that one here, because I don't know what to do with ${said}.\n\n${CAN}`);
  }
  if (q.odd) throw new Stop(`I can't work out ${q.odd === true ? "that mix of stats" : `"${q.odd}" for that stat`} here.\n\n${CAN}`);
  if (q.games || q.longest) return streak(P, q);
  if (q.who) return player(P, q);
  if (q.howMany) throw new Stop(`I can only count for one player here, so add a player's full name.\n\n${CAN}`);
  if (q.rank || (q.pos && !q.metric && q.fantasy)) return finish(P, q);
  if (q.metric) return leaders(P, q);
  throw new Stop(`Which stat do you mean? Try something like "passing yards", "sacks" or "fantasy points".\n\n${CAN}`);
}

const TRIES = ["Who leads the league in sacks this year?", "Who finished as the RB18 in 2020?", "When did someone last score 18 fantasy points in 4 straight games?", "Who has the most rushing yards since 1999?"];
return {
  tries: TRIES, load, answer,
  from(reader) { read = reader; kept.clear(); people = null; },  // for the tests
  async *ask(question, before) {
    try {
      const saved = (await load("recorded.json")).find(r => r.q === question.trim());
      if (saved) {
        yield { type: "note", text: `Claude answered this in the full version on ${DATE(saved.recorded)}. It's a saved example, so its numbers stay as they were that day.` };
        for (const d of saved.data) yield { type: "data", ...d };
        yield { type: "done", text: saved.a }; return;
      }
      const a = await answer(question, before);
      yield { type: "step", text: a.step };
      const keys = Object.keys(a.rows[0] || {}).filter(k => k !== "p" && k !== "years" && k !== "games" || (k === "games" && typeof a.rows[0].games === "number"));
      yield { type: "data", columns: keys, rows: a.rows.map(r => keys.map(k => (r[k] == null ? "NULL" : String(r[k])))), assumed: "Counting " + a.assumed.join("; ") + ".", sql: "", truncated: false };
      yield { type: "done", text: a.text };
    } catch (e) {
      if (e instanceof Stop) { if (e.offer) yield { type: "offer" }; yield { type: "done", text: e.message }; }
      else yield { type: "error", text: e.message };
    }
  },
};
})();
