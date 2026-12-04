# $test-setup — Phase 2: Present Plan

> Part of `$test-setup`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## Phase 2: Present Plan

Based on the engine detected and the existing state, present a plan:

For Web, run `python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper test-scaffold.sh web --dry-run` first. Use its actual `WOULD_CREATE`, `EXISTS`, `SKIPPED` and `NEEDS` rows to name the files and any separately planned changes.
If the generated Web workflow is skipped because the lockfile or test commands
are custom or missing, keep any existing workflow. Review which command runs
Vitest and which runs Playwright. Present a project-specific CI plan that
runs both from locked dependencies before creating or editing a workflow.

```
## Test Setup Plan — [Engine]

I will create the following (skipping any that already exist):

tests/
  unit/           — Isolated unit tests for formulas, state, and logic   (Godot, Web)
  integration/    — Cross-system tests and save/load round-trips         (Godot, Web)
  smoke/          — Critical path test list (15-minute manual gate)
  README.md       — Test framework documentation

[Web: unit/ holds Vitest tests and integration/ Playwright tests; the helper
 test-scaffold.sh web makes the files and adds playwright.config.ts]

[Unity/Unreal: unit and integration tests go under the engine's test root
 instead — Unity Assets/Tests/EditMode|PlayMode/, Unreal
 Source/<Module>/Private/Tests/ — because neither compiles code in tests/]

production/qa/
  evidence/       — Screenshot and manual test sign-off records

[Engine-specific files — see per-engine details below]

.github/workflows/tests.yml  — CI: run tests on every push to main

Estimated time: ~5 minutes to create all files.
```

Ask: "May I create these files? I will not overwrite any test files that
already exist at these paths."

Apply the approved file plan after an explicit yes. This is the setup
approval named in `SKILL.md` and applies in every automation mode.

---
