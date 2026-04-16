"""Command-line entry point for ``baby-game``.

Exposes three subcommands:

* ``render``  -- headless MP4 render (delegates to :mod:`baby_game.record`).
* ``play``    -- windowed live mode (delegates to :mod:`baby_game.live`).
* ``preview`` -- PNG grid of representative frames
  (delegates to :mod:`baby_game.preview`).
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from baby_game.config import DURATION_SEC

DEFAULT_CSV: str = "data/data.csv"
"""Default CSV path (relative to the process cwd)."""

DEFAULT_OUT_MP4: str = "data/output/baby_game.mp4"
"""Default MP4 output path."""

DEFAULT_OUT_PREVIEW: str = "data/output/baby_game_preview.png"
"""Default preview PNG output path."""


def _apply_output_suffixes(base: str | Path, *, anonymous: bool, lang: str) -> Path:
    """Apply ``_anonymous`` and ``_es`` suffixes to the output stem.

    Matches the source script convention (``make_animation.py``):
    ``baby_game.mp4 → baby_game_anonymous_es.mp4`` when both flags are
    set. If neither applies the path is returned unchanged.

    Args:
        base: Default output path.
        anonymous: If ``True``, append ``_anonymous``.
        lang: Language code; appends ``_<lang>`` when not ``"en"``.

    Returns:
        The suffixed path.
    """
    p = Path(base)
    parts: list[str] = []
    if anonymous:
        parts.append("anonymous")
    if lang != "en":
        parts.append(lang)
    if not parts:
        return p
    suffix = "_" + "_".join(parts)
    return p.with_name(p.stem + suffix + p.suffix)


def _cmd_render(args: argparse.Namespace) -> None:
    """Handle ``baby-game render``.

    Args:
        args: Parsed argparse namespace.
    """
    # Local import so ``baby-game --help`` doesn't pay pygame import cost.
    from baby_game.record import record

    out_path: Path
    if args.out is None:
        out_path = _apply_output_suffixes(
            DEFAULT_OUT_MP4, anonymous=args.anonymous, lang=args.lang
        )
    else:
        out_path = Path(args.out)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    record(
        args.csv,
        out_path,
        duration_s=float(args.duration),
        no_sound=args.no_sound,
        anonymous=args.anonymous,
        lang=args.lang,
    )


def _cmd_play(args: argparse.Namespace) -> None:
    """Handle ``baby-game play``.

    Args:
        args: Parsed argparse namespace.
    """
    from baby_game.live import run

    run(args.csv, lang=args.lang, speed=float(args.speed))


def _cmd_preview(args: argparse.Namespace) -> None:
    """Handle ``baby-game preview``.

    Args:
        args: Parsed argparse namespace.
    """
    from baby_game.preview import make_preview

    out_path: Path
    if args.out is None:
        out_path = _apply_output_suffixes(
            DEFAULT_OUT_PREVIEW, anonymous=args.anonymous, lang=args.lang
        )
    else:
        out_path = Path(args.out)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    make_preview(
        args.csv,
        out_path,
        lang=args.lang,
        anonymous=args.anonymous,
    )


def _build_parser() -> argparse.ArgumentParser:
    """Construct the top-level argument parser.

    Returns:
        Configured :class:`argparse.ArgumentParser`.
    """
    parser = argparse.ArgumentParser(
        prog="baby-game",
        description="Pixel-art baby-tracker visualiser.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # render
    p_render = sub.add_parser("render", help="Render an MP4 headlessly.")
    p_render.add_argument("--csv", default=DEFAULT_CSV, help="CSV input path")
    p_render.add_argument(
        "--out",
        default=None,
        help=(
            "MP4 output path (default: data/output/baby_game.mp4 with "
            "_anonymous/_es suffixes applied)"
        ),
    )
    p_render.add_argument(
        "--lang",
        default="en",
        choices=["en", "es"],
        help="Language code",
    )
    p_render.add_argument(
        "--anonymous",
        action="store_true",
        help="Hide dates (use DAY N instead)",
    )
    p_render.add_argument(
        "--no-sound",
        action="store_true",
        help="Render a silent MP4 (skip WAV synthesis and audio mux)",
    )
    p_render.add_argument(
        "--duration",
        type=float,
        default=float(DURATION_SEC),
        help=f"Duration in seconds (default: {DURATION_SEC})",
    )
    p_render.set_defaults(func=_cmd_render)

    # play
    p_play = sub.add_parser("play", help="Open a window and play interactively.")
    p_play.add_argument("--csv", default=DEFAULT_CSV, help="CSV input path")
    p_play.add_argument(
        "--lang", default="en", choices=["en", "es"], help="Language code"
    )
    p_play.add_argument(
        "--speed",
        type=float,
        default=1.0,
        help="Speed multiplier for dt each frame",
    )
    p_play.set_defaults(func=_cmd_play)

    # preview
    p_prev = sub.add_parser(
        "preview", help="Render a PNG grid of representative frames."
    )
    p_prev.add_argument("--csv", default=DEFAULT_CSV, help="CSV input path")
    p_prev.add_argument(
        "--out",
        default=None,
        help=(
            "PNG output path (default: data/output/baby_game_preview.png "
            "with _anonymous/_es suffixes applied)"
        ),
    )
    p_prev.add_argument(
        "--lang", default="en", choices=["en", "es"], help="Language code"
    )
    p_prev.add_argument(
        "--anonymous", action="store_true", help="Hide dates (use DAY N instead)"
    )
    p_prev.set_defaults(func=_cmd_preview)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for the ``baby-game`` console script.

    Args:
        argv: Optional argument vector; defaults to ``sys.argv[1:]``.

    Returns:
        Process exit code (``0`` on success).
    """
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = _build_parser()
    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
