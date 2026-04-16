"""Ambient lighting post-processing.

Darkens the scene region of a surface and layers a warm radial glow to
simulate time-of-day lighting. Uses ``pygame.surfarray.pixels3d`` to
perform the same numpy math as the source ``apply_ambient``.
"""

from __future__ import annotations

from typing import TypedDict

import numpy as np
import pygame

from baby_game.scene.background import HUD_HEIGHT


class AmbientInfo(TypedDict):
    """Ambient lighting description for a given hour.

    Attributes:
        mult: RGB multiplier applied to the scene.
        glow: Intensity of the warm glow in ``[0, 1]``.
        glow_color: RGB tint of the warm glow.
    """

    mult: tuple[float, float, float]
    glow: float
    glow_color: tuple[int, int, int]


def _lerp_f(v1: float, v2: float, t: float) -> float:
    """Linearly interpolate two scalars and clamp ``t`` to ``[0, 1]``.

    Args:
        v1: First value.
        v2: Second value.
        t: Weight (clamped).

    Returns:
        Interpolated scalar.
    """
    t = max(0.0, min(1.0, t))
    return v1 + (v2 - v1) * t


def _lerp_c_f(
    c1: tuple[float, float, float],
    c2: tuple[float, float, float],
    t: float,
) -> tuple[float, float, float]:
    """Linearly interpolate two RGB triples (float, no rounding).

    Args:
        c1: First RGB float triple.
        c2: Second RGB float triple.
        t: Weight (clamped).

    Returns:
        Interpolated float RGB triple.
    """
    t = max(0.0, min(1.0, t))
    return (
        c1[0] + (c2[0] - c1[0]) * t,
        c1[1] + (c2[1] - c1[1]) * t,
        c1[2] + (c2[2] - c1[2]) * t,
    )


def ambient_for_time(hour: float) -> AmbientInfo:
    """Return ambient lighting parameters for ``hour``.

    Args:
        hour: Hour-of-day as a float.

    Returns:
        :class:`AmbientInfo` with RGB multiplier, glow intensity and color.
    """
    if 8 <= hour < 17:
        return AmbientInfo(mult=(1.0, 1.0, 1.0), glow=0.0, glow_color=(0, 0, 0))
    elif hour < 6 or hour >= 21:
        return AmbientInfo(
            mult=(0.60, 0.52, 0.52),
            glow=0.4,
            glow_color=(255, 180, 90),
        )
    elif hour < 8:
        t = (hour - 6) / 2.0
        return AmbientInfo(
            mult=_lerp_c_f((0.70, 0.60, 0.62), (1.0, 1.0, 1.0), t),
            glow=_lerp_f(0.25, 0.0, t),
            glow_color=(255, 180, 120),
        )
    else:
        t = (hour - 17) / 4.0
        return AmbientInfo(
            mult=_lerp_c_f((1.0, 1.0, 1.0), (0.60, 0.52, 0.52), t),
            glow=_lerp_f(0.0, 0.35, t),
            glow_color=(255, 160, 90),
        )


def apply_ambient(surface: pygame.Surface, hour: float) -> None:
    """Apply ambient lighting tint to the scene region of ``surface``.

    Modifies ``surface`` in place. Only pixels below the HUD (``y >=
    HUD_HEIGHT``) are affected, matching the source behavior.

    Args:
        surface: Target surface to modify.
        hour: Hour-of-day used to derive the tint.
    """
    tint = ambient_for_time(hour)

    # pygame.surfarray returns a (width, height, 3) view, transposed
    # relative to numpy's typical (height, width, 3). Operate on that
    # layout directly and keep the math equivalent.
    pixels = pygame.surfarray.pixels3d(surface)
    try:
        w, h, _ = pixels.shape
        scene_h = h - HUD_HEIGHT
        if scene_h <= 0:
            return

        scene = pixels[:, HUD_HEIGHT:, :].astype(np.float32)

        mr, mg, mb = tint["mult"]
        scene[..., 0] *= mr
        scene[..., 1] *= mg
        scene[..., 2] *= mb

        glow = tint["glow"]
        if glow > 0:
            gr, gg, gb = tint["glow_color"]
            # xx indexes along width (axis 0), yy indexes along height
            # (axis 1) for this (w, scene_h) layout.
            xx, yy = np.meshgrid(np.arange(w), np.arange(scene_h), indexing="ij")
            cx, cy = w * 0.45, scene_h * 0.2
            dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
            mask = np.clip(1.0 - dist / (max(w, scene_h) * 0.95), 0.0, 1.0)
            mask = mask**1.4
            scene[..., 0] += gr * glow * mask * 0.7
            scene[..., 1] += gg * glow * mask * 0.7
            scene[..., 2] += gb * glow * mask * 0.7

        scene = np.clip(scene, 0, 255)
        pixels[:, HUD_HEIGHT:, :] = scene.astype(np.uint8)
    finally:
        # Releasing the locked surface by deleting the pixels view.
        del pixels
