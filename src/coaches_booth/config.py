"""Paths and season range for the nflverse warehouse.

In a clone, data lives in the clone. Installed as a tool, it lives in the usual
place for application data, so an upgrade does not throw it away.
"""

from __future__ import annotations

import os
import sys
from datetime import date
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parents[1]
IN_CLONE = (PROJECT_ROOT / "pyproject.toml").exists()


def _default_data_dir() -> Path:
    if IN_CLONE:
        return PROJECT_ROOT / "data"
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/coaches-booth"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "coaches-booth"


DATA_DIR = Path(os.environ.get("COACHES_BOOTH_DATA") or _default_data_dir())
PARQUET_DIR = DATA_DIR / "parquet"
DB_PATH = Path(os.environ.get("COACHES_BOOTH_DB", DATA_DIR / "nflverse.duckdb"))
SCHEMA_DIR = PACKAGE_DIR / "schema"  # hand-written, ships with the package
REFERENCE_DIR = DATA_DIR / "reference"  # generated from the warehouse on every build

# nflverse play-by-play begins in 1999. Most derived feeds (snap counts, NGS,
# participation) start much later; each source declares its own floor in
# ingest.SOURCES and the loader intersects that with this range.
FIRST_SEASON = int(os.environ.get("COACHES_BOOTH_FIRST_SEASON", 1999))


def latest_season(today: date | None = None) -> int:
    """The season in progress, or the last one finished. Seasons start in
    September and end the following February."""
    today = today or date.today()
    return today.year if today.month >= 9 else today.year - 1


LAST_SEASON = int(os.environ.get("COACHES_BOOTH_LAST_SEASON", latest_season()))


def season_range(floor: int | None = None) -> list[int]:
    """Seasons to ingest, clamped to a source-specific floor."""
    start = max(FIRST_SEASON, floor or FIRST_SEASON)
    return list(range(start, LAST_SEASON + 1))


def ensure_dirs() -> None:
    PARQUET_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
