"""Pokemon-style battle card drawn at the bottom of the scene."""

from __future__ import annotations

import pygame

from baby_game.config import NATIVE_H, NATIVE_W, PAL
from baby_game.scene.background import draw_rect

CARD_HEIGHT: int = 30
"""Height of the card panel in pixels."""

CARD_Y: int = NATIVE_H - 34
"""Top y coordinate of the card panel."""


def draw_card(
    surface: pygame.Surface,
    *,
    font: pygame.font.Font,
    title_text: str | None = None,
    title_color: tuple[int, int, int] = PAL["text_yellow"],
    popup_text: str | None = None,
    popup_color: tuple[int, int, int] = PAL["text_white"],
    effect_text: str | None = None,
    effect_color: tuple[int, int, int] = PAL["text_green"],
) -> None:
    """Draw the bottom battle card with optional title / popup / effect text.

    Mirrors the battle-card block at the bottom of ``render_frame`` in
    the source script. ``effect_text`` takes precedence over
    ``popup_text`` on the second line.

    Args:
        surface: Target surface (must be at least ``NATIVE_W`` wide and
            ``NATIVE_H`` tall).
        font: Pygame font used for text rendering (size 8 per source).
        title_text: First-line text, typically describing the action.
        title_color: RGB color for ``title_text``.
        popup_text: Second-line popup text (e.g., "WAAAH!"). Ignored if
            ``effect_text`` is provided.
        popup_color: RGB color for ``popup_text``.
        effect_text: Second-line effect text (e.g., "+120ml!"). If set,
            takes precedence over ``popup_text``.
        effect_color: RGB color for ``effect_text``.
    """
    # Panel background + borders.
    draw_rect(surface, 4, CARD_Y, NATIVE_W - 8, CARD_HEIGHT, PAL["ui_bg"])
    pygame.draw.rect(
        surface,
        PAL["ui_border"],
        pygame.Rect(4, CARD_Y, NATIVE_W - 9, CARD_HEIGHT - 1),
        1,
    )
    pygame.draw.rect(
        surface,
        PAL["black"],
        pygame.Rect(6, CARD_Y + 2, NATIVE_W - 13, CARD_HEIGHT - 5),
        1,
    )

    if title_text:
        glyph = font.render(title_text, False, title_color)
        surface.blit(glyph, (10, CARD_Y + 5))
    if effect_text:
        glyph = font.render(effect_text, False, effect_color)
        surface.blit(glyph, (10, CARD_Y + 17))
    elif popup_text:
        glyph = font.render(popup_text, False, popup_color)
        surface.blit(glyph, (10, CARD_Y + 17))
