# Directory Structure

```text
/
├── AGENTS.md                    # Master configuration
├── project.yaml                 # Machine-readable project config — engine, modes, stage (source of truth)
├── .codex/agents/               # Native TOML role definitions
├── .codex/game-studios/         # Shared studio docs, rules, engine templates and helpers
│   └── studio-tests/            # Evaluation specs for studio skills and roles
├── .game-studios/engine-reference/  # Optional project overrides, organized by engine and page
├── <code root>/                 # Game source code — THE PATH IS ENGINE-SPECIFIC, see below
├── assets/                      # Game assets (art, audio, vfx, shaders, data)
├── design/                      # Game design documents (gdd, narrative, levels, balance)
├── docs/                        # Technical documentation (architecture, api, postmortems)
├── tests/                       # Game test suites (unit, integration, performance, playtest)
├── tools/                       # Build and pipeline tools (ci, build, asset-pipeline)
├── prototypes/                  # One-shot games, throwaway prototypes (outside the code root)
└── production/                  # Production management (sprints, milestones, releases)
    ├── session-state/           # Ephemeral session state (active.md — gitignored)
    └── session-logs/            # Session audit trail (gitignored)
```

Studio skills live in the installed plugin. In the studio source checkout they are under `.agents/skills/`. Game source, asset, test and production folders develop as the project needs them.

## Reading engine references

`engine.name` and `engine.version` in the game's `project.yaml` identify the target
engine and version. In Codex, use `$setup-engine reference <engine> [page]` to
inspect references. For example, `$setup-engine reference godot modules/physics.md`
reads the effective Godot physics page. Omitting the page lists the available
pages. This command only reads the references.

From a shell, invoke the resolver from the installed plugin:

```text
python "<plugin>/scripts/codex/engine_reference.py" --project "<game>" <engine> [relative-file]
```

For each page, the resolver selects `.game-studios/engine-reference/<engine>/<relative-file>`
from the game when present, then falls back to `resources/engine-reference/<engine>/<relative-file>`
in the plugin. With a page argument it prints the absolute path to the selected file. Without
one it lists the effective absolute paths, including project-only pages. An override of
`VERSION.md` changes the reference text for that page only. Check it against the engine
version pinned in `project.yaml` when making version-specific claims.

## The code root is engine-specific

**Two of the four supported engines will not build a project whose code sits in
`src/`.** This is not a style preference — it is a hard constraint of the engine's
own toolchain:

| `engine.name` | Code root | Why it cannot be `src/` |
|---|---|---|
| **Godot** | `src/` | No constraint — Godot loads from `res://` anywhere under the project root. |
| **Unity** | `Assets/` | Unity compiles **only** `Assets/` and `Packages/`. Code outside them is invisible to the compiler. |
| **Unreal** | `Source/<Module>/` | UnrealBuildTool discovers modules under `Source/`; content lives in `Content/`. A module elsewhere is not built. |
| **Web** | `src/` | No constraint — Vite builds what `index.html` imports. |

**Resolve the code root from `engine.name` before writing any source file.** A
path shown as `src/…` alone is a Godot example: read it as *"the code root"* and
substitute the row above. `src/` is the table's Godot row, not a universal path.

**Tests follow the same rule** — the same compilers decide what they see:

| `engine.name` | Test root | Anywhere else |
|---|---|---|
| **Godot** | `tests/unit/`, `tests/integration/` | — |
| **Unity** | `Assets/Tests/EditMode/`, `Assets/Tests/PlayMode/` | not compiled: "0 tests, Passed" |
| **Unreal** | `Source/<Module>/Private/Tests/` | not built: "No automation tests matched" |
| **Web** | `tests/unit/` (Vitest), `tests/integration/` (Playwright) | — |

The rows are the engine table, `.codex/game-studios/engines/engines.tsv`; `engine.code_root`
and `engine.test_root` override them.

Read `tests/unit/[system]/` (or `integration/`) anywhere as the test root plus `[System]/`.
