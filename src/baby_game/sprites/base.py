"""Base pixel-art sprite builder.

Translates the ASCII text-grid sprite format used throughout the original
``make_animation.py`` into :class:`pygame.Surface` objects with per-pixel
alpha. Cells whose character is not present in the palette map become
fully transparent.
"""

from __future__ import annotations

import pygame


class PixelSprite:
    """Pixel-art sprite built from a text grid and a palette map.

    The grid is a list of equal-length strings; each character is looked
    up in ``palette`` to find its RGB color. Characters missing from the
    palette (such as ``'.'``) are written as transparent pixels.

    Attributes:
        grid: The ASCII grid used to construct the sprite.
        palette: Character-to-RGB mapping.
        scale: Integer scale factor applied to the output surface.
        width: Pixel width of :attr:`surface` (``cols * scale``).
        height: Pixel height of :attr:`surface` (``rows * scale``).
        surface: The built ``pygame.Surface`` with ``SRCALPHA`` flag.
    """

    def __init__(
        self,
        grid: list[str],
        palette: dict[str, tuple[int, int, int]],
        scale: int = 1,
    ) -> None:
        """Build a ``pygame.Surface`` from a text-grid sprite definition.

        Args:
            grid: List of equal-length strings representing sprite rows.
            palette: Mapping from grid characters to RGB tuples. Any
                character not in this map becomes a transparent pixel.
            scale: Integer nearest-neighbor scale factor. Defaults to 1.

        Raises:
            ValueError: If ``grid`` is empty or ``scale`` is not positive.
        """
        if not grid:
            raise ValueError("grid must contain at least one row")
        if scale < 1:
            raise ValueError("scale must be >= 1")

        self.grid: list[str] = grid
        self.palette: dict[str, tuple[int, int, int]] = palette
        self.scale: int = scale

        rows = len(grid)
        cols = max(len(row) for row in grid)
        self.width: int = cols * scale
        self.height: int = rows * scale

        self.surface: pygame.Surface = self._build_surface()

    def _build_surface(self) -> pygame.Surface:
        """Construct the underlying ``pygame.Surface``.

        Returns:
            A ``pygame.Surface`` with ``SRCALPHA`` containing the sprite.
        """
        surface = pygame.Surface((self.width, self.height), flags=pygame.SRCALPHA)
        # Start fully transparent so unmapped characters stay transparent.
        surface.fill((0, 0, 0, 0))

        scale = self.scale
        for row_i, row in enumerate(self.grid):
            for col_i, ch in enumerate(row):
                if ch in self.palette:
                    r, g, b = self.palette[ch]
                    color = (r, g, b, 255)
                    if scale == 1:
                        surface.set_at((col_i, row_i), color)
                    else:
                        surface.fill(
                            color,
                            pygame.Rect(col_i * scale, row_i * scale, scale, scale),
                        )
        return surface


def build_pixel_surface(
    grid: list[str],
    palette: dict[str, tuple[int, int, int]],
    scale: int = 1,
) -> pygame.Surface:
    """Convenience wrapper that returns just the ``pygame.Surface``.

    Args:
        grid: List of equal-length strings representing sprite rows.
        palette: Mapping from grid characters to RGB tuples.
        scale: Integer nearest-neighbor scale factor. Defaults to 1.

    Returns:
        The built ``pygame.Surface`` (equivalent to
        ``PixelSprite(grid, palette, scale).surface``).
    """
    return PixelSprite(grid, palette, scale).surface
