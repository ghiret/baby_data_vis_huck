"""Tests for ``baby_game.data.totals``."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from baby_game.data.loader import BabyEvent, find_birth_weight, load_events
from baby_game.data.totals import compute_totals_upto

FIXTURE = Path(__file__).parent / "fixtures" / "mini_data.csv"


def test_totals_cutoff_before_all_is_zero() -> None:
    events = load_events(str(FIXTURE))
    total_ml, sleep_min, diapers, feeds, weight, gain_g = compute_totals_upto(
        events, datetime(2020, 1, 1), find_birth_weight(events)
    )
    assert (total_ml, sleep_min, diapers, feeds) == (0, 0, 0, 0)
    assert weight is None
    assert gain_g is None


def test_totals_after_all_events() -> None:
    events = load_events(str(FIXTURE))
    bw = find_birth_weight(events)
    total_ml, sleep_min, diapers, feeds, weight, gain_g = compute_totals_upto(
        events, datetime(2030, 1, 1), bw
    )
    # Feeds: 60 + 75 + 80 + 90 + 0(breast) = 305
    assert total_ml == 305
    assert feeds == 5
    assert diapers == 4
    # Sleep minutes: 90 + 60 + 90 + (6h30m = 390) = 630
    assert sleep_min == 630
    assert weight is not None
    assert weight == 3.30
    # gain = (3.30 - 3.20) * 1000 = 100
    assert gain_g == 100


def test_totals_cutoff_mid_day() -> None:
    events = load_events(str(FIXTURE))
    bw = find_birth_weight(events)
    # Cutoff at noon on Jan 1: includes Growth, Feed@9, Diaper@9:30, Sleep 10-11:30, Feed@12
    total_ml, sleep_min, diapers, feeds, _weight, gain_g = compute_totals_upto(
        events, datetime(2026, 1, 1, 12, 0), bw
    )
    assert feeds == 2
    assert total_ml == 60 + 75
    assert diapers == 1
    assert sleep_min == 90
    assert gain_g == 0  # only birth weight known at that point


def test_totals_sleep_clamped_to_cutoff() -> None:
    events = load_events(str(FIXTURE))
    # Cutoff mid-sleep (sleep is 10:00-11:30); cutoff at 10:30 -> 30 min credited
    _ml, sleep_min, _d, _f, _w, _g = compute_totals_upto(
        events, datetime(2026, 1, 1, 10, 30), None
    )
    assert sleep_min == 30


def test_totals_gain_none_when_birth_weight_missing() -> None:
    events = load_events(str(FIXTURE))
    *_, gain_g = compute_totals_upto(events, datetime(2030, 1, 1), None)
    assert gain_g is None


def test_totals_sleep_across_midnight() -> None:
    # Fixture has a 20:00 -> 02:30 sleep on Jan 2/3 (6h30m = 390 min).
    events = load_events(str(FIXTURE))
    # Cutoff at 2026-01-03 02:30: that sleep is fully included.
    _ml, sleep_min, *_ = compute_totals_upto(events, datetime(2026, 1, 3, 2, 30), None)
    # Prior sleeps: 90 + 60 + 90 = 240; plus 390 = 630
    assert sleep_min == 630


def test_totals_handles_missing_end_on_sleep() -> None:
    ev = BabyEvent(
        type="Sleep",
        start=datetime(2026, 1, 1, 10, 0),
        end=None,
        duration="",
        cond="",
        end_cond="",
        notes="",
        loc="",
    )
    _ml, sleep_min, *_ = compute_totals_upto([ev], datetime(2026, 1, 1, 11), None)
    assert sleep_min == 0
