# Code root resolution

Use the resolved code root when reading, counting, scanning or writing game source. From the game root, run:

```bash
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper project-state.sh
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" resolve-config --keys engine_row
```

The `code_root` row of the first command names the effective folder and its source. The second command reports the engine defaults. The studio reads those defaults from `.codex/game-studios/engines/engines.tsv`.

| Engine | Default code root | Convention |
| --- | --- | --- |
| Godot | `src/` | Scripts can live anywhere under the game’s `res://` root. |
| Unity | `Assets/` | Game scripts go beneath `Assets/`. Installed packages may also supply code. |
| Unreal | `Source/` | UnrealBuildTool discovers game modules under `Source/`. Assets go in `Content/`. |
| Web | `src/` | The build follows imports from the game’s entry point. |

## Resolution order

1. A nonempty `engine.code_root` in the shared `project.yaml` takes precedence. Examples include `scripts`, `Source/MyGame` or `.` for a flat game. The folder must exist under the project and match its spelling on disk. Absolute paths, traversal, backslashes and reserved studio folders are invalid. An empty value, a placeholder or YAML null leaves the override unset.
2. With no override, look up the configured engine in the table. The resolver can also read a configured engine from `.codex/game-studios/docs/technical-preferences.md`.
3. With no recognized engine row, use the directory tree only if exactly one of `src/`, `Assets/` and `Source/` exists with that spelling. A lowercase Godot `assets/` directory is distinct from Unity’s `Assets/` even on a case-insensitive filesystem.
4. An invalid override or an ambiguous tree leaves the root unresolved. For a scan, report `NOT ASSESSED` with the reason and the affected check. For a write, stop and resolve the target directory with the user.

## Scanning the repository root

When the resolved root is `.`, exclude the studio’s reserved directories and generated output. The shared `CODE_ROOT_SKIP` list in `.codex/game-studios/hooks/yaml-helper.sh` includes `.codex`, `.agents`, `.git`, `production`, `design`, `docs`, `tests`, `studio-tests`, `prototypes`, `tools`, `node_modules` and `dist`. Keep direct scans consistent with the bundled helpers.

For engine-specific layout guidance, read [the studio directory reference](directory-structure.md).
