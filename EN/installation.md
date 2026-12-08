# Codex Game Studios — install and use

[Home](README.md) · [Русский](../RU/installation.md)

## Install

```powershell
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

Open the game's root folder in Codex and ask for the outcome you want. Choose `$design-game`, `$create-game`, `$improve-game`, or `$playtest`; the skills are independent. Installing the plugin does not create project files.

The package supports Web, Godot, Unity, and Unreal. Skills follow the project's own structure and commands. The Web helper requires Python 3.10+ and Bash (Git for Windows on Windows); the game build uses Node.js and the project lockfile dependencies. The plugin does not install editors or SDKs, add hooks, or configure model settings. If a required tool is unavailable, the skill can continue within the available limits and mark an unrun build or game session **NOT ASSESSED**.

To locate a resource in the installed package manually:

```text
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" path engines/web/create-game
```

[Active package context](../resources/package-context.md)
