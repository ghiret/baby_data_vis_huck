"""Audio track planning: map scheduled actions onto a single WAV track.

Exposes the two free functions :func:`build_audio` and :func:`write_wav`
that ``record.py`` imports directly. An :class:`AudioPlan` class wraps
them for future live-mode use but the free functions are the locked
contract.
"""

from __future__ import annotations

import wave
from dataclasses import dataclass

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


@dataclass
class AudioPlan:
    """Thin wrapper around :func:`build_audio` / :func:`write_wav`.

    Currently used only by record mode. A future live-mode implementation
    (Phase 5) will add an ``as_mixer_sounds()`` method to pre-convert
    each sfx to a ``pygame.mixer.Sound``.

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
