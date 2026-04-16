"""Shared pytest fixtures and environment setup.

Sets ``SDL_VIDEODRIVER=dummy`` and ``SDL_AUDIODRIVER=dummy`` *before*
pygame is imported by any test module, so pygame runs headlessly in CI
and local environments without a display or audio device.
"""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402  (must come after the env-var assignments)


def pytest_configure(config: object) -> None:  # noqa: ARG001
    """Initialize pygame once for the whole test session.

    Args:
        config: The pytest config object (unused).
    """
    if not pygame.get_init():
        pygame.init()
    if not pygame.display.get_init():
        pygame.display.init()
    if not pygame.font.get_init():
        pygame.font.init()
