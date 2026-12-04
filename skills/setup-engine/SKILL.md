---
name: setup-engine
description: "Sets up and pins the engine version: web for a new project unless Godot, Unity or Unreal is named. Use to choose or upgrade it, or to look up an effective engine reference page."
---

## Invocation and shared behavior

Use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) when resolving package paths, configuration, approvals, or delegation.

Invoke as `setup-engine`; arguments: `reference <engine> [page] | [engine] | [engine version] | refresh | upgrade [old-version] [new-version] | no args for guided selection`.


## Read-only reference lookup

For `$setup-engine reference <engine> [page]`, go directly to this lookup and return the result. Set `STUDIO_SKILLS` to the absolute parent of this installed skill’s directory. The plugin root is `$STUDIO_SKILLS/../..`. Run the plugin's `scripts/codex/engine_reference.py` with Python 3.11+:

```text
python "<plugin root>/scripts/codex/engine_reference.py" --project "<absolute game root>" "<engine>" "<relative page>"
```

Use the lowercase engine name. Omit the page argument to list all effective files, one absolute path per line. A relative page such as `modules/physics.md` returns the one effective absolute path to read. Pass each argument separately. The resolver selects a game override from `.game-studios/engine-reference/<engine>/` when present, otherwise the shared page from the installed plugin's `resources/engine-reference/<engine>/`. Return the resolved paths, report lookup errors, and stop. A lookup needs neither project setup nor an engine selection prompt and writes no files.

For other modes, use the same installed plugin root and set `STUDIO_SKILLS` before shell commands that reference it. Read the game's pin from `project.yaml`. Use the same resolver for engine pages. When the documented and configured versions differ, verify the cited APIs for the game's pin. Give delegated roles the selected pin and the resolved absolute paths.

Resolve `workflow` with `studio.py resolve-config`; use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) for precedence and fallback.
# Engine Setup

When this skill is invoked:

**Tier awareness.** The `workflow` tier resolved above governs which design
artifact this skill expects and the finish path it recommends in §12:
- **`minimal`** — the design artifact is the one-page `design/game-brief.md`
  (no GDDs, systems decomposition, or per-system design at this tier).
  `$setup-engine` runs *first* in the minimal path, so a missing brief here is
  normal, not a gap. The finish path is the 4-step floor.
- **`standard` / `full`** — the design artifact is `design/gdd/game-concept.md`
  and the finish path is the full pipeline.

If the helper fails, resolve the workflow from project settings as described above.

Ask with the question tool. Without one, list the options numbered and end your turn
to wait. A skipped or dismissed question is not an answer: ask again in plain text.

## 1. Parse Arguments

Modes:

- **Reference:** `$setup-engine reference godot modules/physics.md` — use the read-only lookup above and stop.
- **Full spec**: `$setup-engine godot 4.7` — engine and version provided
- **Engine only**: `$setup-engine unity` — engine provided, version will be looked up
- **Web**: `$setup-engine web` — a browser game with Vite and TypeScript, at the
  versions the web scaffold pins, or an existing web project (a `package.json`),
  recorded as it is. **Read `references/web.md` now and follow it**:
  it replaces Sections 3, 6, 7 and 7.5 for Web and gives the values Sections 4, 5
  and 5.5 write
- **No args**: `$setup-engine` — guided mode: an existing project keeps its engine;
  a new one is offered web first (Section 2)
- **Refresh**: `$setup-engine refresh` — update reference docs (see Section 10)
- **Upgrade**: `$setup-engine upgrade [old-version] [new-version]` — migrate to a new engine version (see Section 11)

---

## 2. Guided Mode (No Arguments)

**Read `references/2-guided-mode.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 3. Look Up Current Version

**Read `references/3-version.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 4. Update AGENTS.md Technology Stack

**Read `references/4-agents-md-stack.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 5. Record Project Conventions

**Read `references/5-project-conventions.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 5.5 Populate `project.yaml` (Primary Config Store)

**Read `references/5.5-project-yaml.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 6. Determine Knowledge Gap

**Read `references/6-knowledge-gap.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 7. Populate Engine Reference Docs

**Read `references/7-reference-docs.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 7.5 Scaffold the Engine Project

**Read `references/7.5-scaffold.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 8. Verify the AGENTS.md Engine Link

**Read `references/8-verify.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 9. Independent technical review

When this workflow needs another technical perspective, delegate a focused question to a built-in Codex subagent with relevant engine expertise. Include the project engine and version, the effective reference pages, the files under review, and the expected findings. The subagent does not need an installed role definition. If it cannot run, report that review as NOT ASSESSED.

Use `$setup-engine reference <engine> VERSION.md` and the relevant engine page to ground version-specific findings. Ask the user before changing a project-specific reference page.

---
## 10. Refresh Subcommand

If invoked as `$setup-engine refresh`:

1. Read the game's engine name and version from `project.yaml`.
2. Resolve the effective pages for that engine and check the official sources for the project's pin.
3. For each new or changed fact, follow the per-page override procedure in `references/7-reference-docs.md`. Leave unchanged pages in the shared baseline. A refresh with no substantive changes creates no project files.
4. Report the project pin, sources checked and pages changed or still unverified.

---

## 11. Upgrade Subcommand

**Read `references/11-upgrade.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 12. Output Summary

**Read `references/12-output-summary.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Guardrails

- Check the engine version (web search or the user's word): a guessed pin breaks APIs
- Store machine-readable settings only in `project.yaml` or `project.local.yaml`. Keep constraints in existing rule documents, testing requirements in QA documents, and durable decisions in ADRs.
- Ask before overwriting reference docs (they hold checked notes); append or update
- Keep references for other engines when switching the project pin
- Show the proposed AGENTS.md change when a new engine decision needs approval; after that decision, write and verify it without asking again
- If a web search returns ambiguous results, show the user and let them decide
- When the user chose **GDScript**: copy the GDScript AGENTS.md template from **A1** in `references/godot-language-config.md` exactly. Do not add "C++ via GDExtension" to the Language field. GDScript projects may use GDExtension, but it is not a primary project language. For native extensions, ask a built-in Codex subagent with GDExtension expertise to review the scoped changes.

---

## Appendix A — Godot Language Configuration

Moved out of this file so it costs nothing on non-Godot runs.

**When the chosen engine is Godot, read**
`references/godot-language-config.md`
and use the subsection for the chosen language:

- **A1** — AGENTS.md Technology Stack templates (GDScript / C# / Both)
- **A2** — naming conventions
- **A3** — no longer used; engine guidance is selected in the task brief

**Load discipline.** On any engine other than Godot, **never load it** — nothing in Sections 4, 5 or 5.5 needs it, and reading it anyway spends the tokens the split exists to save. On Godot, read it once when you first reach Section 4 and keep using it for Sections 5 and 5.5; do not re-read it at each reference.
