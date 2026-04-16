"""Baby sprite pixel grids and surface factory.

In Phase 2 only the visual data and a ``make_baby_surface`` helper live
here. The ``Baby`` :class:`pygame.sprite.Sprite` subclass with the
``BabyState`` finite-state machine is added in Phase 3 by extending this
same file.
"""

from __future__ import annotations

from typing import Literal

import pygame

from baby_game.config import PAL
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
