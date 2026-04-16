"""Action scheduling: compress real events onto the animation timeline.

Defines :class:`Action` (the single, canonical action type consumed by
controllers, sprites, and the Game class) and :func:`build_action_schedule`,
which places actions at their proportional position on the reveal timeline
while skipping overlaps.
"""

from __future__ import annotations

from dataclasses import dataclass

from baby_game.config import ACTION_DURATIONS
from baby_game.data.loader import BabyEvent, classify_diaper


@dataclass
class Action:
    """A scheduled on-screen action derived from a :class:`BabyEvent`.

    Attributes:
        type: Action type string (``"sleep"``, ``"feed"``, ``"diaper_pee"``,
            ``"diaper_poo"``, ``"growth"``, or ``"idle"``).
        start_s: Animation-time start, in seconds.
        dur_s: Duration on screen, in seconds.
        event: The source event that produced this action.
    """

    type: str
    start_s: float
    dur_s: float
    event: BabyEvent


def build_action_schedule(
    events: list[BabyEvent], total_reveal_s: float
) -> list[Action]:
    """Map real-time events onto the animation timeline.

    Walks events in chronological order; each event's proportional position on
    the real timeline becomes its target position on the reveal timeline. If a
    target would overlap the previous action, the action is pushed to start
    after the previous end (plus a small gap). If an action would run past the
    reveal window, iteration stops.

    Args:
        events: Chronologically ordered events from :func:`load_events`.
        total_reveal_s: Total seconds of animation time available for events.

    Returns:
        List of :class:`Action` instances, sorted by ``start_s``.
    """
    if not events:
        return []

    t0 = events[0].start
    t1 = max((e.end or e.start) for e in events)
    total_timeline_s = (t1 - t0).total_seconds()
    if total_timeline_s == 0:
        return []

    actions: list[Action] = []
    last_end_s = 0.0
    min_gap_s = 0.05

    for ev in events:
        t = ev.type
        frac = (ev.start - t0).total_seconds() / total_timeline_s
        target_s = frac * total_reveal_s

        if t == "Sleep":
            atype = "sleep"
        elif t == "Feed":
            atype = "feed"
        elif t == "Diaper":
            atype = "diaper_" + classify_diaper(ev)
        elif t == "Growth":
            atype = "growth"
        else:
            continue

        dur = ACTION_DURATIONS[atype]
        start_s = max(target_s, last_end_s + min_gap_s)
        if start_s + dur > total_reveal_s:
            break
        actions.append(Action(type=atype, start_s=start_s, dur_s=dur, event=ev))
        last_end_s = start_s + dur

    return actions
