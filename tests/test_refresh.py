"""Refresh safety: bad downloads and bad builds must never replace good data."""

from datetime import date

import duckdb
import polars as pl
import pytest

from coaches_booth import config, ingest, warehouse
from coaches_booth.sources import Source


@pytest.fixture
def dirs(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    monkeypatch.setattr(config, "PARQUET_DIR", tmp_path / "parquet")
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "live.duckdb")
    monkeypatch.setattr(config, "LAST_SEASON", 2026)
    monkeypatch.setenv("NFL_STACK_ROOT", str(tmp_path))
    monkeypatch.setattr(ingest, "RETRY_SECONDS", 0)
    return tmp_path


SRC = Source(table="toy", loader="load_toy", floor=2025)


def _loader(monkeypatch, fn):
    monkeypatch.setattr(ingest.nfl, "load_toy", fn, raising=False)


@pytest.mark.parametrize("day,season", [
    (date(2026, 9, 1), 2026), (date(2026, 12, 23), 2026),
    (date(2027, 2, 10), 2026), (date(2027, 8, 31), 2026),
])
def test_latest_season(day, season):
    assert config.latest_season(day) == season


def test_only_current_season_is_redownloaded(dirs, monkeypatch):
    calls = []

    def load(seasons):
        calls.append(seasons[0])
        return pl.DataFrame({"season": seasons * 100})

    _loader(monkeypatch, load)
    ingest.fetch_source(SRC)
    ingest.fetch_source(SRC, refresh_season=2026)
    assert calls == [2025, 2026, 2026]


@pytest.mark.parametrize("rows", [0, 50])
def test_empty_or_partial_download_keeps_old_file(dirs, monkeypatch, rows):
    _loader(monkeypatch, lambda seasons: pl.DataFrame({"season": seasons * 100}))
    ingest.fetch_source(SRC)
    _loader(monkeypatch, lambda seasons: pl.DataFrame({"season": seasons * rows}))
    result = ingest.fetch_source(SRC, refresh_season=2026)
    assert 2026 in result.seasons_failed
    assert pl.read_parquet(ingest._season_path(SRC, 2026)).height == 100


def test_retry_clears_the_memoised_partial(dirs, monkeypatch):
    state = {"cached": True}
    monkeypatch.setattr(ingest.nfl, "clear_cache", lambda: state.update(cached=False))
    _loader(monkeypatch, lambda seasons: pl.DataFrame(
        {"season": [] if state["cached"] else seasons * 5}))
    assert not ingest.fetch_source(SRC).seasons_failed


def test_nested_columns_become_real_json():
    df = ingest._flatten_nested(pl.DataFrame({"h": [[{"year": "2026", "cap": 1.5}]]}))
    assert df["h"][0] == '[{"year": "2026", "cap": 1.5}]'


@pytest.mark.parametrize("fails", [True, False])
def test_live_file_changes_only_when_gates_pass(dirs, monkeypatch, fails):
    def write(path, value):
        with duckdb.connect(str(path)) as con:
            con.execute(f"CREATE TABLE t AS SELECT '{value}' AS v")

    def populate(path, feeds, report):
        write(path, "new")
        if fails:
            report.failures.append("grain:pbp: duplicates")

    write(config.DB_PATH, "old")
    monkeypatch.setattr(warehouse, "_populate", populate)
    # A reader holding the live file open must not block the swap.
    with duckdb.connect(str(config.DB_PATH), read_only=True):
        report = warehouse.build(fetch=False)
    assert report.published is not fails
    with duckdb.connect(str(config.DB_PATH), read_only=True) as con:
        assert con.execute("SELECT v FROM t").fetchone()[0] == ("old" if fails else "new")


def test_crash_during_build_leaves_live_file(dirs, monkeypatch):
    config.DB_PATH.write_text("old")

    def boom(*_):
        raise RuntimeError("boom")

    monkeypatch.setattr(warehouse, "_populate", boom)
    assert not warehouse.build(fetch=False).published
    assert config.DB_PATH.read_text() == "old"


def test_second_build_is_refused(dirs):
    with warehouse._lock():
        with pytest.raises(warehouse.AlreadyRunning):
            warehouse.build(fetch=False)
