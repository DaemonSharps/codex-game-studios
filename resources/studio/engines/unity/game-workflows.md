# Unity project workflows

Use this page for the Unity route in `design-game`, `create-game`, `improve-game`,
and `playtest`. The project is the source of truth for its structure, commands,
dependencies, and requested target. Do not require Web, the Studio resolver, an
extra setup skill, or production registries.

## Identify the project and its version

- Treat `ProjectSettings/ProjectVersion.txt` as the strongest Unity signature.
  Read its `m_EditorVersion` value as the project's recorded editor version. It
  does not prove that this editor is installed or available. A `ProjectSettings/`
  directory, `Assets/`, `Packages/manifest.json`, or a `.sln` file alone is only
  supporting evidence; if the characteristic project file is absent or evidence
  conflicts, describe the uncertainty and ask before assuming Unity.
- Read the existing `AGENTS.md`, `README`, project docs, `Packages/manifest.json`,
  and relevant CI files as present. Follow project-specific structure and commands.
  Unity source belongs under `Assets/`; packages and project settings may be under
  `Packages/` and `ProjectSettings/`. Do not create Studio lifecycle files or
  invent a project command.
- Read only files needed for the request. Treat package versions declared by the
  project as project facts, not proof that packages are installed or that code
  compiles.

## Choose work and source claims

- For a new game, first settle the requested game direction. If Unity is requested
  or selected, describe a small Unity-native first scope and identify what would
  need the Unity Editor. Do not divert to a Web prototype. Without the Editor,
  limit implementation to source/project files the user requested; do not claim a
  generated project is ready to open or play.
- For an existing game, use the project's own structure and documented scripts.
  Make the smallest requested change in `Assets/` and matching tests where the
  project provides them. Do not scaffold over an existing Unity project.
- Before making version-specific API claims, check the effective reference for the
  relevant page: prefer the game's `.game-studios/engine-reference/unity/` page,
  otherwise use `resources/engine-reference/unity/` from this package. Check that
  the page actually covers the version in `ProjectVersion.txt`. If it does not,
  say what is not covered; do not present a guess as sourced guidance.
- Use only commands documented by the project or confirmed available in its
  environment. Do not assume `Unity`, Unity Hub, a license, SDK, or a headless
  build command is installed just because project files exist.

## Check and report honestly

- If a requested Editor operation cannot run, state the exact missing executable,
  license, SDK, or other prerequisite. Mark build, launch, and gameplay **NOT
  ASSESSED** when the missing prerequisite prevents those checks. Static source
  inspection and file creation do not establish that Unity compiles or runs it.
- Keep evidence labels separate: project inspection/static checks, automated
  checks actually run, and observed gameplay. Never count an unexecuted or stubbed
  command as a passing check.
- In playtest, analyze supplied real player notes when available. For a live test,
  report the Editor/tool blocker and **NOT ASSESSED** if the game cannot be opened;
  do not invent player observations. A code or scene review is not a playtest.

## Small fixture used for instruction review

`fixtures/minimal-project/` contains the Unity project marker and a small set of
representative project files. Use it to reason about recognition and which project
facts are available. `fixtures/ambiguous-project/` contains only an `Assets/`
folder to check that weak evidence is not overstated. These fixtures do not prove
that Unity is installed, that a build succeeds, or that gameplay works.
