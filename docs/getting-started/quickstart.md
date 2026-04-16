# Quickstart

## 1. Put your CSV in `data/`

The default input path is `data/data.csv`. Drop your baby-tracker export
there (the directory is gitignored). See the [README](../index.md)
for the column layout.

If you don't have an export handy, use the bundled fixture:

```bash
uv run baby-game render --csv tests/fixtures/mini_data.csv --duration 5 --no-sound
```

## 2. Iterate with `preview`

The preview subcommand renders a 2x3 PNG grid (idle + one mid-action
frame per action type) in about a second — much faster than a full
render when you're tweaking palette or layout:

```bash
uv run baby-game preview
# wrote preview grid: data/output/baby_game_preview.png
```

## 3. Full render

Once you're happy with the preview, produce the MP4:

```bash
uv run baby-game render
# wrote mp4 with audio: data/output/baby_game.mp4
```

The default render is 10 minutes at 30 fps; pass `--duration` to shorten
it. Use `--no-sound` to skip the WAV synthesis and audio-mux step
entirely (video-only MP4, ~5x faster).

## Flag combinations

### Language

All three subcommands accept `--lang en|es`. This changes the HUD
labels, battle-card text, and (for `render` / `preview` when `--out` is
omitted) appends `_es` to the default output stem.

```bash
uv run baby-game render --lang es
# wrote mp4 with audio: data/output/baby_game_es.mp4
```

### Anonymous mode

`--anonymous` replaces real dates in the HUD with `DAY N` counters (day
1 = first event's date). The flag also appends `_anonymous` to the
default output stem:

```bash
uv run baby-game render --anonymous --lang es
# wrote mp4 with audio: data/output/baby_game_anonymous_es.mp4
```

## 4. Interactive play

For hands-on tinkering with the scene, drive it manually:

```bash
uv run baby-game play
```

Keys: `Space` / `F` feed, `S` sleep, `D` diaper (pee), `P` diaper (poo),
`G` growth, `Esc` quit.
