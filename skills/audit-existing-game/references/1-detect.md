# $audit-existing-game — Phase 1: Detect Project State

> Part of `$audit-existing-game`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## Phase 1: Detect Project State

Emit one line before reading: `"Scanning project artifacts..."` — this confirms the
skill is running during the silent read phase.

Then read silently before presenting anything else.

### Existence check
- `project.stage` in `project.yaml` — if present, use that configured value; otherwise assess maturity from artifacts without assigning a project stage
- `design/gdd/game-concept.md` (or, at the minimal tier, `design/game-brief.md`) — concept exists?
- `design/gdd/systems-index.md` — systems index exists?
- Count GDD files: `design/gdd/*.md` (excluding game-concept.md and systems-index.md)
- Count ADR files: `docs/architecture/adr-*.md`
- Count story files: `production/epics/**/*.md` (excluding EPIC.md)
- `project.yaml` (`engine.name`) — engine configured?
- For the configured engine, resolve VERSION.md and check whether it covers the project pin. Shared pages count in a game without local overrides.
- Glob `docs/adoption-plan-*.md` — note the filename of the most recent prior plan if any exist

### Assess maturity (if `project.stage` is unset)
Use the same heuristic as `$assess-project-stage`:
- 10+ meaningful, non-whitespace source files in the code root → Production
- Stories in `production/epics/` → Pre-Production
- ADRs exist → Technical Setup
- systems-index.md exists → Systems Design
- game-concept.md (or `design/game-brief.md`) exists → Concept
- No meaningful source or game/design/production artifacts → Fresh (not a brownfield project — suggest `$start`)

Any meaningful source code is evidence of an existing game, including fewer
than 10 files. The 10-file threshold is only the Production maturity heuristic.

Ignore zero-byte and whitespace-only installer files. A detected maturity is
observational and does not assign or write `project.stage`. If an explicit
`Concept` conflicts with more advanced artifacts, report the discrepancy while
keeping the configured stage authoritative.

If the project appears fresh (no meaningful artifacts; empty installer files
do not count), use `ask the user`:
- "This looks like a fresh project — no existing artifacts found. `$audit-existing-game` is for
  projects with work to migrate. What would you like to do?"
  - "Run `$start` — begin guided first-time onboarding"
  - "My artifacts are in a non-standard location — help me find them"
  - "Cancel"

`$start` and Cancel end this skill: say which, and stop.

**If they pick "help me find them"**, search before asking anything else:

1. Search the folder they named, if they named one; otherwise the whole
   project, skipping `<studio-package>/resources/studio/`, `.git/`, `.game-studios/engine-reference/`,
   `<studio-package>/resources/studio/studio-tests/`, `node_modules/` and the engine's build and
   cache folders.
2. Glob `**/*.md` there, then Grep the matches for the headings each artifact
   carries: a GDD has `## Overview` with `## Detailed Rules` or
   `## Detailed Design`; an ADR `## Status` with `## Decision`; a story
   `## Acceptance Criteria` with a `Status` line; a concept doc
   `## Elevator Pitch` or `## Game Pillars`; a brief `## Core loop` with
   `## Features` (`## MVP` in briefs from before 1.3.0).
3. Show what was found, grouped by type, each with the place every skill reads
   it from: GDD → `design/gdd/[name].md`; ADR →
   `docs/architecture/adr-NNNN-[name].md`; story →
   `production/epics/[epic]/story-NNN-[name].md`; concept →
   `design/gdd/game-concept.md`; brief → `design/game-brief.md`. If nothing
   matched, say so, name the folders and headings searched, and offer `$start`.
4. Ask before moving anything — a move takes the file away from its old path,
   so it is a `file_deletions` decision: "May I move these [N] files to the
   standard folders?" — `[A] Move them all` / `[B] Let me pick which` /
   `[C] Don't move them — I'll do it myself`. Move with `git mv` in a git
   repository (the file's history follows it), plain `mv` otherwise. Never
   overwrite a file already at the target: name the clash and skip that file.
   Files are moved, never edited.
5. After the moves, run Phase 1 again from the top, so the audit reads the files
   where every other skill will. With [C], print the moves as a list and stop.

Report: "Detected phase: [phase]. Found: [N] GDDs, [M] ADRs, [P] stories."

---
