# Codex Game Studios workflows

[Home](README.md) · [Русский](../RU/workflows.md)

Invoke a skill in chat with `$skill-name`. Include arguments, a document path, or the task description in the same message. For a game connected through the marketplace, set up its folder first. [Installation and setup](installation.md)

## Choose a starting point

| Task | Skill |
| --- | --- |
| Explore a game idea | `$brainstorm` |
| Build a first browser prototype | `$prototype` |
| Choose an engine or bring in an existing game | `$start`, `$setup-engine`, `$audit-existing-game` |
| Find the current stage and next step | `$next-step` |
| Design a mechanic, level, visual direction, or interface | `$quick-design`, `$design-game-system`, `$develop-level`, `$art-bible`, `$ux-design` |
| Document architecture and decisions | `$create-architecture`, `$architecture-decision`, `$architecture-review` |
| Plan a sprint or implement an approved story | `$create-epics`, `$create-stories`, `$sprint-plan`, `$implement-story` |
| Plan checks, run a smoke test, or review a playtest | `$qa-plan`, `$smoke-check`, `$playtest-report`, `$test-evidence-review` |
| Coordinate a feature or prepare a release | `$develop-combat`, `$develop-level`, `$develop-ui`, or `$release-checklist` |

## The short path from idea to game

In `minimal` mode, the studio starts with a brief and a playable prototype. The build order in the brief guides the work. Add stories and sprints when the project needs a separate backlog.

```text
$prototype A puzzle game where shadows reveal paths the player can walk
```

1. Refine the idea and approve the brief. The skill saves it as `design/game-brief.md`.
2. After approval, build the prototype in `prototypes/<name>/`. Play it and describe what to change.
3. When the prototype is ready to grow, ask `$prototype` to turn it into a web project. Add one feature at a time and check the affected gameplay scenario.
4. Before release, use `$reduce-scope` to settle scope and `$release-checklist` to check readiness.

Use `$prototype --spike` to test a mechanic in isolation. For an existing game, `$audit-existing-game` helps identify its current state. [Workflow diagrams](workflow-diagrams.md)

## Work through the studio stages

In `standard` and `full` modes, the studio connects design, architecture, stories, and checks. Consult `$next-step` for the next stage and use `$check-stage-readiness` when the project's workflow calls for a readiness review.

| Stage | Result | Skills |
| --- | --- | --- |
| Concept | Approved idea, engine, and list of game systems | `$brainstorm`, `$setup-engine`, `$map-systems` |
| Systems design | Mechanic rules, tuning parameters, and acceptance criteria | `$design-game-system`, `$design-review`, `$review-game-design` |
| Technical setup | Architecture, decision records, and initial checks | `$create-architecture`, `$architecture-decision`, `$test-setup` |
| Pre-production | Tested game loop, UX specs, and initial stories | `$ux-design`, `$ux-review`, `$vertical-slice`, `$create-stories` |
| Production | Implemented stories with verified acceptance criteria | `$sprint-plan`, `$story-readiness`, `$implement-story`, `$qa-plan`, `$complete-story` |
| Polish | Checked performance, balance, and regressions | `$perf-profile`, `$balance-check`, `$regression-suite`, `$run-qa-cycle` |
| Release | Readiness review, changelog, and support plan | `$release-checklist`, `$launch-checklist`, `$write-changelog`, `$release-game` |

`$qa-plan` accepts a story file, a scope with matching stories, or an existing sprint. Use `$create-stories` to prepare stories in a new project. `$playtest-report` collects playtest observations in a report.

## Read an engine reference

Ask `$setup-engine reference godot modules/input.md` for a specific page, or
`$setup-engine reference godot` to list the effective pages. A version pin at
`.game-studios/engine-reference/godot/VERSION.md` overrides only `VERSION.md`.
For other pages the plugin still supplies its copies from `resources/engine-reference/godot/`.
Save new and customized pages under the game's `.game-studios/engine-reference/<engine>/`.

For shell use, run the helper from the installed plugin with an explicit game path.
The command prints the selected absolute path. Omit the final relative filename
to print one absolute path per effective page.

```sh
python "<plugin>/scripts/codex/engine_reference.py" --project "<game>" godot modules/input.md
```

## Delegation and approvals

In coordinated workflows, each built-in Codex subagent receives a concrete task, input documents, file boundaries and expected output. Count an independent review as complete after a separate subagent returns its findings. If that review cannot run, report it as `NOT ASSESSED`.

An approved design plus a request to build authorizes implementation and checks within that scope. Ask for new creative decisions, publication, release, commit and push separately. Distinguish document review, automated checks, and gameplay scenarios you actually ran. [Studio rules by task](studio-rules.md) · [Repository instructions for Codex](../AGENTS.md)

## Project settings and helpers

Shared settings live in `project.yaml`, with personal overrides in `project.local.yaml`. `modes.rigor` sets the amount of process. The engine determines the source and test roots. [Engine table](../resources/studio/engines/engines.tsv) · [Configuration precedence and defaults](../resources/studio/docs/config-resolution.md)

Use the [active package](../resources/package-context.md) and the game root to inspect settings and project state.

```sh
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" resolve-config --keys engine,review_mode,workflow
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper project-state.sh
```

Configuration resolution uses Python 3.11 or newer. Shell helpers use Bash, including Git Bash on Windows. Report any shell check you could not run. Browser checks require a running game and an available browser. [Codex hooks](hooks.md)

## Maintain the plugin

Edit skill instructions in `skills/` and shared resources in `resources/studio/`. From the plugin root, run `python scripts/codex/validate_package.py` to check the package. [Contributor guide](../CONTRIBUTING.md)
