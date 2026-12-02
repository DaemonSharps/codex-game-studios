---
name: test-setup
description: "Sets up the test framework and CI: tests/ directory, engine runner, GitHub Actions workflow. Use once, before the first sprint."
---

## Codex invocation and environment

Resolve shared `.codex/game-studios/` paths in this skill and its references under the installed plugin root, three directories above this skill's directory. Pass absolute paths to shared inputs in commands and handoffs.

Invoke this workflow as `$test-setup`. Treat any text following the skill name as its arguments (expected form: `[force]`).
Ask the user when a workflow decision is required. Delegate work through the named Studio subagent available in the Codex session, honoring game-local overrides. Report required reviews that could not run.

For engine checks, read the configured engine and version from `project.yaml`. Use the read-only `$setup-engine reference <engine> [page]` lookup: read the returned absolute file, or select the needed pages from its listing. Verify claims for the project pin if a page covers another version. Pass the pin and resolved page paths to any delegated reviewer.

Resolve these settings using the repository helper: `python scripts/codex/studio.py resolve-config --keys automation,workflow,qa.level`. Pass each key as data; do not build or execute shell text from user arguments or configuration. If the helper is unavailable, read `project.local.yaml` then `project.yaml` and follow `.codex/game-studios/docs/config-resolution.md` manually.
**Automation mode**: Resolve `modes.automation` (`project.local.yaml` →
`project.yaml` → default `collaborative`). Every question and
every file write follows `.codex/game-studios/docs/automation-modes.md`
(collaborative asks always · guided major-only · autonomous logs and proceeds;
`automation_always_ask` categories always prompt).

# Test Setup

This skill scaffolds the automated testing infrastructure for the project.
It detects the configured engine, generates the appropriate test runner
configuration, creates the standard directory layout, and wires up CI/CD
so tests run on every push.

Run this once during the Technical Setup phase, before any implementation
begins. A test framework installed at sprint start costs 30 minutes.
A test framework installed at sprint four costs 3 sprints.

**Output:** `tests/` directory structure + `.github/workflows/tests.yml`

---

## Phase 1: Detect Engine and Existing State

**Read `references/1-detect.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 2: Present Plan

**Read `references/2-plan.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 3: Create Directory Structure

**Read `references/3-directories.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 4: Create CI/CD Workflow

**Read `references/4-ci.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 5: Create Smoke Test Seed

**Read `references/5-smoke-seed.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 6: Post-Setup Summary

**Read `references/6-summary.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Collaborative Protocol

- **Never overwrite existing test files** — only create files that are missing.
  If a test runner file exists, leave it as-is.
- **Always ask before creating files** — Phase 2 requires explicit approval.
- **Engine detection is non-negotiable** — if the engine is not configured,
  stop and redirect to `$setup-engine`. Do not guess.
- **`force` flag skips the "already exists" early-exit but never overwrites.**
  It means "create any missing files even if the directory already exists."
- For Unity CI, note that the `UNITY_LICENSE` secret must be configured
  manually. Do not attempt to automate license management.
