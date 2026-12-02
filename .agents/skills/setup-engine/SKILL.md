---
name: setup-engine
description: "Sets up and pins the engine version: web for a new project unless Godot, Unity or Unreal is named. Use to choose or upgrade it, or to look up an effective engine reference page."
---

## Codex invocation and environment

Resolve shared `.codex/game-studios/` paths in this skill and its references under the installed plugin root, three directories above this skill's directory. Pass absolute paths to shared inputs in commands and handoffs.

Invoke this workflow as `$setup-engine`. Treat any text following the skill name as its arguments (expected form: `reference <engine> [page] | [engine] | [engine version] | refresh | upgrade [old-version] [new-version] | no args for guided selection`).
Ask the user when a workflow decision is required. Delegate work through the named Studio subagent available in the Codex session, honoring game-local overrides. Report required reviews that could not run.

## Read-only reference lookup

For `$setup-engine reference <engine> [page]`, go directly to this lookup and return the result. Set `STUDIO_SKILLS` to the absolute parent of this installed skill’s directory. The plugin root is `$STUDIO_SKILLS/../..`. Run the plugin's `scripts/codex/engine_reference.py` with Python 3.11+:

```text
python "<plugin root>/scripts/codex/engine_reference.py" --project "<absolute game root>" "<engine>" "<relative page>"
```

Use the lowercase engine name. Omit the page argument to list all effective files, one absolute path per line. A relative page such as `modules/physics.md` returns the one effective absolute path to read. Pass each argument separately. The resolver selects a game override from `.game-studios/engine-reference/<engine>/` when present, otherwise the shared page from the installed plugin's `resources/engine-reference/<engine>/`. Return the resolved paths, report lookup errors, and stop. A lookup needs neither project setup nor an engine selection prompt and writes no files.

For other modes, use the same installed plugin root and set `STUDIO_SKILLS` before shell commands that reference it. Read the game's pin from `project.yaml`. Use the same resolver for engine pages. When the documented and configured versions differ, verify the cited APIs for the game's pin. Give delegated roles the selected pin and the resolved absolute paths.

Resolve these settings using the repository helper: `python scripts/codex/studio.py resolve-config --keys workflow`. Pass each key as data; do not build or execute shell text from user arguments or configuration. If the helper is unavailable, read `project.local.yaml` then `project.yaml` and follow `.codex/game-studios/docs/config-resolution.md` manually.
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

## 5. Populate Technical Preferences

**Read `references/5-technical-preferences.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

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

## 9. Verify Specialist Instructions

On Web there is no engine specialist agent: skip this section and say so
(`references/web.md`, W7).

For each specialist selected in the project's routing, read the game's
`.codex/agents/<name>.toml` if present. Otherwise, read the matching `.codex/agents/`
file under the installed plugin root. Check for a `Version Awareness` section.
Report roles unavailable in this session and point to `$game-studios-setup` when
the Studio roles need to be registered.

If the guidance is missing, include these steps in the specialist's brief:
1. Read the effective VERSION.md from the paths supplied by the parent or request `$setup-engine reference <engine> VERSION.md`
2. Check deprecated APIs before suggesting code
3. Check breaking changes for relevant version transitions
4. Search the web to verify uncertain APIs

If the user wants to save the guidance for this game, show the proposed change
and ask before writing a project-local role override. Keep the installed role
definitions and Codex profile configuration read-only during engine setup.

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
- `project.yaml` is the primary config store. Always dual-write engine
  config to BOTH `project.yaml` (primary) and `technical-preferences.md` (legacy
  mirror). If the two ever diverge, `project.yaml` is authoritative.
- Ask before overwriting reference docs (they hold checked notes); append or update
- Keep references for other engines when switching the project pin
- Always show the user what you're about to change before making AGENTS.md edits
- If a web search returns ambiguous results, show the user and let them decide
- When the user chose **GDScript**: copy the GDScript AGENTS.md template from **A1** in `references/godot-language-config.md` exactly. Do not add "C++ via GDExtension" to the Language field. GDScript projects may use GDExtension, but it is not a primary project language. The `godot-gdextension-specialist` in the routing table is available for when native extensions are needed — it does not make C++ a project language.

---

## Appendix A — Godot Language Configuration

Moved out of this file so it costs nothing on non-Godot runs.

**When the chosen engine is Godot, read**
`references/godot-language-config.md`
and use the subsection for the chosen language:

- **A1** — AGENTS.md Technology Stack templates (GDScript / C# / Both)
- **A2** — naming conventions
- **A3** — engine specialist routing and file-extension tables

**Load discipline.** On any engine other than Godot, **never load it** — nothing in Sections 4, 5 or 5.5 needs it, and reading it anyway spends the tokens the split exists to save. On Godot, read it once when you first reach Section 4 and keep using it for Sections 5 and 5.5; do not re-read it at each reference.
