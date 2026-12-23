"""Player name resolution.

The model must never guess which player a name refers to. "Josh Allen" is an
active QB (BUF) and an active edge rusher (JAX); "AJ Brown", "A.J. Brown" and
"Marquise Brown" all collide under naive matching; suffixes (Jr./III) appear
inconsistently across feeds. Resolving names inside the LLM turns these into
confident wrong answers, so resolution happens here, in SQL, and returns
*candidates* -- an ambiguous name comes back as multiple rows, and the agent is
required to disambiguate or ask.

Two tables are built:

  player_directory -- one row per gsis_id, with career span, positions, teams,
                      and games played (the prominence signal used for ranking).
  player_aliases   -- many rows per gsis_id, one per surface form.
"""

from __future__ import annotations

import logging
import re
import unicodedata

import duckdb
import polars as pl

log = logging.getLogger(__name__)

SUFFIXES = {"jr", "sr", "ii", "iii", "iv", "v"}


def normalize(name: str | None) -> str:
    """Fold a name to its match key.

    Strips accents, punctuation and generational suffixes, collapses spaces,
    lowercases. 'Ja'Marr Chase' -> 'jamarr chase'; 'T.J. Hockenson' ->
    'tj hockenson'; 'Odell Beckham Jr.' -> 'odell beckham'.
    """
    if not name:
        return ""
    text = unicodedata.normalize("NFKD", name)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    # Drop punctuation entirely rather than mapping it to a space, so that
    # "a.j." collapses to "aj" the way people actually type it.
    text = re.sub(r"[.’']", "", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    parts = [p for p in text.split() if p]
    while len(parts) > 1 and parts[-1] in SUFFIXES:
        parts.pop()
    return " ".join(parts)


def _alias_forms(row: dict) -> set[str]:
    """Every surface form a user might plausibly type for this player."""
    first = row.get("first_name") or ""
    common = row.get("common_first_name") or ""
    football = row.get("football_name") or ""
    last = row.get("last_name") or ""

    candidates = {
        row.get("display_name"),
        row.get("short_name"),
        football,
        f"{first} {last}",
        f"{common} {last}",
        f"{football} {last}",
    }
    forms = {normalize(c) for c in candidates if c}

    # First initial + last name ("j allen") -- common in box-score shorthand.
    for given in (first, common, football):
        g, l = normalize(given), normalize(last)
        if g and l:
            forms.add(f"{g[0]} {l}")

    return {f for f in forms if f and " " in f}


# Feeds that carry a player's name *as recorded at the time*, keyed by gsis_id.
# The `players` directory holds only current legal names, so a player who
# changed his name is unreachable by the name he played under: the Jacksonville
# edge rusher is "Josh Hines-Allen" there, and "Josh Allen" resolves only to the
# Buffalo QB and a 2014 center. Historical rows still say "Josh Allen", so
# harvesting them recovers the alias without hand-maintaining a rename list.
_HISTORICAL_NAME_SOURCES = (
    ("player_stats_week", "player_id", "player_display_name"),
    ("rosters_weekly", "gsis_id", "full_name"),
    ("depth_charts", "gsis_id", "full_name"),
)


def _harvest_historical(con: duckdb.DuckDBPyConnection) -> list[dict]:
    """Collect every name a player has appeared under in the historical feeds."""
    out: list[dict] = []
    for table, id_col, name_col in _HISTORICAL_NAME_SOURCES:
        cols = {
            r[0]
            for r in con.execute(
                "SELECT column_name FROM duckdb_columns() WHERE table_name = ?",
                [table],
            ).fetchall()
        }
        if not {id_col, name_col} <= cols:
            log.warning("skipping alias harvest from %s (columns missing)", table)
            continue
        rows = con.execute(
            f"""
            SELECT DISTINCT "{id_col}" AS gsis_id, "{name_col}" AS name
            FROM {table}
            WHERE "{id_col}" IS NOT NULL AND "{name_col}" IS NOT NULL
            """
        ).fetchall()
        for gsis_id, name in rows:
            alias = normalize(name)
            if alias and " " in alias:
                out.append({"alias": alias, "gsis_id": gsis_id, "is_primary": False})
    return out


def build(con: duckdb.DuckDBPyConnection) -> tuple[int, int]:
    """Create player_directory and player_aliases. Returns (players, aliases)."""
    players = con.execute(
        """
        SELECT gsis_id, display_name, first_name, last_name,
               common_first_name, football_name, short_name,
               position, status, college_name, birth_date,
               pfr_id, espn_id, pff_id, otc_id, esb_id
        FROM players
        WHERE gsis_id IS NOT NULL
        """
    ).pl()

    rows: list[dict] = []
    for row in players.iter_rows(named=True):
        for alias in _alias_forms(row):
            rows.append(
                {
                    "alias": alias,
                    "gsis_id": row["gsis_id"],
                    "is_primary": alias == normalize(row["display_name"]),
                }
            )

    rows.extend(_harvest_historical(con))

    # A name harvested from history is only an alias if the directory doesn't
    # already claim it as that player's primary form; is_primary is resolved by
    # max() so a duplicate harvested row can't demote the canonical spelling.
    alias_df = (
        pl.DataFrame(rows)
        .group_by(["alias", "gsis_id"])
        .agg(pl.col("is_primary").max())
    )
    con.register("_alias_src", alias_df)

    # Career span and prominence come from weekly stats when available, which
    # covers everyone who ever recorded a stat line. Roster-only players (never
    # played) fall back to NULLs and sort last.
    has_stats = con.execute(
        "SELECT count(*) FROM duckdb_tables() WHERE table_name = 'player_stats_week'"
    ).fetchone()[0]

    career_sql = (
        """
        SELECT player_id AS gsis_id,
               min(season) AS first_season,
               max(season) AS last_season,
               count(DISTINCT season || '-' || week || '-' || season_type) AS games_played,
               list_distinct(list(team ORDER BY season)) AS teams
        FROM player_stats_week
        GROUP BY 1
        """
        if has_stats
        else "SELECT NULL::VARCHAR AS gsis_id, NULL::INT AS first_season, "
        "NULL::INT AS last_season, NULL::BIGINT AS games_played, "
        "NULL::VARCHAR[] AS teams WHERE FALSE"
    )

    con.execute("DROP TABLE IF EXISTS player_directory")
    con.execute(
        f"""
        CREATE TABLE player_directory AS
        SELECT p.gsis_id,
               p.display_name,
               p.position,
               p.status,
               p.college_name,
               p.birth_date,
               c.first_season,
               c.last_season,
               coalesce(c.games_played, 0) AS games_played,
               list_transform(coalesce(c.teams, []), x -> x) AS teams,
               p.pfr_id, p.espn_id, p.pff_id, p.otc_id, p.esb_id
        FROM players p
        LEFT JOIN ({career_sql}) c USING (gsis_id)
        WHERE p.gsis_id IS NOT NULL
        """
    )

    con.execute("DROP TABLE IF EXISTS player_aliases")
    con.execute(
        """
        CREATE TABLE player_aliases AS
        SELECT a.alias,
               a.gsis_id,
               a.is_primary,
               d.display_name,
               d.position,
               d.first_season,
               d.last_season,
               d.games_played,
               count(*) OVER (PARTITION BY a.alias) AS alias_share_count
        FROM _alias_src a
        JOIN player_directory d USING (gsis_id)
        """
    )
    con.unregister("_alias_src")

    n_players = con.execute("SELECT count(*) FROM player_directory").fetchone()[0]
    n_alias = con.execute("SELECT count(*) FROM player_aliases").fetchone()[0]
    return n_players, n_alias


RESOLVE_SQL = """
SELECT gsis_id, display_name, position, first_season, last_season,
       games_played, alias_share_count > 1 AS name_is_shared
FROM player_aliases
WHERE alias = ?
  AND (? IS NULL OR position = ?)
  AND (? IS NULL OR (? BETWEEN first_season AND last_season))
ORDER BY is_primary DESC, games_played DESC
"""


def resolve(
    con: duckdb.DuckDBPyConnection,
    name: str,
    position: str | None = None,
    season: int | None = None,
) -> list[dict]:
    """Return ranked candidates for a typed name. Empty list means no match.

    More than one row means the name is genuinely ambiguous under the given
    filters -- the caller must disambiguate rather than taking the first row.
    """
    key = normalize(name)
    rel = con.execute(RESOLVE_SQL, [key, position, position, season, season])
    cols = [c[0] for c in rel.description]
    return [dict(zip(cols, r)) for r in rel.fetchall()]
