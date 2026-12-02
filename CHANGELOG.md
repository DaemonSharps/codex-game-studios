# Codex Game Studios changelog

## 0.2.0

- Skills and roles are maintained directly in their Codex formats.
- Project setup places studio resources and workflow evaluation specs under `.codex/game-studios/`. Engine reference pages are read from the installed plugin. Each game can supply individual overrides under `.game-studios/engine-reference/`. `$setup-engine reference` looks up a page or lists the effective collection for an engine.
- The installer supports migration from the 0.1.0 marketplace layout. [Upgrade instructions](UPGRADING.md)

## 0.1.0

Initial marketplace package with a project setup skill, 49 custom roles, game development workflows and optional project hooks.
