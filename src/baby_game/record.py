"""Headless MP4 recording driver.

Sets ``SDL_VIDEODRIVER=dummy`` before importing pygame, builds a
:class:`~baby_game.game.Game`, dumps a PNG per frame at fixed ``dt``,
and invokes ``ffmpeg`` to encode. When ``no_sound=True`` the audio
synthesis and mux steps are skipped and the produced MP4 is silent.
"""

from __future__ import annotations

import logging
import os
import subprocess
import tempfile
from pathlib import Path

# Must be set BEFORE pygame is imported by the rest of the package.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from baby_game.config import FPS, NATIVE_H, NATIVE_W, SCALE  # noqa: E402
from baby_game.controllers.scripted import ScriptedController  # noqa: E402
from baby_game.data.loader import load_events  # noqa: E402
from baby_game.data.schedule import build_action_schedule  # noqa: E402
from baby_game.game import Game  # noqa: E402

logger = logging.getLogger(__name__)


def record(
    csv_path: str | os.PathLike[str],
    out_path: str | os.PathLike[str],
    *,
    duration_s: float,
    fps: int = FPS,
    no_sound: bool = False,
    anonymous: bool = False,
    lang: str = "en",
) -> Path:
    """Render a baby-game MP4 headlessly.

    Args:
        csv_path: Path to the baby-tracker CSV.
        out_path: Destination MP4 path.
        duration_s: Animation duration in seconds.
        fps: Frames per second. Defaults to :data:`config.FPS`.
        no_sound: If ``True``, skip audio synthesis and mux (produces
            a silent MP4).
        anonymous: If ``True``, HUD shows ``DAY N`` instead of dates.
        lang: Language code passed to the HUD / card.

    Returns:
        Path to the produced MP4 file.

    Raises:
        FileNotFoundError: If the CSV cannot be read.
        subprocess.CalledProcessError: If ``ffmpeg`` fails.
    """
    out_path_p = Path(out_path)
    out_path_p.parent.mkdir(parents=True, exist_ok=True)

    # Initialize pygame (display + font subsystems).
    if not pygame.get_init():
        pygame.init()
    if not pygame.display.get_init():
        pygame.display.init()
    if not pygame.font.get_init():
        pygame.font.init()

    # Load CSV and build schedule.
    events = load_events(str(csv_path))
    total_reveal_s = duration_s * 0.95  # match REVEAL_FRACTION default
    actions = build_action_schedule(events, total_reveal_s)
    controller = ScriptedController(actions)

    game = Game(
        events=events,
        controller=controller,
        lang=lang,
        anonymous=anonymous,
        duration_s=duration_s,
        reveal_fraction=0.95,
    )

    dt = 1.0 / fps
    total_frames = int(round(fps * duration_s))
    out_w = NATIVE_W * SCALE
    out_h = NATIVE_H * SCALE
    output_surface = pygame.Surface((out_w, out_h))

    with tempfile.TemporaryDirectory(prefix="baby_game_frames_") as frames_dir:
        for i in range(total_frames):
            game.update(dt)
            game.draw(output_surface)
            pygame.image.save(output_surface, os.path.join(frames_dir, f"f{i:05d}.png"))

        # Encode video-only MP4 (ffmpeg command ported from source script).
        video_only = out_path_p.with_name(out_path_p.stem + "_video.mp4")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                str(fps),
                "-i",
                os.path.join(frames_dir, "f%05d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "18",
                "-vf",
                "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                str(video_only),
            ],
            check=True,
            capture_output=True,
        )

    if no_sound:
        # Silent MP4: just rename video-only to the final path.
        if out_path_p.exists():
            out_path_p.unlink()
        os.rename(video_only, out_path_p)
        logger.info("wrote silent mp4: %s", out_path_p)
        return out_path_p

    # Audio path (deferred import so record.py imports cleanly without
    # the audio/ subpackage being present). Phase 4 will implement
    # build_audio / write_wav.
    try:
        from baby_game.audio.plan import build_audio, write_wav  # type: ignore
    except ImportError as exc:  # pragma: no cover - Phase 3 stub
        raise RuntimeError(
            "audio pipeline not yet implemented; use no_sound=True"
        ) from exc

    wav_path = out_path_p.with_suffix(".wav")
    audio = build_audio(actions, duration_s)
    write_wav(str(wav_path), audio)

    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(video_only),
                "-i",
                str(wav_path),
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-shortest",
                str(out_path_p),
            ],
            check=True,
            capture_output=True,
        )
    finally:
        # Always clean up intermediates, even if ffmpeg fails.
        video_only.unlink(missing_ok=True)
        wav_path.unlink(missing_ok=True)
    logger.info("wrote mp4 with audio: %s", out_path_p)
    return out_path_p
