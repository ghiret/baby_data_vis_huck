"""Scene props: bottle, nappy, bassinet, changing table, nappy bin.

The first two (bottle, nappy) are small PixelSprite grids. The latter
three are rendered directly into a scene surface by stamping rectangles
and single pixels, matching the original ``make_animation.py`` layout.
"""

from __future__ import annotations

import pygame

from baby_game.config import PAL
from baby_game.scene.background import draw_rect
from baby_game.sprites.baby import BABY_PAL, BABY_SLEEP
from baby_game.sprites.base import PixelSprite

# ---------------------------------------------------------------------------
# Pixel-grid props (bottle, nappy)
# ---------------------------------------------------------------------------

BOTTLE_SPRITE: list[str] = [
    "........",
    "..TTTT..",
    ".TTTTTT.",
    ".TBBBBT.",
    ".TRRRRT.",
    ".MMMMMM.",
    ".MMMMMM.",
    ".MMMMMM.",
    ".MMMMMM.",
    ".MMMMMM.",
    ".MMMMMM.",
    ".MMMMMM.",
    ".MMMMMM.",
    ".DDDDDD.",
    "..DDDD..",
    "........",
]
"""Baby bottle pixel grid."""

BOTTLE_PAL: dict[str, tuple[int, int, int]] = {
    "T": PAL["bottle_top"],
    "B": PAL["bottle_top"],
    "R": PAL["bottle_ring"],
    "M": PAL["bottle_milk"],
    "D": PAL["bottle_ring"],
}
"""Bottle palette."""

NAPPY_SPRITE: list[str] = [
    "..NNNNNNNN..",
    ".NNNNNNNNNN.",
    "NNNNBBBBBNNN",
    "NNNBBBBBBBBN",
    "NNNNBBBBBNNN",
    ".NNNNNNNNNN.",
    "..NNNNNNNN..",
]
"""Nappy (folded diaper) pixel grid."""

NAPPY_PAL: dict[str, tuple[int, int, int]] = {
    "N": PAL["nappy_white"],
    "B": PAL["nappy_band"],
}
"""Nappy palette."""


def make_bottle_surface(scale: int = 1) -> pygame.Surface:
    """Build a ``pygame.Surface`` for the baby bottle.

    Args:
        scale: Integer nearest-neighbor scale factor. Defaults to 1.

    Returns:
        A ``pygame.Surface`` with per-pixel alpha for the bottle.
    """
    return PixelSprite(BOTTLE_SPRITE, BOTTLE_PAL, scale=scale).surface


def make_nappy_surface(scale: int = 1) -> pygame.Surface:
    """Build a ``pygame.Surface`` for the nappy.

    Args:
        scale: Integer nearest-neighbor scale factor. Defaults to 1.

    Returns:
        A ``pygame.Surface`` with per-pixel alpha for the nappy.
    """
    return PixelSprite(NAPPY_SPRITE, NAPPY_PAL, scale=scale).surface


# ---------------------------------------------------------------------------
# Furniture drawn directly onto a scene Surface
# ---------------------------------------------------------------------------


class Bassinet:
    """Bassinet furniture renderer.

    Draws the bassinet (cradle) directly onto a target surface, optionally
    including a sleeping baby inside. Geometry mirrors
    ``draw_bassinet`` in the source script.
    """

    def draw(
        self,
        surface: pygame.Surface,
        x: int,
        y: int,
        baby_inside: bool = False,
    ) -> None:
        """Draw the bassinet onto ``surface`` at pixel ``(x, y)``.

        Args:
            surface: Target surface to draw into.
            x: Left pixel coordinate of the bassinet.
            y: Top pixel coordinate of the bassinet.
            baby_inside: If ``True``, blit a sleeping baby sprite inside.
        """
        draw_rect(surface, x, y, 70, 6, PAL["grey_md"])
        draw_rect(surface, x + 1, y + 1, 68, 4, PAL["grey"])
        panel_y = y + 6
        draw_rect(surface, x, panel_y, 70, 26, PAL["grey"])
        draw_rect(surface, x + 6, panel_y + 4, 58, 18, PAL["grey_lt"])
        for mx in range(x + 8, x + 64, 3):
            for my in range(panel_y + 6, panel_y + 20, 3):
                surface.set_at((mx, my), PAL["mesh"])
                surface.set_at((mx + 1, my), PAL["mesh"])
        draw_rect(surface, x, panel_y + 26, 70, 3, PAL["grey_md"])
        leg_top_y = panel_y + 29
        draw_rect(surface, x + 6, leg_top_y, 4, 12, PAL["grey_leg"])
        draw_rect(surface, x + 60, leg_top_y, 4, 12, PAL["grey_leg"])
        draw_rect(surface, x + 10, leg_top_y + 8, 50, 2, PAL["grey_md"])
        foot_y = leg_top_y + 12
        draw_rect(surface, x - 2, foot_y, 20, 3, PAL["grey_leg"])
        draw_rect(surface, x - 2, foot_y + 3, 20, 1, PAL["grey_dk"])
        draw_rect(surface, x - 2, foot_y + 4, 3, 2, PAL["grey_dk"])
        draw_rect(surface, x + 15, foot_y + 4, 3, 2, PAL["grey_dk"])
        draw_rect(surface, x + 52, foot_y, 20, 3, PAL["grey_leg"])
        draw_rect(surface, x + 52, foot_y + 3, 20, 1, PAL["grey_dk"])
        draw_rect(surface, x + 52, foot_y + 4, 3, 2, PAL["grey_dk"])
        draw_rect(surface, x + 69, foot_y + 4, 3, 2, PAL["grey_dk"])

        if baby_inside:
            baby = PixelSprite(BABY_SLEEP, BABY_PAL).surface
            surface.blit(baby, (x + 18, panel_y + 2))


class ChangingTable:
    """Changing-table furniture renderer."""

    def draw(self, surface: pygame.Surface, x: int, y: int) -> None:
        """Draw the changing table onto ``surface`` at pixel ``(x, y)``.

        Args:
            surface: Target surface to draw into.
            x: Left pixel coordinate of the table.
            y: Top pixel coordinate of the table.
        """
        draw_rect(surface, x, y, 60, 3, PAL["white"])
        draw_rect(surface, x + 1, y + 1, 58, 1, PAL["shadow"])
        draw_rect(surface, x, y, 3, 10, PAL["white"])
        draw_rect(surface, x + 57, y, 3, 10, PAL["white"])
        draw_rect(surface, x + 3, y + 3, 54, 7, PAL["offwhite"])
        draw_rect(surface, x, y + 10, 60, 2, PAL["shadow"])
        shelf_y = y + 12
        draw_rect(surface, x, shelf_y, 60, 12, PAL["white"])
        draw_rect(surface, x + 3, shelf_y + 1, 54, 10, PAL["shadow"])
        draw_rect(surface, x + 3, shelf_y + 9, 54, 2, PAL["offwhite"])
        drawer_y = shelf_y + 12
        for i in range(2):
            dy = drawer_y + i * 10
            draw_rect(surface, x, dy, 60, 10, PAL["white"])
            # Outlined rectangle (hollow) for drawer face.
            pygame.draw.rect(
                surface,
                PAL["shadow"],
                pygame.Rect(x + 4, dy + 2, 52, 7),
                1,
            )
            draw_rect(surface, x + 29, dy + 4, 3, 3, PAL["black"])
        leg_y = drawer_y + 20
        draw_rect(surface, x + 2, leg_y, 3, 8, PAL["white"])
        draw_rect(surface, x + 55, leg_y, 3, 8, PAL["white"])
        draw_rect(surface, x + 2, leg_y + 7, 3, 1, PAL["shadow"])
        draw_rect(surface, x + 55, leg_y + 7, 3, 1, PAL["shadow"])


class NappyBin:
    """Tommee-Tippee-style nappy bin renderer."""

    def draw(
        self,
        surface: pygame.Surface,
        x: int,
        y: int,
        lid_open: bool = False,
    ) -> None:
        """Draw the nappy bin onto ``surface`` at pixel ``(x, y)``.

        Args:
            surface: Target surface to draw into.
            x: Left pixel coordinate of the bin body.
            y: Top pixel coordinate of the bin body.
            lid_open: If ``True``, draw the lid tilted open.
        """
        body_w = 16
        body_h = 22
        draw_rect(surface, x - 1, y + 4 + body_h, body_w + 2, 1, PAL["shadow"])
        draw_rect(surface, x, y + 4, body_w, body_h, PAL["bin_body"])
        draw_rect(surface, x + body_w - 2, y + 4, 2, body_h, PAL["bin_shade"])
        draw_rect(surface, x + 1, y + 4, 1, body_h, PAL["white"])
        band_y = y + 4 + 8
        draw_rect(surface, x, band_y, body_w, 3, (140, 195, 210))
        draw_rect(surface, x, band_y + 2, body_w, 1, (100, 160, 180))
        surface.set_at((x + body_w // 2 - 1, band_y + 1), PAL["white"])
        surface.set_at((x + body_w // 2, band_y + 1), PAL["white"])
        if lid_open:
            draw_rect(surface, x - 1, y - 3, body_w + 2, 3, PAL["bin_lid"])
            draw_rect(surface, x - 1, y - 4, body_w + 2, 1, PAL["bin_shade"])
            draw_rect(surface, x + body_w // 2 - 2, y - 7, 4, 3, PAL["bin_shade"])
            draw_rect(surface, x + 1, y + 4, body_w - 2, 2, PAL["black"])
        else:
            draw_rect(surface, x - 1, y, body_w + 2, 5, PAL["bin_lid"])
            surface.set_at((x - 1, y), PAL["wall"])
            surface.set_at((x + body_w, y), PAL["wall"])
            draw_rect(surface, x + 1, y + 1, body_w - 2, 1, (230, 230, 238))
            draw_rect(surface, x - 1, y + 4, body_w + 2, 1, PAL["bin_shade"])
            knob_x = x + body_w // 2 - 2
            draw_rect(surface, knob_x, y - 2, 4, 3, PAL["bin_shade"])
            draw_rect(surface, knob_x + 1, y - 2, 2, 1, PAL["bin_lid"])
