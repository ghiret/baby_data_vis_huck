"""Tests for sprite surface dimensions and known-pixel colors."""

from __future__ import annotations

import pygame
import pytest

from baby_game.config import PAL
from baby_game.sprites.baby import (
    BABY_CRY,
    BABY_IDLE,
    BABY_PAL,
    BABY_SLEEP,
    make_baby_surface,
)
from baby_game.sprites.base import PixelSprite, build_pixel_surface
from baby_game.sprites.monsters import (
    PEE_PAL,
    PEE_SPRITE,
    POO_PAL,
    POO_SPRITE,
    make_pee_surface,
    make_poo_surface,
)
from baby_game.sprites.props import (
    BOTTLE_PAL,
    NAPPY_PAL,
    Bassinet,
    ChangingTable,
    NappyBin,
    make_bottle_surface,
    make_nappy_surface,
)

# ---------------------------------------------------------------------------
# PixelSprite base behavior
# ---------------------------------------------------------------------------


def test_pixel_sprite_rejects_empty_grid() -> None:
    """Empty grid must raise ``ValueError``."""
    with pytest.raises(ValueError):
        PixelSprite([], {"x": (1, 2, 3)})


def test_pixel_sprite_rejects_zero_scale() -> None:
    """Scale < 1 must raise ``ValueError``."""
    with pytest.raises(ValueError):
        PixelSprite(["x"], {"x": (1, 2, 3)}, scale=0)


def test_pixel_sprite_dimensions_match_grid() -> None:
    """Surface size must be ``cols * scale`` by ``rows * scale``."""
    grid = ["xxx", "xxx"]
    sprite = PixelSprite(grid, {"x": (10, 20, 30)}, scale=2)
    assert sprite.surface.get_size() == (6, 4)
    assert sprite.width == 6
    assert sprite.height == 4


def test_pixel_sprite_unmapped_chars_are_transparent() -> None:
    """Cells outside the palette must produce alpha 0 pixels."""
    surface = build_pixel_surface(["x.", ".x"], {"x": (255, 0, 0)})
    assert surface.get_at((0, 0)) == (255, 0, 0, 255)
    # (1, 0) is '.', not in palette -> fully transparent.
    assert surface.get_at((1, 0))[3] == 0
    assert surface.get_at((0, 1))[3] == 0
    assert surface.get_at((1, 1)) == (255, 0, 0, 255)


def test_pixel_sprite_scale_fills_blocks() -> None:
    """Scale > 1 must produce a filled nearest-neighbor block."""
    surface = build_pixel_surface(["x"], {"x": (10, 20, 30)}, scale=3)
    assert surface.get_size() == (3, 3)
    for x in range(3):
        for y in range(3):
            assert surface.get_at((x, y)) == (10, 20, 30, 255)


def test_pixel_sprite_surface_has_alpha_flag() -> None:
    """Sprite surfaces must support per-pixel alpha."""
    sprite = PixelSprite(["x"], {"x": (1, 2, 3)})
    assert sprite.surface.get_flags() & pygame.SRCALPHA


# ---------------------------------------------------------------------------
# Baby sprites
# ---------------------------------------------------------------------------


def test_baby_idle_dimensions() -> None:
    """BABY_IDLE is 24 wide and 24 tall."""
    surface = make_baby_surface("idle")
    assert surface.get_size() == (24, 24)


def test_baby_idle_hair_pixel() -> None:
    """BABY_IDLE row 2 col 8 is ``'H'`` -> hair color."""
    surface = make_baby_surface("idle")
    r, g, b, a = surface.get_at((8, 2))
    assert (r, g, b) == PAL["hair"]
    assert a == 255


def test_baby_idle_transparent_corner() -> None:
    """Top-left corner (0, 0) is ``'.'`` -> transparent."""
    surface = make_baby_surface("idle")
    assert surface.get_at((0, 0))[3] == 0


def test_baby_cry_dimensions_and_hair() -> None:
    """BABY_CRY has same hair pixel position as idle."""
    surface = make_baby_surface("cry")
    assert surface.get_size() == (24, 24)
    r, g, b, a = surface.get_at((8, 2))
    assert (r, g, b) == PAL["hair"]
    assert a == 255


def test_baby_sleep_dimensions_and_hair() -> None:
    """BABY_SLEEP row 6 col 6 is ``'H'``."""
    surface = make_baby_surface("sleep")
    assert surface.get_size() == (24, 24)
    r, g, b, a = surface.get_at((6, 6))
    assert (r, g, b) == PAL["hair"]
    assert a == 255


def test_baby_grid_lengths_consistent() -> None:
    """All baby pose grids have consistent 24x24 dimensions."""
    for grid in (BABY_IDLE, BABY_CRY, BABY_SLEEP):
        assert len(grid) == 24
        for row in grid:
            assert len(row) == 24


def test_baby_palette_contains_expected_keys() -> None:
    """Baby palette exposes the canonical sprite characters."""
    for key in ("H", "s", "K", "O", "o", "C", "R", "T", "W", "m", "X", "~"):
        assert key in BABY_PAL


def test_make_baby_surface_invalid_pose() -> None:
    """Unknown pose must raise ``KeyError``."""
    with pytest.raises(KeyError):
        make_baby_surface("dancing")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Monster sprites
# ---------------------------------------------------------------------------


def test_poo_sprite_dimensions() -> None:
    """POO_SPRITE is 24 wide and 20 tall."""
    surface = make_poo_surface()
    assert surface.get_size() == (24, 20)


def test_poo_sprite_steam_pixel() -> None:
    """POO_SPRITE row 0 col 9 is ``'S'`` -> poo_steam color."""
    surface = make_poo_surface()
    r, g, b, a = surface.get_at((9, 0))
    assert (r, g, b) == POO_PAL["S"]
    assert a == 255


def test_poo_sprite_transparent_bottom_row() -> None:
    """Last row of POO_SPRITE is all ``'.'`` -> transparent."""
    surface = make_poo_surface()
    for x in range(24):
        assert surface.get_at((x, 19))[3] == 0


def test_pee_sprite_dimensions() -> None:
    """PEE_SPRITE is 24 wide and 20 tall."""
    surface = make_pee_surface()
    assert surface.get_size() == (24, 20)


def test_pee_sprite_dark_pixel() -> None:
    """PEE_SPRITE row 1 col 8 is ``'Y'`` -> pee_dark color."""
    surface = make_pee_surface()
    r, g, b, a = surface.get_at((8, 1))
    assert (r, g, b) == PEE_PAL["Y"]
    assert a == 255


def test_monster_grid_lengths_consistent() -> None:
    """Monster grids have 20 rows of 24 cols each."""
    for grid in (POO_SPRITE, PEE_SPRITE):
        assert len(grid) == 20
        for row in grid:
            assert len(row) == 24


# ---------------------------------------------------------------------------
# Prop sprites (bottle + nappy)
# ---------------------------------------------------------------------------


def test_bottle_sprite_dimensions() -> None:
    """BOTTLE_SPRITE is 8 wide and 16 tall."""
    surface = make_bottle_surface()
    assert surface.get_size() == (8, 16)


def test_bottle_sprite_top_pixel() -> None:
    """BOTTLE_SPRITE row 1 col 2 is ``'T'`` -> bottle_top color."""
    surface = make_bottle_surface()
    r, g, b, a = surface.get_at((2, 1))
    assert (r, g, b) == BOTTLE_PAL["T"]
    assert a == 255


def test_bottle_sprite_milk_pixel() -> None:
    """BOTTLE_SPRITE row 5 col 2 is ``'M'`` -> bottle_milk color."""
    surface = make_bottle_surface()
    r, g, b, a = surface.get_at((2, 5))
    assert (r, g, b) == BOTTLE_PAL["M"]
    assert a == 255


def test_bottle_sprite_transparent_corners() -> None:
    """The all-``.`` first row is fully transparent."""
    surface = make_bottle_surface()
    for x in range(8):
        assert surface.get_at((x, 0))[3] == 0


def test_nappy_sprite_dimensions() -> None:
    """NAPPY_SPRITE is 12 wide and 7 tall."""
    surface = make_nappy_surface()
    assert surface.get_size() == (12, 7)


def test_nappy_sprite_white_pixel() -> None:
    """NAPPY_SPRITE row 0 col 2 is ``'N'`` -> nappy_white color."""
    surface = make_nappy_surface()
    r, g, b, a = surface.get_at((2, 0))
    assert (r, g, b) == NAPPY_PAL["N"]
    assert a == 255


def test_nappy_sprite_band_pixel() -> None:
    """NAPPY_SPRITE row 2 col 4 is ``'B'`` -> nappy_band color."""
    surface = make_nappy_surface()
    r, g, b, a = surface.get_at((4, 2))
    assert (r, g, b) == NAPPY_PAL["B"]
    assert a == 255


def test_nappy_sprite_transparent_corner() -> None:
    """NAPPY_SPRITE top-left corner (0, 0) is ``'.'`` -> transparent."""
    surface = make_nappy_surface()
    assert surface.get_at((0, 0))[3] == 0


# ---------------------------------------------------------------------------
# Furniture draws onto a scene surface
# ---------------------------------------------------------------------------


def _blank_scene() -> pygame.Surface:
    """Return a 240x160 solid-color scene surface for testing."""
    surface = pygame.Surface((240, 160))
    surface.fill((0, 0, 0))
    return surface


def test_bassinet_draws_visible_pixels() -> None:
    """Drawing a bassinet at (6, 75) must paint pixels in that region."""
    surface = _blank_scene()
    Bassinet().draw(surface, 6, 75)
    # The top rail of the bassinet is grey_md, 70px wide starting at x=6.
    assert tuple(surface.get_at((10, 75))[:3]) == PAL["grey_md"]


def test_bassinet_with_baby_inside_renders_hair() -> None:
    """When ``baby_inside=True``, a sleeping-baby sprite is blitted."""
    surface = _blank_scene()
    Bassinet().draw(surface, 6, 75, baby_inside=True)
    # Baby is drawn at (6 + 18, panel_y + 2) = (24, 83); sleep hair 'H'
    # appears at BABY_SLEEP-local (6, 6) -> (30, 89).
    assert tuple(surface.get_at((30, 89))[:3]) == PAL["hair"]


def test_changing_table_draws_visible_pixels() -> None:
    """Changing-table top rail should be white at (x+5, y)."""
    surface = _blank_scene()
    ChangingTable().draw(surface, 168, 58)
    assert tuple(surface.get_at((173, 58))[:3]) == PAL["white"]


def test_nappy_bin_closed_lid_color() -> None:
    """Closed nappy-bin lid should be bin_lid colored at (x, y)."""
    surface = _blank_scene()
    NappyBin().draw(surface, 145, 98, lid_open=False)
    # Lid spans x-1..x+body_w (body_w=16) at y..y+4 before shadow row at y+4.
    assert tuple(surface.get_at((148, 98))[:3]) == PAL["bin_lid"]


def test_nappy_bin_open_lid_shows_dark_interior() -> None:
    """Open-lid bin exposes black interior at (x+body_w//2, y+4)."""
    surface = _blank_scene()
    NappyBin().draw(surface, 145, 98, lid_open=True)
    assert tuple(surface.get_at((150, 102))[:3]) == PAL["black"]
