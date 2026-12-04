# Project settings at a glance

This document summarizes the behavior controlled by project settings. The
authoritative source for keys, defaults, validation, and precedence is
[`config-resolution.md`](config-resolution.md). Do not add a second precedence
table here.

## Configuration files

- `project.yaml` stores shared project facts and settings. Commit it.
- `project.local.yaml` stores only the supported personal overrides. Keep it
  local and untracked.
- `modes.rigor` supplies defaults for workflow, documentation depth, QA level,
  story granularity, review depth, and delegation size. Explicit settings take
  precedence over derived values.
- Skills resolve settings through the package launcher. They should not read
  configuration files independently when the resolver can provide the value.

## Setting groups

| Group | Keys | Effect |
| --- | --- | --- |
| Project identity | `project.name`, `version`, `genre`, `kind`, `stage` | Names the game and its current production stage. |
| Engine and tools | `engine.*`, `commands.*`, `testing.framework` | Selects project technology, build/run commands, and test framework. |
| Rigor and workflow | `modes.rigor`, `modes.workflow`, `workflow_overrides.*`, `docs.density`, `modes.story_granularity` | Sets required design artifacts, their depth, and story sizing. |
| Quality | `qa.level`, `qa.coverage_minimum`, `testing.strict.*`, `strict_gate_checks` | Sets expected evidence and whether checks block completion or stage changes. |
| Review and delegation | `modes.review_mode`, `team.size` | Controls review depth and how much independent work may be delegated. It never removes required checks or changes project artifacts. |
| Automation | `modes.automation`, `modes.automation_always_ask` | Controls routine implementation choices and decisions that must be returned to the user. Material creative decisions and scope changes always require user input. |
| Budgets and accessibility | `performance.*`, `accessibility.target`, `platform.*` | Records shared game targets and constraints used by design and QA work. |
| Cadence and local experience | `cadence.*`, `features.*`, `updates.check` | Records planning intervals and supported workflow preferences. |

## Change rules

- Add or change a setting only when a skill or package tool has a defined use
  for it. Document its type, allowed values, default, and local-override status
  in `config-resolution.md` and the package resolver.
- Shared project facts and settings that affect files on disk belong in
  `project.yaml`; personal preferences belong in `project.local.yaml` only when
  explicitly listed as overridable.
- Keep secrets out of both files. Use environment variables or an appropriate
  secret store.
- Game-specific forbidden patterns, approved libraries, and architectural
  constraints belong in game-scoped `AGENTS.md` rules or architecture decision
  records.
- The `modes.automation` setting does not grant publishing, deployment, release,
  or destructive-operation approval. Follow the user's explicit instructions
  and the applicable workflow gate.
