"""Wall and floor background renderer.

Provides the :func:`draw_rect` pygame primitive (mirroring the PIL helper
of the same name in the source script) and the :func:`draw_background`
routine that fills a surface with the nursery wall + wooden floor.
"""

from __future__ import annotations

import pygame

from baby_game.config import NATIVE_H, NATIVE_W, PAL

HUD_HEIGHT: int = 22
"""Height in pixels reserved for the top HUD bar."""

FLOOR_Y: int = 118
"""Y coordinate where the wooden floor begins."""


def draw_rect(
    surface: pygame.Surface,
    x: int,
    y: int,
    w: int,
    h: int,
    color: tuple[int, int, int] | tuple[int, int, int, int],
) -> None:
    """Fill a rectangle on ``surface`` with ``color``.

    Pygame equivalent of the PIL ``draw_rect`` helper in the original
    script. Uses ``Surface.fill`` with a ``pygame.Rect`` clip region.

    Args:
        surface: Target surface to draw into.
        x: Left pixel coordinate.
        y: Top pixel coordinate.
        w: Rectangle width in pixels.
        h: Rectangle height in pixels.
        color: RGB or RGBA tuple.
    """
    surface.fill(color, pygame.Rect(x, y, w, h))


def draw_background(surface: pygame.Surface) -> None:
    """Paint the nursery wall and wooden floor onto ``surface``.

    Expects ``surface`` to be at least ``NATIVE_W x NATIVE_H``. The HUD
    region (top 22 px) is left untouched; scene content starts at
    ``HUD_HEIGHT`` and extends to the bottom. Mirrors the base-scene
    drawing block in the source ``render_frame``.

    Args:
        surface: Target surface to draw into.
    """
    # Wall
    draw_rect(surface, 0, HUD_HEIGHT, NATIVE_W, FLOOR_Y - HUD_HEIGHT, PAL["wall"])
    draw_rect(surface, 0, HUD_HEIGHT, NATIVE_W, 3, PAL["wall_shade"])
    draw_rect(surface, 0, FLOOR_Y - 2, NATIVE_W, 1, PAL["wall_trim"])
    # Floor
    draw_floor(surface)


def draw_floor(surface: pygame.Surface) -> None:
    """Paint the wooden floor onto ``surface``.

    Args:
        surface: Target surface to draw into.
    """
    draw_rect(surface, 0, FLOOR_Y, NATIVE_W, NATIVE_H - FLOOR_Y, PAL["floor"])
    for fx in range(0, NATIVE_W, 16):
        pygame.draw.line(
            surface,
            PAL["floor_line"],
            (fx, FLOOR_Y),
            (fx, NATIVE_H - 1),
        )
    draw_rect(surface, 0, FLOOR_Y, NATIVE_W, 1, PAL["floor_dark"])
