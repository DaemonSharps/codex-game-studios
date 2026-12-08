---
name: improve-game
description: "Implement and verify a requested feature or bug fix in an existing game while following its project conventions and preserving unrelated work. Use when the user asks to change a game they already have."
---

## Improve an existing game

Work in the existing game root. Read its `AGENTS.md` files, relevant source and tests, project configuration, and current Git changes before editing. Resume from the files and project history; a Studio session file, onboarding, stage, registry, story, or checkpoint is not required. Do not scaffold or reorganize the project.

### Understand and plan

Use the requested change and preferences already present in project docs, config, code, tests, and recent history. Inspect the project's actual scripts and tool versions before choosing commands or APIs. For Web, check `package.json`, its lockfile, build/test scripts, and the relevant browser tooling. Use the existing test framework and conventions; do not install dependencies or replace project configuration as a shortcut.

Trace the affected gameplay path and identify the smallest relevant files. For Godot, follow the [Godot workflows](../../resources/studio/engines/godot/game-workflows.md) to identify the native project, available CLI version, and project-supported checks. For a bug, reproduce the reported failure and add a regression check that fails before the fix. For a feature, add a check for the requested behavior. Keep the change within the request. Ask before a material creative choice, a change to the agreed direction, or a substantial scope increase; proceed with reversible implementation details and state harmless assumptions.

### Implement and verify

Preserve unrelated files, local preferences, user changes, and project structure. Never overwrite or delete work outside the requested change. Add or update checks using project conventions. Run the project's relevant existing checks and report the exact commands and results. For a bug fix, confirm the regression check failed on the old behavior and passes after the fix.

For a Web game, start it with its documented project command, use real browser input for the changed interaction, inspect the visible result and browser errors, and save a screenshot under the game's existing evidence location when one exists. If launch or browser access is unavailable, state the exact blocker and mark observed gameplay **NOT ASSESSED**; a build or source review alone is not gameplay evidence. Do not create a new evidence hierarchy just for this task.

### Report

Summarize the game behavior changed, files changed, checks actually run, observed result and evidence location. Separate automated checks from observed gameplay. State any check that could not run and its reason. Suggest one useful next step only when it follows from the result. Do not publish, deploy, or release without a separate request.
