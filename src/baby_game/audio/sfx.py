"""Game sound effects built from chiptune primitives.

Each ``sfx_*`` function returns a ``float32`` mono waveform sampled at
:data:`baby_game.audio.chiptune.SAMPLE_RATE`. The implementations are
ported verbatim from ``external_code/baby_game_package/make_animation.py``.
"""

from __future__ import annotations

import numpy as np

from baby_game.audio.chiptune import (
    SAMPLE_RATE,
    envelope,
    lowpass,
    midi_to_freq,
    noise_burst,
    pitch_sweep,
    square_wave,
    triangle_wave,
)

# Brahms Lullaby opening phrase: (midi note, beats).
_BRAHMS: list[tuple[int, float]] = [
    (67, 0.5),
    (67, 0.5),
    (69, 1.0),
    (67, 1.0),
    (72, 1.0),
    (71, 2.0),
    (67, 0.5),
    (67, 0.5),
    (69, 1.0),
    (67, 1.0),
    (74, 1.0),
    (72, 2.0),
]


def sfx_lullaby(tempo_bps: float = 4.5, volume: float = 0.22) -> np.ndarray:
    """Short triangle-wave rendition of Brahms' Lullaby.

    Args:
        tempo_bps: Beats per second. Defaults to ``4.5``.
        volume: Peak amplitude per note in ``[0, 1]``.

    Returns:
        A ``float32`` array containing the lullaby.
    """
    parts: list[np.ndarray] = []
    for midi, beats in _BRAHMS:
        dur = beats / tempo_bps
        freq = midi_to_freq(midi - 12)
        note = triangle_wave(freq, dur * 0.9, volume=volume)
        note = envelope(note, 0.01, min(0.2, dur * 0.5))
        gap = np.zeros(int(SAMPLE_RATE * dur * 0.1), dtype=np.float32)
        parts.append(note)
        parts.append(gap)
    return np.concatenate(parts)


def sfx_feed_glug() -> np.ndarray:
    """Three descending ``glug`` pitch sweeps for feeding.

    Returns:
        A ``float32`` array containing the effect.
    """
    parts: list[np.ndarray] = []
    for base, det in [(280, 200), (260, 185), (240, 170)]:
        g = pitch_sweep(base, det, 0.09, 0.5, 0.28)
        g = envelope(g, 0.005, 0.04)
        parts.append(g)
        parts.append(np.zeros(int(SAMPLE_RATE * 0.04), dtype=np.float32))
    return np.concatenate(parts)


def sfx_waterfall() -> np.ndarray:
    """Filtered-noise waterfall for the pee diaper action.

    Returns:
        A ``float32`` array containing the effect.
    """
    dur = 0.55
    n = noise_burst(dur, 1.0)
    filt = lowpass(n, 2200)
    nn = len(filt)
    env = np.ones(nn, dtype=np.float32)
    swell = int(SAMPLE_RATE * 0.08)
    fade = int(SAMPLE_RATE * 0.2)
    env[:swell] = np.linspace(0, 1, swell)
    env[-fade:] = np.linspace(1, 0, fade)
    t = np.arange(nn) / SAMPLE_RATE
    rumble = 0.08 * np.sin(2 * np.pi * 80 * t).astype(np.float32)
    return (filt * env * 0.35 + rumble * env).astype(np.float32)


def sfx_fart() -> np.ndarray:
    """Low, raspy fart for the poo diaper action.

    Returns:
        A ``float32`` array containing the effect.
    """
    dur = 0.38
    n = int(SAMPLE_RATE * dur)
    t = np.arange(n) / SAMPLE_RATE
    base = 95 + 15 * np.sin(2 * np.pi * 7 * t)
    base = base - 20 * (t / dur)
    phase = np.cumsum(base) / SAMPLE_RATE
    phase = phase % 1.0
    duty = 0.3 + 0.2 * np.sin(2 * np.pi * 11 * t)
    square = np.where(phase < duty, 0.35, -0.35).astype(np.float32)
    rasp = noise_burst(dur, 0.08)
    combined = square + rasp
    env = np.ones(n, dtype=np.float32)
    attack = int(SAMPLE_RATE * 0.01)
    release = int(SAMPLE_RATE * 0.08)
    env[:attack] = np.linspace(0, 1, attack)
    env[-release:] = np.linspace(1, 0, release)
    return combined * env


def sfx_cry() -> np.ndarray:
    """Short 8-bit baby cry: two quick descending wails.

    Returns:
        A ``float32`` array containing the effect.
    """
    parts: list[np.ndarray] = []
    for _ in range(2):
        up = pitch_sweep(700, 1000, 0.10, 0.5, 0.24)
        up = envelope(up, 0.01, 0.02)
        dn = pitch_sweep(1000, 500, 0.18, 0.5, 0.24)
        dn = envelope(dn, 0.005, 0.08)
        parts.append(up)
        parts.append(dn)
        parts.append(np.zeros(int(SAMPLE_RATE * 0.06), dtype=np.float32))
    return np.concatenate(parts)


def sfx_levelup() -> np.ndarray:
    """Rising four-note arpeggio (C E G C) for the growth event.

    Returns:
        A ``float32`` array containing the effect.
    """
    notes = [523, 659, 784, 1047]  # C E G C
    parts: list[np.ndarray] = []
    for f in notes:
        s = square_wave(f, 0.11, 0.5, 0.28)
        s = envelope(s, 0.002, 0.03)
        parts.append(s)
    return np.concatenate(parts)
