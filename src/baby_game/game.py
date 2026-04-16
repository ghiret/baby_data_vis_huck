"""Top-level Game class assembling controller, baby, scene, HUD, card.

The :class:`Game` is a single frame producer driven by a controller.
Calling :meth:`Game.update` advances one frame of animation time, then
:meth:`Game.draw` composes the scene onto a target surface (typically
the up-scaled output surface used by ``record.py``).
"""

from __future__ import annotations

from datetime import datetime

import pygame

from baby_game.config import (
    DURATION_SEC,
    NATIVE_H,
    NATIVE_W,
    REVEAL_FRACTION,
)
from baby_game.controllers.base import Controller
from baby_game.data.loader import BabyEvent, find_birth_weight
from baby_game.data.totals import compute_totals_upto
from baby_game.i18n import STRINGS
from baby_game.scene.lighting import apply_ambient
from baby_game.scene.scene import Card, Hud, Scene
from baby_game.sprites.baby import BABY_X, BABY_Y, Baby


class Game:
    """Top-level game object.

    Owns the :class:`Baby` sprite, the :class:`Scene`, :class:`Hud`,
    :class:`Card` adapters, and the :class:`Controller`. Each frame
    advances ``self.t`` by ``dt`` and re-derives the current scene
    datetime, which drives HUD totals and ambient lighting.
    """

    def __init__(
        self,
        *,
        events: list[BabyEvent],
        controller: Controller,
        lang: str = "en",
        anonymous: bool = False,
        duration_s: float = float(DURATION_SEC),
        reveal_fraction: float = REVEAL_FRACTION,
    ) -> None:
        """Initialize the game.

        Args:
            events: Chronologically sorted :class:`BabyEvent` list.
            controller: Action provider (e.g., :class:`ScriptedController`).
            lang: UI language code (``"en"`` or ``"es"``).
            anonymous: If ``True``, HUD shows ``DAY N`` instead of dates.
            duration_s: Total animation duration in seconds.
            reveal_fraction: Fraction of the duration used for event reveal.
        """
        self.events: list[BabyEvent] = events
        self.controller: Controller = controller
        self.lang: str = lang
        self.anonymous: bool = anonymous
        self.duration_s: float = duration_s
        self.reveal_fraction: float = reveal_fraction
        self.birth_weight: float | None = find_birth_weight(events)

        # Date list for HUD (sorted unique event dates).
        self._dates: list = sorted({e.start.date() for e in events})

        # Compute real-world time range for interpolation during idle.
        if events:
            self._t0: datetime = events[0].start
            self._t1: datetime = max((e.end or e.start) for e in events)
        else:
            now = datetime.now()
            self._t0 = now
            self._t1 = now

        # Animation time (seconds).
        self.t: float = 0.0
        self.dt: float = 0.0
        self.current_dt: datetime = self._t0
        self.current_hour: float = (
            self._t0.hour + self._t0.minute / 60.0 if events else 0.0
        )
        self.current_totals: tuple[int, int, int, int, float | None, int | None] = (
            0,
            0,
            0,
            0,
            None,
            None,
        )

        strings = STRINGS[lang]
        # Sprites, scene, adapters.
        self.baby: Baby = Baby(BABY_X, BABY_Y)
        self.scene: Scene = Scene()
        self.hud: Hud = Hud(
            events=events,
            strings=strings,
            anonymous=anonymous,
            dates=self._dates,
        )
        self.card: Card = Card(strings=strings, font_small=self.hud.font_small)

        # Native-resolution scene surface (up-scaled at draw time).
        self.surface: pygame.Surface = pygame.Surface((NATIVE_W, NATIVE_H))

    def update(self, dt: float) -> None:
        """Advance the game by ``dt`` seconds.

        Resolves the current action, derives the current scene datetime
        (for HUD + ambient), and updates the baby / scene / card.

        Args:
            dt: Frame delta in seconds.
        """
        self.t += dt
        self.dt = dt

        action = self.controller.next_action(self.t)
        progress = 0.0
        if action is not None:
            progress = (self.t - action.start_s) / max(action.dur_s, 1e-9)
            progress = max(0.0, min(1.0, progress))
            self.current_dt = action.event.start
        else:
            # Idle: interpolate real-world datetime along the reveal window.
            if self.events:
                reveal_end = self.duration_s * self.reveal_fraction
                frac = min(self.t / reveal_end, 1.0) if reveal_end > 0 else 0.0
                delta = self._t1 - self._t0
                self.current_dt = self._t0 + delta * frac
            else:
                self.current_dt = datetime.now()

        self.current_hour = self.current_dt.hour + self.current_dt.minute / 60.0

        # Update adapters (these only mutate state; drawing is separate).
        self.scene.set_action(action, progress)
        self.card.set_action(action, progress, self.birth_weight)
        self.baby.update(dt, action, progress)

        # Compute HUD totals for this frame.
        self.current_totals = compute_totals_upto(
            self.events, self.current_dt, self.birth_weight
        )

    def draw(self, target_surface: pygame.Surface) -> None:
        """Render the current frame onto ``target_surface``.

        Args:
            target_surface: Destination surface (any size); the native
                ``self.surface`` is nearest-neighbor scaled onto it.
        """
        # Scene: background, window, furniture, monster.
        self.scene.draw(self.surface, self.current_hour, self.dt)

        # Baby (layered after monster, before bottle / zzz / flying nappy).
        if self.baby.visible:
            self.surface.blit(self.baby.image, self.baby.rect.topleft)

        # Bottle (in front of baby's mouth) - uses baby's current rect so
        # the bob applies to the bottle too.
        self.scene.draw_bottle(self.surface, self.baby.rect.left, self.baby.rect.top)
        # Floating Zs above the bassinet.
        self.scene.draw_zzz(self.surface, self.hud.font_small)
        # Flying nappy from bin to monster.
        self.scene.draw_flying_nappy(self.surface)

        # Ambient lighting (scene region only; HUD drawn after).
        apply_ambient(self.surface, self.current_hour)

        # HUD + card overlay.
        self.hud.draw(self.surface, self.current_dt, self.current_totals)
        self.card.draw(self.surface)

        # Scale into target.
        pygame.transform.scale(self.surface, target_surface.get_size(), target_surface)
