"""Scripted CSV-driven controller.

Walks a pre-built list of :class:`Action` instances and returns the
currently-active action for the current animation time.
"""

from __future__ import annotations

from baby_game.data.schedule import Action


class ScriptedController:
    """Deterministic CSV-driven controller.

    Holds a sorted list of :class:`Action` instances (by ``start_s``) and
    returns the one whose ``[start_s, start_s + dur_s)`` window contains
    the query time.

    Attributes:
        actions: The immutable list of scheduled actions.
    """

    def __init__(self, actions: list[Action]) -> None:
        """Initialize the controller.

        Args:
            actions: Chronologically sorted list of actions to replay.
        """
        self.actions: list[Action] = list(actions)
        self._index: int = 0

    def current_action(self, t_seconds: float) -> Action | None:
        """Return the action currently active at ``t_seconds``.

        The internal index is advanced past any actions whose end time
        is less than or equal to ``t_seconds``, so subsequent calls are
        amortized O(1) when queried in monotonically increasing order.

        Args:
            t_seconds: Animation-time in seconds.

        Returns:
            The :class:`Action` whose window contains ``t_seconds``, or
            ``None`` if no action is active.
        """
        # Advance past expired actions (relies on monotonic t_seconds
        # for amortized O(1); out-of-order queries still work but may
        # return None until the index catches up).
        while (
            self._index < len(self.actions)
            and self.actions[self._index].start_s + self.actions[self._index].dur_s
            <= t_seconds
        ):
            self._index += 1

        if self._index >= len(self.actions):
            return None

        a = self.actions[self._index]
        if a.start_s <= t_seconds < a.start_s + a.dur_s:
            return a
        return None

    def next_action(self, t_seconds: float) -> Action | None:
        """Protocol-compatible alias for :meth:`current_action`.

        Args:
            t_seconds: Animation-time in seconds.

        Returns:
            The currently-active :class:`Action`, or ``None``.
        """
        return self.current_action(t_seconds)
