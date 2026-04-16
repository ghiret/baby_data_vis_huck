# Installation

## Prerequisites

- Python 3.12 or newer
- [uv](https://github.com/astral-sh/uv) package manager
- `ffmpeg` (required by `baby-game render` to encode MP4)
- `fonts-dejavu-core` (optional; the HUD falls back to pygame's default
  font if DejaVu is missing)

## Using the devcontainer (recommended)

The supplied `.devcontainer/` preinstalls Python 3.12, `uv`, `ffmpeg`,
and `fonts-dejavu-core`, so you can skip the system-package step below.

1. Open the repository in VS Code.
2. Click **Reopen in Container** when prompted.
3. Wait for the container to build.

## System packages (non-devcontainer)

On Debian/Ubuntu:

```bash
sudo apt update
sudo apt install -y ffmpeg fonts-dejavu-core
```

On macOS:

```bash
brew install ffmpeg
# DejaVu is optional; pygame's default font is used if missing.
```

## Python environment

Install `uv` if you haven't:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then from the repo root:

```bash
uv sync --all-extras
```

This installs the `baby-game` package in editable mode along with the
`dev` and `docs` optional dependency groups. The `baby-game` console
script becomes available inside the `uv` environment.

## Headless (CI) environments

Pygame needs `SDL_VIDEODRIVER=dummy` (and `SDL_AUDIODRIVER=dummy`) when
no display or audio device is available. The test suite sets these in
`tests/conftest.py` before importing pygame. For ad-hoc CI scripts,
export them yourself:

```bash
export SDL_VIDEODRIVER=dummy
export SDL_AUDIODRIVER=dummy
uv run baby-game render --duration 5 --no-sound
```

## Verify the install

```bash
uv run pytest
uv run ruff check
```

Both should report clean runs. Then confirm the CLI resolves:

```bash
uv run baby-game --help
```
