"""CSV loading and parsing for baby-tracker events.

Ports ``parse_dt``, ``parse_ml``, ``load_events``, ``find_birth_weight``, and
``classify_diaper`` from the original ``make_animation.py``. The legacy dict
return of ``load_events`` is replaced by a typed :class:`BabyEvent` dataclass.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from datetime import datetime


@dataclass
class BabyEvent:
    """A single row of the baby-tracker CSV, normalized.

    Attributes:
        type: Event type, e.g. ``"Feed"``, ``"Sleep"``, ``"Diaper"``, ``"Growth"``.
        start: Event start datetime (always present after loading).
        end: Optional event end datetime; may be ``None``.
        duration: Raw ``Duration`` column contents, as a string.
        cond: Start condition column (e.g. ``"Formula"``, ``"3.2 kg"``).
        end_cond: End condition column (e.g. ``"105ml"``, ``"Pee:medium"``).
        notes: Notes column contents.
        loc: Start location column contents.
    """

    type: str
    start: datetime
    end: datetime | None
    duration: str
    cond: str
    end_cond: str
    notes: str
    loc: str


def parse_dt(s: str | None) -> datetime | None:
    """Parse a ``YYYY-MM-DD HH:MM`` timestamp from the tracker CSV.

    Args:
        s: Raw timestamp string; may be empty or ``None``.

    Returns:
        A ``datetime`` instance, or ``None`` if the input is empty.
    """
    if not s:
        return None
    return datetime.strptime(s.strip(), "%Y-%m-%d %H:%M")


def parse_ml(s: str | None) -> int:
    """Extract an integer milliliter count from a free-form feed string.

    Matches the first ``<digits>ml`` token (case-insensitive).

    Args:
        s: Free-form condition string (e.g. ``"105ml"``, ``"Formula 80 ml"``).

    Returns:
        The parsed integer milliliters, or ``0`` if no match is found.
    """
    if not s:
        return 0
    m = re.search(r"(\d+)\s*ml", s.lower())
    return int(m.group(1)) if m else 0


def load_events(path: str) -> list[BabyEvent]:
    """Load and sort baby-tracker events from a CSV file.

    Rows missing a ``Start`` timestamp are skipped. Results are sorted by
    start time ascending.

    Args:
        path: Filesystem path to the CSV export.

    Returns:
        List of :class:`BabyEvent` entries in chronological order.
    """
    events: list[BabyEvent] = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            start = parse_dt(row.get("Start"))
            if not start:
                continue
            events.append(
                BabyEvent(
                    type=row.get("Type", ""),
                    start=start,
                    end=parse_dt(row.get("End")),
                    duration=row.get("Duration", "") or "",
                    cond=row.get("Start Condition", "") or "",
                    end_cond=row.get("End Condition", "") or "",
                    notes=row.get("Notes", "") or "",
                    loc=row.get("Start Location", "") or "",
                )
            )
    events.sort(key=lambda e: e.start)
    return events


def find_birth_weight(events: list[BabyEvent]) -> float | None:
    """Return the earliest Growth event's weight (kg), if any.

    Scans events in order and returns the first ``<number> kg`` match in a
    Growth event's ``cond`` field.

    Args:
        events: Events previously loaded via :func:`load_events`.

    Returns:
        Birth weight in kilograms, or ``None`` if no Growth event records one.
    """
    for ev in events:
        if ev.type == "Growth":
            m = re.search(r"([\d.]+)\s*kg", ev.cond)
            if m:
                return float(m.group(1))
    return None


def classify_diaper(ev: BabyEvent) -> str:
    """Classify a Diaper event as ``"poo"`` or ``"pee"``.

    Looks at the end-condition text. Any occurrence of ``"poo"`` classifies as
    ``"poo"``; otherwise defaults to ``"pee"``.

    Args:
        ev: The diaper event to classify.

    Returns:
        Either ``"poo"`` or ``"pee"``.
    """
    info = (ev.end_cond or "").lower()
    if "poo" in info:
        return "poo"
    return "pee"
