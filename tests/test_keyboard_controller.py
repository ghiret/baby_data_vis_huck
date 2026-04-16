"""Unit tests for :class:`baby_game.controllers.keyboard.KeyboardController`.

Covers key mapping, action queueing, non-overlap placement, and the
"no-key-pressed" baseline.
"""

from __future__ import annotations

import pygame
import pytest

from baby_game.config import ACTION_DURATIONS
from baby_game.controllers.keyboard import KeyboardController


@pytest.fixture
def controller() -> KeyboardController:
    """Return a fresh :class:`KeyboardController`."""
    return KeyboardController()


def _keydown(key: int) -> pygame.event.Event:
    """Construct a synthetic ``KEYDOWN`` pygame event.

    Args:
        key: The pygame key constant.

    Returns:
        A :class:`pygame.event.Event` with ``type == pygame.KEYDOWN``.
    """
    return pygame.event.Event(pygame.KEYDOWN, {"key": key})


def test_no_events_returns_none(controller: KeyboardController) -> None:
    """Without any key events the controller should return ``None``."""
    assert controller.current_action(0.0) is None
    assert controller.next_action(1.5) is None


def test_space_queues_feed_action(controller: KeyboardController) -> None:
    """Space key should synthesize a ``feed`` action at ``current_t``."""
    controller.handle_event(_keydown(pygame.K_SPACE), current_t=2.0)

    action = controller.current_action(2.1)
    assert action is not None
    assert action.type == "feed"
    assert action.start_s == 2.0
    assert action.dur_s == ACTION_DURATIONS["feed"]
    assert action.event.type == "Feed"


@pytest.mark.parametrize(
    ("key", "expected_type"),
    [
        (pygame.K_SPACE, "feed"),
        (pygame.K_f, "feed"),
        (pygame.K_s, "sleep"),
        (pygame.K_d, "diaper_pee"),
        (pygame.K_p, "diaper_poo"),
        (pygame.K_g, "growth"),
    ],
)
def test_key_mapping(
    controller: KeyboardController, key: int, expected_type: str
) -> None:
    """Each mapped key should produce an action of the expected type."""
    controller.handle_event(_keydown(key), current_t=0.0)
    action = controller.current_action(0.1)
    assert action is not None
    assert action.type == expected_type


def test_unmapped_key_ignored(controller: KeyboardController) -> None:
    """Keys not in the map (e.g. ``K_a``) should not queue actions."""
    controller.handle_event(_keydown(pygame.K_a), current_t=0.5)
    assert controller.current_action(0.6) is None
    assert controller.actions == []


def test_non_keydown_event_ignored(controller: KeyboardController) -> None:
    """``KEYUP`` / ``QUIT`` events should be ignored."""
    keyup = pygame.event.Event(pygame.KEYUP, {"key": pygame.K_SPACE})
    controller.handle_event(keyup, current_t=0.0)
    controller.handle_event(pygame.event.Event(pygame.QUIT, {}), current_t=0.0)
    assert controller.actions == []


def test_consecutive_actions_do_not_overlap(
    controller: KeyboardController,
) -> None:
    """A second keypress while an action is in-flight queues after the first."""
    controller.handle_event(_keydown(pygame.K_s), current_t=0.0)
    # Sleep duration is 2.2s; pressing Feed at 1.0s should push start
    # to 2.2s (end of sleep), not 1.0s.
    controller.handle_event(_keydown(pygame.K_SPACE), current_t=1.0)

    assert len(controller.actions) == 2
    sleep_a, feed_a = controller.actions
    assert sleep_a.type == "sleep"
    assert sleep_a.start_s == 0.0
    assert feed_a.type == "feed"
    assert feed_a.start_s == pytest.approx(sleep_a.start_s + sleep_a.dur_s)


def test_current_action_window_exclusive_end(
    controller: KeyboardController,
) -> None:
    """``current_action`` should treat the end time as exclusive."""
    controller.handle_event(_keydown(pygame.K_SPACE), current_t=0.0)
    feed = controller.actions[0]
    end = feed.start_s + feed.dur_s

    assert controller.current_action(feed.start_s) is feed
    assert controller.current_action(end - 1e-6) is feed
    assert controller.current_action(end) is None
    assert controller.current_action(end + 1.0) is None
