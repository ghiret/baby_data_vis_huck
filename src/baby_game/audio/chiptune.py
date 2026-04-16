"""Chiptune synthesis primitives.

Pure-numpy helpers for generating 8-bit-style waveforms, envelopes,
filters, and MIDI conversions. All generators return ``np.ndarray``
with ``dtype=np.float32``. These primitives are used by :mod:`sfx` to
compose the game's sound effects and by :mod:`plan` to render the
offline WAV track.

The implementations are ported verbatim from the original
``external_code/baby_game_package/make_animation.py`` script.
"""

from __future__ import annotations

import numpy as np

SAMPLE_RATE: int = 44100
"""Audio sample rate (Hz). Mono throughout."""


def square_wave(
    freq: float, dur: float, duty: float = 0.5, volume: float = 0.3
) -> np.ndarray:
    """Generate a square wave.

    Args:
        freq: Frequency in Hz.
        dur: Duration in seconds.
        duty: Duty cycle in ``[0, 1]``. Defaults to ``0.5``.
        volume: Peak amplitude in ``[0, 1]``. Defaults to ``0.3``.

    Returns:
        A ``float32`` array of length ``int(SAMPLE_RATE * dur)`` whose
        values are ``+volume`` or ``-volume``.
    """
    n = int(SAMPLE_RATE * dur)
    t = np.arange(n) / SAMPLE_RATE
    phase = (t * freq) % 1.0
    return np.where(phase < duty, volume, -volume).astype(np.float32)


def triangle_wave(freq: float, dur: float, volume: float = 0.3) -> np.ndarray:
    """Generate a triangle wave.

    Args:
        freq: Frequency in Hz.
        dur: Duration in seconds.
        volume: Peak amplitude in ``[0, 1]``. Defaults to ``0.3``.

    Returns:
        A ``float32`` array of length ``int(SAMPLE_RATE * dur)``.
    """
    n = int(SAMPLE_RATE * dur)
    t = np.arange(n) / SAMPLE_RATE
    phase = (t * freq) % 1.0
    tri = 4 * np.abs(phase - 0.5) - 1
    return (tri * volume).astype(np.float32)


def noise_burst(dur: float, volume: float = 0.2) -> np.ndarray:
    """Generate uniform white noise.

    Args:
        dur: Duration in seconds.
        volume: Peak amplitude in ``[0, 1]``. Defaults to ``0.2``.

    Returns:
        A ``float32`` array of length ``int(SAMPLE_RATE * dur)`` of
        uniformly distributed samples in ``[-volume, volume]``.
    """
    n = int(SAMPLE_RATE * dur)
    return (np.random.uniform(-1, 1, n) * volume).astype(np.float32)


def pitch_sweep(
    f1: float,
    f2: float,
    dur: float,
    duty: float = 0.5,
    volume: float = 0.3,
) -> np.ndarray:
    """Generate a square wave whose frequency glides exponentially.

    Args:
        f1: Start frequency in Hz.
        f2: End frequency in Hz.
        dur: Duration in seconds.
        duty: Duty cycle in ``[0, 1]``. Defaults to ``0.5``.
        volume: Peak amplitude in ``[0, 1]``. Defaults to ``0.3``.

    Returns:
        A ``float32`` array of length ``int(SAMPLE_RATE * dur)``.
    """
    n = int(SAMPLE_RATE * dur)
    t = np.arange(n) / SAMPLE_RATE
    freqs = f1 * (f2 / f1) ** (t / dur)
    phase = np.cumsum(freqs) / SAMPLE_RATE
    phase = phase % 1.0
    return np.where(phase < duty, volume, -volume).astype(np.float32)


def envelope(
    samples: np.ndarray, attack: float = 0.005, release: float = 0.05
) -> np.ndarray:
    """Apply a linear attack-release amplitude envelope.

    Args:
        samples: Input waveform.
        attack: Attack duration in seconds. Defaults to ``0.005``.
        release: Release duration in seconds. Defaults to ``0.05``.

    Returns:
        A new array, same shape as ``samples``, with the envelope
        multiplied in.
    """
    n = len(samples)
    env = np.ones(n, dtype=np.float32)
    a = min(int(SAMPLE_RATE * attack), n)
    r = min(int(SAMPLE_RATE * release), n - a)
    if a > 0:
        env[:a] = np.linspace(0, 1, a)
    if r > 0:
        env[-r:] = np.linspace(1, 0, r)
    return samples * env


def lowpass(samples: np.ndarray, cutoff: float) -> np.ndarray:
    """Apply a single-pole RC low-pass filter.

    Args:
        samples: Input waveform.
        cutoff: Cutoff frequency in Hz. If not inside
            ``(0, SAMPLE_RATE/2)`` the input is returned unchanged.

    Returns:
        A new ``float32`` array containing the filtered samples.
    """
    if cutoff <= 0 or cutoff >= SAMPLE_RATE / 2:
        return samples
    rc = 1.0 / (2 * np.pi * cutoff)
    dt = 1.0 / SAMPLE_RATE
    alpha = dt / (rc + dt)
    out = np.zeros_like(samples)
    prev = 0.0
    for i in range(len(samples)):
        prev = prev + alpha * (samples[i] - prev)
        out[i] = prev
    return out


def midi_to_freq(m: float) -> float:
    """Convert a MIDI note number to frequency in Hz.

    Args:
        m: MIDI note number (A4 = 69 → 440 Hz).

    Returns:
        Frequency in Hz.
    """
    return 440.0 * (2 ** ((m - 69) / 12.0))
