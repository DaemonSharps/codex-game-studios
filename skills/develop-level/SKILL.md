---
name: develop-level
description: "Design a game level or area, including spatial layout, pacing, encounters, accessibility and QA. Use when planning or creating a playable level."
---

## Invocation and shared behavior

Use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) when resolving package paths, configuration, approvals, or delegation.

Invoke as `develop-level`; arguments: `[level name or area to design] [--review full|lean|solo]`.


Resolve `review_mode,automation,team.size` with `studio.py resolve-config`; use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) for precedence and fallback.
# Develop Level

If no argument is provided, output usage guidance and exit without spawning any agents or reading any design files:
> Usage: `$develop-level [level name or area to design] [--review full|lean|solo]` — specify the level or area to design (e.g., `forest temple`, `tutorial village`, `final boss arena`). Do not use `ask the user` here; output the guidance directly.

When this skill is invoked:

**Decision points:** Ask about new creative choices, scope changes, and required gate decisions. Once the user approves the design and asks for implementation, continue through the agreed work and checks without asking for each phase or file write. Ask separately before publishing, deployment, release, overwriting existing content, or changing Git history.
## Phase 0: Resolve Config

Apply `--review` to override the resolved `review_mode`.

`review_mode` controls whether independent gate reviews run. Use a built-in `explorer` to check a gate file against the relevant project artifacts and return the gate's stated verdict. Mark any required review that did not run as NOT ASSESSED.

`team.size` controls parallelism only: `individual` keeps work sequential, `small` parallelizes independent work where useful, and `studio` may assign one built-in subagent to each independent workstream. It never selects a named role pool. Use `worker` for bounded authoring and implementation, and `explorer` for read-only reviews.

Follow shared skill guidance for approval boundaries. Ask about new creative decisions and scope changes; after the approved scope is clear, complete its deliverables and checks without per-phase or per-file permission prompts. Publishing, deployment, release, overwrite and Git history changes require their own approval.
## How to Delegate

Use built-in `worker` subagents for bounded, independent tasks:
- Built-in `worker` task: Narrative purpose, characters, emotional arc
- Built-in `worker` task: Lore context, environmental storytelling, world rules
- Built-in `worker` task: Spatial layout, pacing, encounters, navigation
- Built-in `worker` task: Enemy compositions, loot tables, difficulty balance
- Built-in `worker` task: Visual theme, color palette, lighting, asset requirements
- Built-in `worker` task: Navigation clarity, colorblind safety, cognitive load
- Built-in `worker` task: Test cases, boundary testing, playtest checklist

**Brief each agent — do not dump context.** Read the shared inputs **once** and pass a distilled brief inline: the lines each agent actually needs, never a file path for a document you have already read (an agent handed a path re-reads the whole file). Pass a path only for a document you have not read and only that agent needs.

**Return contract:** Return artifact paths, a concise decision summary, and blockers. Name writable files in the task; an approved scope authorizes those writes.

**Substitute a real path for `[path]`.** Working artifacts go under
`production/levels/[level-name]/`, slugged as in the "Save to" step below. One
file per agent, so the parallel steps never share one:

| Step / agent | Writes to |
|---|---|
| 1 narrative direction | `production/levels/[level-name]/narrative.md` |
| 1 world-building | `production/levels/[level-name]/lore.md` |
| 1 art direction | `production/levels/[level-name]/visual-direction.md` |
| 2 level design | `production/levels/[level-name]/layout.md` |
| 3 systems design | `production/levels/[level-name]/systems.md` |
| 4 art direction | `production/levels/[level-name]/production-concepts.md` |
| 4 accessibility review | `production/levels/[level-name]/accessibility.md` |
| 5 QA review | `production/qa/test-cases/[level-name]-cases.md` — test cases, edge cases, playtest checklist, acceptance criteria |

These are working drafts; the durable record is the level design document you
compile from them (`design/levels/[level-name].md`).

> **Approval:** An approved scope authorizes its listed work and outputs. Pause for a new creative decision, a scope change, or a release approval.

3. **Complete the level design workstreams** in sequence:

### Step 1: Narrative + Visual Direction (narrative direction + world-building + art direction, parallel)

Use built-in `worker` subagents for the three independent tasks; start them in parallel.

Use a built-in `worker` for this bounded narrative task to:
- Define the narrative purpose of this area (what story beats happen here?)
- Identify key characters, dialogue triggers, and lore elements
- Specify emotional arc (how should the player feel entering, during, leaving?)

Use a built-in `worker` for this bounded worldbuilding task to:
- Provide lore context for the area (history, faction presence, ecology)
- Define environmental storytelling opportunities
- Specify any world rules that affect gameplay in this area

Use a built-in `worker` subagent with relevant domain expertise to:
- Establish visual theme targets for this area — these are INPUTS to layout, not outputs of it
- Define the color temperature and lighting mood for this area (how does it differ from adjacent areas?)
- Specify shape language direction (angular fortress? organic cave? decayed grandeur?)
- Name the primary visual landmarks that will orient the player
- Read `design/art/art-bible.md` if it exists — anchor all direction in the established art bible. Read it by section: find the headings you need with `rg -n '^#' <file>` and read only those line ranges using available file-reading tools.

**The art direction's visual targets from Step 1 must be passed to the level design in Step 2** as explicit constraints. Layout decisions happen within the visual direction, not before it.

**Gate**: Use `ask the user` to present all three Step 1 outputs (narrative brief, lore foundation, visual direction targets) and confirm before proceeding to Step 2.

### Step 2: Layout and Encounter Design (level design)
Spawn the `level design` agent with the full Step 1 output as context:
- Narrative brief (from narrative direction)
- Lore foundation (from world-building)
- **Visual direction targets (from art direction)** — layout must work within these targets, not contradict them

The level design should:
- Design the spatial layout (critical path, optional paths, secrets) — ensuring primary routes align with the visual landmark targets from Step 1
- Define pacing curve (tension peaks, rest areas, exploration zones) — coordinated with the emotional arc from narrative direction
- Place encounters with difficulty progression
- Design environmental puzzles or navigation challenges
- Define points of interest and landmarks for wayfinding — these must match the visual landmarks the art direction specified
- Specify entry/exit points and connections to adjacent areas

**Adjacent area dependency check**: After the layout is produced, check `design/levels/` for each adjacent area referenced by the level design. If any referenced area's `.md` file does not exist, surface the gap:
> "Level references [area-name] as an adjacent area but `design/levels/[area-name].md` does not exist."

Use `ask the user` with options:
- (a) Proceed with a placeholder reference — mark the connection as UNRESOLVED in the level doc and list it in the open cross-level dependencies section of the summary report
- (b) Pause and run `$develop-level [area-name]` first to establish that area

Do NOT invent content for the missing adjacent area.

**Gate**: Use `ask the user` to present Step 2 layout (including any unresolved adjacent area dependencies) and confirm before proceeding to Step 3.

### Step 3: Systems Integration (systems design)
Use a built-in `worker` subagent with relevant domain expertise to:
- Specify enemy compositions and encounter formulas
- Define loot tables and reward placement
- Balance difficulty relative to expected player level/gear
- Design any area-specific mechanics or environmental hazards
- Specify resource distribution (health pickups, save points, shops)

**Gate**: Use `ask the user` to present Step 3 outputs and confirm before proceeding to Step 4.

### Step 4: Production Concepts + Accessibility (art direction + accessibility review, parallel)

**Note**: The art direction's directional pass (visual theme, color targets, mood) happened in Step 1. This pass is location-specific production concepts — given the finalized layout, what does each specific space look like?

Spawn the `art direction` agent with the finalized layout from Step 2:
- Produce location-specific concept specs for key spaces (entrance, key encounter zones, landmarks, exits)
- Specify which art assets are unique to this area vs. shared from the global pool
- Define sight-line and lighting setups per key space (these are now layout-informed, not directional)
- Specify VFX needs that are specific to this area's layout (weather volumes, particles, atmospheric effects)
- Flag any locations where the layout creates visual direction conflicts with the Step 1 targets — surface these as production risks

Use a built-in `worker` subagent in parallel to review accessibility:
- Review the level layout for navigation clarity (can players orient themselves without relying on color alone?)
- Check that critical path signposting uses shape/icon/sound cues in addition to color
- Review any puzzle mechanics for cognitive load — flag anything that requires holding more than 3 simultaneous states
- Check that key gameplay areas have sufficient contrast for colorblind players
- Output: accessibility concerns list with severity (BLOCKING / RECOMMENDED / NICE TO HAVE)

Wait for both agents to return before proceeding.

**Gate**: Use `ask the user` to present both Step 4 results. If the accessibility review returned any BLOCKING concerns, highlight them prominently and offer:
- (a) Return to level design and art direction to redesign the flagged elements before Step 5
- (b) Document as a known accessibility gap and proceed to Step 5 with the concern explicitly logged in the final report

Do NOT proceed to Step 5 without the user acknowledging any BLOCKING accessibility concerns.

### Step 5: QA Planning (QA review)
Use a built-in `worker` subagent with relevant domain expertise to:
- Write test cases for the critical path
- Identify boundary and edge cases (sequence breaks, softlocks)
- Create a playtest checklist for the area
- Define acceptance criteria for level completion

4. **Compile the level design document** combining all team outputs into the
   level design template format.

The orchestrator already holds each subagent's output; compile the document
itself rather than delegating a second time. Write the requested deliverable to
`design/levels/[level-name].md` within the approved scope. Ask only if a new
creative decision or scope change is needed, or the target would overwrite user work.

5. **Save to** `design/levels/[level-name].md`.
   `[level-name]` is the argument as a slug — lowercase, spaces → hyphens
   (`forest dungeon` → `forest-dungeon.md`) — and `[area-name]` in the adjacent
   area check is slugged the same way.

6. **Output a summary** with: area overview, encounter count, estimated asset
   list, narrative beats, any cross-team dependencies or open questions, open
   cross-level dependencies (adjacent areas referenced but not yet designed, each
   marked UNRESOLVED), and accessibility concerns with their resolution status.

## File Write Protocol

Write each requested artifact to the path assigned in its approved task brief.
The skill invocation authorizes its requested deliverables and checks. Ask before
changing scope, overwriting existing user work, publishing, releasing, or changing Git history.

Verdict: **COMPLETE** — level design document produced and all team outputs compiled.
Verdict: **BLOCKED** — one or more agents blocked, or an agent was skipped (`<studio-package>/resources/studio/docs/error-recovery-protocol.md` step 5); partial report produced with unresolved items listed.

## Next Steps

- Run `$design-review design/levels/[level-name].md` to validate the completed level design doc.
- Run `$implement-story` to implement level content once the design is approved.
- Run `$qa-plan` to generate a QA test plan for this level.

## Error Recovery Protocol

**First, verify the artifact.** If the return contract named a path, check the
path exists before treating the phase as done — **a named artifact that is not
on disk is a failed phase, however fluent the response reads.** An agent can
burn a full phase and return a plausible preamble having written nothing, which
is neither BLOCKED nor an error nor "cannot complete", so the trigger below
never fires. Resume it naming the unmet contract; the context is
usually still there.

If any spawned agent returns BLOCKED, errors, or cannot complete: **surface it
immediately, don't proceed past a dependency it blocks, and always produce a
partial report.** A skipped agent's section stays a named gap — never fill it with content of your own. Full procedure: `<studio-package>/resources/studio/docs/error-recovery-protocol.md`.

Common blockers:
- Input file missing (story not found, GDD absent) → redirect to the skill that creates it
- ADR status is Proposed → do not implement; once it is decided, accept it with `$architecture-decision accept ADR-NNNN`
- Scope too large → split into two stories via `$create-stories`
- Conflicting instructions between ADR and story → surface the conflict, do not guess
