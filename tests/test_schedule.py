"""Tests for ``baby_game.data.schedule``."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from baby_game.config import ACTION_DURATIONS
from baby_game.data.loader import BabyEvent, load_events
from baby_game.data.schedule import Action, build_action_schedule

FIXTURE = Path(__file__).parent / "fixtures" / "mini_data.csv"


def test_empty_events_empty_schedule() -> None:
    assert build_action_schedule([], 100.0) == []


def test_single_event_zero_timeline_empty() -> None:
    ev = BabyEvent(
        type="Feed",
        start=datetime(2026, 1, 1, 9),
        end=None,
        duration="",
        cond="",
        end_cond="60ml",
        notes="",
        loc="",
    )
    assert build_action_schedule([ev], 100.0) == []


def test_schedule_from_fixture_is_sorted_and_nonoverlapping() -> None:
    events = load_events(str(FIXTURE))
    actions = build_action_schedule(events, 60.0)
    assert len(actions) > 0
    for a, b in zip(actions, actions[1:], strict=False):
        assert a.start_s + a.dur_s <= b.start_s


def test_schedule_action_types_all_valid() -> None:
    events = load_events(str(FIXTURE))
    actions = build_action_schedule(events, 60.0)
    valid = {"sleep", "feed", "diaper_pee", "diaper_poo", "growth"}
    assert {a.type for a in actions}.issubset(valid)


def test_schedule_maps_each_event_type() -> None:
    events = load_events(str(FIXTURE))
    actions = build_action_schedule(events, 60.0)
    seen = {a.type for a in actions}
    # Fixture contains all of: Sleep, Feed, Diaper (both pee+poo), Growth
    assert {"sleep", "feed", "diaper_pee", "diaper_poo", "growth"}.issubset(seen)


def test_schedule_stops_when_out_of_time() -> None:
    events = load_events(str(FIXTURE))
    # A tight reveal window that can't fit all events
    actions = build_action_schedule(events, 3.0)
    # Every action must fit within the window
    for a in actions:
        assert a.start_s + a.dur_s <= 3.0
    # And should have stopped early
    assert len(actions) < len(events)


def test_schedule_durations_match_config() -> None:
    events = load_events(str(FIXTURE))
    actions = build_action_schedule(events, 60.0)
    for a in actions:
        assert a.dur_s == ACTION_DURATIONS[a.type]


def test_schedule_action_is_dataclass_with_event_ref() -> None:
    events = load_events(str(FIXTURE))
    actions = build_action_schedule(events, 60.0)
    a = actions[0]
    assert isinstance(a, Action)
    assert isinstance(a.event, BabyEvent)


def test_schedule_skips_unknown_event_types() -> None:
    ev1 = BabyEvent(
        type="Feed",
        start=datetime(2026, 1, 1, 9),
        end=None,
        duration="",
        cond="",
        end_cond="60ml",
        notes="",
        loc="",
    )
    ev2 = BabyEvent(
        type="Mystery",
        start=datetime(2026, 1, 1, 10),
        end=None,
        duration="",
        cond="",
        end_cond="",
        notes="",
        loc="",
    )
    ev3 = BabyEvent(
        type="Sleep",
        start=datetime(2026, 1, 1, 11),
        end=datetime(2026, 1, 1, 12),
        duration="",
        cond="",
        end_cond="",
        notes="",
        loc="",
    )
    actions = build_action_schedule([ev1, ev2, ev3], 60.0)
    assert {a.type for a in actions} == {"feed", "sleep"}
