---
name: create-game
description: "Create a new playable game from the user's idea, prepare its project, run the available checks, and show evidence that it works. Use when the user asks to make a new game, including a direct request without a separate design session."
---

## Create a game

Use the active package containing this skill. Read [package context](../../resources/package-context.md) to locate engine resources. Work in the game root the user names; for an empty directory, treat the request itself as the approved direction. Do not require `design-game`, onboarding, project stages, setup skills, registries, or grow workflows.

For a Godot request, follow the [Godot workflows](../../resources/studio/engines/godot/game-workflows.md): author the native project without opening the editor and report unavailable engine checks honestly. The starter and helper steps below apply to Web.

### Understand the request

Reuse the idea, player action, controls, and style already supplied. Ask only for a choice that materially changes the game. If the user gave enough to build a small first version, state any harmless assumption and proceed. Keep the requested engine; do not route an explicitly requested native game to Web. For Godot, follow the native route linked above; for Unity, follow [Unity project workflows](../../resources/studio/engines/unity/game-workflows.md) and report any Editor-dependent work that cannot be checked. For Unreal, follow [Unreal project workflows](../../resources/studio/engines/unreal/game-workflows.md) and report exact Editor or tool blockers.

Keep the first playable scope small: one clear objective, a short repeatable action, visible feedback, and controls the user can try. Do not introduce new creative direction that would materially change the request without checking first.

### Prepare and build

1. Inspect the target directory and its `AGENTS.md` when present. Preserve existing files. If it is not an empty/new project, stop before scaffolding and handle it as an existing-game change rather than overwriting it.
2. Resolve commands and project facts from the project itself. For Web, the package helper creates only missing starter files and reports conflicts; it never replaces existing paths:

   ```sh
   python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper create-web-game.sh --root "<game-root>" --title "<game title>"
   ```

   If the helper reports a collision or failure, preserve the files and report the exact paths. Do not continue as if a complete scaffold exists.
3. For Web, implement the requested game in the generated project. Replace generic starter behavior with the requested player action and feedback. Keep tuning data in `data/config.json`; keep gameplay logic independently testable in `src/game.ts`. The starter provides a visible canvas and status label plus a real keyboard test; adapt that test to the game's visible objective and feedback. Do not copy hook-driven, manual-clock, single-file-build, or one-shot starter conventions into this route.
4. For Web, install only this project's pinned dependencies when absent. Installing packages runs third-party scripts and accesses the network: ask the user before the first such install. Do not install game editors for other engines.
5. For Web, add or adapt unit and browser checks for the core rule and the player's actual keyboard or pointer input. Run `npm run build`, `npm test`, and any project-specific checks that apply. The Playwright check launches the Vite game, presses the real browser key, checks visible feedback and browser errors, and writes `evidence/initial-play.png`; inspect that screenshot as evidence.

For Unity, put requested C# source under `Assets/` and use commands that the project documents and the environment can run. Do not invent a Unity command or treat source creation as a complete playable project. If the Editor or another required tool is unavailable, state the exact blocker and mark build, launch, and gameplay **NOT ASSESSED**.

For Unreal, follow the project structure and documented commands; do not invent a build command or treat source files as proof of a playable project. If Unreal Editor or another required tool is unavailable, give the exact blocker and mark the affected build, launch, and gameplay checks **NOT ASSESSED**.

### Report

For Web, give the launch command and controls, link the screenshot, and report exact browser and build/test commands. For Unity or Unreal, summarize the project files changed and the documented commands available. Separate static validation, automated checks, and observed gameplay. If an Editor or other required tool is unavailable, name it and mark the affected build, launch, or gameplay check **NOT ASSESSED**; do not infer success from files or a successful build. Report any remaining issue with its exact path or error.

Only prepare a distributable export if requested. A local build for verification does not publish or deploy the game.
