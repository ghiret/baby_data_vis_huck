"""Pokemon-style "monster" sprites for diaper events.

Provides the pee-splash and poo-monster grids and Surface factories.
"""

from __future__ import annotations

import pygame

from baby_game.config import PAL
from baby_game.sprites.base import PixelSprite

POO_SPRITE: list[str] = [
    ".........S..S...........",
    "........S.SS.S..........",
    ".......S...S.SS.........",
    ".....sssssssssss........",
    "....sLLLLsssssLLLs......",
    "...sLLbbbLLLLLbbbLs.....",
    "..sbbbbWWbbbbWWbbbbs....",
    ".sbbbbWKWbbbWKWbbbbbs...",
    "sbbbbbWWWbbbWWWbbbbbbs..",
    "sbbbbbbbbMMMMMbbbbbbbs..",
    ".sbbbbbMMMMMMMMMbbbbs...",
    "..sbbbbbMMMMMMMbbbbs....",
    "...sbbbbbbbbbbbbbbs.....",
    "....sbbbbbbbbbbbbs......",
    ".....sbbbbbbbbbbs.......",
    "......sbbbbbbbbs........",
    ".......ssssssss.........",
    "........................",
    "........................",
    "........................",
]
"""Poo monster pixel grid."""

POO_PAL: dict[str, tuple[int, int, int]] = {
    "S": PAL["poo_steam"],
    "s": PAL["poo_light"],
    "L": (150, 100, 60),
    "b": PAL["poo_brown"],
    "W": PAL["white"],
    "K": PAL["black"],
    "M": (50, 25, 15),
}
"""Poo monster palette."""

PEE_SPRITE: list[str] = [
    "........................",
    "........YYY.............",
    ".......YYYYY............",
    "......YYyyYYY...........",
    ".....YYyyyYYYy..........",
    "....YyyyyyYYYYy.........",
    "....YyyWWyyYYYy.........",
    "...YyyWKWyyYYYyy........",
    "...YyyyWyyyYYYyy........",
    "...YyyyyyyyYYYyy........",
    "...YyyMMMyyyYYyy........",
    "....YyMMMMMyyYyy........",
    "....YyyyyyyyyYyy........",
    ".....YyyyyyyyyYy........",
    "......YYyyyyyyy.........",
    ".......YYYYYYYY.........",
    "........YYYYYy..........",
    "........................",
    "........................",
    "........................",
]
"""Pee monster pixel grid."""

PEE_PAL: dict[str, tuple[int, int, int]] = {
    "Y": PAL["pee_dark"],
    "y": PAL["pee_yellow"],
    "W": PAL["white"],
    "K": PAL["black"],
    "M": (130, 80, 20),
}
"""Pee monster palette."""


def make_poo_surface(scale: int = 1) -> pygame.Surface:
    """Build a ``pygame.Surface`` for the poo monster.

    Args:
        scale: Integer nearest-neighbor scale factor. Defaults to 1.

    Returns:
        A ``pygame.Surface`` with per-pixel alpha containing the poo monster.
    """
    return PixelSprite(POO_SPRITE, POO_PAL, scale=scale).surface


def make_pee_surface(scale: int = 1) -> pygame.Surface:
    """Build a ``pygame.Surface`` for the pee monster.

    Args:
        scale: Integer nearest-neighbor scale factor. Defaults to 1.

    Returns:
        A ``pygame.Surface`` with per-pixel alpha containing the pee monster.
    """
    return PixelSprite(PEE_SPRITE, PEE_PAL, scale=scale).surface
