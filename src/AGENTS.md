# Source Directory

When writing or editing game code in this directory, follow these standards.

## Engine Version Warning

Before using an engine API, request `$setup-engine reference <engine> VERSION.md`
and the relevant subsystem page. Each request uses the game's page under
`.game-studios/engine-reference/<engine>/` when present, then falls back to the
plugin's bundled reference. Confirm API signatures against the installed version.

## Coding Standards

- All public APIs require doc comments
- Gameplay values must be **data-driven** (external config files), never hardcoded
- Prefer dependency injection over singletons for testability
- Architecture decisions go in `docs/architecture/` as ADRs — **how many depends on
  `modes.workflow`**: all at `full`, critical only at `standard`, none required at
  `minimal` (the decision log carries them)
- Commits must reference the relevant story ID or design document

## File Routing

Match the engine-specialist agent to the file type being written.
`$setup-engine` records which specialist handles code, shaders and UI in the
`specialists` block of `project.yaml`.

When in doubt, use `specialists.code` from `project.yaml`.

## Tests

Use the test directory configured for the game engine. Run `$test-setup` to
scaffold the test framework if it does not exist yet.
Every gameplay system should have unit tests covering its formulas and edge cases.

## Verification-Driven Development

Write tests first when adding gameplay systems.
For UI changes, verify with screenshots.
Compare expected output to actual output before marking work complete.
