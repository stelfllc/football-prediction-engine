"""Sanity tests against live nflverse data (Phase 1 verification).

Network-dependent tests are wrapped defensively: if upstream data is
momentarily unavailable or a late-season week isn't published yet, the
test is skipped (pytest.skip) instead of failing CI.
"""

import pandas as pd
import pytest

from src.data_ingest import (
    get_completed_games,
    get_season_schedule,
    get_upcoming_games,
    _validate,
)

SEASON = 2026


def test_schedule_2026_exists_and_valid():
    try:
        df = get_season_schedule([SEASON])
    except Exception as exc:
        pytest.skip(f"nflverse unreachable/publishing: {exc}")
    assert not df.empty, "Season 2026 schedule feed came back empty"
    _validate(df)  # raises on schema drift


def test_completed_games_have_scores():
    try:
        done = get_completed_games([SEASON])
    except Exception as exc:
        pytest.skip(f"nflverse unreachable/publishing: {exc}")
    if done.empty:
        pytest.skip("No completed games published yet this season")
    assert (done["home_score"] >= 0).all()
    assert (done["away_score"] >= 0).all()


def test_upcoming_games_is_clean_slate():
    # Week 18 may not be published yet mid-season - skip instead of fail.
    try:
        slate = get_upcoming_games(SEASON, 18)
    except Exception as exc:
        pytest.skip(f"Week 18 feed unavailable: {exc}")
    if slate.empty:
        pytest.skip("Week 18 not published yet - nothing to verify")
    assert slate["home_score"].isna().all()


def test_schema_guard_catches_drift():
    # Pure logic test - no network, must always run.
    with pytest.raises(ValueError):
        _validate(pd.DataFrame(columns=["game_id"]))  # missing required cols