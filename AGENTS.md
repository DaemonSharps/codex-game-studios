# Codex Game Studios

Start with `$prototype` for a browser game idea, `$start` for onboarding, or `$next-step` for a project already underway.

- Resolve settings from `project.local.yaml` and `project.yaml` before selecting code and test roots. Check the [engine table](.codex/game-studios/engines/engines.tsv) and request `$setup-engine reference <engine> VERSION.md` before using version-specific APIs. For each page, prefer `.game-studios/engine-reference/<engine>/<page>` in the game and fall back to `resources/engine-reference/<engine>/<page>` in the installed plugin. Use lowercase engine names.
- Read the applicable domain rules under `.codex/game-studios/rules/` before editing a subsystem. Each rule identifies the paths or tasks it covers. Apply the scoped `AGENTS.md` in the relevant game directory.
- Follow the [collaboration protocol](docs/COLLABORATIVE-DESIGN-PRINCIPLE.md). Get approval for draft designs, implementation, publishing and releases at the relevant workflow gate. Commit or push when the user authorizes it.
- Delegate by ownership when appropriate. Give each named Codex role the inputs, question and file boundaries. Run independent assignments in parallel and collect findings before dependent work. Report any required independent review that could not run.
- Distinguish design review, static validation, automated tests and observed gameplay. Report the commands and scenarios actually run.

For session recovery, check `production/session-state/active.md` when present. Consult the studio's [project layout](.codex/game-studios/docs/directory-structure.md), [coordination rules](.codex/game-studios/docs/coordination-rules.md), [coding standards](.codex/game-studios/docs/coding-standards.md), [context management](.codex/game-studios/docs/context-management.md) and [configuration reference](.codex/game-studios/docs/config-resolution.md) as needed.

The plugin supplies studio skills. Project roles live in `.codex/agents/`, and shared studio resources live in `.codex/game-studios/`. From the game root, run `python scripts/codex/studio.py resolve-config --keys engine,workflow` to inspect the effective configuration.

## Technology Stack

- **Engine**: [CHOOSE: Web / Godot / Unity / Unreal]
- **Language**: [CHOOSE after selecting an engine]
- **Version Control**: Git with trunk-based development
- **Build System**: [SPECIFY after selecting an engine]
- **Asset Pipeline**: [SPECIFY after selecting an engine]

<!-- ENGINE-REFERENCE -->
