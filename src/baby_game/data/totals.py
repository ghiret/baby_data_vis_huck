"""Running totals for the HUD: feeds, sleep minutes, diapers, weight delta."""

from __future__ import annotations

import re
from datetime import datetime

from baby_game.data.loader import BabyEvent, parse_ml


def compute_totals_upto(
    events: list[BabyEvent],
    cutoff_dt: datetime,
    birth_weight: float | None,
) -> tuple[int, int, int, int, float | None, int | None]:
    """Accumulate HUD totals across all events up to a cutoff datetime.

    Args:
        events: Chronologically ordered baby events.
        cutoff_dt: Only events with ``start <= cutoff_dt`` contribute.
        birth_weight: Birth weight in kg, used to derive the ``gain_g`` column.
            If ``None``, the returned ``gain_g`` is ``None``.

    Returns:
        Tuple of ``(total_ml, sleep_min, diapers, feeds, weight, gain_g)``
        where ``total_ml`` is the sum of feed milliliters; ``sleep_min``
        is cumulative minutes slept (sleep ends clamped to cutoff);
        ``diapers`` is the count of Diaper events; ``feeds`` is the
        count of Feed events; ``weight`` is the most recent Growth
        weight in kg, or ``None``; and ``gain_g`` is grams gained since
        birth, or ``None`` if either weight is unknown.
    """
    total_ml = 0
    sleep_min = 0
    diapers = 0
    feeds = 0
    weight: float | None = None
    for ev in events:
        if ev.start > cutoff_dt:
            continue
        if ev.type == "Feed":
            total_ml += parse_ml(ev.end_cond)
            feeds += 1
        elif ev.type == "Sleep" and ev.end:
            end = min(ev.end, cutoff_dt)
            if end > ev.start:
                sleep_min += int((end - ev.start).total_seconds() // 60)
        elif ev.type == "Diaper":
            diapers += 1
        elif ev.type == "Growth":
            m = re.search(r"([\d.]+)\s*kg", ev.cond)
            if m:
                weight = float(m.group(1))
    gain_g: int | None = None
    if weight is not None and birth_weight is not None:
        gain_g = int(round((weight - birth_weight) * 1000))
    return total_ml, sleep_min, diapers, feeds, weight, gain_g
