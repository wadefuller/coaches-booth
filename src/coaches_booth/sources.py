"""Registry of nflverse feeds to materialize.

Each Source maps one nflreadpy loader onto one DuckDB table. `floor` is the
first season the feed exists for; the loader intersects it with the configured
range so we never request seasons upstream doesn't publish.

`grain` documents the primary key in prose -- it is the basis for the uniqueness
assertions in validate.py and for the curated schema docs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Source:
    table: str
    loader: str
    floor: int | None = None
    seasonless: bool = False
    kwargs: dict[str, Any] = field(default_factory=dict)
    grain: str = ""
    notes: str = ""
    # When set, collapse rows sharing these keys down to one, keeping the
    # most-populated row. Only for feeds with known upstream duplication.
    dedupe_keys: tuple[str, ...] = ()

    @property
    def label(self) -> str:
        if not self.kwargs:
            return self.loader
        args = ",".join(f"{k}={v}" for k, v in self.kwargs.items())
        return f"{self.loader}({args})"


SOURCES: tuple[Source, ...] = (
    # --- reference / dimension tables (no season argument) -------------------
    Source(
        table="players",
        loader="load_players",
        seasonless=True,
        grain="one row per gsis_id",
        notes="ID crosswalk: gsis_id, pfr_id, espn_id, pff_id, otc_id, esb_id.",
    ),
    Source(
        table="teams",
        loader="load_teams",
        seasonless=True,
        grain="one row per team abbreviation",
        notes="Includes relocated franchises under multiple abbreviations.",
    ),
    Source(
        table="contracts",
        loader="load_contracts",
        seasonless=True,
        grain="one row per player-contract",
        notes="OverTheCap sourced; sparse before ~2013.",
    ),
    # --- core fact tables ----------------------------------------------------
    Source(
        table="pbp",
        loader="load_pbp",
        floor=1999,
        grain="one row per play (game_id, play_id)",
        notes="~400 columns. The base for all situational questions.",
    ),
    Source(
        table="player_stats_week",
        loader="load_player_stats",
        floor=1999,
        kwargs={"summary_level": "week"},
        grain="one row per (player_id, season, week, season_type)",
    ),
    Source(
        table="team_stats_week",
        loader="load_team_stats",
        floor=1999,
        kwargs={"summary_level": "week"},
        grain="one row per (team, season, week, season_type)",
    ),
    Source(
        table="schedules",
        loader="load_schedules",
        floor=1999,
        grain="one row per game_id",
        notes="Carries spread_line, total_line, roof, surface, and old_game_id.",
    ),
    # --- weekly / seasonal detail feeds --------------------------------------
    Source(
        table="rosters_weekly",
        loader="load_rosters_weekly",
        floor=2002,
        grain="one row per (season, week, team, gsis_id, status)",
        dedupe_keys=("season", "week", "team", "gsis_id", "status"),
        notes=(
            "`status` is part of the key -- a player traded mid-week appears once "
            "per transaction state (ACT/TRD/TRT/TRC). Upstream also emits ~450 "
            "near-duplicate rows differing only in external IDs; the loader keeps "
            "the most-populated row. Uses PFR-style team codes (ARZ/BLT/CLV/HST) "
            "-- normalize with canon_team() before joining."
        ),
    ),
    Source(
        table="depth_charts",
        loader="load_depth_charts",
        floor=2001,
        grain="one row per (season, week, team, position, depth slot)",
    ),
    Source(
        table="snap_counts",
        loader="load_snap_counts",
        floor=2013,  # upstream publishes nothing for 2012 despite the docs
        grain="one row per (game_id, pfr_player_id)",
        notes="Joins to players via pfr_id, NOT gsis_id.",
    ),
    Source(
        table="injuries",
        loader="load_injuries",
        floor=2009,
        grain="one row per (season, week, team, gsis_id)",
    ),
    Source(
        table="officials",
        loader="load_officials",
        floor=2015,
        grain="one row per (game_id, official)",
        notes="Keys on old_game_id (YYYYMMDD form), not game_id.",
    ),
    Source(
        table="draft_picks",
        loader="load_draft_picks",
        floor=1980,
        grain="one row per (season, pick)",
    ),
    Source(
        table="combine",
        loader="load_combine",
        floor=2000,
        grain="one row per (season, player)",
    ),
    Source(
        table="participation",
        loader="load_participation",
        floor=2016,
        grain="one row per (nflverse_game_id, play_id)",
        notes=(
            "Local coverage is 2016-2025; sourced from NFL NGS through 2022 "
            "and FTN Data from 2023 onward, with post-season availability."
        ),
    ),
    Source(
        table="ftn_charting",
        loader="load_ftn_charting",
        floor=2022,
        grain="one row per (nflverse_game_id, nflverse_play_id)",
    ),
    # --- typed feeds: one loader, several stat_type variants ------------------
    Source(
        table="ngs_passing",
        loader="load_nextgen_stats",
        floor=2016,
        kwargs={"stat_type": "passing"},
        grain="one row per (season, week, player_gsis_id); week=0 is the season roll-up",
    ),
    Source(
        table="ngs_receiving",
        loader="load_nextgen_stats",
        floor=2016,
        kwargs={"stat_type": "receiving"},
        grain="one row per (season, week, player_gsis_id); week=0 is the season roll-up",
    ),
    Source(
        table="ngs_rushing",
        loader="load_nextgen_stats",
        floor=2016,
        kwargs={"stat_type": "rushing"},
        grain="one row per (season, week, player_gsis_id); week=0 is the season roll-up",
    ),
    Source(
        table="pfr_pass_week",
        loader="load_pfr_advstats",
        floor=2018,
        kwargs={"stat_type": "pass", "summary_level": "week"},
        grain="one row per (game_id, pfr_id)",
    ),
    Source(
        table="pfr_rush_week",
        loader="load_pfr_advstats",
        floor=2018,
        kwargs={"stat_type": "rush", "summary_level": "week"},
        grain="one row per (game_id, pfr_id)",
    ),
    Source(
        table="pfr_rec_week",
        loader="load_pfr_advstats",
        floor=2018,
        kwargs={"stat_type": "rec", "summary_level": "week"},
        grain="one row per (game_id, pfr_id)",
    ),
    Source(
        table="pfr_def_week",
        loader="load_pfr_advstats",
        floor=2018,
        kwargs={"stat_type": "def", "summary_level": "week"},
        grain="one row per (game_id, pfr_id)",
    ),
)

BY_TABLE = {s.table: s for s in SOURCES}
