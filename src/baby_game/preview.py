"""Preview-grid PNG renderer (port of the original ``--test`` mode).

Renders one idle-ish frame plus a mid-point frame for each action type
in the schedule, stitches them into a 2x3 grid, scales 2x and saves as
PNG. Runs headlessly (``SDL_VIDEODRIVER=dummy``) — no window is opened.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

# Headless — preview never opens a window.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from baby_game.config import FPS, NATIVE_H, NATIVE_W, REVEAL_FRACTION  # noqa: E402
from baby_game.controllers.scripted import ScriptedController  # noqa: E402
from baby_game.data.loader import load_events  # noqa: E402
from baby_game.data.schedule import build_action_schedule  # noqa: E402
from baby_game.game import Game  # noqa: E402

logger = logging.getLogger(__name__)


def _render_native_frame(game: Game, target_frame_index: int) -> pygame.Surface:
    """Advance ``game`` to ``target_frame_index`` and return a native-sized copy.

    The game is advanced frame-by-frame at ``dt = 1 / FPS`` to preserve
    the stateful FSM transitions (sprites depend on accumulated state).

    Args:
        game: A freshly constructed :class:`Game` (or one whose ``t`` is
            smaller than ``target_frame_index / FPS``).
        target_frame_index: Frame number to render.

    Returns:
        A copy of ``game.surface`` at ``NATIVE_W x NATIVE_H``.
    """
    dt = 1.0 / FPS
    current_idx = int(round(game.t / dt))
    while current_idx < target_frame_index:
        game.update(dt)
        current_idx += 1
    # Draw into a temporary native-resolution surface.
    out = pygame.Surface((NATIVE_W, NATIVE_H))
    # game.draw expects a target and scales into it; native-size target
    # is a no-op scale (identity).
    game.draw(out)
    return out.copy()


def make_preview(
    csv_path: str | os.PathLike[str],
    out_path: str | os.PathLike[str],
    *,
    lang: str = "en",
    anonymous: bool = False,
) -> Path:
    """Render the preview grid and save it as PNG.

    Renders at most six representative frames (one idle + one per action
    type encountered in the schedule), lays them out in a 2x3 grid with
    4-pixel gaps and a dark background, scales the whole grid 2x, and
    writes to ``out_path``.

    Args:
        csv_path: Path to the baby-tracker CSV.
        out_path: Destination PNG path.
        lang: UI language code (``"en"`` or ``"es"``).
        anonymous: If ``True``, HUD shows ``DAY N`` instead of dates.

    Returns:
        The output PNG path.
    """
    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)

    if not pygame.get_init():
        pygame.init()
    if not pygame.display.get_init():
        pygame.display.init()
    if not pygame.font.get_init():
        pygame.font.init()

    events = load_events(str(csv_path))
    # Use a short duration window for the preview so action mid-points
    # land at reasonable frame indices.
    duration_s = 30.0
    reveal_s = duration_s * REVEAL_FRACTION
    actions = build_action_schedule(events, reveal_s)

    # Target frame indices: one idle start + one mid-action per type.
    frame_indices: list[int] = [int(FPS * 0.3)]
    seen: set[str] = set()
    for a in actions:
        if a.type not in seen:
            mid_s = a.start_s + a.dur_s * 0.5
            frame_indices.append(int(mid_s * FPS))
            seen.add(a.type)
            if len(seen) >= 5:
                break
    frame_indices.sort()

    # One Game, advanced forward in order.
    controller = ScriptedController(actions)
    game = Game(
        events=events,
        controller=controller,
        lang=lang,
        anonymous=anonymous,
        duration_s=duration_s,
        reveal_fraction=REVEAL_FRACTION,
    )

    frames: list[pygame.Surface] = [
        _render_native_frame(game, fi) for fi in frame_indices
    ]

    # Grid: 2x3, 4-pixel gap, dark background.
    cols = 3
    rows = (len(frames) + cols - 1) // cols
    gap = 4
    grid_w = NATIVE_W * cols + gap * (cols - 1)
    grid_h = NATIVE_H * rows + gap * (rows - 1)
    grid = pygame.Surface((grid_w, grid_h))
    grid.fill((20, 20, 30))
    for i, f in enumerate(frames):
        r, c = i // cols, i % cols
        grid.blit(f, (c * (NATIVE_W + gap), r * (NATIVE_H + gap)))

    scaled = pygame.transform.scale(grid, (grid_w * 2, grid_h * 2))
    pygame.image.save(scaled, str(out_p))
    logger.info("wrote preview grid: %s", out_p)
    return out_p
