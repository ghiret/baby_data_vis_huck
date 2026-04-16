# baby-game

`baby-game` is a pixel-art [pygame](https://www.pygame.org/) animation
driven by a baby-tracker CSV export. A `ScriptedController` drives a
`Baby` sprite through feed / sleep / diaper / growth actions at a
compressed pace; the scene, HUD, and battle card narrate each event.
The default output is a 10-minute MP4, but a live-play window and a
fast PNG preview grid are also available.

## Quick links

- [Installation](getting-started/installation.md)
- [Quickstart](getting-started/quickstart.md)
- [API reference](api/index.md)
- [Contributing](contributing.md)

## At a glance

| Subcommand | Purpose |
|---|---|
| `baby-game render` | Produce an MP4 headlessly |
| `baby-game play` | Open an interactive pygame window (keyboard-driven) |
| `baby-game preview` | Render a 2x3 PNG grid of representative frames |

The project package layout lives under
[`src/baby_game/`](api/index.md). The CLI entry point is defined by the
`[project.scripts]` table in `pyproject.toml` and points at
`baby_game.cli:main`.
