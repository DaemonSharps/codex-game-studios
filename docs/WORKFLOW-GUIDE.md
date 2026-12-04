# Codex Game Studios workflow guide

[Сценарии Codex](../RU/workflows.md) · [Codex workflows](../EN/workflows.md)

Studio skills live in `skills/`; shared rules, templates and workflow data live in `resources/studio/`. Open the game root in Codex and use the installed plugin package. The game keeps its own code, design documents, settings and first-use helpers. See [package context](../resources/package-context.md).

## Choose a starting workflow

| Situation | Start with | Result |
| --- | --- | --- |
| Browser game idea | `$prototype` | A playable prototype and evidence from checks that ran |
| New game or engine setup | `$start` | Project configuration and the next step |
| Existing game | `$audit-existing-game` | State audit and adoption plan |
| Work already underway | `$next-step` | Current stage, blockers and next action |

A natural-language request such as “make a browser game” can select a relevant game skill. Service skills such as `$game-studios-setup` and `$project-settings` are invoked by name.

## From design to release

The project's `modes.rigor` and `modes.workflow` decide which steps apply. The effective phase catalog is `resources/studio/docs/workflow-catalog.yaml`; the minimal route is `resources/workflow-paths.yaml`. `$next-step` reads project state and points to the applicable next task.

1. **Concept:** `$brainstorm`, `$setup-engine`, `$map-systems` establish the player idea, engine and systems. In minimal mode, the concise design record is `design/game-brief.md`.
2. **Systems design:** `$design-game-system`, `$design-review` and `$review-game-design` produce and check rules and acceptance criteria.
3. **Technical setup:** `$create-architecture`, `$architecture-decision` and `$test-setup` establish architecture and relevant checks.
4. **Pre-production:** `$ux-design`, `$vertical-slice` and `$create-stories` establish a playable loop and implementable stories.
5. **Production:** `$story-readiness`, `$implement-story` and `$complete-story` implement and verify stories.
6. **Polish:** `$perf-profile`, `$balance-check`, `$regression-suite` and `$run-qa-cycle` investigate quality.
7. **Release:** `$release-checklist`, `$launch-checklist`, `$write-changelog` and `$release-game` prepare and carry out the approved release.

At `rigor: minimal`, use the game brief's build order and create stories only when useful. At `standard` and `full`, `$check-stage-readiness` reports readiness at defined transitions. Its report distinguishes failures from `NOT ASSESSED` checks.

## Collaborative work

Follow the [collaboration protocol](COLLABORATIVE-DESIGN-PRINCIPLE.md). Ask the user to settle material creative choices and review a draft. An approved design plus an instruction to build authorizes implementation and verification within that scope. Obtain authorization before publishing or releasing, and before committing or pushing when the user has not already requested it.

Coordinated skills such as `$develop-combat`, `$develop-level` and `$develop-ui` may use built-in Codex subagents. Give each a concrete task, input paths, file ownership and expected output. Run independent reviews when required by the workflow. Report any review that could not run as `NOT ASSESSED` with the reason.

## Package and game files

- `project.yaml` is the shared machine configuration. `project.local.yaml` contains personal overrides.
- `.game-studios/engine-reference/<engine>/<page>` overrides one packaged engine reference page. Use `$setup-engine reference <engine> VERSION.md` before version-specific APIs.
- `.game-studios/scripts/godot-parse-check.gd` and `.game-studios/scripts/page-shot.sh` appear only when their checks are configured. These and engine overrides are game source files and belong in Git.
- `.codex/config.toml` and optional `.codex/hooks.json` are local Codex settings in the game. The plugin package itself has no root `.codex/` directory.
- The Studio skill-test catalog and results belong to the plugin package, not the game.

## Verification

Report separately the design review, static validation, automated tests, and gameplay actually observed. Run `python scripts/codex/validate_package.py` and `python -m unittest discover -s scripts/codex` when maintaining the package. A check that was unavailable or skipped is `NOT ASSESSED`, not a pass.
