"""Tuning constants and color palette for the baby-game renderer.

All magic numbers that govern the scene geometry, animation timing, output
resolution, and color palette live here. Ported verbatim from the original
``make_animation.py`` CONFIG / PALETTE blocks.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Output geometry and timing
# ---------------------------------------------------------------------------

NATIVE_W: int = 240
"""Native render width in pixels before upscaling."""

NATIVE_H: int = 160
"""Native render height in pixels before upscaling."""

SCALE: int = 4
"""Nearest-neighbor scale factor applied to the final video output."""

FPS: int = 30
"""Target frame rate for video output."""

DURATION_SEC: int = 600
"""Default animation duration in seconds (10 minutes)."""

TOTAL_FRAMES: int = FPS * DURATION_SEC
"""Total number of frames in a default render."""

REVEAL_FRACTION: float = 0.95
"""Fraction of the duration during which events are revealed (last 5% holds)."""


# ---------------------------------------------------------------------------
# Per-action on-screen durations (seconds)
# ---------------------------------------------------------------------------

ACTION_DURATIONS: dict[str, float] = {
    "sleep": 2.2,
    "feed": 2.0,
    "diaper_pee": 1.6,
    "diaper_poo": 1.8,
    "growth": 1.5,
    "idle": 0.4,
}
"""Seconds spent on each action type in the animation timeline."""


# ---------------------------------------------------------------------------
# Color palette (RGB tuples)
# ---------------------------------------------------------------------------

PAL: dict[str, tuple[int, int, int]] = {
    "wall": (253, 240, 185),
    "wall_shade": (240, 220, 155),
    "wall_trim": (220, 195, 125),
    "floor": (200, 170, 130),
    "floor_dark": (160, 130, 95),
    "floor_line": (140, 110, 80),
    "grey_lt": (195, 200, 210),
    "grey": (155, 160, 175),
    "grey_md": (120, 125, 140),
    "grey_dk": (85, 90, 105),
    "grey_leg": (165, 170, 180),
    "mesh": (230, 233, 240),
    "white": (250, 248, 243),
    "offwhite": (225, 220, 210),
    "shadow": (195, 188, 175),
    "skin": (255, 215, 180),
    "skin_dark": (220, 170, 135),
    "hair": (90, 55, 35),
    "cheek": (255, 155, 160),
    "cheek_dark": (220, 100, 110),
    "onesie": (255, 190, 215),
    "onesie_dark": (215, 140, 175),
    "tear": (140, 200, 240),
    "bottle_milk": (248, 245, 230),
    "bottle_top": (255, 200, 210),
    "bottle_ring": (180, 180, 185),
    "bin_body": (230, 230, 235),
    "bin_lid": (200, 200, 210),
    "bin_shade": (150, 150, 160),
    "nappy_white": (252, 250, 245),
    "nappy_band": (180, 200, 240),
    "poo_brown": (110, 70, 40),
    "poo_light": (160, 105, 65),
    "poo_steam": (225, 220, 215),
    "pee_yellow": (250, 225, 110),
    "pee_light": (255, 245, 180),
    "pee_dark": (210, 180, 70),
    "ui_bg": (55, 45, 65),
    "ui_bg_lt": (75, 60, 85),
    "ui_border": (240, 230, 210),
    "text_yellow": (255, 225, 120),
    "text_white": (245, 240, 230),
    "text_green": (140, 225, 140),
    "text_blue": (130, 190, 235),
    "text_purple": (195, 165, 245),
    "text_pink": (255, 170, 200),
    "text_red": (255, 130, 130),
    "black": (20, 15, 25),
    "zzz": (180, 220, 255),
}
"""Named RGB color palette shared across sprites, scene, and HUD."""
