"""Draw the README diagrams: `python3 docs/diagrams.py` (standard library only).

Writes a light and a dark SVG of each. Edit the text here, not in the SVGs.
"""

from html import escape
from pathlib import Path

W = 880
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
THEMES = {
    "light": dict(ink="#1f2328", mute="#59636e", line="#d1d9e0", card="#ffffff", zone="#f6f8fa",
                  arrow="#818b98", feed="#ddf4ff", feedln="#54aeff", feedtx="#0550ae",
                  view="#dafbe1", viewln="#4ac26b", viewtx="#116329",
                  bad="#ffebe9", badln="#ff8182", badtx="#a40e26", solid="#0969da", good="#1a7f37",
                  fail="#cf222e", white="#ffffff"),
    "dark": dict(ink="#f0f6fc", mute="#9198a1", line="#3d444d", card="#151b23", zone="#0d1117",
                 arrow="#7d8590", feed="#121d2f", feedln="#1f6feb", feedtx="#79c0ff",
                 view="#12261e", viewln="#238636", viewtx="#7ee787",
                 bad="#25171c", badln="#da3633", badtx="#ff7b72", solid="#1f6feb", good="#238636",
                 fail="#da3633", white="#ffffff"),
}


class Svg:
    def __init__(self, theme: str, height: int, title: str, desc: str):
        self.c = THEMES[theme]
        self.out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" '
            f'height="{height}" role="img" aria-labelledby="t d" font-family="{SANS}">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>',
            f'<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" '
            f'orient="auto"><path d="M0 0L8 4L0 8z" fill="{self.c["arrow"]}"/></marker></defs>',
        ]

    def box(self, x, y, w, h, fill="card", line="line", r=8, dash=False):
        d = ' stroke-dasharray="5 4"' if dash else ""
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
                        f'fill="{self.c[fill]}" stroke="{self.c[line]}"{d}/>')

    def text(self, x, y, s, size=13, color="ink", bold=False, mono=False, anchor="start"):
        self.out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{self.c[color]}" text-anchor="{anchor}"'
            + (' font-weight="600"' if bold else "") + (f' font-family="{MONO}"' if mono else "")
            + f">{escape(s, quote=False)}</text>")

    def mark(self, x, y, ok=True, r=10):
        """A round pass or fail badge centred on x, y."""
        k = r / 10
        d = "M-4.5 0.5L-1.5 3.5L4.5 -3" if ok else "M-3.5 -3.5L3.5 3.5M3.5 -3.5L-3.5 3.5"
        self.out.append(
            f'<g transform="translate({x} {y}) scale({k})"><circle r="10" fill="{self.c["good" if ok else "fail"]}"/>'
            f'<path d="{d}" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round" '
            f'stroke-linejoin="round"/></g>')

    def step(self, n, y, title):
        """A numbered section heading."""
        self.out.append(f'<circle cx="26" cy="{y}" r="18" fill="{self.c["solid"]}"/>')
        self.text(26, y + 6, str(n), 18, "white", bold=True, anchor="middle")
        self.text(64, y + 8, title, 22, bold=True)

    def arrow(self, x1, y1, x2, y2):
        self.out.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{self.c["arrow"]}" '
                        f'stroke-width="1.5" fill="none" marker-end="url(#a)"/>')

    def save(self, path: Path):
        path.write_text("\n".join([*self.out, "</svg>"]) + "\n")


def how_it_works(theme: str) -> Svg:
    s = Svg(theme, 1108, "How a question becomes an answer",
            "A plain-English question goes to Claude, which uses the context layer: either a "
            "ready-made query, or a guide for writing its own. Both run against a local database, "
            "and the answer comes from the rows returned. The data is refreshed and checked daily.")
    s.text(8, 34, "How a question becomes an answer", 30, bold=True)
    s.text(8, 62, "Claude looks it up in the data instead of answering from memory", 16, "mute")
    s.out.append(f'<path d="M26 110V886" stroke="{s.c["line"]}" stroke-width="2"/>')

    s.step(1, 110, "You ask in plain English")
    s.box(64, 142, 330, 46, "solid", "solid", r=16)
    s.text(84, 171, "Who finished as the RB18 in 2020?", 16, "white", bold=True)

    s.step(2, 238, "Claude uses the context layer")
    s.text(64, 270, "It takes one of two routes, depending on the question.", 15, "mute")
    s.box(64, 290, 330, 338, "feed", "feedln", r=12)
    s.text(84, 328, "Ready-made", 26, "feedtx", bold=True)
    s.text(84, 352, "Common questions. The SQL is written.", 15)
    for i, (name, ex) in enumerate((("leaders", "Most rushing yards in 2023?"),
                                    ("fantasy_finish", "Who was the RB18 in 2020?"),
                                    ("streak", "18+ points, 4 games straight?"))):
        y = 370 + i * 82
        s.box(84, y, 290, 70, "card", r=10)
        s.text(100, y + 28, name, 15, "feedtx", bold=True, mono=True)
        s.text(100, y + 52, ex, 14)

    s.box(408, 290, 464, 338, "view", "viewln", r=12)
    s.text(428, 328, "Custom", 26, "viewtx", bold=True)
    s.text(428, 352, "Everything else. Claude writes the SQL, with help.", 15)
    s.box(428, 370, 424, 152, "card", r=10)
    s.text(444, 398, "sql_guide", 15, "viewtx", bold=True, mono=True)
    s.text(536, 398, "Read the rules first", 14)
    for i, (head, sub) in enumerate((("What words mean", "sacks, RB18, “this year”"),
                                     ("Data traps", "where easy queries fail"),
                                     ("Worked examples", "queries known to run"),
                                     ("Columns and dates", "what exists, how current"))):
        x, y = 444 + (i % 2) * 200, 412 + (i // 2) * 51
        s.box(x, y, 192, 45, "zone", r=6)
        s.text(x + 12, y + 19, head, 14, bold=True)
        s.text(x + 12, y + 36, sub, 12, "mute")
    for i, (name, what, dx) in enumerate((("resolve_player", "Find the right player, or ask", 144),
                                          ("run_sql", "Run a read-only query", 144))):
        y = 532 + i * 41
        s.box(428, y, 424, 35, "card", r=8)
        s.text(444, y + 23, name, 15, "viewtx", bold=True, mono=True)
        s.text(444 + dx, y + 23, what, 14)

    s.step(3, 678, "The query runs on a local database")
    # Database cylinder.
    s.out.append(f'<g fill="{s.c["feed"]}" stroke="{s.c["feedln"]}" stroke-width="1.5">'
                 f'<path d="M64 728V820A50 14 0 0 0 164 820V728"/><ellipse cx="114" cy="728" rx="50" ry="14"/>'
                 f'<path d="M64 759A50 14 0 0 0 164 759M64 790A50 14 0 0 0 164 790" fill="none"/></g>')
    s.text(188, 752, "8 views", 24, "viewtx", bold=True)
    s.text(188, 774, "built to be easy to query", 14)
    s.text(188, 810, "23 nflverse feeds", 24, "feedtx", bold=True)
    s.text(188, 832, "1999 to the current season", 14)
    s.arrow(414, 774, 444, 774)
    s.box(456, 712, 416, 124, "card", r=10)
    s.text(476, 736, "Rank", 12, "mute")
    s.text(540, 736, "Player", 12, "mute")
    s.text(812, 736, "Half-PPR points", 12, "mute", anchor="end")
    s.box(464, 772, 400, 28, "view", "view", r=6)
    for i, (rank, name, pts) in enumerate(
            (("RB17", "Chris Carson", "169.3"), ("RB18", "D’Andre Swift", "166.8"), ("RB19", "David Johnson", "163.0"))):
        y, hit = 763 + i * 28, i == 1
        for x, t, anc in ((476, rank, "start"), (540, name, "start"), (812, pts, "end")):
            s.text(x, y, t, 14, "ink" if hit else "mute", bold=hit, anchor=anc)
    s.mark(842, 786)

    s.step(4, 886, "Claude answers from those rows")
    s.box(64, 918, 500, 46, "card", r=16)
    s.text(84, 947, "D’Andre Swift was the RB18, with 166.8 half-PPR points.", 16, bold=True)

    s.box(8, 996, 864, 104, "zone", r=12)
    s.text(28, 1026, "Fresh data every morning", 18, bold=True)
    steps = ("Download the latest", "Build a separate copy", "Check it for errors", "Swap in if it passes")
    for i, step in enumerate(steps):
        x = 28 + i * 210
        s.box(x, 1042, 188, 40, "card", r=20)
        s.text(x + 94, 1067, step, 14, bold=i == 3, anchor="middle")
        if i:
            s.arrow(x - 20, 1062, x - 3, 1062)
    return s


# view, what it is, a question it answers, feeds, other views
VIEW_GROUPS = (
    ("Games and teams", (
        ("game_results", "One row per game: winner, margin, spread, weather",
         "Highest-scoring game since 1999?", ("schedules",), ()),
        ("team_season_stats", "Team totals with record and points",
         "The Lions’ record in 2024?", ("team_stats_week",), ("game_results",)))),
    ("Players", (
        ("player_season_stats", "Season totals, with rates averaged, not summed",
         "Who led in rushing yards in 2023?", ("player_stats_week",), ()),
        ("player_game_log", "Every game with opponent, venue and result",
         "Brees’ 300-yard games in 2011?", ("player_stats_week",), ("game_results",)))),
    ("Fantasy", (
        ("fantasy_weekly", "Points per game: standard, half and full PPR",
         "Last 18-point, 4-game streak?", ("player_stats_week", "rosters_weekly"), ()),
        ("fantasy_finishes", "Position ranks, by total and per game",
         "Who was the RB18 in 2020?", ("schedules",), ("fantasy_weekly",)))),
    ("Plays and contracts", (
        ("pbp_lite", "Every play, cut from 372 columns to 64",
         "Who converts best on third down?", ("pbp",), ()),
        ("contract_years", "One row per player, team and cap year",
         "Mahomes’ cap hit in 2023?", ("contracts",), ()))),
)
DIRECT = (
    ("Next Gen Stats", "2016 on"), ("PFR advanced stats", "2018 on"), ("FTN charting", "2022 on"),
    ("Snap counts", "2013 on"), ("Personnel on field", "2016 on"), ("Injuries", "2009 on"),
    ("Depth charts", "2001 to 2024"), ("Officials", "2015 on"), ("Draft picks", "1999 on"),
    ("Combine", "2000 on"), ("Players", "looks up names"), ("Teams", "looks up team codes"),
)


def views(theme: str) -> Svg:
    rows = [v for _, vs in VIEW_GROUPS for v in vs]
    s = Svg(theme, 1208, "What each view is built from",
            "; ".join(f"{v} is built from {', '.join(f + o)}" for v, _, _, f, o in rows) + ".")
    s.text(8, 34, "What each view is built from", 30, bold=True)
    s.text(8, 62, "Eight views turn raw feeds into tables that are easy to ask about", 16, "mute")
    s.box(622, 18, 18, 18, "feed", "feedln", r=5)
    s.text(648, 32, "nflverse feed", 14)
    s.box(758, 18, 18, 18, "view", "viewln", r=5)
    s.text(784, 32, "view we built", 14)

    y = 88
    for group, members in VIEW_GROUPS:
        s.text(8, y + 26, group, 22, bold=True)
        y += 42
        for name, what, question, feeds, others in members:
            chips = [(f, "feed") for f in feeds] + [(o, "view") for o in others]
            for j, (chip, kind) in enumerate(chips):
                cy = y + (20 if len(chips) == 1 else 4 + j * 34)
                s.box(8, cy, 172, 30, kind, kind + "ln", r=8)
                s.text(20, cy + 20, chip, 14, kind + "tx", mono=True)
            s.arrow(186, y + 35, 210, y + 35)
            s.box(212, y, 660, 70, "view", "viewln", r=12)
            s.text(232, y + 30, name, 18, "viewtx", bold=True, mono=True)
            s.text(232, y + 53, what, 14)
            s.box(610, y + 16, 248, 38, "solid", "solid", r=14)
            s.text(734, y + 40, question, 14, "white", anchor="middle")
            y += 80
        y += 14

    s.box(8, y, 864, 248, "zone", r=12)
    s.text(28, y + 34, "Queried directly", 22, bold=True)
    s.text(28, y + 57, "Feeds that work fine without a view", 15, "mute")
    for i, (name, years) in enumerate(DIRECT):
        x, ty = 28 + (i % 4) * 208, y + 72 + (i // 4) * 56
        s.box(x, ty, 200, 48, "feed", "feedln", r=8)
        s.text(x + 14, ty + 21, name, 14, "feedtx", bold=True)
        s.text(x + 14, ty + 38, years, 12)
    return s


def evaluation(theme: str) -> Svg:
    s = Svg(theme, 1030, "How we test the answers",
            "Questions with known answers each go to a fresh Claude session. The query result and "
            "the written reply are scored separately. Misses are read, the cause is fixed, and "
            "every question runs again.")
    s.text(8, 34, "How we test the answers", 30, bold=True)
    s.text(8, 62, "Real questions, checked answers, and a fix for every miss", 16, "mute")
    s.out.append(f'<path d="M26 110V846" stroke="{s.c["line"]}" stroke-width="2"/>')

    s.step(1, 110, "Ask questions we know the answers to")
    kinds = (("Should answer", ("Who led the NFL", "in sacks in 2021?"), "T.J. Watt, with 22.5"),
             ("Should ask back", ("How many sacks", "does Josh Allen have?"), "Bills QB or Jaguars DE?"),
             ("Should decline", ("Who won the rushing", "title in 1995?"), "The data starts in 1999"))
    for i, (head, q, reply) in enumerate(kinds):
        x = 64 + i * 262
        s.box(x, 142, 248, 158, "zone", r=12)
        s.text(x + 16, 168, head, 15, bold=True)
        s.box(x + 58, 182, 176, 54, "solid", "solid", r=14)
        s.text(x + 72, 205, q[0], 14, "white")
        s.text(x + 72, 224, q[1], 14, "white")
        s.box(x + 14, 246, 196, 38, "card", r=14)
        s.text(x + 28, 270, reply, 14, bold=True)

    s.step(2, 346, "Give each one a fresh Claude session")
    s.text(64, 378, "Only the NFL tools. No memory of the other questions.", 15, "mute")
    for i in range(6):
        x = 64 + i * 130.8
        s.out.append(f'<g opacity="{(1, 1, 1, 1, .6, .3)[i]}">')
        s.box(x, 394, 118, 72, "card", r=8)
        s.out.append(f'<path d="M{x} 410H{x + 118}" stroke="{s.c["line"]}"/>')
        for j in range(3):
            s.out.append(f'<circle cx="{x + 10 + j * 8}" cy="402" r="2.5" fill="{s.c["arrow"]}"/>')
        s.box(x + 46, 418, 62, 14, "solid", "solid", r=7)
        s.box(x + 10, 440, (72, 58, 80, 64, 76, 60)[i], 14, "line", "line", r=7)
        s.out.append("</g>")

    s.step(3, 514, "Score two things separately")
    s.box(64, 546, 379, 252, "feed", "feedln", r=12)
    s.text(84, 582, "Data", 26, "feedtx", bold=True)
    s.text(84, 606, "Did the query return the right numbers?", 15)
    s.box(84, 624, 339, 112, "card", r=8)
    s.text(100, 646, "Player", 12, "mute")
    s.text(368, 646, "Sacks", 12, "mute", anchor="end")
    for i, (name, n) in enumerate((("T.J. Watt", "22.5"), ("Robert Quinn", "18.5"), ("Myles Garrett", "16.0"))):
        y = 670 + i * 26
        s.text(100, y, name, 14, "ink" if i == 0 else "mute", bold=i == 0)
        s.text(368, y, n, 14, "ink" if i == 0 else "mute", bold=i == 0, anchor="end")
    s.mark(396, 665)
    s.text(84, 762, "If this fails", 14, "feedtx", bold=True)
    s.text(84, 782, "The data, a tool or the SQL is wrong.", 14)

    s.box(457, 546, 379, 252, "view", "viewln", r=12)
    s.text(477, 582, "Answer", 26, "viewtx", bold=True)
    s.text(477, 606, "Did Claude say it correctly?", 15)
    s.box(477, 624, 270, 38, "card", r=14)
    s.text(493, 648, "T.J. Watt led with 22.5 sacks.", 14, bold=True)
    for i, rule in enumerate(("Leads with the answer", "Calls a tie a tie", "Comes from a query, not memory")):
        s.mark(486, 681 + i * 23, r=8)
        s.text(504, 686 + i * 23, rule, 14)
    s.text(477, 762, "If only this fails", 14, "viewtx", bold=True)
    s.text(477, 782, "Claude misread good data.", 14)

    s.step(4, 846, "Read the misses and fix the cause")
    s.text(64, 878, "Never change an expected answer to match a wrong reply.", 15, "mute")
    s.text(64, 912, "A real one: “Which teams had the most takeaways in 2024?”", 15, bold=True)
    s.box(64, 926, 338, 44, "bad", "badln", r=12)
    s.mark(86, 948, ok=False)
    s.text(106, 953, "Minnesota, with 33", 15, "badtx", bold=True)
    s.arrow(412, 948, 446, 948)
    s.box(457, 926, 379, 44, "view", "viewln", r=12)
    s.mark(479, 948)
    s.text(499, 953, "Minnesota and Pittsburgh, tied at 33", 15, "viewtx", bold=True)
    s.text(64, 996, "Why", 14, bold=True)
    s.text(112, 996, "Play-by-play credits muffed punts to the wrong team.", 14)
    s.text(64, 1018, "Fix", 14, bold=True)
    s.text(112, 1018, "The guide now uses team stats, and the scorer now checks for ties.", 14)

    # Back to step 1.
    s.out.append(f'<path d="M838 948H848Q858 948 858 938V231Q858 221 848 221H840" stroke="{s.c["solid"]}" '
                 f'stroke-width="2.5" fill="none"/><path d="M845 214L837 221L845 228" fill="none" '
                 f'stroke="{s.c["solid"]}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
    s.out.append(f'<text transform="translate(877 500) rotate(-90)" font-size="14" font-weight="600" '
                 f'fill="{s.c["feedtx"]}" text-anchor="middle">Run every question again</text>')
    return s


if __name__ == "__main__":
    here = Path(__file__).parent
    for theme in THEMES:
        how_it_works(theme).save(here / f"how-it-works-{theme}.svg")
        views(theme).save(here / f"views-{theme}.svg")
        evaluation(theme).save(here / f"evaluation-{theme}.svg")
