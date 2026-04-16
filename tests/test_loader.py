"""Tests for ``baby_game.data.loader``."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from baby_game.data.loader import (
    BabyEvent,
    classify_diaper,
    find_birth_weight,
    load_events,
    parse_dt,
    parse_ml,
)

FIXTURE = Path(__file__).parent / "fixtures" / "mini_data.csv"


# --- parse_dt --------------------------------------------------------------


def test_parse_dt_valid() -> None:
    assert parse_dt("2026-01-01 09:00") == datetime(2026, 1, 1, 9, 0)


def test_parse_dt_strips_whitespace() -> None:
    assert parse_dt("  2026-01-01 09:00  ") == datetime(2026, 1, 1, 9, 0)


@pytest.mark.parametrize("empty", ["", None])
def test_parse_dt_empty_returns_none(empty: str | None) -> None:
    assert parse_dt(empty) is None


def test_parse_dt_invalid_raises() -> None:
    with pytest.raises(ValueError):
        parse_dt("not a date")


# --- parse_ml --------------------------------------------------------------


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("60ml", 60),
        ("105 ml", 105),
        ("90 mL", 90),
        ("80ML", 80),
        ("", 0),
        (None, 0),
        ("Breast", 0),
        ("+120ml at 9am", 120),
    ],
)
def test_parse_ml_cases(raw: str | None, expected: int) -> None:
    assert parse_ml(raw) == expected


# --- load_events ----------------------------------------------------------


def test_load_events_count_and_sorted() -> None:
    events = load_events(str(FIXTURE))
    assert len(events) == 15
    # Sorted by start
    for a, b in zip(events, events[1:], strict=False):
        assert a.start <= b.start


def test_load_events_all_have_type_and_start() -> None:
    events = load_events(str(FIXTURE))
    for ev in events:
        assert isinstance(ev, BabyEvent)
        assert ev.type in {"Feed", "Sleep", "Diaper", "Growth"}
        assert isinstance(ev.start, datetime)


def test_load_events_end_may_be_none() -> None:
    events = load_events(str(FIXTURE))
    # Diaper and Feed events have no End in fixture
    assert any(ev.end is None for ev in events)
    # Sleep events have End
    sleeps = [ev for ev in events if ev.type == "Sleep"]
    assert all(ev.end is not None for ev in sleeps)


def test_load_events_preserves_non_ascii(tmp_path: Path) -> None:
    p = tmp_path / "ascii.csv"
    p.write_text(
        '"Type","Start","End","Duration","Start Condition","Start Location",'
        '"End Condition","Notes"\n'
        '"Feed","2026-01-01 09:00",,,"Fórmula","Bótella","60ml","café"\n',
        encoding="utf-8",
    )
    events = load_events(str(p))
    assert len(events) == 1
    assert events[0].cond == "Fórmula"
    assert events[0].notes == "café"


def test_load_events_skips_missing_start(tmp_path: Path) -> None:
    p = tmp_path / "bad.csv"
    p.write_text(
        '"Type","Start","End","Duration","Start Condition","Start Location",'
        '"End Condition","Notes"\n'
        '"Feed",,,,,,,"no start"\n'
        '"Feed","2026-01-01 09:00",,,,,"60ml",\n',
        encoding="utf-8",
    )
    events = load_events(str(p))
    assert len(events) == 1


def test_load_events_duration_field_preserved() -> None:
    events = load_events(str(FIXTURE))
    sleeps = [ev for ev in events if ev.type == "Sleep"]
    assert sleeps[0].duration == "01:30"


# --- find_birth_weight ----------------------------------------------------


def test_find_birth_weight_returns_first_growth() -> None:
    events = load_events(str(FIXTURE))
    assert find_birth_weight(events) == pytest.approx(3.20)


def test_find_birth_weight_none_when_no_growth() -> None:
    events = load_events(str(FIXTURE))
    non_growth = [ev for ev in events if ev.type != "Growth"]
    assert find_birth_weight(non_growth) is None


# --- classify_diaper ------------------------------------------------------


def _make_diaper(end_cond: str) -> BabyEvent:
    return BabyEvent(
        type="Diaper",
        start=datetime(2026, 1, 1),
        end=None,
        duration="",
        cond="",
        end_cond=end_cond,
        notes="",
        loc="",
    )


@pytest.mark.parametrize(
    "end_cond,expected",
    [
        ("Pee:small", "pee"),
        ("Poo:large", "poo"),
        ("Both, pee:medium poo:medium", "poo"),
        ("", "pee"),
        ("pee:large", "pee"),
        ("POO:MEDIUM", "poo"),
    ],
)
def test_classify_diaper(end_cond: str, expected: str) -> None:
    assert classify_diaper(_make_diaper(end_cond)) == expected
