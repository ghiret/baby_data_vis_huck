# Rehydrating this working copy

On 2026-11-28 the local copy of `baby_data_vis_huck` was archived to this branch (`wip/2026-11-28-cleanup`) and deleted from the Mac. The branch was cut from `main` at `a3e720d7862c` and holds, in addition to the tracked files, everything that was uncommitted and the git-ignored files that cannot be regenerated (plans, reports, outputs, PDFs, data).

To get the working copy back: clone, `git switch wip/2026-11-28-cleanup`, restore the secrets listed below from `~/dev/_salvage/baby_data_vis_huck/`, then rebuild what is listed as regenerable.

## Git-ignored files NOT committed (public repository)

Copied to `~/dev/_salvage/baby_data_vis_huck/ignored/` on the Mac instead.

```
      30277  agent_docs/baby_game_pygame_port.md
      43408  data/data.csv
   14060849  data/output/baby_game_anonymous.mp4
       6531  external_code/baby_game_package/README.md
      43408  external_code/baby_game_package/data.csv
      46654  external_code/baby_game_package/make_animation.py
     146833  uv.lock
```

## Regenerable, dropped

Dependency folders, caches, build output and LaTeX by-products (`uv sync`, `npm install`, `mkdocs build`, `latexmk`):

- site/  (55 files, 4.2 MB)
- tests/  (13 files, 0.2 MB)
- src/  (32 files, 0.2 MB)
- .pytest_cache/  (5 files, 0.0 MB)
- .DS_Store  (1 files, 0.0 MB)
- data/  (1 files, 0.0 MB)
- .ruff_cache/  (8 files, 0.0 MB)
