# Install and set up Codex Game Studios

[Home](README.md) · [Русский](../RU/installation.md)

## Install from the marketplace

Installation requires Codex CLI. Game setup and helper scripts require Python 3.11 or newer and Bash. On Windows, Bash comes with Git for Windows. On macOS and Linux, you can use the system Bash.

Run these commands once per Codex profile in a terminal:

```powershell
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

To test a downloaded version, extract the package and run the following commands from its root.

```sh
codex plugin marketplace add .
codex plugin add codex-game-studios@codex-game-studios
```

## Set up a game folder

1. Open the game's root folder as a trusted local project in Codex.
2. Start a new chat and invoke `$game-studios-setup`. The skill previews the files it will add or update. Review the list and ask Codex to apply the setup to this project.
3. Start another chat in the same folder and invoke `$next-step`. Use `$start` to configure the engine for the first time.

The plugin keeps its skills in the Codex cache. Setup places roles in `.codex/agents/` and shared rules, templates, Bash helpers and skill evaluation specs in `.codex/game-studios/`. The game also receives `scripts/codex/studio.py` and starter game files. Engine references are read from the installed plugin. The game uses `.game-studios/engine-reference/` only for project-specific pages. Project instructions use `AGENTS.md` in the root and relevant game directories. If it finds a conflict with a project file, it reports the path and stops before writing. Add hooks with `--with-hooks`, then review them in Codex. [Hooks and trust review](hooks.md)

After installation and verification in the game, you can remove the separate `codex-game-studios` working clone. Codex manages the plugin cache.

## Set up again after an update

After a plugin update, run `$game-studios-setup` again in each game project that uses its scripts and roles. When upgrading from 0.1.0, setup checks the old manifest and distribution hashes. It retires recognized old copies and reports retained custom files so you can carry your edits forward. Games without a setup manifest require manual review of earlier files.

When upgrading references from `docs/engine-reference/`, setup retires recognized stock copies and migrates recognized edits into `.game-studios/engine-reference/` at the same relative paths. Review any conflicts or files whose origin setup could not establish. [Upgrade instructions](../UPGRADING.md)

## Use a local clone as a project template

Open a clone of `codex-game-studios` as a project in Codex Desktop, or start Codex CLI in the clone's root. Codex reads skills from `.agents/skills/` and roles from `.codex/agents/`. Pick a starting workflow that fits your task. [Studio workflows](workflows.md)
