# Codex Game Studios

Start with `$prototype` for a browser game idea, `$start` for onboarding, or `$next-step` for a project already underway.

- Resolve settings from `project.local.yaml` and `project.yaml` before selecting code and test roots. Check `engines/engines.tsv` in the studio resources and request `$setup-engine reference <engine> VERSION.md` before using version-specific APIs. For each page, prefer `.game-studios/engine-reference/<engine>/<page>` in the game and fall back to `resources/engine-reference/<engine>/<page>` in the installed plugin. Use lowercase engine names.
- Read the applicable `rules/` in the studio resources before editing a subsystem. Each rule identifies the paths or tasks it covers. Apply the scoped `AGENTS.md` in the relevant game directory.
- Follow the [collaboration protocol](docs/COLLABORATIVE-DESIGN-PRINCIPLE.md). Get approval for draft designs, implementation, publishing and releases at the relevant workflow gate. Commit or push when the user authorizes it.
- Delegate by ownership when appropriate. Give each named Codex role the inputs, question and file boundaries. Run independent assignments in parallel and collect findings before dependent work. Report any required independent review that could not run.
- Before starting Studio subagents, read `subagents.models` in the game's `project.yaml`. Use the selected role as `agent_type` and pass its configured model ID in `spawn_agent` as `model`. With no override, omit `model` so Codex uses the game's `agents.default_subagent_model` (Luna-6 out of the box). Report the role and model ID if the current session cannot use the configured model.
- Distinguish design review, static validation, automated tests and observed gameplay. Report the commands and scenarios actually run.

For session recovery, check `production/session-state/active.md` when present. The studio resources include `docs/directory-structure.md`, `docs/coordination-rules.md`, `docs/coding-standards.md`, `docs/context-management.md` and `docs/config-resolution.md`.

The installed plugin supplies studio skills and shared resources. From the game root, run `python scripts/codex/studio.py path` to locate the package's `.codex/game-studios/` directory, or pass a resource path such as `rules/gameplay-code.md`. Resolve references to shared `.codex/game-studios/` paths inside that directory, including references in older instructions. Run Bash helpers with `python scripts/codex/studio.py helper <name> [args]`.

Read and write game files from the game root. Use the named studio roles available in the Codex session. Game-specific role overrides live in `.codex/agents/`. Technical preferences in `.codex/game-studios/docs/technical-preferences.md`, agent memory and the studio test catalog and results belong to the game. From the game root, run `python scripts/codex/studio.py resolve-config --keys engine,workflow` to inspect the effective configuration.

## Technology Stack

- **Engine**: [CHOOSE: Web / Godot / Unity / Unreal]
- **Language**: [CHOOSE after selecting an engine]
- **Version Control**: Git with trunk-based development
- **Build System**: [SPECIFY after selecting an engine]
- **Asset Pipeline**: [SPECIFY after selecting an engine]

<!-- ENGINE-REFERENCE -->

## Agent skills

### Issue tracker

Issues and specs live in GitHub Issues for `DaemonSharps/codex-game-studios`.
See `docs/agents/issue-tracker.md`.

### Triage labels

Use the standard Matt Pocock triage labels. See `docs/agents/triage-labels.md`.

### Domain docs

This is a single-context repository. See `docs/agents/domain.md`.
