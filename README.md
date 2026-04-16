# baby-game

A pixel-art [pygame](https://www.pygame.org/) animation driven by a
baby-tracker CSV export. Renders feeds, naps, diapers, and growth events
as a tiny "Pokemon-style" scene — a baby sprite in a nursery, with a HUD
showing running totals and a battle card narrating each action.

The deliverable is a shareable MP4. A live windowed play mode and a
quick-iteration preview grid are available too.

![preview](docs/images/preview.png)

## Features

- Three output modes (`render`, `play`, `preview`) from a single `baby-game` CLI.
- Deterministic headless MP4 render: fixed `dt = 1/FPS`, offline WAV mux.
- Interactive play mode with a keyboard controller.
- Chiptune audio synthesized from numpy primitives (no samples bundled).
- English and Spanish HUD / battle-card text.
- Anonymous mode (`DAY N` instead of real dates).

## Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) package manager
- `ffmpeg` (for the render subcommand) — bundled in the devcontainer
- `fonts-dejavu-core` (for the HUD monospace font) — bundled in the devcontainer

Non-devcontainer users need to install `ffmpeg` and `fonts-dejavu-core`
manually (e.g., `apt install ffmpeg fonts-dejavu-core` on Debian/Ubuntu,
or `brew install ffmpeg` on macOS — the HUD will fall back to the
default pygame font if DejaVu is missing).

## Installation

```bash
# Clone and enter the repo, then:
uv sync --all-extras
```

This installs the package in editable mode along with the dev and docs
extras. The `baby-game` console script becomes available inside the
`uv` environment.

## Usage

The CLI exposes three subcommands:

### `baby-game render` — produce an MP4

```bash
baby-game render [--csv PATH] [--out PATH] [--lang en|es] \
                 [--anonymous] [--no-sound] [--duration SEC]
```

Defaults: `--csv data/data.csv`, output at `data/output/baby_game.mp4`,
`--lang en`, duration 600 s.

Examples:

```bash
# Default 10-minute render with audio.
baby-game render

# Silent 5-second smoke render.
baby-game render --duration 5 --no-sound

# Spanish, anonymous (produces data/output/baby_game_anonymous_es.mp4).
baby-game render --lang es --anonymous
```

### `baby-game play` — interactive window

```bash
baby-game play [--csv PATH] [--lang en|es] [--speed 1.0]
```

Opens a pygame window sized `NATIVE_W * SCALE` x `NATIVE_H * SCALE`
(960x640 by default). Actions are triggered by keypresses (the bot is
replaced by a `KeyboardController`).

Key map:

| Key | Action |
|---|---|
| `Space` / `F` | Feed |
| `S` | Sleep |
| `D` | Diaper (pee) |
| `P` | Diaper (poo) |
| `G` | Growth |
| `Esc` | Quit |

The HUD still reads events from the CSV for totals and date labels;
only the action playback is keyboard-driven.

### `baby-game preview` — 2x3 PNG grid

```bash
baby-game preview [--csv PATH] [--out PATH] [--lang en|es] [--anonymous]
```

Renders one idle frame plus a representative mid-action frame for each
action type in the schedule, lays them out in a 2x3 grid scaled 2x, and
writes a PNG. Useful for quick visual iteration without waiting for a
full MP4 encode. The preview image at the top of this README was
generated with:

```bash
baby-game preview --csv tests/fixtures/mini_data.csv --out docs/images/preview.png
```

### Output-path suffix convention

When `--out` is omitted, `baby-game` applies suffixes to the default
output stem to keep multiple runs distinct:

| Flags | Output filename |
|---|---|
| (default) | `baby_game.mp4` |
| `--anonymous` | `baby_game_anonymous.mp4` |
| `--lang es` | `baby_game_es.mp4` |
| `--anonymous --lang es` | `baby_game_anonymous_es.mp4` |

The same rule applies to `preview` (default stem `baby_game_preview.png`).
This behavior lives in `baby_game.cli._apply_output_suffixes` and
mirrors the naming convention of the original `make_animation.py`.

## CSV format

The CSV is a Baby Tracker app export. Columns used:

| Column | Contents |
|---|---|
| `Type` | `Feed`, `Sleep`, `Diaper`, or `Growth` |
| `Start` | Start datetime, `YYYY-MM-DD HH:MM` |
| `End` | Optional end datetime (used for `Sleep` to compute minutes) |
| `Duration` | Free-form; for diapers the Tracker app encodes the color here (rarely used) |
| `Start Condition` | `Formula`/`Breast` for feeds; `<kg> kg` for growth |
| `Start Location` | e.g. `Bottle` |
| `End Condition` | `<n>ml` for feeds; `Pee:*` / `Poo:*` for diapers |
| `Notes` | Free-form |

The parser lives in `baby_game.data.loader`; see
`tests/fixtures/mini_data.csv` for a tiny working example covering all
event types.

### Default paths

- Input: `data/data.csv` (gitignored — put your export there).
- Output: `data/output/` (gitignored — generated MP4s and PNGs land here).

## Tuning

Most visual / timing knobs live in `src/baby_game/config.py`:

| Constant | Default | Meaning |
|---|---|---|
| `NATIVE_W` / `NATIVE_H` | 240 / 160 | Native render resolution |
| `SCALE` | 4 | Nearest-neighbor upscale factor |
| `FPS` | 30 | Frame rate |
| `DURATION_SEC` | 600 | Default animation duration |
| `REVEAL_FRACTION` | 0.95 | Fraction of duration used for event reveal |
| `ACTION_DURATIONS` | dict | Seconds each action takes on screen |
| `PAL` | dict | Named RGB palette shared across sprites + HUD |

Edit the file to rescale, re-palette, or change per-action pacing.

## Development

```bash
# Run the test suite
uv run pytest

# Lint + format
uv run ruff check
uv run ruff format

# Serve docs locally (hot reload)
uv run mkdocs serve

# Build docs statically
uv run mkdocs build
```

CI tests use `SDL_VIDEODRIVER=dummy` / `SDL_AUDIODRIVER=dummy` so pygame
runs without a display or audio device. The fixture at
`tests/fixtures/mini_data.csv` is a hand-crafted ~15-row CSV covering
every event type.

## License

MIT — see [LICENSE](LICENSE).
