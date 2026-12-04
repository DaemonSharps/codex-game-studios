# Codex Game Studios

[Русский](../README.md)

Codex Game Studios is a game development plugin for Codex. It includes 76 focused skills covering the path from an idea and a browser prototype to development, playtesting, and release. Workflows delegate bounded tasks to built-in Codex subagents when useful.

## Install from GitHub

These commands add the marketplace and install the plugin in your Codex profile. Run them once in a terminal.

```powershell
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

Open the game's root folder in Codex. Use `$prototype` for a browser game, `$start` to configure an engine, or `$next-step` to continue an existing game. [Installation and game setup](installation.md)

## Use a local clone as a template

You can open a clone of this repository in Codex as a standalone game template. [Run from a local clone](installation.md#use-a-local-clone-as-a-project-template)

## First run

- `$prototype` starts a browser prototype from your game idea.
- `$start` helps configure the engine or bring an existing game into the studio.
- `$next-step` identifies the current project stage and suggests the next step.

## Project settings

`project.yaml` holds project settings and `project.local.yaml` holds personal overrides. Engine reference pages ship with the plugin. A game can supply its own pages under `.game-studios/engine-reference/`. [Project settings and helpers](workflows.md#project-settings-and-helpers)

## Documentation

- [Installation and setup](installation.md)
- [Studio workflows](workflows.md)
- [Workflow diagrams](workflow-diagrams.md)
- [Studio rules by task](studio-rules.md)
- [Codex hooks](hooks.md)

## License

The studio is distributed under the MIT license. [License text](../LICENSE)
