# Unreal project workflows

Use this page for Unreal work in `design-game`, `create-game`, `improve-game`,
and `playtest`. The game project supplies its structure, declared engine
association, commands, dependencies, and requested target. Do not require a Web
prototype, Studio resolver, separate setup skill, or production registries.

## Identify the project and its version

- A project-root `*.uproject` file is the characteristic Unreal project marker.
  Read it as JSON. Its `EngineAssociation` can be a launcher version string or a
  source-build GUID; a GUID alone does not reveal the engine version. Epic's
  [Managing Game Code](https://dev.epicgames.com/documentation/unreal-engine/managing-game-code-in-unreal-engine)
  docs describe this distinction. Treat an association or version written in
  project files as the project's recorded value, not proof that the matching
  editor is installed or available.
- If the `.uproject` is missing, malformed, or conflicts with surrounding files,
  state what the evidence supports and ask before assuming Unreal. `Source/`,
  `Content/`, `Config/`, `Binaries/`, or generated IDE files alone are not enough
  to assert a complete Unreal project.
- Read the existing `AGENTS.md`, README/project docs, `.uproject`, relevant
  source/build files and CI only as needed. Preserve the project's folder layout
  and existing content. Do not scaffold over an existing game or create Studio
  lifecycle files.
- Before making a version-specific API claim, read the effective reference for
  the relevant topic: prefer the game's
  `.game-studios/engine-reference/unreal/<page>`, otherwise use
  `resources/engine-reference/unreal/<page>` from this package. Confirm that the
  page covers the project's recorded version. If it does not, say what version or
  topic is uncovered; do not infer support from a newer reference.

## Choose work and commands

- For a new Unreal game, settle the requested game direction, then describe a
  small Unreal-native first scope and identify what requires the Unreal Editor.
  Do not divert to Web. Create only the project/source files requested and do
  not claim that a project is ready to open or play without the relevant checks.
- For an existing game, use its instructions and documented build/test/run
  commands. Make only the requested change in its established locations and use
  matching tests when present. Do not assume that `UnrealEditor`, UnrealBuildTool,
  an SDK, a license, or a headless build is installed because project files exist.
- Check a documented command using the environment and executable/path it names.
  If no suitable command is documented or its executable is unavailable, state
  the exact command/tool that is missing and ask for the required path or access
  only if the task needs it. Never substitute a stub or invented command.

## Check and report honestly

- When a requested check cannot run, report the exact missing executable,
  license, SDK, or other prerequisite. Mark affected build, launch, or gameplay
  **NOT ASSESSED**. Static file inspection or source edits do not prove that the
  project compiles or runs.
- For example, when the project documents no build/run command and no editor path
  is configured, check whether `UnrealEditor` is available on `PATH`. If it is
  not, report that exact result along with the absence of a project command and
  mark build, launch, and gameplay **NOT ASSESSED**. Do not claim that the editor
  is absent from the whole machine based only on a `PATH` lookup.
- Keep project inspection/static checks, automated checks actually run, and
  observed gameplay separate. An unavailable editor is not a gameplay session.
- In playtest, analyze supplied real player notes as notes. For a live test,
  report the editor/tool blocker and **NOT ASSESSED**; do not invent observations.

## Small fixtures used for instruction review

- `fixtures/minimal-project/` contains a `.uproject` with a recorded engine
  association and sample project structure. Its README intentionally declares no
  build or gameplay command.
- `fixtures/source-build-project/` uses a GUID association to demonstrate that
  the GUID alone does not provide a version string.
- `fixtures/ambiguous-project/` contains Unreal-like folders without a `.uproject`
  marker, to check that weak evidence is not overstated.

These fixtures check instruction selection and project facts only. They do not
prove an editor is installed or that an Unreal project builds or plays.
