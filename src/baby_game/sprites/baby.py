"""Baby sprite pixel grids, surface factory, and FSM.

Phase 2 shipped the pixel-grid data and a ``make_baby_surface`` helper.
Phase 3 extends this module with the :class:`BabyState` enum and the
:class:`Baby` :class:`pygame.sprite.Sprite` subclass driven by the
current :class:`baby_game.data.schedule.Action`.
"""

from __future__ import annotations

import math
from enum import Enum
from typing import Literal

import pygame

from baby_game.config import PAL
from baby_game.data.schedule import Action
from baby_game.sprites.base import PixelSprite

BABY_IDLE: list[str] = [
    "........................",
    "........................",
    "........HHHHHHHH........",
    ".......HHHHHHHHHH.......",
    "......HHsssssssHH.......",
    "......Hssssssssss.......",
    ".....Hsssssssssss.......",
    ".....ssssKssKssss.......",
    ".....ssssKssKssss.......",
    ".....ssssssssssss.......",
    ".....sCssssssssCs.......",
    ".....ssssmmmmssss.......",
    "......ssssssssss........",
    ".......OOOOOOOO.........",
    "......OOOOOOOOOO........",
    ".....OOoooOOooOOO.......",
    ".....OOoooOOooOOO.......",
    ".....OOOOOOOOOOOO.......",
    ".....OOOOOOOOOOOO.......",
    "......OO......OO........",
    "......OO......OO........",
    ".....ssss....ssss.......",
    "........................",
    "........................",
]
"""Idle pose: standing with arms at sides."""

BABY_CRY: list[str] = [
    "........................",
    "........................",
    "........HHHHHHHH........",
    ".......HHHHHHHHHH.......",
    "......HHsssssssHH.......",
    "......Hssssssssss.......",
    ".....Hsssssssssss.......",
    ".....sssXXssXXsss.......",
    ".....ssXKXssXKXss.......",
    ".....ssssssssssss.......",
    ".....sRTsssssssRs.......",
    ".....sRRsssssssRs.......",
    "......sssWWWWsss........",
    ".......sWWWWWWss........",
    "......sWWWWWWWWs........",
    ".....OOWWWWWWWWOO.......",
    ".....OOoooOOooOOO.......",
    ".....OOOOOOOOOOOO.......",
    ".....OOOOOOOOOOOO.......",
    "......OO......OO........",
    "......OO......OO........",
    ".....ssss....ssss.......",
    "........................",
    "........................",
]
"""Crying pose: squeezed eyes, tear, open mouth, red cheeks."""

BABY_SLEEP: list[str] = [
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "......HHHHHHH...........",
    ".....HHsssssHH..........",
    "....HssssssssH..........",
    "...Hsss~~~~ssss.........",
    "...sssssssssss..........",
    "....Csssssmsssss........",
    ".....ssssssssss.........",
    "....OOOOOOOOOOOO........",
    "...OOooOOOOooOOO........",
    "...OOooOOOOooOOO........",
    "....OOOOOOOOOOO.........",
    ".....OOOOOOOO...........",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
]
"""Sleeping pose: lying curled up with closed eyes."""

BABY_PAL: dict[str, tuple[int, int, int]] = {
    "H": PAL["hair"],
    "s": PAL["skin"],
    "K": PAL["black"],
    "X": PAL["skin_dark"],
    "C": PAL["cheek"],
    "R": PAL["cheek_dark"],
    "T": PAL["tear"],
    "m": (180, 80, 90),
    "W": (100, 40, 50),
    "O": PAL["onesie"],
    "o": PAL["onesie_dark"],
    "~": PAL["hair"],
}
"""Baby sprite palette mapping characters to RGB colors."""


BabyPose = Literal["idle", "cry", "sleep"]


_POSE_GRIDS: dict[str, list[str]] = {
    "idle": BABY_IDLE,
    "cry": BABY_CRY,
    "sleep": BABY_SLEEP,
}


def make_baby_surface(pose: BabyPose, scale: int = 1) -> pygame.Surface:
    """Build a ``pygame.Surface`` for the given baby pose.

    Args:
        pose: One of ``"idle"``, ``"cry"``, or ``"sleep"``.
        scale: Integer nearest-neighbor scale factor. Defaults to 1.

    Returns:
        A ``pygame.Surface`` with per-pixel alpha containing the pose.

    Raises:
        KeyError: If ``pose`` is not a known pose name.
    """
    grid = _POSE_GRIDS[pose]
    return PixelSprite(grid, BABY_PAL, scale=scale).surface


class BabyState(Enum):
    """High-level finite-state machine labels for the baby."""

    IDLE = "idle"
    CRYING = "crying"
    SLEEPING = "sleeping"
    FEEDING = "feeding"
    HIDDEN = "hidden"


# Baby pixel-position anchor on the scene surface (mirrors render_frame).
BABY_X: int = 100
"""Default baby x position on the native scene surface."""

BABY_Y: int = 94
"""Default baby y position on the native scene surface."""


class Baby(pygame.sprite.Sprite):
    """Baby sprite with a finite-state machine driven by actions.

    The :class:`Baby` pre-builds one :class:`pygame.Surface` per pose in
    ``__init__`` and swaps ``self.image`` between them during
    :meth:`update` according to the currently-active
    :class:`baby_game.data.schedule.Action`. The per-action phase logic
    (e.g., sleep 0-0.15 lie-down, 0.15-0.85 sleeping, 0.85-1 wake-cry)
    is ported directly from ``render_frame`` in the source script.

    Attributes:
        state: Current :class:`BabyState`.
        visible: ``False`` when hidden inside the bassinet.
        image: Current :class:`pygame.Surface` (the active pose).
        rect: Pygame rect positioned at ``(BABY_X, BABY_Y)``.
    """

    def __init__(self, x: int = BABY_X, y: int = BABY_Y) -> None:
        """Initialize the baby sprite and cache pose surfaces.

        Args:
            x: Baby x position on the native scene surface.
            y: Baby y position on the native scene surface.
        """
        super().__init__()
        self._poses: dict[str, pygame.Surface] = {
            "idle": make_baby_surface("idle"),
            "cry": make_baby_surface("cry"),
            "sleep": make_baby_surface("sleep"),
        }
        self._base_x: int = x
        self._base_y: int = y
        self.state: BabyState = BabyState.IDLE
        self.visible: bool = True
        self.image: pygame.Surface = self._poses["idle"]
        self.rect: pygame.Rect = self.image.get_rect(topleft=(x, y))
        self._t: float = 0.0
        self._current_pose: str = "idle"

    def update(
        self,
        dt: float,
        action: Action | None = None,
        progress: float = 0.0,
    ) -> None:
        """Advance the baby's state based on ``action`` and ``progress``.

        Mirrors the per-action branches in ``render_frame``:

        - ``sleep``: lie-down (0-0.15) → sleep (0.15-0.85) → wake-cry (0.85-1).
        - ``feed``: cry (0-0.3) → drink bottle (0.3-1).
        - ``diaper_*``: baby stays idle (monster handled by the Scene).
        - ``growth``: idle.
        - ``None``: idle.

        Args:
            dt: Frame delta in seconds (accumulated for bob/shake phases).
            action: Currently-active :class:`Action`, or ``None`` for idle.
            progress: Action progress in ``[0, 1]``. Ignored if
                ``action`` is ``None``.
        """
        self._t += dt
        if action is None:
            self._set_pose("idle")
            self.state = BabyState.IDLE
            self.visible = True
        else:
            atype = action.type
            p = progress
            if atype == "sleep":
                # Hidden in bassinet for the first 85% of the sleep, then
                # a visible wake-cry for the final 15%.
                if p < 0.85:
                    self.state = BabyState.SLEEPING
                    self.visible = False
                    # Pose doesn't matter while hidden, but keep one set.
                    self._set_pose("sleep")
                else:
                    self.state = BabyState.CRYING
                    self.visible = True
                    self._set_pose("cry")
            elif atype == "feed":
                self.visible = True
                if p < 0.3:
                    self.state = BabyState.CRYING
                    self._set_pose("cry")
                else:
                    self.state = BabyState.FEEDING
                    self._set_pose("idle")
            else:
                # diaper_pee, diaper_poo, growth, idle: baby visible + idle.
                self.state = BabyState.IDLE
                self.visible = True
                self._set_pose("idle")

        # Per-frame position bob/shake, matching render_frame.
        x, y = self._base_x, self._base_y
        if self._current_pose == "idle":
            y += int(math.sin(self._t * 4))
        elif self._current_pose == "cry" and (self._t % 0.2) < 0.15:
            # Shake left-right, burst at beginning of every 0.2-second cycle.
            x += int(math.sin(self._t * 20))
        self.rect.topleft = (x, y)

    def _set_pose(self, pose: str) -> None:
        """Swap ``self.image`` to the pre-built surface for ``pose``.

        Args:
            pose: One of ``"idle"``, ``"cry"``, ``"sleep"``.
        """
        if pose != self._current_pose:
            self._current_pose = pose
            self.image = self._poses[pose]
