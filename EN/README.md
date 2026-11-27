# Codex Game Studios

[Русский](../README.md)

Codex Game Studios adapts Claude Code Game Studios for game development in Codex. It includes 75 studio skills, three aliases, a project setup skill, and 49 subagent roles. The studio covers the path from an idea and a browser prototype to development, playtesting, and release. [Original Claude Code Game Studios repository](https://github.com/Donchitos/Claude-Code-Game-Studios)

## Install from GitHub

These commands add the marketplace and install the plugin in your Codex profile. Run them once in a terminal.

```powershell
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

Open the game's root folder in Codex and invoke `$game-studios-setup`. Review the file list and ask Codex to apply the setup. Then open a new chat in the same folder and invoke `$next-step`. [Installation, game setup, and updates](installation.md)

## Use a local clone as a template

You can open a clone of this repository in Codex as a standalone game template. [Run from a local clone](installation.md#use-a-local-clone-as-a-project-template)

## First run

- `$prototype` starts a browser prototype from your game idea.
- `$start` helps configure the engine or bring an existing game into the studio.
- `$next-step` identifies the current project stage and suggests the next step.

## Project settings

`project.yaml` holds the project settings, and `project.local.yaml` holds personal overrides. [Project settings and helpers](workflows.md#project-settings-and-helpers)

## Documentation

- [Installation and updates](installation.md)
- [Studio workflows](workflows.md)
- [Workflow diagrams](workflow-diagrams.md)
- [Studio rules by task](studio-rules.md)
- [Codex hooks](hooks.md)

## License

The original template and this adaptation are distributed under the MIT license. [License text](../LICENSE)
