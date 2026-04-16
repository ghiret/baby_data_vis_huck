"""Smoke tests for :mod:`baby_game.live`.

``live.run`` blocks on an event loop and needs a real display, so we
can't exercise it end-to-end in CI. These tests only check the module
imports cleanly and exposes the expected public signature.
"""

from __future__ import annotations

import inspect


def test_live_module_imports() -> None:
    """The module must import cleanly under ``SDL_VIDEODRIVER=dummy``."""
    from baby_game import live

    assert hasattr(live, "run")
    assert callable(live.run)


def test_run_signature() -> None:
    """``run`` should accept ``csv_path``, ``lang`` and ``speed``."""
    from baby_game.live import run

    sig = inspect.signature(run)
    params = sig.parameters
    assert "csv_path" in params
    assert "lang" in params
    assert "speed" in params
    assert params["lang"].default == "en"
    assert params["speed"].default == 1.0
