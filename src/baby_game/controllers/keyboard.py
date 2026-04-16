"""Keyboard-driven controller for live mode.

Maps pygame ``KEYDOWN`` events to synthetic :class:`Action` instances so
the :class:`~baby_game.game.Game` can be driven interactively. Events
are fed into :meth:`KeyboardController.handle_event` from the live
event loop; :meth:`current_action` / :meth:`next_action` then return
the currently-active action at the query time.

Key mapping (documented in the plan):
    - ``Space`` / ``F``: feed action
    - ``S``: sleep action
    - ``D``: diaper action (pee)
    - ``P``: diaper action (poo)
    - ``G``: growth action
"""

from __future__ import annotations

from datetime import datetime

import pygame

from baby_game.config import ACTION_DURATIONS
from baby_game.data.loader import BabyEvent
from baby_game.data.schedule import Action

# Map pygame key constants to action type strings.
_KEY_ACTION_MAP: dict[int, str] = {
    pygame.K_SPACE: "feed",
    pygame.K_f: "feed",
    pygame.K_s: "sleep",
    pygame.K_d: "diaper_pee",
    pygame.K_p: "diaper_poo",
    pygame.K_g: "growth",
}


def _synthetic_event(action_type: str) -> BabyEvent:
    """Build a minimal :class:`BabyEvent` suitable for keyboard-triggered actions.

    The game's sprite / HUD code reads ``event.type``, ``event.start``,
    ``event.end``, ``event.cond`` and ``event.end_cond`` — we populate
    just enough to keep the rendering machinery happy.

    Args:
        action_type: One of ``"feed"``, ``"sleep"``, ``"diaper_pee"``,
            ``"diaper_poo"``, ``"growth"``.

    Returns:
        A new :class:`BabyEvent` instance.
    """
    now = datetime.now()
    if action_type == "feed":
        return BabyEvent(
            type="Feed",
            start=now,
            end=None,
            duration="",
            cond="Formula",
            end_cond="100ml",
            notes="",
            loc="Bottle",
        )
    if action_type == "sleep":
        return BabyEvent(
            type="Sleep",
            start=now,
            end=None,
            duration="",
            cond="",
            end_cond="",
            notes="",
            loc="",
        )
    if action_type == "diaper_pee":
        return BabyEvent(
            type="Diaper",
            start=now,
            end=None,
            duration="",
            cond="",
            end_cond="Pee:medium",
            notes="",
            loc="",
        )
    if action_type == "diaper_poo":
        return BabyEvent(
            type="Diaper",
            start=now,
            end=None,
            duration="",
            cond="",
            end_cond="Poo:medium",
            notes="",
            loc="",
        )
    if action_type == "growth":
        return BabyEvent(
            type="Growth",
            start=now,
            end=None,
            duration="",
            cond="4.0 kg",
            end_cond="",
            notes="",
            loc="",
        )
    # Fallback for unknown types — never fired by the default key map.
    return BabyEvent(
        type="",
        start=now,
        end=None,
        duration="",
        cond="",
        end_cond="",
        notes="",
        loc="",
    )


class KeyboardController:
    """Live-mode controller translating key presses into actions.

    Actions are placed sequentially on the animation timeline: a new
    keypress schedules its action to start at ``max(current_t, end of
    previous action)``. At most one action is returned at a time; calls
    made before any key is pressed return ``None``.

    Attributes:
        actions: Sequential list of synthesized actions so far.
    """

    def __init__(self) -> None:
        """Create an empty controller with no pending actions."""
        self.actions: list[Action] = []

    def handle_event(self, event: pygame.event.Event, current_t: float) -> None:
        """Consume a pygame event; if it maps to an action, queue it.

        Non-``KEYDOWN`` events (or unmapped keys) are ignored. Scheduled
        actions never overlap: a new action always starts at
        ``max(current_t, last_end)``.

        Args:
            event: A pygame event from the event pump.
            current_t: Current game time in seconds.
        """
        if event.type != pygame.KEYDOWN:
            return
        action_type = _KEY_ACTION_MAP.get(event.key)
        if action_type is None:
            return
        dur = ACTION_DURATIONS[action_type]
        last_end = (
            self.actions[-1].start_s + self.actions[-1].dur_s if self.actions else 0.0
        )
        start_s = max(current_t, last_end)
        self.actions.append(
            Action(
                type=action_type,
                start_s=start_s,
                dur_s=dur,
                event=_synthetic_event(action_type),
            )
        )

    def current_action(self, t_seconds: float) -> Action | None:
        """Return the action active at ``t_seconds``, or ``None``.

        Args:
            t_seconds: Current game time in seconds.

        Returns:
            The :class:`Action` whose ``[start_s, start_s + dur_s)``
            window contains ``t_seconds``, or ``None`` if none.
        """
        for a in self.actions:
            if a.start_s <= t_seconds < a.start_s + a.dur_s:
                return a
        return None

    def next_action(self, t_seconds: float) -> Action | None:
        """Protocol-compatible alias for :meth:`current_action`.

        Args:
            t_seconds: Current game time in seconds.

        Returns:
            The currently-active :class:`Action`, or ``None``.
        """
        return self.current_action(t_seconds)
