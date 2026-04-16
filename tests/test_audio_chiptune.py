"""Tests for :mod:`baby_game.audio.chiptune` primitives.

Verifies dtype, length, amplitude bounds, envelope shape, low-pass
attenuation, and the MIDI-to-frequency reference point.
"""

from __future__ import annotations

import numpy as np
import pytest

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


@pytest.mark.parametrize(
    "factory",
    [
        lambda: square_wave(440, 0.1),
        lambda: triangle_wave(440, 0.1),
        lambda: noise_burst(0.1),
        lambda: pitch_sweep(200, 800, 0.1),
    ],
    ids=["square", "triangle", "noise", "sweep"],
)
def test_primitive_length_matches_duration(factory) -> None:
    """All 0.1 s primitives should have ``SAMPLE_RATE * 0.1`` samples."""
    samples = factory()
    expected = int(SAMPLE_RATE * 0.1)
    assert len(samples) == expected == 4410


@pytest.mark.parametrize(
    "factory",
    [
        lambda: square_wave(440, 0.05),
        lambda: triangle_wave(440, 0.05),
        lambda: noise_burst(0.05),
        lambda: pitch_sweep(200, 800, 0.05),
    ],
    ids=["square", "triangle", "noise", "sweep"],
)
def test_primitive_dtype_is_float32(factory) -> None:
    """All primitives return ``np.float32`` arrays."""
    samples = factory()
    assert samples.dtype == np.float32


@pytest.mark.parametrize(
    "factory",
    [
        lambda: square_wave(440, 0.05, volume=0.9),
        lambda: triangle_wave(440, 0.05, volume=0.9),
        lambda: noise_burst(0.05, volume=0.9),
        lambda: pitch_sweep(200, 800, 0.05, volume=0.9),
    ],
    ids=["square", "triangle", "noise", "sweep"],
)
def test_primitive_amplitude_within_pm1(factory) -> None:
    """Amplitude of any primitive stays inside ``[-1, 1]``."""
    samples = factory()
    assert float(np.max(np.abs(samples))) <= 1.0


def test_square_wave_values_are_exactly_plus_or_minus_volume() -> None:
    """A square wave only takes the values ``+volume`` or ``-volume``."""
    samples = square_wave(440, 0.01, duty=0.5, volume=0.4)
    uniq = np.unique(samples)
    assert sorted(float(v) for v in np.round(uniq, 6)) == pytest.approx([-0.4, 0.4])


def test_envelope_starts_and_ends_at_zero() -> None:
    """With attack>0 and release>0 the envelope's endpoints are zero."""
    raw = np.ones(int(SAMPLE_RATE * 0.2), dtype=np.float32)
    shaped = envelope(raw, attack=0.01, release=0.05)
    assert float(shaped[0]) == pytest.approx(0.0, abs=1e-6)
    assert float(shaped[-1]) == pytest.approx(0.0, abs=1e-6)
    # Middle sample should be at full amplitude.
    mid = len(shaped) // 2
    assert float(shaped[mid]) == pytest.approx(1.0, abs=1e-6)


def test_envelope_returns_same_length() -> None:
    """Envelope preserves the input length."""
    raw = np.ones(1000, dtype=np.float32)
    shaped = envelope(raw, attack=0.001, release=0.001)
    assert len(shaped) == len(raw)


def test_lowpass_attenuates_high_frequency_signal() -> None:
    """A 100 Hz cutoff strongly attenuates a 1 kHz tone."""
    sig = triangle_wave(1000, 0.2, volume=1.0)
    filtered = lowpass(sig, cutoff=100)
    raw_peak = float(np.max(np.abs(sig)))
    filt_peak = float(np.max(np.abs(filtered[SAMPLE_RATE // 20 :])))
    assert raw_peak > 0.5  # sanity
    assert filt_peak < 0.2 * raw_peak


def test_lowpass_passthrough_for_out_of_range_cutoff() -> None:
    """Cutoff <= 0 or >= Nyquist returns the input array untouched."""
    sig = triangle_wave(500, 0.05, volume=0.5)
    assert lowpass(sig, cutoff=0) is sig
    assert lowpass(sig, cutoff=SAMPLE_RATE) is sig


def test_midi_to_freq_a4_is_440_hz() -> None:
    """MIDI 69 (A4) maps to exactly 440 Hz."""
    assert midi_to_freq(69) == 440.0


def test_midi_to_freq_octave_doubles() -> None:
    """A 12-semitone step doubles the frequency."""
    assert midi_to_freq(81) == pytest.approx(880.0)
    assert midi_to_freq(57) == pytest.approx(220.0)


def test_pitch_sweep_length_matches_duration() -> None:
    """Pitch sweep length matches ``int(SAMPLE_RATE * dur)``."""
    s = pitch_sweep(200, 800, 0.3)
    assert len(s) == int(SAMPLE_RATE * 0.3)
