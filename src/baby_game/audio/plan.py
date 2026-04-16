"""Audio track planning: map scheduled actions onto a single WAV track.

Exposes the two free functions :func:`build_audio` and :func:`write_wav`
that ``record.py`` imports directly. An :class:`AudioPlan` class wraps
them for record-mode use and also exposes :meth:`AudioPlan.as_mixer_sounds`
for live playback via :mod:`pygame.mixer`.
"""

from __future__ import annotations

import wave
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import numpy as np

from baby_game.audio.chiptune import SAMPLE_RATE
from baby_game.audio.sfx import (
    sfx_cry,
    sfx_fart,
    sfx_feed_glug,
    sfx_levelup,
    sfx_lullaby,
    sfx_waterfall,
)
from baby_game.data.schedule import Action

if TYPE_CHECKING:  # pragma: no cover - typing only
    pass


def build_audio(actions: list[Action], duration_s: float) -> np.ndarray:
    """Render the offline WAV track for an action schedule.

    Places each action's sound effects at the appropriate fraction of
    the action's duration (matching the original
    ``make_animation.py`` timing), sums them into a single mono buffer,
    and normalises the peak to ``0.95`` if the raw mix exceeds that.

    Args:
        actions: Chronologically ordered actions from
            :func:`baby_game.data.schedule.build_action_schedule`.
        duration_s: Total animation duration in seconds. The returned
            buffer has length ``int(SAMPLE_RATE * duration_s)``.

    Returns:
        A mono ``float32`` array of normalised samples in ``[-0.95, 0.95]``.
    """
    total_samples = int(SAMPLE_RATE * duration_s)
    track = np.zeros(total_samples, dtype=np.float32)

    def place(sfx: np.ndarray, at_s: float, gain: float = 1.0) -> None:
        start = int(at_s * SAMPLE_RATE)
        end = start + len(sfx)
        if start >= total_samples:
            return
        end = min(end, total_samples)
        track[start:end] += sfx[: end - start] * gain

    for a in actions:
        t = a.type
        start = a.start_s
        dur = a.dur_s
        if t == "sleep":
            # Lullaby starts right after lie-down (0.15 of action).
            place(
                sfx_lullaby(tempo_bps=5.0, volume=0.18),
                start + 0.15 * dur,
                gain=0.7,
            )
            # Wake cry at 0.85.
            place(sfx_cry(), start + 0.85 * dur, gain=0.9)
        elif t == "feed":
            # Cry first (hunger).
            place(sfx_cry(), start + 0.02 * dur, gain=0.9)
            # Glug sweeps.
            place(sfx_feed_glug(), start + 0.35 * dur, gain=0.85)
            place(sfx_feed_glug(), start + 0.65 * dur, gain=0.85)
        elif t == "diaper_pee":
            place(sfx_waterfall(), start + 0.1 * dur, gain=0.8)
        elif t == "diaper_poo":
            place(sfx_fart(), start + 0.1 * dur, gain=0.9)
        elif t == "growth":
            place(sfx_levelup(), start + 0.15 * dur, gain=1.1)

    peak = float(np.max(np.abs(track))) if total_samples > 0 else 0.0
    if peak > 0.95:
        track = track * (0.95 / peak)
    return track


def write_wav(path: str, samples: np.ndarray) -> None:
    """Write a mono 16-bit WAV at :data:`SAMPLE_RATE`.

    Args:
        path: Destination path. The file is overwritten if it exists.
        samples: Mono ``float32`` waveform with values in ``[-1, 1]``.
            Values outside that range are clipped.
    """
    s16 = np.clip(samples * 32767, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(s16.tobytes())


def _float32_to_int16(samples: np.ndarray) -> np.ndarray:
    """Clip ``float32`` samples in ``[-1, 1]`` to ``int16``.

    Args:
        samples: Mono ``float32`` waveform.

    Returns:
        A new ``int16`` array of the same length as ``samples``.
    """
    return np.clip(samples * 32767, -32768, 32767).astype(np.int16)


@dataclass
class AudioPlan:
    """Wrapper exposing both offline (WAV) and live (mixer) audio renders.

    For record mode, use :meth:`build` or :meth:`render_wav` — both call
    :func:`build_audio` / :func:`write_wav`.

    For live mode, call :meth:`as_mixer_sounds` once at startup and hold
    the resulting dict. Each :class:`pygame.mixer.Sound` can be ``.play()``-ed
    when the corresponding action fires. Record mode must NEVER call
    :meth:`as_mixer_sounds` — pre-mixed determinism depends on the offline
    path.

    Attributes:
        actions: Scheduled actions to render.
        duration_s: Total animation duration in seconds.
    """

    actions: list[Action]
    duration_s: float

    def build(self) -> np.ndarray:
        """Render the planned audio track.

        Returns:
            Mono ``float32`` normalised waveform.
        """
        return build_audio(self.actions, self.duration_s)

    def render_wav(self, out_path: str) -> None:
        """Render and write the WAV file to ``out_path``.

        Args:
            out_path: Destination path.
        """
        write_wav(out_path, self.build())

    def as_mixer_sounds(self) -> dict[str, Any]:
        """Pre-convert each sfx to a :class:`pygame.mixer.Sound`.

        The caller is responsible for having initialised the mixer
        beforehand with
        ``pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1)``.
        Live mode uses this method; record mode must not.

        Returns:
            Dictionary keyed by action sub-event name:
            ``"cry"``, ``"lullaby"``, ``"feed_glug"``, ``"waterfall"``,
            ``"fart"``, ``"levelup"``. Values are
            :class:`pygame.mixer.Sound` objects ready for ``.play()``.

        Raises:
            RuntimeError: If the pygame mixer is not initialised.
        """
        import pygame  # local import — keeps record-mode clean

        if not pygame.mixer.get_init():
            raise RuntimeError(
                "pygame.mixer must be initialised before calling "
                "AudioPlan.as_mixer_sounds(); call pygame.mixer.init("
                f"frequency={SAMPLE_RATE}, size=-16, channels=1) first."
            )

        sources: dict[str, np.ndarray] = {
            "cry": sfx_cry(),
            "lullaby": sfx_lullaby(tempo_bps=5.0, volume=0.18),
            "feed_glug": sfx_feed_glug(),
            "waterfall": sfx_waterfall(),
            "fart": sfx_fart(),
            "levelup": sfx_levelup(),
        }
        sounds: dict[str, Any] = {}
        for name, arr in sources.items():
            i16 = _float32_to_int16(arr)
            sounds[name] = pygame.sndarray.make_sound(i16)
        return sounds
