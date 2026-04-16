"""Controller protocol for driving the game.

Defines the :class:`Controller` protocol. The single canonical
:class:`Action` type is imported from :mod:`baby_game.data.schedule`;
controllers must never redefine it.
"""

from __future__ import annotations

from typing import Protocol

from baby_game.data.schedule import Action


class Controller(Protocol):
    """Protocol for objects that supply actions to the game loop.

    Implementations must return the currently-active :class:`Action` for
    the given animation time, or ``None`` if no action is active.
    """

    def next_action(self, t_seconds: float) -> Action | None:
        """Return the currently-active action at ``t_seconds``.

        Args:
            t_seconds: Animation-time elapsed since the start.

        Returns:
            The active :class:`Action`, or ``None`` if no action applies.
        """
        ...
