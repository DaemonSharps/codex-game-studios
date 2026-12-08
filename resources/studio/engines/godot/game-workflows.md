# Godot workflows without the editor UI

Use this page for the four user-facing game skills when the project is Godot. Work from the native project and the tools already available; do not require the graphical editor or install an engine/editor as part of the task.

## Identify the project and its tools

- Treat a root `project.godot` as the native project marker. Read it with the project's `README`, `AGENTS.md`, source, tests, and current changes before choosing paths or commands. Godot conventionally stores scripts, scenes, and resources under `res://`; follow the actual tree rather than assuming directories.
- `config/features` in `project.godot` is a project compatibility feature list. It does not establish the exact engine release used to create or run the project.
- If a Godot executable is available, run `godot --version` and report its exact output as the available version. Do not infer the installed version from `project.godot`, a reference page, or a version pin. If the command is missing, report that the Godot CLI/editor executable is unavailable; continue source/design work where possible, and mark engine execution **NOT ASSESSED**.
- Resolve commands from scripts in the project, README/agent instructions, CI, or a checked-in test runner. For a minimal native project with no project-specific command, the general Godot launch command is `godot --path .`; use `godot --headless --path . --quit-after 5` only as a short noninteractive smoke run. A smoke run does not establish that a player-facing session was observed.
- Only run a test command when the project contains its test runner or documents that command. For example, gdUnit4 requires its checked-in `addons/gdUnit4/bin/GdUnitCmdTool.gd`; do not present that command as universally available. Headless checks can also be unavailable or incomplete when project resources have not been imported or a display/device is required.

## Use the guide for each skill

- **design-game:** use project settings and existing materials to understand the current game and constraints; keep new creative decisions with the user. Do not run or claim to test the game for a design-only request.
- **create-game:** a requested Godot route may create a small native `project.godot` project and source files without opening the editor. Inspect the target first and preserve existing files. Run the available CLI checks; if no executable is available, report static work separately and gameplay **NOT ASSESSED**.
- **improve-game:** follow the existing Godot project structure and test runner. Use a focused headless check only when its prerequisites are present. Report the exact command and outcome; a parse or smoke check is not observed gameplay.
- **playtest:** attempt a player-facing run only when an available Godot executable and usable display path support it. If only headless execution is possible, report that limitation and **NOT ASSESSED** for observed play. Player notes remain a separate evidence source.

## Source version-specific claims

Before recommending a Godot API or version-sensitive setting, read the matching page under `resources/engine-reference/godot/` (or the game's `.game-studios/engine-reference/godot/` override) and compare the documented coverage with the exact output of `godot --version`. State the source and version it covers. If the installed version is unavailable, differs from the reference, or the relevant behavior is not covered, do not assert compatibility: report **NOT SOURCEABLE** with the missing source/version evidence. A project compatibility feature is not a substitute for this check.
