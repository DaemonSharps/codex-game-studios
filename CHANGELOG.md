# Codex Game Studios changelog

## Unreleased

- Replace the 76-skill Studio process with four independent game skills: design-game, create-game, improve-game, and playtest.
- Retain Web, Godot, Unity, and Unreal guidance; remove lifecycle configuration, project hooks, legacy setup, and unused references.
- Add a lockfile and direct browser-input check to the Web starter.

## 0.4.0

- Prepare the plugin listing for the public catalog with publisher, category, descriptions, capabilities, starter prompts, and brand colors; publication remains separate.

## 0.3.0

- Publish 76 distinct skills directly under `skills/`; rename 17 unclear commands and remove three aliases.
- Keep shared Studio data under `resources/studio/`; create game-owned helpers under `.game-studios/` only when needed.
- Use built-in Codex subagents for bounded work and independent review. Remove packaged TOML roles and the game role installer.

## 0.2.1

- Game projects read shared rules, templates, workflow specs and helpers from the installed Codex plugin. Setup creates missing project files.

## 0.2.0

- Skills and roles are maintained directly in their Codex formats.
- Project setup places studio resources and workflow evaluation specs under `.codex/game-studios/`.

## 0.1.0

Initial marketplace package with a project setup skill, 49 custom roles, game development workflows and optional project hooks.
