# Install and set up Codex Game Studios

[Home](README.md) · [Русский](../RU/installation.md)

## Install from the marketplace

Installation requires Codex CLI. Game setup and helper scripts require Python 3.11 or newer and Bash. On Windows, Bash comes with Git for Windows. On macOS and Linux, you can use the system Bash.

Run these commands once per Codex profile in a terminal:

```powershell
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

## Set up a game folder

1. Open the game's root folder as a trusted local project in Codex.
2. Start a new chat and invoke `$game-studios-setup`. The skill previews the files it will add or update. Review the list and ask Codex to apply the setup to this project.
3. Start another chat in the same folder and invoke `$next-step`. Use `$start` to configure the engine for the first time.

The plugin keeps the skills in the Codex cache. Setup adds scripts, templates, and subagent roles to the game folder while preserving existing `AGENTS.md` and `project.yaml`. If it finds a conflict with a project file, it reports the path and stops before writing. Add hooks with `--with-hooks`, then review them in Codex. [Hooks and trust review](hooks.md)

After installation and verification in the game, you can remove the separate `codex-game-studios` working clone. Codex manages the plugin cache.

## Set up again after an update

After a plugin update, run `$game-studios-setup` again in each game project that uses its scripts and roles. Setup updates bundled files that match the recorded version and reports conflicts with edited project files.

## Use a local clone as a project template

Open a clone of `codex-game-studios` as a project in Codex Desktop, or start Codex CLI in the clone's root. Codex reads skills from `.agents/skills/` and roles from `.codex/agents/`. Pick a starting workflow that fits your task. [Studio workflows](workflows.md)
