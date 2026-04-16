"""Sky color model and window renderer (parameterized by hour-of-day).

Exports :func:`sky_for_time` returning the same dict shape as the source
script, :func:`draw_window` that paints the window directly onto a
surface at ``(x, y)``, and :func:`make_window_surface` which returns a
free-standing per-pixel-alpha window surface.
"""

from __future__ import annotations

from typing import TypedDict

import pygame

from baby_game.config import PAL
from baby_game.scene.background import draw_rect


class SkyInfo(TypedDict):
    """Description of the sky at a given hour.

    Attributes:
        top: Top-of-sky RGB color (used at the top of the gradient).
        bot: Bottom-of-sky RGB color.
        moon: Whether to render the moon.
        stars: Whether to render stars.
        sun: Whether to render the sun.
        clouds: Whether to render clouds.
    """

    top: tuple[int, int, int]
    bot: tuple[int, int, int]
    moon: bool
    stars: bool
    sun: bool
    clouds: bool


def _lerp_c(
    c1: tuple[int, int, int],
    c2: tuple[int, int, int],
    t: float,
) -> tuple[int, int, int]:
    """Linearly interpolate between two RGB colors and round to int.

    Args:
        c1: First RGB tuple.
        c2: Second RGB tuple.
        t: Interpolation weight in ``[0, 1]`` (clamped).

    Returns:
        Interpolated integer RGB tuple.
    """
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def sky_for_time(hour: float) -> SkyInfo:
    """Return sky description for ``hour`` in the 24-hour range.

    Args:
        hour: Hour-of-day as a float (``13.5`` = 13:30).

    Returns:
        A :class:`SkyInfo` dict with gradient endpoints and flags for
        moon/stars/sun/clouds.
    """
    if hour < 5 or hour >= 21:
        return SkyInfo(
            top=(25, 30, 70),
            bot=(55, 55, 100),
            moon=True,
            stars=True,
            sun=False,
            clouds=False,
        )
    elif hour < 7:
        t = (hour - 5) / 2.0
        return SkyInfo(
            top=_lerp_c((25, 30, 70), (255, 170, 140), t),
            bot=_lerp_c((55, 55, 100), (255, 220, 170), t),
            moon=t < 0.5,
            stars=t < 0.3,
            sun=t > 0.5,
            clouds=False,
        )
    elif hour < 10:
        t = (hour - 7) / 3.0
        return SkyInfo(
            top=_lerp_c((255, 170, 140), (135, 195, 235), t),
            bot=_lerp_c((255, 220, 170), (190, 225, 245), t),
            moon=False,
            stars=False,
            sun=True,
            clouds=True,
        )
    elif hour < 16:
        return SkyInfo(
            top=(135, 195, 235),
            bot=(190, 225, 245),
            moon=False,
            stars=False,
            sun=True,
            clouds=True,
        )
    elif hour < 19:
        t = (hour - 16) / 3.0
        return SkyInfo(
            top=_lerp_c((135, 195, 235), (255, 140, 110), t),
            bot=_lerp_c((190, 225, 245), (255, 200, 140), t),
            moon=False,
            stars=False,
            sun=t < 0.7,
            clouds=t < 0.5,
        )
    else:
        t = (hour - 19) / 2.0
        return SkyInfo(
            top=_lerp_c((255, 140, 110), (25, 30, 70), t),
            bot=_lerp_c((255, 200, 140), (55, 55, 100), t),
            moon=t > 0.5,
            stars=t > 0.6,
            sun=False,
            clouds=False,
        )


def draw_window(surface: pygame.Surface, x: int, y: int, hour: float) -> None:
    """Draw the nursery window at ``(x, y)`` showing the sky at ``hour``.

    Args:
        surface: Target surface to draw into.
        x: Left pixel coordinate of the window frame.
        y: Top pixel coordinate of the window frame.
        hour: Hour-of-day used to pick sky colors and celestial bodies.
    """
    w, h = 48, 36
    draw_rect(surface, x, y, w, h, PAL["white"])
    draw_rect(surface, x + 1, y + 1, w - 2, h - 2, PAL["offwhite"])
    sky = sky_for_time(hour)
    sky_x, sky_y = x + 3, y + 3
    sky_w, sky_h = w - 6, h - 6
    for row in range(sky_h):
        t = row / sky_h
        color = _lerp_c(sky["top"], sky["bot"], t)
        draw_rect(surface, sky_x, sky_y + row, sky_w, 1, color)
    if sky["moon"]:
        mx, my = sky_x + sky_w - 14, sky_y + 5
        pygame.draw.ellipse(surface, (255, 245, 200), pygame.Rect(mx, my, 11, 11))
        pygame.draw.ellipse(surface, (255, 250, 220), pygame.Rect(mx + 2, my + 1, 7, 7))
    if sky["stars"]:
        star_color = (255, 240, 170)
        for sx, sy in [
            (sky_x + 5, sky_y + 4),
            (sky_x + 11, sky_y + 11),
            (sky_x + 20, sky_y + 6),
            (sky_x + 7, sky_y + 19),
            (sky_x + 27, sky_y + 21),
            (sky_x + 15, sky_y + 25),
        ]:
            surface.set_at((sx, sy), star_color)
            surface.set_at((sx + 1, sy), star_color)
            surface.set_at((sx, sy + 1), star_color)
    if sky["sun"]:
        sxp, syp = sky_x + sky_w - 13, sky_y + 4
        pygame.draw.ellipse(
            surface, (255, 240, 180), pygame.Rect(sxp - 2, syp - 2, 15, 15)
        )
        pygame.draw.ellipse(surface, (255, 220, 100), pygame.Rect(sxp, syp, 11, 11))
        pygame.draw.ellipse(
            surface, (255, 250, 200), pygame.Rect(sxp + 2, syp + 1, 7, 7)
        )
    if sky["clouds"]:
        cloud_color = (245, 245, 250)
        for cx, cy in [(sky_x + 4, sky_y + 18), (sky_x + 20, sky_y + 12)]:
            pygame.draw.ellipse(surface, cloud_color, pygame.Rect(cx, cy, 11, 6))
            pygame.draw.ellipse(
                surface, cloud_color, pygame.Rect(cx + 5, cy - 2, 10, 7)
            )
    pygame.draw.line(
        surface,
        PAL["white"],
        (x + w // 2, y + 2),
        (x + w // 2, y + h - 3),
    )
    pygame.draw.line(
        surface,
        PAL["white"],
        (x + 2, y + h // 2),
        (x + w - 3, y + h // 2),
    )


def make_window_surface(hour: float) -> pygame.Surface:
    """Return a standalone window ``pygame.Surface`` (48x36 px).

    Args:
        hour: Hour-of-day used to pick sky colors and celestial bodies.

    Returns:
        A ``pygame.Surface`` containing just the window artwork.
    """
    surface = pygame.Surface((48, 36))
    draw_window(surface, 0, 0, hour)
    return surface


def build_sky_surface(hour: float, width: int, height: int) -> pygame.Surface:
    """Build a plain sky gradient surface (no window frame, sun, etc.).

    Args:
        hour: Hour-of-day used to pick sky colors.
        width: Surface width in pixels.
        height: Surface height in pixels.

    Returns:
        A ``pygame.Surface`` with a vertical sky gradient filling it.
    """
    surface = pygame.Surface((width, height))
    sky = sky_for_time(hour)
    for row in range(height):
        t = row / max(height, 1)
        color = _lerp_c(sky["top"], sky["bot"], t)
        draw_rect(surface, 0, row, width, 1, color)
    return surface
