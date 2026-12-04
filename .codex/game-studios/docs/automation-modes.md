# Automation modes

Studio skills use `modes.automation` to decide which choices to bring back to the user. Run this command from the game root at the start of the workflow.

```bash
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" resolve-config --keys automation,automation_always_ask
```

The resolver applies eligible personal overrides from `project.local.yaml`, then team settings from `project.yaml`. The default mode is `collaborative`. To change it for your own sessions, invoke `$project-settings --local modes.automation=guided` in Codex.

## Universal rules per mode

| Mode | Decision procedure |
| --- | --- |
| `collaborative` | Present the design choices, discuss trade-offs, show the draft and wait for approval before writing. Follow the workflow's individual section approvals. |
| `guided` | Ask for major decisions. State a recommendation for minor details and continue within the approved scope. Summarize updates to existing files. Name new files and wait for approval before creating them. |
| `autonomous` | Choose routine details within the authorized scope, record the choice and continue. Ask for configured always-ask categories and explicit workflow approvals. |

Chat is sufficient for a decision. A skipped question, an empty reply or an unattended run leaves a required decision pending. Name the decision and resume dependent work after receiving an answer. Codex permissions, explicit release gates and the user's instructions apply in every mode.

## Major and minor decisions

Choosing the engine, changing project scope, replacing an architecture or choosing between incompatible game designs is a major decision. Formatting, section order and detail within an approved design are minor decisions. Request approval when the calling workflow requires it. The studio treats `$hotfix`, `$gate-check`, `$day-one-patch` and `$setup-engine` as collaborative workflows.

## Always-ask categories

Read the resolved list. The default contains `scope_changes`, `file_deletions` and `schema_changes`. Projects can also configure `architecture_decisions`, `version_bumps` and `external_calls`. Appending an entity to an existing registry adds data. Changing the registry schema changes its structure and uses `schema_changes`.

## Decision log

Append autonomous choices to `production/session-logs/decision-log.md`. Record the skill, UTC timestamp, decision, options, chosen action, reason and category. Combine related choices from a single decision point into one entry. Preserve previous entries.

The Bash function `log_decision` is available after sourcing the helper from the active package. Pass each value as an argument. For example, from the game root:

```bash
source "<studio-package>/.codex/game-studios/hooks/yaml-helper.sh"
log_decision "design-system" "Section order" "Rules first, examples first" "Rules first" "Examples depend on the rules" "minor"
```

See the `modes.automation` and `modes.automation_always_ask` sections in [the settings reference](effects-map.md).
