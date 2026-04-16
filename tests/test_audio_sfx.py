"""Tests for :mod:`baby_game.audio.sfx` effects.

Verifies dtype, amplitude bounds, non-empty output, and that each
effect has a reasonable duration.
"""

from __future__ import annotations

import numpy as np
import pytest

from baby_game.audio.chiptune import SAMPLE_RATE
from baby_game.audio.sfx import (
    sfx_cry,
    sfx_fart,
    sfx_feed_glug,
    sfx_levelup,
    sfx_lullaby,
    sfx_waterfall,
)


@pytest.mark.parametrize(
    "factory",
    [sfx_lullaby, sfx_feed_glug, sfx_waterfall, sfx_fart, sfx_cry, sfx_levelup],
    ids=["lullaby", "feed_glug", "waterfall", "fart", "cry", "levelup"],
)
def test_sfx_returns_non_empty_float32(factory) -> None:
    """Every ``sfx_*`` returns a non-empty ``float32`` array."""
    samples = factory()
    assert isinstance(samples, np.ndarray)
    assert samples.dtype == np.float32
    assert len(samples) > 0


@pytest.mark.parametrize(
    "factory",
    [sfx_lullaby, sfx_feed_glug, sfx_waterfall, sfx_fart, sfx_cry, sfx_levelup],
    ids=["lullaby", "feed_glug", "waterfall", "fart", "cry", "levelup"],
)
def test_sfx_amplitude_within_pm1(factory) -> None:
    """Every ``sfx_*`` stays in the ``[-1, 1]`` amplitude range."""
    samples = factory()
    assert float(np.max(np.abs(samples))) <= 1.0


def test_sfx_lullaby_is_seconds_long() -> None:
    """The Brahms lullaby runs for a handful of seconds."""
    samples = sfx_lullaby()
    dur = len(samples) / SAMPLE_RATE
    assert dur > 1.0
    assert dur < 15.0


def test_sfx_cry_duration_around_0_7_s() -> None:
    """The baby cry lasts ~0.7 s (two wails + gaps)."""
    samples = sfx_cry()
    dur = len(samples) / SAMPLE_RATE
    assert 0.5 < dur < 1.0


def test_sfx_fart_duration_around_0_4_s() -> None:
    """The fart lasts ~0.38 s (matches source dur constant)."""
    samples = sfx_fart()
    dur = len(samples) / SAMPLE_RATE
    assert 0.3 < dur < 0.5


def test_sfx_waterfall_duration_around_0_55_s() -> None:
    """Waterfall matches the hard-coded 0.55 s duration."""
    samples = sfx_waterfall()
    dur = len(samples) / SAMPLE_RATE
    assert 0.5 < dur < 0.65


def test_sfx_levelup_four_notes() -> None:
    """Level-up is 4 notes * 0.11 s each ~= 0.44 s."""
    samples = sfx_levelup()
    dur = len(samples) / SAMPLE_RATE
    assert 0.35 < dur < 0.55
