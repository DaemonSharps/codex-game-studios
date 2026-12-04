# Install and set up Codex Game Studios

[Home](README.md) · [Русский](../RU/installation.md)

## Install from the marketplace

Installation requires Codex CLI. Game setup and configuration resolution require Python 3.11 or newer. Some helpers also require Bash. On Windows, Bash comes with Git for Windows. On macOS and Linux, you can use the system Bash.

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
2. In a new chat, invoke `$prototype`, `$start`, or `$next-step` for the current stage of the game.
3. Review the plan when a workflow proposes creating settings or setting up checks for the chosen engine.

Skills read shared rules, templates, helpers, and references from the package copy that Codex used to load them. Put game-specific reference pages under `.game-studios/engine-reference/`. Godot and Playwright files are created locally when you set up the corresponding checks.

Use `$game-studios-setup` when you want to configure an existing game explicitly. Preview the project files first, or request optional hooks with `--with-hooks`. Setup preserves existing files. [Hooks and trust review](hooks.md)

To run a helper in a terminal, choose the package and game directory explicitly. In the template checkout, the package is the checkout root.

```text
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" path
```

Use the packaged invocation above for games with an older copied launcher. A current project-local copy can select a package with `--package` or `STUDIO_PACKAGE_ROOT`. Ask Codex for the package path if you need it. [How skills select the package](../resources/package-context.md)

After installation and verification in the game, you can remove the separate `codex-game-studios` working clone. Codex manages the plugin cache.

## Subagent models

Lightweight workflows use Codex's built-in subagents. For Studio workflows, use `$game-studios-setup` to preview and install selected roles under the game's `.codex/agents/`. Codex reads a shared model setting from `[agents].default_subagent_model` in the game's `.codex/config.toml` when configured. Start a new chat in the trusted project after editing the TOML file.

To select models for individual roles, add them to `project.yaml`:

```yaml
subagents:
  models:
    qa-tester: gpt-6-sol
    technical-director: gpt-6.2-astra
```

The Studio coordinator passes the selected model to Codex when spawning the role. A model set in the role definition takes precedence. To locate legacy profile and project definitions before migrating, run `project_roles.py inspect` with the game path and selected roles as shown in the model guide. [Model selection and migration](../.codex/game-studios/docs/model-tiers.md)

## Use a local clone as a project template

Open a clone of `codex-game-studios` as a project in Codex Desktop, or start Codex CLI in the clone's root. Codex reads skills from `.agents/skills/` and roles from `.codex/agents/`. Pick a starting workflow that fits your task. [Studio workflows](workflows.md)
