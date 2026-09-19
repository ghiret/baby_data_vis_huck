# Changelog

## 0.1.0 (2026-09-19)


### Features

* add baby-game CLI and pygame live-play mode ([497ec92](https://github.com/ghiret/baby_data_vis_huck/commit/497ec925ee6d35c7b8642c76e6949f147a6067b8))
* add chiptune audio synthesis and MP4 muxing ([1efff5d](https://github.com/ghiret/baby_data_vis_huck/commit/1efff5dda5e5123829a45f43a5144eeec34ab59f))
* bootstrap baby-game package skeleton and data layer ([3ec43ba](https://github.com/ghiret/baby_data_vis_huck/commit/3ec43ba967e7fb598949e96ff748bbba2afa4581))
* port sprites and scene to pygame Surfaces ([d865416](https://github.com/ghiret/baby_data_vis_huck/commit/d865416ef43529c72abdcf5a0203502daca334a4))
* wire up game loop, scripted controller, and MP4 recording ([c98a33d](https://github.com/ghiret/baby_data_vis_huck/commit/c98a33d2a41ec06872512818c27c77d9ff459692))


### Documentation

* rewrite README and populate MkDocs site for baby-game ([a3e720d](https://github.com/ghiret/baby_data_vis_huck/commit/a3e720d7862c526fe75ed24648e6a0081d4f141c))

## [Unreleased]

### BREAKING CHANGES

- Renamed project from `python-template` to `baby-game`.

### Added

- `src/baby_game/` package skeleton with a data layer (`data.loader`, `data.schedule`, `data.totals`), `config` module, and `i18n` with English and Spanish translations.
- `pygame>=2.5.0` and `numpy>=1.26.0` as core runtime dependencies.
- `ffmpeg` and `fonts-dejavu-core` system packages in the devcontainer.
- Console script entry point `baby-game` (implementation lands in later phases).
- Tests for the new data layer.
- `src/baby_game/sprites/` package: `PixelSprite` (text-grid → `pygame.Surface`), baby/monsters/props sprite grids, and scene furniture (`Bassinet`, `ChangingTable`, `NappyBin`).
- `src/baby_game/scene/` package: wall/floor background, sky + window with day/night cycle, ambient-lighting post-process via `pygame.surfarray.pixels3d`, HUD renderer with DejaVu TTF fallback, and Pokémon-style battle card.
- `tests/conftest.py` configures headless SDL drivers pre-import so pygame tests run without a display/audio device.
- `tests/test_sprites.py` (33 tests) asserting surface dimensions, known-pixel colors, and transparent-cell handling.
- `src/baby_game/controllers/` package: `Controller` protocol and `ScriptedController` driving a `Game` from a pre-built `Action` schedule.
- `src/baby_game/sprites/baby.py` extended with `BabyState` enum and `Baby(pygame.sprite.Sprite)` FSM that swaps cached pose surfaces per frame.
- `src/baby_game/scene/scene.py`: thin `Scene`, `Hud`, `Card` adapter classes that hold per-frame state and dispatch to the Phase 2 free functions.
- `src/baby_game/game.py`: `Game` class wiring controller → baby → scene → HUD → card with per-frame `current_hour` / `current_totals` derived from the event timeline.
- `src/baby_game/record.py`: headless MP4 renderer using `SDL_VIDEODRIVER=dummy`, `pygame.image.save()` per frame, and an ffmpeg encode step. The `--no-sound` path produces a silent MP4 without importing the unimplemented `audio/` package.
- `tests/test_game_smoke.py`: end-to-end 30-frame smoke test asserting the produced MP4 is 960x640 with no audio stream.
- `src/baby_game/audio/chiptune.py`: 8-bit synth primitives (`square_wave`, `triangle_wave`, `noise_burst`, `pitch_sweep`, `envelope`, `lowpass`, `midi_to_freq`) returning float32 numpy arrays at 44.1 kHz.
- `src/baby_game/audio/sfx.py`: chiptune sound effects for each action type — `sfx_lullaby` (Brahms opening), `sfx_feed_glug`, `sfx_waterfall`, `sfx_fart`, `sfx_cry`, `sfx_levelup`.
- `src/baby_game/audio/plan.py`: module-level `build_audio(actions, duration_s)` and `write_wav(path, audio)` satisfying the contract `record.py` already imports; renders a full mono 16-bit WAV mixed from the scheduled actions.
- `tests/test_audio_chiptune.py` and `tests/test_audio_sfx.py`: 37 tests asserting sample counts, dtypes, amplitude bounds, and envelope shapes.
- `tests/test_game_smoke.py` now also runs a with-audio render and asserts the output MP4 has an AAC audio stream.
- `src/baby_game/cli.py`: `baby-game` console entry point with `render`, `play`, `preview` subcommands and auto-suffixing output paths (`_anonymous`, `_es`).
- `src/baby_game/live.py`: windowed play mode. Opens a pygame window, wires a `KeyboardController` into the `Game`, and triggers `pygame.mixer.Sound` playback on action transitions. Falls back silently when no audio device is available.
- `src/baby_game/preview.py`: headless 2×3 PNG preview grid (idle + one representative frame per action type) for quick visual iteration.
- `src/baby_game/controllers/keyboard.py`: `KeyboardController` mapping Space/F→feed, S→sleep, D→diaper-pee, P→diaper-poo, G→growth. Non-overlapping queue semantics.
- `src/baby_game/audio/plan.py`: `AudioPlan.as_mixer_sounds()` pre-builds `pygame.mixer.Sound` instances from the chiptune effects for use in live mode. Record mode must not call this.
- `src/baby_game/record.py`: wrap the audio-mux ffmpeg invocation in `try/finally` so `.wav` and `_video.mp4` intermediates are always cleaned up (even on failure).
- `tests/test_cli.py`, `tests/test_keyboard_controller.py`, `tests/test_live.py`: CLI smoke tests, keyboard-controller queue/protocol tests, and live-mode import sanity.

### Documentation

- Rewrote `README.md` to cover all three CLI subcommands (`render`, `play`, `preview`),
  the output-path suffix convention (`_anonymous` / `_es`), the keyboard map for
  `play` mode, the CSV schema, and the tuning knobs in `config.py`. Removed all
  references to the original `python-template` scaffolding.
- Replaced template placeholder docs under `docs/` with a baby-game landing page,
  installation/quickstart walkthroughs, full API-reference index pulling every
  Phase 1-5 module via mkdocstrings, and updated contributing guidelines.
- Added a `docs/images/preview.png` sample generated via `baby-game preview`.
- Updated `mkdocs.yml` — removed the stale `python-template` site_url / repo_url
  placeholders.
- Audited Google-style docstrings across every Phase 1-5 module; fixed a minor
  indentation issue in `baby_game.data.totals.compute_totals_upto` that tripped
  griffe during the docs build.

### Removed

- Template placeholder tests.

## [0.2.0](https://github.com/ghiret/python-template/compare/v0.1.0...v0.2.0) (2026-03-18)


### Features

* add /ralph-execute meta-skill for autonomous implementation ([c1b73ae](https://github.com/ghiret/python-template/commit/c1b73ae2167f0e36f402fc7d680d22fffcd94199))
* add /ralph-review meta-skill for autonomous plan review ([6a6eeb6](https://github.com/ghiret/python-template/commit/6a6eeb632a882320736392615c13ef8543c42ad3))
* add code-reviewer, test-writer, and security-reviewer subagents ([6796c0a](https://github.com/ghiret/python-template/commit/6796c0a7fb4ddb8e7ac0876b30efb01474fa2612))
* add install.sh for one-liner installation from GitHub ([ca65db1](https://github.com/ghiret/python-template/commit/ca65db16240cd2dcb29aa6ab2a1102b1ed706739))
* add path-specific rules for tests, docs, and src ([7507045](https://github.com/ghiret/python-template/commit/75070453e77cdd3a7b0898714b99ecdcb38691e0))
* add project settings, hooks, and jq dependency ([4457de5](https://github.com/ghiret/python-template/commit/4457de58b10f7c7a5184a206f71708724efc28cb))
* add ralph-review and ralph-execute to plugin ([f724863](https://github.com/ghiret/python-template/commit/f724863d03a6d64514cdc1f399e040ef78cfd5e1))
* package skills, agents, and hooks as python-factory plugin ([0415ce3](https://github.com/ghiret/python-template/commit/0415ce3defae7a4c5f78afb32eda8b809c2b0876))
* rename skills to short names and add frontmatter ([e270b69](https://github.com/ghiret/python-template/commit/e270b6908caf8a911af8b0e8b6c9b35623cc60ef))


### Documentation

* add install.sh usage to README with behavior details ([bb8a19e](https://github.com/ghiret/python-template/commit/bb8a19ee5e6ec9b32936f1e0f7a049fec0c4281b))
* update README with DevContainer auth, plugin usage, and ralph workflow ([7e3bcb6](https://github.com/ghiret/python-template/commit/7e3bcb6de6c4f75c34ad9749b970a466a3704528))

## 0.1.0 (2026-01-25)


### Features

* add Claude Code skills and commands ([2c295d7](https://github.com/ghiret/python-template/commit/2c295d77f2e399e26afbcf68e882fc1177c1810a))
* add devcontainer configuration ([80680f6](https://github.com/ghiret/python-template/commit/80680f614deafb189f101cea0f53cc2cc0e0cc8b))
* add GitHub Actions for CI and Release Please ([c99911a](https://github.com/ghiret/python-template/commit/c99911ac996f04308f05720799978b757acc4e4d))
* add GitHub Pages toggle to project initialization ([ec7182f](https://github.com/ghiret/python-template/commit/ec7182f7d9ff76677b09ad0e6a4a7bd77dd85bf8))
* add hypothesis for property-based testing and coverage config ([ac52156](https://github.com/ghiret/python-template/commit/ac52156067cdcadb6876b6a204f20615adc5b3f6))
* add MkDocs documentation with Material theme ([572570d](https://github.com/ghiret/python-template/commit/572570d6455013dd94cf18b5dd269633174a1d5a))
* add Python project structure and configuration ([dd76070](https://github.com/ghiret/python-template/commit/dd7607026ae3910af09ac5f095d59d2a94743c4d))


### Bug Fixes

* add ruff as dev dependency for CI ([0bd5b91](https://github.com/ghiret/python-template/commit/0bd5b91bedcd1224e7e549f00b5dba12b9aff682))
* configure Release Please to update pyproject.toml version ([3090f3a](https://github.com/ghiret/python-template/commit/3090f3a945e6db3d163b544a62efa7c06ad2a05c))
* correct import block formatting in test examples ([34ab545](https://github.com/ghiret/python-template/commit/34ab545509260b9ef6b54c3c6740e57404d6d1b2))
