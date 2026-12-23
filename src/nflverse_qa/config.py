"""Paths and season range for the nflverse warehouse."""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = Path(os.environ.get("NFLVERSE_QA_DATA", PROJECT_ROOT / "data"))
PARQUET_DIR = DATA_DIR / "parquet"
DB_PATH = Path(os.environ.get("NFLVERSE_QA_DB", DATA_DIR / "nflverse.duckdb"))
SCHEMA_DIR = PROJECT_ROOT / "schema"

# nflverse play-by-play begins in 1999. Most derived feeds (snap counts, NGS,
# participation) start much later; each source declares its own floor in
# ingest.SOURCES and the loader intersects that with this range.
FIRST_SEASON = int(os.environ.get("NFLVERSE_QA_FIRST_SEASON", 1999))


def latest_season(today: date | None = None) -> int:
    """The season in progress, or the last one finished. Seasons start in
    September and end the following February."""
    today = today or date.today()
    return today.year if today.month >= 9 else today.year - 1


LAST_SEASON = int(os.environ.get("NFLVERSE_QA_LAST_SEASON", latest_season()))


def season_range(floor: int | None = None) -> list[int]:
    """Seasons to ingest, clamped to a source-specific floor."""
    start = max(FIRST_SEASON, floor or FIRST_SEASON)
    return list(range(start, LAST_SEASON + 1))


def ensure_dirs() -> None:
    PARQUET_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
