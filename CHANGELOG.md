# Codex Game Studios changelog

## 0.4.0

- Prepare the plugin listing for the public catalog with publisher, category, descriptions, capabilities, starter prompts, and brand colors; publication remains separate.
- Use only `project.yaml` for the shared project stage. An unset stage stays unset, invalid values are reported, and existing `production/stage.txt` files are ignored.

## 0.3.0 (unreleased)

- Publish 76 distinct skills directly under `skills/`; rename 17 unclear commands and remove three aliases.
- Keep shared Studio data under `resources/studio/`; create game-owned helpers under `.game-studios/` only when needed.
- Use built-in Codex subagents for bounded work and independent review. Remove packaged TOML roles and the game role installer.
- Remove the technical-preferences fallback and keep optional project hooks in the game.

## 0.2.1

- Game projects read shared rules, templates, workflow specs and helpers from the installed Codex plugin. Setup creates missing project files.
- Studio roles load from the same cache through a single link in the Codex profile. Existing game-specific roles stay in the game.

## 0.2.0

- Skills and roles are maintained directly in their Codex formats.
- Project setup places studio resources and workflow evaluation specs under `.codex/game-studios/`. Engine reference pages are read from the installed plugin. Each game can supply individual overrides under `.game-studios/engine-reference/`. `$setup-engine reference` looks up a page or lists the effective collection for an engine.

## 0.1.0

Initial marketplace package with a project setup skill, 49 custom roles, game development workflows and optional project hooks.
