"""Top HUD overlay: day/date, weight, feeds/ml, sleep, diapers, time-of-day.

Mirrors the HUD drawing block at the bottom of ``render_frame`` in the
original script.
"""

from __future__ import annotations

from datetime import date, datetime

import pygame

from baby_game.config import NATIVE_W, PAL
from baby_game.scene.background import HUD_HEIGHT, draw_rect

_FONT_PATH: str = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def load_fonts() -> tuple[pygame.font.Font, pygame.font.Font]:
    """Load HUD fonts (size 10 and 8), falling back to pygame's default.

    If the DejaVu TTF is missing (e.g., outside the devcontainer), the
    loader falls back to ``pygame.font.Font(None, size)``.

    Returns:
        Tuple of ``(font_10, font_8)``.
    """
    if not pygame.font.get_init():
        pygame.font.init()
    try:
        big = pygame.font.Font(_FONT_PATH, 10)
        small = pygame.font.Font(_FONT_PATH, 8)
    except FileNotFoundError:
        big = pygame.font.Font(None, 10)
        small = pygame.font.Font(None, 8)
    return big, small


def _blit_text(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    pos: tuple[int, int],
    color: tuple[int, int, int],
) -> None:
    """Render ``text`` with ``font`` (no anti-aliasing) onto ``surface``.

    Args:
        surface: Target surface.
        font: Pygame font to render with.
        text: String to render.
        pos: Top-left pixel position.
        color: RGB color of the text.
    """
    glyph = font.render(text, False, color)
    surface.blit(glyph, pos)


def draw_hud(
    surface: pygame.Surface,
    *,
    current_dt: datetime,
    total_ml: int,
    sleep_min: int,
    diapers: int,
    feeds: int,
    gain_g: int | None,
    strings: dict[str, str],
    anonymous: bool,
    dates: list[date],
    font_small: pygame.font.Font,
) -> None:
    """Draw the top HUD bar onto ``surface``.

    Args:
        surface: Target surface (must be at least ``NATIVE_W`` wide).
        current_dt: Current scene datetime (drives day label and clock).
        total_ml: Running total milliliters fed.
        sleep_min: Running total sleep minutes.
        diapers: Running diaper count.
        feeds: Running feed count.
        gain_g: Weight gain in grams vs birth (``None`` hides the row).
        strings: Localized strings dict (``i18n.STRINGS[lang]``).
        anonymous: If ``True``, show ``DAY N`` instead of a date.
        dates: Sorted unique event dates (used for ``DAY N`` counter).
        font_small: Font for all HUD text (size 8 per source).
    """
    # Background bar + border.
    draw_rect(surface, 0, 0, NATIVE_W, HUD_HEIGHT, PAL["ui_bg"])
    draw_rect(surface, 0, HUD_HEIGHT - 1, NATIVE_W, 1, PAL["ui_border"])

    # Day label
    if anonymous:
        days_in = (current_dt.date() - dates[0]).days + 1 if dates else 1
        day_label = f"{strings['day']} {days_in}"
    else:
        day_label = current_dt.strftime("%b %d").upper()
    _blit_text(surface, font_small, day_label, (4, 2), PAL["text_yellow"])

    # Weight gain
    if gain_g is not None:
        sign = "+" if gain_g >= 0 else ""
        wcolor = PAL["text_green"] if gain_g >= 0 else PAL["text_red"]
        _blit_text(surface, font_small, f"{sign}{gain_g}g", (4, 12), wcolor)

    # Feed count + total ml
    _blit_text(
        surface,
        font_small,
        f"{strings['feeds']} {feeds}",
        (58, 2),
        PAL["text_blue"],
    )
    _blit_text(surface, font_small, f"{total_ml}ml", (58, 12), PAL["text_blue"])

    # Sleep hours + diapers
    sleep_h = sleep_min / 60.0
    _blit_text(
        surface,
        font_small,
        f"{strings['sleep']} {sleep_h:.0f}{strings['hours']}",
        (125, 2),
        PAL["text_purple"],
    )
    _blit_text(
        surface,
        font_small,
        f"\u2716 {diapers}",
        (125, 12),
        PAL["text_yellow"],
    )

    # Time of day (top-right)
    hour = current_dt.hour + current_dt.minute / 60.0
    time_str = f"{int(hour):02d}:{int((hour % 1) * 60):02d}"
    _blit_text(surface, font_small, time_str, (200, 2), PAL["text_white"])
