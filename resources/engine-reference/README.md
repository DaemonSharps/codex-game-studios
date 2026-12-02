# Engine reference pages

The plugin ships versioned Markdown references for Godot, Unity, Unreal and the Web toolchain. Each collection includes a VERSION.md with its verification dates, alongside API changes, deprecated APIs and engine-specific module or plugin pages.

The game pins its engine in `project.yaml`. Compare that pin and the installed editor or toolchain with the selected reference's verification scope before applying version-sensitive advice.

## Read a page from a game

Use `$setup-engine reference <engine> [page]` in Codex. The plugin also includes a read-only command that works independently of the current directory.

```sh
python "<plugin>/scripts/codex/engine_reference.py" --project "<game>" godot modules/physics.md
```

For each page, the command selects the game's `.game-studios/engine-reference/<engine>/<page>` when present, then falls back to this collection. Omit the page argument to list the effective files, including game-specific additions.

## Update a reference

Use `$setup-engine refresh` to verify the selected engine against official sources. Store additions and changed pages for a game under its `.game-studios/engine-reference/<engine>/`. Create a page when there is a project-specific observation or correction to record. Keep the verification date, source links and applicable versions with the information.

For changes intended for every game, edit this collection in the plugin source and publish it with the plugin.
