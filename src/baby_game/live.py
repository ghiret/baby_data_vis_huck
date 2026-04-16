"""Windowed live play driver.

Opens a pygame display, pumps events into a :class:`KeyboardController`,
and runs the :class:`~baby_game.game.Game` loop until the user closes
the window or presses ``Esc``.

This module is imported by :mod:`baby_game.cli` when the user invokes
``baby-game play``. It is NOT used in record mode.

Note:
    The ``SDL_VIDEODRIVER=dummy`` env var (set by :mod:`baby_game.record`)
    must NOT be set when ``run()`` is called — the user needs a real
    window. If the mixer can't be initialised (no audio device), the
    function continues with silent playback.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pygame

from baby_game.audio.chiptune import SAMPLE_RATE
from baby_game.audio.plan import AudioPlan
from baby_game.config import (
    DURATION_SEC,
    FPS,
    NATIVE_H,
    NATIVE_W,
    REVEAL_FRACTION,
    SCALE,
)
from baby_game.controllers.keyboard import KeyboardController
from baby_game.data.loader import load_events
from baby_game.data.schedule import build_action_schedule
from baby_game.game import Game

logger = logging.getLogger(__name__)


_ACTION_TO_SOUND: dict[str, str] = {
    "sleep": "lullaby",
    "feed": "feed_glug",
    "diaper_pee": "waterfall",
    "diaper_poo": "fart",
    "growth": "levelup",
}


def run(
    csv_path: str | Path,
    *,
    lang: str = "en",
    speed: float = 1.0,
) -> None:
    """Run the live windowed game loop.

    Args:
        csv_path: Path to the baby-tracker CSV. Events are loaded for
            the HUD date list and scene datetime derivation, but
            actions are driven by keyboard input (not the CSV).
        lang: UI language code (``"en"`` or ``"es"``).
        speed: Multiplier applied to ``dt`` each frame. ``1.0`` is
            real time; ``2.0`` is double speed.

    Raises:
        FileNotFoundError: If ``csv_path`` does not exist.
    """
    pygame.init()
    pygame.display.set_mode((NATIVE_W * SCALE, NATIVE_H * SCALE))
    pygame.display.set_caption("Baby Game")
    if not pygame.font.get_init():
        pygame.font.init()

    # Try to init mixer; continue silently if no audio device.
    sounds: dict[str, pygame.mixer.Sound] | None = None
    try:
        pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1)
    except pygame.error as exc:
        logger.warning("pygame.mixer unavailable (%s); playing silently", exc)
    else:
        plan = AudioPlan(actions=[], duration_s=0.0)
        try:
            sounds = plan.as_mixer_sounds()
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("could not build mixer sounds: %s", exc)
            sounds = None

    events = load_events(str(csv_path))
    reveal_s = DURATION_SEC * REVEAL_FRACTION
    # Still build the schedule so HUD has correct date list / totals,
    # even though the keyboard controller overrides action playback.
    _ = build_action_schedule(events, reveal_s)

    controller = KeyboardController()
    game = Game(
        events=events,
        controller=controller,
        lang=lang,
        anonymous=False,
        duration_s=float(DURATION_SEC),
        reveal_fraction=REVEAL_FRACTION,
    )

    screen = pygame.display.get_surface()
    clock = pygame.time.Clock()
    running = True
    last_action_type: str | None = None

    while running:
        dt = clock.tick(FPS) / 1000.0 * speed

        for event in pygame.event.get():
            if (
                event.type == pygame.QUIT
                or event.type == pygame.KEYDOWN
                and event.key == pygame.K_ESCAPE
            ):
                running = False
            else:
                controller.handle_event(event, game.t)

        game.update(dt)

        # Fire a sound each time the active action transitions.
        current = controller.current_action(game.t)
        current_type = current.type if current is not None else None
        if sounds is not None and current_type != last_action_type:
            if current_type is not None:
                sound_name = _ACTION_TO_SOUND.get(current_type)
                if sound_name is not None and sound_name in sounds:
                    sounds[sound_name].play()
            last_action_type = current_type

        game.draw(screen)
        pygame.display.flip()

    pygame.quit()
