# Studio package and game project

The package containing the loaded skill is the active package. Its `.codex-plugin/plugin.json` identifies Codex Game Studios. Resolve shared resources relative to that package and keep all game changes under the user’s game root.

- `<studio-package>` is the absolute package root; `<game-root>` is the absolute game project root.
- Read the game’s own instructions, source, tests, and current changes before editing. Follow its structure and commands.
- Engine workflows live at `resources/studio/engines/<engine>/game-workflows.md`; use lowercase engine names. Treat project metadata as evidence of the project’s declared engine/version, not proof that an editor is installed.
- Resolve installed package resources or run a helper from the game root:

```text
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" path engines/web/create-game
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper create-web-game.sh --root "<game-root>"
```

The launcher supports `path` and checked-in Bash helpers only. There is no project lifecycle configuration or automatic project setup.
