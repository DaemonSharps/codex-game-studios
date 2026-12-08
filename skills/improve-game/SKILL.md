---
name: improve-game
description: "Implement and verify a requested feature or bug fix in an existing game while following its project conventions and preserving unrelated work. Use when the user asks to change a game they already have."
---

## Improve an existing game

Work in the existing game root. Read its `AGENTS.md` files, relevant source and tests, project configuration, and current Git changes before editing. Resume from the files and project history; a Studio session file, onboarding, stage, registry, story, or checkpoint is not required. Do not scaffold or reorganize the project.

For Unity, use [Unity project workflows](../../resources/studio/engines/unity/game-workflows.md) to recognize the project, read its recorded version without treating it as an installed version, select applicable references, and report Editor/tool limits.

For Unreal, use [Unreal project workflows](../../resources/studio/engines/unreal/game-workflows.md) to recognize the project, distinguish its declared engine association from an installed version, select applicable references and project commands, and report exact Editor/tool limits.

### Understand and plan

Use the requested change and preferences already present in project docs, config, code, tests, and recent history. Inspect the project's actual scripts and tool versions before choosing commands or APIs. For Web, check `package.json`, its lockfile, build/test scripts, and the relevant browser tooling. Use the existing test framework and conventions; do not install dependencies or replace project configuration as a shortcut.

Trace the affected gameplay path and identify the smallest relevant files. For Godot, follow the [Godot workflows](../../resources/studio/engines/godot/game-workflows.md) to identify the native project, available CLI version, and project-supported checks. For a bug, reproduce the reported failure and add a regression check that fails before the fix. For a feature, add a check for the requested behavior. Keep the change within the request. Ask before a material creative choice, a change to the agreed direction, or a substantial scope increase; proceed with reversible implementation details and state harmless assumptions.

For a balance, economy, or progression request, use only the relevant project data and the user's target values. Compare a small, named outcome (for example, turns to afford an upgrade) with that target, make the smallest data-backed adjustment, and run the existing check for that outcome. If targets or usable data are missing, ask for them or label a proposed value as a hypothesis; do not call the balance correct. For optimization, choose one reported bottleneck, capture a baseline and the same measurement after the change with the available profiler or timing check, and state the setup. If comparable measurement is unavailable, give the exact reason and mark performance impact **NOT ASSESSED**. Read only material needed for this request. A local multiplayer mock can check message handling, but does not establish network feel or real latency behavior.

### Implement and verify

Preserve unrelated files, local preferences, user changes, and project structure. Never overwrite or delete work outside the requested change. Add or update checks using project conventions. Run the project's relevant existing checks and report the exact commands and results. For a bug fix, confirm the regression check failed on the old behavior and passes after the fix.

For a Web game, start it with its documented project command, use real browser input for the changed interaction, inspect the visible result and browser errors, and save a screenshot under the game's existing evidence location when one exists. If launch or browser access is unavailable, state the exact blocker and mark observed gameplay **NOT ASSESSED**; a build or source review alone is not gameplay evidence. Do not create a new evidence hierarchy just for this task.

For Unity, edit only the requested project files under `Assets/` and follow its documented command and test conventions. Check version-specific API use against the project's applicable Unity reference. Without the required Editor/license/SDK, report the specific blocker and **NOT ASSESSED** for build, launch, and observed gameplay; source inspection and file checks are not a successful Unity run.

### Report

Summarize the game behavior changed, files changed, checks actually run, observed result and evidence location. Separate automated checks from observed gameplay. State any check that could not run and its reason. Suggest one useful next step only when it follows from the result. Do not publish, deploy, or release without a separate request.
