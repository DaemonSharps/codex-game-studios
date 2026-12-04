# Codex Game Studios

Start with `$prototype` for a browser game idea, `$start` for onboarding, or `$next-step` for a project already underway.

- Resolve settings from `project.local.yaml` and `project.yaml` before selecting code and test roots. Check `engines/engines.tsv` in the studio resources and request `$setup-engine reference <engine> VERSION.md` before using version-specific APIs. For each page, prefer `.game-studios/engine-reference/<engine>/<page>` in the game and fall back to `resources/engine-reference/<engine>/<page>` in the installed plugin. Use lowercase engine names.
- Read the applicable `rules/` in the studio resources before editing a subsystem. Each rule identifies the paths or tasks it covers. Apply the scoped `AGENTS.md` in the relevant game directory.
- Follow the [collaboration protocol](docs/COLLABORATIVE-DESIGN-PRINCIPLE.md). Confirm new creative decisions with the user. An approved design plus an implementation request authorizes implementation and checks. Confirm publishing and releases separately. Commit or push when the user authorizes it.
- Delegate by ownership when appropriate. Give each built-in Codex subagent a concrete task, inputs, file boundaries and expected output. Run independent assignments in parallel and collect findings before dependent work. Report any required independent review that could not run. Use a configured model only when `project.yaml` explicitly supplies a supported override.
- Distinguish design review, static validation, automated tests and observed gameplay. Report the commands and scenarios actually run.

For session recovery, check `production/session-state/active.md` when present. The studio resources include `docs/directory-structure.md`, `docs/coordination-rules.md`, `docs/coding-standards.md`, `docs/context-management.md` and `docs/config-resolution.md`.

The installed plugin supplies studio skills and shared resources. Resolve the installed package root from the active skill's installed path. Run `python "<package>/scripts/codex/studio.py" --project "<game>" path` to locate the package's `resources/studio/` directory, or pass a resource path such as `rules/gameplay-code.md`. Run Bash helpers with `python "<package>/scripts/codex/studio.py" --project "<game>" helper <name> [args]`.

Read and write game files from the game root. Resolve machine settings from `project.yaml` and `project.local.yaml`; use the game's scoped rules and QA documents for constraints and test requirements. `.game-studios/` contains game-owned engine reference overrides and first-use helper scripts, which belong in Git. Studio skill-test catalog and results remain in the plugin package. From the game root, run `python "<package>/scripts/codex/studio.py" --project "<game>" resolve-config --keys engine,workflow` to inspect the effective configuration.

## Technology Stack

- **Engine**: [CHOOSE: Web / Godot / Unity / Unreal]
- **Language**: [CHOOSE after selecting an engine]
- **Version Control**: Git with trunk-based development
- **Build System**: [SPECIFY after selecting an engine]
- **Asset Pipeline**: [SPECIFY after selecting an engine]

<!-- ENGINE-REFERENCE -->
