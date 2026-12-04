---
name: design-game-system
description: "Section-by-section GDD authoring for one system — walks through each required section, cross-references dependencies."
---

## Codex invocation and environment

Use the [Studio package context](../../resources/package-context.md) for shared resources and commands.

Invoke this workflow as `$design-game-system`. Treat any text following the skill name as its arguments (expected form: `<system-name> [--review full|lean|solo]`).
Ask when a workflow decision needs user input. Delegate independent work to Codex built-in subagents with a concrete task, relevant inputs and file boundaries. Report reviews that could not run.

For version-specific engine checks, use `engine.name` and `engine.version` from `project.yaml` with `$setup-engine reference <engine> [page]`. Report uncovered claims as `NOT ASSESSED`.

Resolve `review_mode,automation,workflow,docs.density,system_overrides` with `studio.py resolve-config --keys review_mode,automation,workflow,docs.density,system_overrides`; pass keys as data. If unavailable, read `project.local.yaml` then `project.yaml`.
Apply `--review` to override the resolved `review_mode`.

# Design System

**This skill spawns no agents** — not for a section and not for the
CD-GDD-ALIGN sign-off, even when the person asks for a specialist's or "the
creative director's" view: what each specialist checked is in a lens file in
`references/`, and you apply it here. (The agent files exist for other skills.)

When this skill is invoked:

## 1. Parse Arguments & Validate

**Read `references/1-parse-arguments.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 2. Gather Context (Read Phase)

**Read `references/2-gather-context.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 3. Create File Skeleton

**Read `references/3-file-skeleton.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 4. Section-by-Section Design

**Read `references/4-section-design.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 5. Post-Design Validation

**Read `references/5-post-design.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## 6. Design Review Lenses

This skill applies domain checks in the current conversation; it does not create
or route to project roles. Read only the relevant review lens from
`references/lens-specialists.md`, `references/lens-systems-designer.md`, or
`references/lens-acceptance-criteria.md` when its section calls for it.

| System content | Apply these checks |
| --- | --- |
| Foundation, persistence, infrastructure | Ownership, state boundaries, lifecycle and integration with the engine |
| Combat, damage, health | Player decisions, formula boundaries, enemy behavior and feedback |
| Economy, loot, crafting | Faucets, sinks, progression loops and reward value |
| Progression, XP, skills | Unlock pacing, player choice, curve boundaries and economy effects |
| Dialogue, quests, lore | Narrative consistency, character voice and player-facing text |
| UI systems | User flows, state transitions, accessibility, rendering constraints |
| Audio systems | Audio cues, music triggers and feedback per game event |
| AI, pathfinding, behavior | Perception, decisions, targeting and fairness |
| Level/world systems | Spatial pacing, encounter layout and world context |
| Camera, input, controls | Responsiveness, accessibility and moment-to-moment feel |
| Animation and character movement | Pose language, rig constraints, timing and player feedback |
| Visual effects and shaders | Visual direction, performance budget and trigger/state integration |
| Character systems | Archetypes, character arc consistency, stat rules and formula boundaries |

When multiple checks apply, apply their union and state why. Write each view in
its own block. Show conflicts and new design choices to the user before writing
those choices into the GDD.

---

## 7. Recovery & Resume

If the session is interrupted (compaction, crash, new session):

1. Read `production/session-state/active.md` — it records the current system and
   which sections are complete
2. Read `design/gdd/[system-name].md` — sections with real content are done;
   sections with `[To be designed]` still need work. Read it by section: find the
   headings with `rg -n '^#' <file>` and Read those
   ranges with offset and limit.
3. Resume from the next incomplete section — no need to re-discuss completed ones

This is why incremental writing matters: every approved section survives any
disruption.

---

## Collaborative Protocol

**In `collaborative` mode (the default).** For `guided` and `autonomous`
modes, see the per-mode rules in `<studio-package>/resources/studio/docs/automation-modes.md` — the
"Never" lines below describe what collaborative mode requires, not what
applies universally.

This skill follows the collaborative design principle at every step:

1. **Question -> Options -> Decision -> Draft -> Approval** for every section
2. **ask the user** at every decision point (Explain -> Capture pattern):
   - Phase 2: "Ready to start, or need more context?"
   - Phase 3: "May I create the skeleton?"
   - Phase 4 (each section): Design questions, approach options, draft approval
   - Phase 5: "May I update the entity registry? May I update the systems
     index? What's next?" — **not** "Run design review?": §5c forbids offering
     `$design-review` inline, because the reviewing agent must not inherit this
     session's design history. Phase 5c presents the hand-off; it never asks.
3. **Approve each design section before writing it.** The approval confirms its creative decision and authorizes recording it in the GDD; do not ask separately for file-write permission.
4. **Incremental writing**: Each section is written to file immediately after approval
5. **Session state updates**: After every section write
6. **Cross-referencing**: Every section checks existing GDDs for conflicts
7. **Specialist routing**: Complex sections get expert agent input, presented to
   the user for decision — never written silently

**Never** auto-generate the full GDD and present it as a fait accompli.
**Never** write a section containing a new creative decision until the user approves that decision.
**Never** contradict an existing approved GDD without flagging the conflict.
**Always** show where decisions come from (dependency GDDs, pillars, user choices).

## Context Window Awareness

This is a long-running skill. After writing each section, check if the status line
shows context at or above 70%. If so, append this notice to the response:

> **Context is approaching the limit (≥70%).** Your progress is saved — all approved
> sections are written to `design/gdd/[system-name].md`. When you're ready to continue,
> open a fresh Codex session and run `$design-game-system [system-name]` — it will
> detect which sections are complete and resume from the next one.

---

## Recommended Next Steps

- Run `$design-review design/gdd/[system-name].md` in a **fresh session** to validate the completed GDD independently
- Run `$consistency-check` to verify this GDD's values don't conflict with other GDDs
- Run `$map-systems next` to move to the next highest-priority undesigned system
- Run `$check-stage-readiness technical-setup` when all MVP GDDs are authored and reviewed
