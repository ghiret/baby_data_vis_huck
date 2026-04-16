"""Adapter classes (Scene, Hud, Card) backing the Game sketch.

Phase 2 shipped free drawing functions (``draw_background``,
``draw_window``, ``draw_hud``, ``draw_card``) plus renderer classes
(:class:`~baby_game.sprites.props.Bassinet`,
:class:`~baby_game.sprites.props.ChangingTable`,
:class:`~baby_game.sprites.props.NappyBin`). These adapters hold the
per-frame state needed to call those functions (current action, cached
fonts, fixed prop positions) and orchestrate the draw order that
``render_frame`` originally encoded inline.
"""

from __future__ import annotations

import math
from datetime import date, datetime

import pygame

from baby_game.config import NATIVE_H, PAL
from baby_game.data.loader import BabyEvent
from baby_game.data.schedule import Action
from baby_game.scene.background import draw_background
from baby_game.scene.card import draw_card
from baby_game.scene.hud import draw_hud, load_fonts
from baby_game.scene.sky import draw_window
from baby_game.sprites.monsters import make_pee_surface, make_poo_surface
from baby_game.sprites.props import (
    Bassinet,
    ChangingTable,
    NappyBin,
    make_bottle_surface,
    make_nappy_surface,
)

# Fixed positions (mirrors render_frame).
BASSINET_XY: tuple[int, int] = (6, 75)
CHANGING_TABLE_XY: tuple[int, int] = (168, 58)
NAPPY_BIN_XY: tuple[int, int] = (145, 98)
WINDOW_XY: tuple[int, int] = (85, 28)
MONSTER_XY: tuple[int, int] = (130, 88)


class Scene:
    """Scene adapter holding furniture and per-frame action state.

    Attributes:
        bassinet: :class:`Bassinet` renderer.
        changing_table: :class:`ChangingTable` renderer.
        nappy_bin: :class:`NappyBin` renderer.
    """

    def __init__(self) -> None:
        """Build renderers and cache monster / bottle / nappy surfaces."""
        self.bassinet: Bassinet = Bassinet()
        self.changing_table: ChangingTable = ChangingTable()
        self.nappy_bin: NappyBin = NappyBin()

        self._poo_surface: pygame.Surface = make_poo_surface()
        self._pee_surface: pygame.Surface = make_pee_surface()
        self._bottle_surface: pygame.Surface = make_bottle_surface()
        self._nappy_surface: pygame.Surface = make_nappy_surface()

        # Per-frame state (driven by set_action).
        self.action: Action | None = None
        self.progress: float = 0.0
        self.baby_in_crib: bool = False
        self.show_bin_open: bool = False
        self.show_monster: str | None = None
        self.show_bottle: bool = False
        self.show_zzz: bool = False
        self.show_nappy_flying: bool = False
        self.nappy_progress: float = 0.0
        self._t: float = 0.0

    def set_action(self, action: Action | None, progress: float) -> None:
        """Update per-frame flags based on the current action.

        Ports the scene-related branches of ``render_frame``.

        Args:
            action: Currently-active :class:`Action`, or ``None`` for idle.
            progress: Action progress in ``[0, 1]``.
        """
        self.action = action
        self.progress = progress
        # Reset flags.
        self.baby_in_crib = False
        self.show_bin_open = False
        self.show_monster = None
        self.show_bottle = False
        self.show_zzz = False
        self.show_nappy_flying = False
        self.nappy_progress = 0.0

        if action is None:
            return

        atype = action.type
        p = progress
        if atype == "sleep":
            # Baby is inside the crib (hidden) for the first 85% of sleep.
            if p < 0.85:
                self.baby_in_crib = True
            self.show_zzz = 0.15 < p < 0.85
        elif atype == "feed":
            if p >= 0.3:
                self.show_bottle = True
        elif atype in ("diaper_poo", "diaper_pee"):
            kind = "poo" if atype == "diaper_poo" else "pee"
            if p < 0.3:
                self.show_monster = kind
            elif p < 0.7:
                self.show_monster = kind
                self.show_bin_open = True
                self.show_nappy_flying = True
                self.nappy_progress = (p - 0.3) / 0.4
            else:
                # Defeated: monster gone, bin closed.
                self.show_monster = None

    def draw(
        self,
        surface: pygame.Surface,
        hour: float,
        dt: float,
    ) -> None:
        """Draw the full scene onto ``surface``.

        Args:
            surface: Target scene surface (native resolution).
            hour: Hour-of-day used to pick window / sky colors.
            dt: Per-frame delta in seconds (used for bob/zzz/nappy phase).
        """
        self._t += dt
        # Background + window.
        draw_background(surface)
        wx, wy = WINDOW_XY
        draw_window(surface, wx, wy, hour)

        # Bassinet (optionally with sleeping baby).
        bx, by = BASSINET_XY
        self.bassinet.draw(surface, bx, by, baby_inside=self.baby_in_crib)

        # Changing table.
        tx, ty = CHANGING_TABLE_XY
        self.changing_table.draw(surface, tx, ty)

        # Nappy bin.
        nx, ny = NAPPY_BIN_XY
        self.nappy_bin.draw(surface, nx, ny, lid_open=self.show_bin_open)

        # Monster on the floor.
        if self.show_monster is not None:
            mx, my = MONSTER_XY
            bob = int(2 * math.sin(self._t * 6))
            monster_surface = (
                self._poo_surface if self.show_monster == "poo" else self._pee_surface
            )
            surface.blit(monster_surface, (mx, my + bob))

    def draw_bottle(self, surface: pygame.Surface, baby_x: int, baby_y: int) -> None:
        """Draw the feeding bottle in front of the baby, if active.

        Args:
            surface: Target scene surface.
            baby_x: Current baby x on the scene.
            baby_y: Current baby y on the scene.
        """
        if not self.show_bottle:
            return
        bob = int(math.sin(self._t * 8))
        surface.blit(self._bottle_surface, (baby_x + 8, baby_y + 4 + bob))

    def draw_zzz(self, surface: pygame.Surface, font_small: pygame.font.Font) -> None:
        """Draw the floating ``Z`` glyphs above the bassinet, if active.

        Args:
            surface: Target scene surface.
            font_small: Small font used for the ``Z`` glyphs.
        """
        if not self.show_zzz:
            return
        base_x = BASSINET_XY[0] + 35
        base_y = 65
        from baby_game.scene.background import HUD_HEIGHT

        for i in range(3):
            phase = (self._t * 1.5 + i * 0.6) % 2.0
            zx = base_x + int(6 * math.sin(phase * 3 + i))
            zy = int(base_y - phase * 20)
            if zy > HUD_HEIGHT + 2:
                glyph = font_small.render("Z", False, PAL["zzz"])
                surface.blit(glyph, (zx, zy))

    def draw_flying_nappy(self, surface: pygame.Surface) -> None:
        """Draw the flying nappy arcing from bin to monster, if active.

        Args:
            surface: Target scene surface.
        """
        if not self.show_nappy_flying:
            return
        bin_x, bin_y = NAPPY_BIN_XY
        monster_x, monster_y = MONSTER_XY
        start_xy = (bin_x + 6, bin_y)
        end_xy = (monster_x + 10, monster_y + 10)
        p = self.nappy_progress
        nx = int(start_xy[0] + (end_xy[0] - start_xy[0]) * p)
        arc = -12 * math.sin(p * math.pi)
        ny = int(start_xy[1] + (end_xy[1] - start_xy[1]) * p + arc)
        surface.blit(self._nappy_surface, (nx, ny))


class Hud:
    """HUD adapter holding events, language, and cached fonts.

    Attributes:
        events: All :class:`BabyEvent` instances in order.
        strings: Localized UI strings dict.
        anonymous: If ``True``, show ``DAY N`` instead of a date.
        dates: Sorted unique event dates.
        birth_weight: Optional birth weight in kg.
    """

    def __init__(
        self,
        *,
        events: list[BabyEvent],
        strings: dict[str, str],
        anonymous: bool,
        dates: list[date],
    ) -> None:
        """Initialize the HUD adapter.

        Args:
            events: All baby events (for HUD context).
            strings: Localized strings dict.
            anonymous: If ``True``, show ``DAY N`` instead of dates.
            dates: Sorted unique event dates.
        """
        self.events: list[BabyEvent] = events
        self.strings: dict[str, str] = strings
        self.anonymous: bool = anonymous
        self.dates: list[date] = dates
        self._font_big, self._font_small = load_fonts()

    @property
    def font_small(self) -> pygame.font.Font:
        """Return the cached small HUD font."""
        return self._font_small

    def draw(
        self,
        surface: pygame.Surface,
        current_dt: datetime,
        totals: tuple[int, int, int, int, float | None, int | None],
    ) -> None:
        """Draw the HUD bar onto ``surface``.

        Args:
            surface: Target native scene surface.
            current_dt: Current scene datetime.
            totals: ``(total_ml, sleep_min, diapers, feeds, weight, gain_g)``
                as returned by ``compute_totals_upto``.
        """
        total_ml, sleep_min, diapers, feeds, _weight, gain_g = totals
        draw_hud(
            surface,
            current_dt=current_dt,
            total_ml=total_ml,
            sleep_min=sleep_min,
            diapers=diapers,
            feeds=feeds,
            gain_g=gain_g,
            strings=self.strings,
            anonymous=self.anonymous,
            dates=self.dates,
            font_small=self._font_small,
        )


class Card:
    """Battle-card adapter holding action-derived text state.

    The card renders a title line, plus either an effect line (e.g.
    ``+120ml!``) or a popup line (e.g. ``WAAAH!``). Phase logic is
    ported from ``render_frame``.
    """

    def __init__(
        self, *, strings: dict[str, str], font_small: pygame.font.Font
    ) -> None:
        """Initialize the card adapter.

        Args:
            strings: Localized strings dict.
            font_small: Small font (usually shared with the HUD).
        """
        self.strings: dict[str, str] = strings
        self._font: pygame.font.Font = font_small
        self.title_text: str | None = None
        self.title_color: tuple[int, int, int] = PAL["text_yellow"]
        self.popup_text: str | None = None
        self.popup_color: tuple[int, int, int] = PAL["text_white"]
        self.effect_text: str | None = None

    def set_action(
        self,
        action: Action | None,
        progress: float,
        birth_weight: float | None,
    ) -> None:
        """Update card text based on the current action and phase.

        Args:
            action: Currently-active :class:`Action`, or ``None``.
            progress: Action progress in ``[0, 1]``.
            birth_weight: Optional birth weight for growth weight-delta.
        """
        import re

        from baby_game.data.loader import parse_ml

        S = self.strings
        self.title_text = None
        self.title_color = PAL["text_yellow"]
        self.popup_text = None
        self.popup_color = PAL["text_white"]
        self.effect_text = None

        if action is None:
            return

        atype = action.type
        p = progress
        ev = action.event

        if atype == "sleep":
            if p < 0.15:
                self.title_text = S["sleepy"]
            elif p < 0.85:
                self.title_text = S["used_sleep"]
            else:
                self.title_text = S["nap_over"]
                self.popup_text = S["waah"]
                self.popup_color = PAL["text_red"]
        elif atype == "feed":
            if p < 0.3:
                self.title_text = S["hungry"]
                self.popup_text = S["waah"]
                self.popup_color = PAL["text_red"]
            else:
                self.title_text = S["drinks_bottle"]
                ml = parse_ml(ev.end_cond)
                if ml > 0 and p > 0.8:
                    self.effect_text = S["ml_gained"].format(ml=ml)
        elif atype == "diaper_poo":
            if p < 0.3:
                self.title_text = S["wild_poo"]
            elif p < 0.7:
                self.title_text = S["used_diaper"]
            else:
                self.title_text = S["defeated"]
        elif atype == "diaper_pee":
            if p < 0.3:
                self.title_text = S["wild_pee"]
            elif p < 0.7:
                self.title_text = S["used_diaper"]
            else:
                self.title_text = S["defeated_pee"]
        elif atype == "growth":
            self.title_text = S["level_up"]
            self.title_color = PAL["text_yellow"]
            m = re.search(r"([\d.]+)\s*kg", ev.cond)
            if m and birth_weight is not None:
                g = int(round((float(m.group(1)) - birth_weight) * 1000))
                sign = "+" if g >= 0 else ""
                self.effect_text = S["weight_change"].format(sign=sign, g=g)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the card onto ``surface``.

        Args:
            surface: Target native scene surface (must be at least
                ``NATIVE_H`` tall).
        """
        # If no title is set, skip drawing the card at all (the source
        # script still drew the frame, but for idle frames the card is
        # effectively blank - matching its behavior).
        # We still draw the panel so the UI is consistent between
        # frames; matches render_frame which unconditionally draws it.
        _ = NATIVE_H  # silence flake8 for imported constant usage.
        draw_card(
            surface,
            font=self._font,
            title_text=self.title_text,
            title_color=self.title_color,
            popup_text=self.popup_text,
            popup_color=self.popup_color,
            effect_text=self.effect_text,
        )
