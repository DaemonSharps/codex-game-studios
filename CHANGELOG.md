# Codex Game Studios changelog

## 0.2.1

- Game projects read shared rules, templates, workflow specs and helpers from the installed Codex plugin. Setup removes unchanged copies from earlier installs and keeps local edits.
- Studio roles load from the same cache through a single link in the Codex profile. Existing game-specific roles stay in the game.

## 0.2.0

- Skills and roles are maintained directly in their Codex formats.
- Project setup places studio resources and workflow evaluation specs under `.codex/game-studios/`. Engine reference pages are read from the installed plugin. Each game can supply individual overrides under `.game-studios/engine-reference/`. `$setup-engine reference` looks up a page or lists the effective collection for an engine.

## 0.1.0

Initial marketplace package with a project setup skill, 49 custom roles, game development workflows and optional project hooks.
