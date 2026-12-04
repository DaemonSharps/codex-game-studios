# Studio package and game project

Use the package containing the `SKILL.md` that Codex loaded. Its `.codex-plugin/plugin.json` identifies Codex Game Studios. When this file is read through the link in the skill, the package root is the parent of the `resources` directory containing this file.

- `<studio-package>` is the absolute package root. Read shared `.codex/game-studios/` paths relative to it. When a command refers to `STUDIO_SKILLS`, set it to the absolute path of the package's `.agents/skills/` directory for that command.
- `<game-root>` is the absolute root of the game the user is working on. Use it for game files and as the working directory for game commands. Apply the game's instructions and preserve project-local templates and engine reference overrides.
- Replace both placeholders with the actual paths and pass paths, command arguments, and configuration values as data. The package launcher takes `--project` before the subcommand. It works for a release, a plugin installed as `local`, and the repository opened as a template.

```text
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" resolve-config --keys engine,workflow
```

When calling another Studio skill in the same workflow, pass the game root and use the called skill's own package context.
