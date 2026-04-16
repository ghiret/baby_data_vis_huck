"""CLI-level integration tests for ``baby-game``.

Covers:

* ``--help`` on the top-level parser and each subcommand (subprocess,
  so we exercise the installed console script exactly as users will).
* End-to-end ``render --duration 1 --no-sound`` against the fixture CSV.
* End-to-end ``preview`` against the fixture CSV.
* ``_apply_output_suffixes`` unit tests.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from baby_game.cli import _apply_output_suffixes

FIXTURE_CSV = Path(__file__).parent / "fixtures" / "mini_data.csv"


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    """Invoke ``baby-game`` via ``python -m`` so tests don't depend on PATH.

    Args:
        *args: Arguments passed to the CLI.

    Returns:
        The completed subprocess.
    """
    return subprocess.run(
        [sys.executable, "-m", "baby_game.cli", *args],
        check=False,
        capture_output=True,
        text=True,
    )


def test_top_level_help() -> None:
    """``baby-game --help`` should exit 0 and mention all subcommands."""
    result = _run_cli("--help")
    assert result.returncode == 0, result.stderr
    assert "render" in result.stdout
    assert "play" in result.stdout
    assert "preview" in result.stdout


@pytest.mark.parametrize("sub", ["render", "play", "preview"])
def test_subcommand_help(sub: str) -> None:
    """Each subcommand should accept ``--help`` and exit 0."""
    result = _run_cli(sub, "--help")
    assert result.returncode == 0, result.stderr
    assert sub in result.stdout or "usage" in result.stdout


def test_render_end_to_end(tmp_path: Path) -> None:
    """``render --duration 1 --no-sound`` produces a non-empty MP4."""
    out_mp4 = tmp_path / "cli_render.mp4"
    result = _run_cli(
        "render",
        "--duration",
        "1",
        "--no-sound",
        "--csv",
        str(FIXTURE_CSV),
        "--out",
        str(out_mp4),
    )
    assert result.returncode == 0, result.stderr
    assert out_mp4.exists()
    assert out_mp4.stat().st_size > 0


def test_preview_end_to_end(tmp_path: Path) -> None:
    """``preview`` produces a PNG file at the requested path."""
    out_png = tmp_path / "cli_preview.png"
    result = _run_cli(
        "preview",
        "--csv",
        str(FIXTURE_CSV),
        "--out",
        str(out_png),
    )
    assert result.returncode == 0, result.stderr
    assert out_png.exists()
    assert out_png.stat().st_size > 0
    # PNG signature: first 8 bytes are 89 50 4E 47 0D 0A 1A 0A.
    with out_png.open("rb") as fh:
        header = fh.read(8)
    assert header == b"\x89PNG\r\n\x1a\n"


def test_apply_output_suffixes_no_op() -> None:
    """English + non-anonymous should leave the path unchanged."""
    out = _apply_output_suffixes("data/output/x.mp4", anonymous=False, lang="en")
    assert out == Path("data/output/x.mp4")


def test_apply_output_suffixes_anonymous() -> None:
    """``anonymous`` should append ``_anonymous`` before the suffix."""
    out = _apply_output_suffixes("a/b/x.mp4", anonymous=True, lang="en")
    assert out == Path("a/b/x_anonymous.mp4")


def test_apply_output_suffixes_lang() -> None:
    """Non-English lang should append ``_<lang>``."""
    out = _apply_output_suffixes("a/b/x.mp4", anonymous=False, lang="es")
    assert out == Path("a/b/x_es.mp4")


def test_apply_output_suffixes_both() -> None:
    """Both flags should combine as ``_anonymous_<lang>``."""
    out = _apply_output_suffixes("a/b/x.mp4", anonymous=True, lang="es")
    assert out == Path("a/b/x_anonymous_es.mp4")
