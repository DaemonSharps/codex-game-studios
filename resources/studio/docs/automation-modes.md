# Automation modes

Studio skills use `modes.automation` to decide which choices to bring back to the user. Run this command from the game root at the start of the workflow.

```bash
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" resolve-config --keys automation,automation_always_ask
```

The resolver applies eligible personal overrides from `project.local.yaml`, then team project-settings from `project.yaml`. The default mode is `collaborative`. To change it for your own sessions, invoke `$project-settings --local modes.automation=guided` in Codex.

## Universal rules per mode

| Mode | Decision procedure |
| --- | --- |
| `collaborative` | Present new creative decisions and trade-offs, show the draft and wait for approval before writing. |
| `guided` | Ask about new creative decisions and scope changes. Resolve routine implementation details within the approved scope. |
| `autonomous` | Resolve routine implementation details within the approved scope and record the choice. Ask about every new creative decision and scope change. |

Chat is sufficient for a decision. A skipped question, an empty reply or an unattended run leaves a required decision pending. Name the decision and resume dependent work after receiving an answer. Codex permissions, explicit release gates and the user's instructions apply in every mode.

## Creative decisions and implementation

Choosing or changing a game concept, core mechanic, player experience, engine,
architecture or project scope is a creative decision. Ask before proceeding,
regardless of automation mode. Once the user approves a design and requests its
implementation, write code and run checks within that scope without asking
again. Automation mode may change how routine implementation details are
recorded; it does not change those approval boundaries. The studio treats
`$hotfix`, `$check-stage-readiness`, `$day-one-patch` and `$setup-engine` as
collaborative workflows.

## Always-ask categories

Read the resolved list. The default contains `scope_changes`, `file_deletions` and `schema_changes`. Projects can also configure `architecture_decisions`, `version_bumps` and `external_calls`. Appending an entity to an existing registry adds data. Changing the registry schema changes its structure and uses `schema_changes`.

## Decision log

Append autonomous choices to `production/session-logs/decision-log.md`. Record the skill, UTC timestamp, decision, options, chosen action, reason and category. Combine related choices from a single decision point into one entry. Preserve previous entries.

The Bash function `log_decision` is available after sourcing the helper from the active package. Pass each value as an argument. For example, from the game root:

```bash
source "<studio-package>/resources/studio/hooks/yaml-helper.sh"
log_decision "design-game-system" "Section order" "Rules first, examples first" "Rules first" "Examples depend on the rules" "minor"
```

See the `modes.automation` and `modes.automation_always_ask` sections in [the project-settings reference](effects-map.md).
