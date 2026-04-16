"""End-to-end smoke test for the Game record path.

Runs the :func:`baby_game.record.record` function on the fixture CSV
for one second (30 frames) with ``no_sound=True`` and asserts that a
valid MP4 is produced at the expected resolution and frame count.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from baby_game.config import NATIVE_H, NATIVE_W, SCALE
from baby_game.record import record

FIXTURE_CSV = Path(__file__).parent / "fixtures" / "mini_data.csv"


def _have_ffprobe() -> bool:
    """Return ``True`` if ``ffprobe`` is on PATH."""
    return shutil.which("ffprobe") is not None


@pytest.mark.skipif(
    not _have_ffprobe(), reason="ffprobe is required for this smoke test"
)
def test_smoke_record_no_sound_produces_30_frame_mp4(tmp_path: Path) -> None:
    """Record 1 s at 30 fps with ``no_sound`` and verify ffprobe output.

    Expected: MP4 exists, is non-empty, has 30 video frames at
    ``NATIVE_W*SCALE x NATIVE_H*SCALE``.
    """
    out_mp4 = tmp_path / "smoke.mp4"
    result = record(
        FIXTURE_CSV,
        out_mp4,
        duration_s=1.0,
        fps=30,
        no_sound=True,
    )

    assert result == out_mp4
    assert out_mp4.exists()
    assert out_mp4.stat().st_size > 0

    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-count_frames",
            "-show_entries",
            "stream=nb_read_frames,width,height,codec_type",
            "-print_format",
            "json",
            str(out_mp4),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(probe.stdout)
    streams = data.get("streams", [])
    assert len(streams) == 1, f"expected 1 video stream, got {streams!r}"
    s = streams[0]
    assert s["codec_type"] == "video"
    assert int(s["width"]) == NATIVE_W * SCALE
    assert int(s["height"]) == NATIVE_H * SCALE
    assert int(s["nb_read_frames"]) == 30


@pytest.mark.skipif(
    not _have_ffprobe(), reason="ffprobe is required for this smoke test"
)
def test_smoke_record_no_sound_has_no_audio_stream(tmp_path: Path) -> None:
    """Verify the ``no_sound`` path produces an MP4 with no audio stream."""
    out_mp4 = tmp_path / "silent.mp4"
    record(
        FIXTURE_CSV,
        out_mp4,
        duration_s=1.0,
        fps=30,
        no_sound=True,
    )

    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=codec_type",
            "-print_format",
            "json",
            str(out_mp4),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(probe.stdout)
    assert data.get("streams", []) == []


@pytest.mark.skipif(
    not _have_ffprobe(), reason="ffprobe is required for this smoke test"
)
def test_smoke_record_with_audio_has_audio_stream(tmp_path: Path) -> None:
    """Record with audio enabled and verify the MP4 contains an audio stream."""
    out_mp4 = tmp_path / "with_audio.mp4"
    result = record(
        FIXTURE_CSV,
        out_mp4,
        duration_s=1.0,
        fps=30,
        no_sound=False,
    )

    assert result == out_mp4
    assert out_mp4.exists()
    assert out_mp4.stat().st_size > 0

    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "csv=p=0",
            str(out_mp4),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert probe.stdout.strip() == "audio"

    # Also confirm the intermediate WAV / video-only files were cleaned up.
    assert not out_mp4.with_suffix(".wav").exists()
    assert not out_mp4.with_name(out_mp4.stem + "_video.mp4").exists()
