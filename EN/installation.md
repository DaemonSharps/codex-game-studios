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
2. Start a new chat and invoke `$game-studios-setup`. Review the proposed additions, updates and removals, then ask Codex to apply the setup to this project.
3. Start another chat in the same folder and invoke `$next-step`. Use `$start` to configure the engine for the first time.

Skills, studio roles, shared rules, templates, helpers, evaluation specs and engine references are read from the Codex cache. Setup links `agents/codex-game-studios` in the Codex profile to the cached roles. Every game using that profile shares the link. Keep game-specific roles in the game's `.codex/agents/`.

The game receives its settings and instructions, the `scripts/codex/studio.py` launcher, and files that Godot and Playwright load directly from the game. Run `python scripts/codex/studio.py path` from the game root to locate shared resources. Put engine reference overrides under `.game-studios/engine-reference/`. Add project hooks with `--with-hooks`, then review them in Codex. [Hooks and trust review](hooks.md)

After installation and verification in the game, you can remove the separate `codex-game-studios` working clone. Codex manages the plugin cache.

## Set up again after an update

After updating the plugin, run `$game-studios-setup` again in each game that uses its scripts and roles. Review the proposed changes before applying setup. The upgrade removes unchanged copies of shared resources recorded by the old setup and preserves local edits. [Upgrade instructions](../UPGRADING.md)

## Use a local clone as a project template

Open a clone of `codex-game-studios` as a project in Codex Desktop, or start Codex CLI in the clone's root. Codex reads skills from `.agents/skills/` and roles from `.codex/agents/`. Pick a starting workflow that fits your task. [Studio workflows](workflows.md)
