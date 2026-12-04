---
name: develop-narrative
description: "Create narrative content for a game, from world and character direction through dialogue and integration. Use when developing story, lore or narrative events."
---

## Invocation and shared behavior

Use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) when resolving package paths, configuration, approvals, or delegation.

Invoke as `develop-narrative`; arguments: `[narrative content description] [--review full|lean|solo]`.


Resolve `review_mode,automation,team.size` with `studio.py resolve-config`; use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) for precedence and fallback.
# Develop Narrative

If no argument is provided, output usage guidance and exit without spawning any agents:
> Usage: `$develop-narrative [narrative content description] [--review full|lean|solo]` — describe the story content, scene, or narrative area to work on (e.g., `boss encounter cutscene`, `faction intro dialogue`, `tutorial narrative`). Do not use `ask the user` here; output the guidance directly.

When this skill is invoked with an argument, orchestrate the narrative team through a structured pipeline.

**Decision points:** Ask about new creative choices, scope changes, and required gate decisions. Once the user approves the design and asks for implementation, continue through the agreed work and checks without asking for each phase or file write. Ask separately before publishing, deployment, release, overwriting existing content, or changing Git history.
## Phase 0: Resolve Config

Apply `--review` to override the resolved `review_mode`.

`review_mode` controls whether independent gate reviews run. Use a built-in `explorer` to check a gate file against the relevant project artifacts and return the gate's stated verdict. Mark any required review that did not run as NOT ASSESSED.

`team.size` controls parallelism only: `individual` keeps work sequential, `small` parallelizes independent work where useful, and `studio` may assign one built-in subagent to each independent workstream. It never selects a named role pool. Use `worker` for bounded authoring and implementation, and `explorer` for read-only reviews.

Follow shared skill guidance for approval boundaries. Ask about new creative decisions and scope changes; after the approved scope is clear, complete its deliverables and checks without per-phase or per-file permission prompts. Publishing, deployment, release, overwrite and Git history changes require their own approval.
## Workstreams

- Narrative framing, world lore, level integration, localization, and review.

## How to Delegate

Use built-in `worker` subagents for bounded, independent tasks:
- Built-in `worker` task: Story arcs, character design, narrative vision
- Built-in `worker` task: Dialogue writing, lore entries, in-game text
- Built-in `worker` task: World rules, faction design, history, geography
- Built-in `worker` task: Character visual profiles, environmental visual storytelling, cinematic tone
- Built-in `worker` task: Level layouts that serve the narrative, pacing
- Built-in `worker` task: Localization readiness — flags non-localizable strings, cultural assumptions, and i18n gaps

**Read the canon first.** Before Phase 1, read the shared inputs that exist — the narrative bible or tone guide, the character and faction files under `design/narrative/`, and the world rules. Never tell an agent to invent canon: if none exists, say so and ask the user before any drafting.

**Brief each agent — do not dump context.** Read the shared inputs **once** and pass a distilled brief inline: the lines each agent actually needs, never a file path for a document you have already read (an agent handed a path re-reads the whole file). Pass a path only for a document you have not read and only that agent needs.

**Return contract:** Return artifact paths, a concise decision summary, and blockers. Name writable files in the task; an approved scope authorizes those writes.

**Substitute a real path for `[path]`.** Agents write drafts under
`production/narrative/[content-slug]/` — inside the approved scope below. The
finished documents belong in `design/narrative/`, which the exception does **not**
cover, so **you** write those after one approval (see "Write the finals"):

| Agent | Drafts to (`[path]`) | Final document (you write it) |
|---|---|---|
| narrative direction | `production/narrative/[content-slug]/brief.md` | `design/narrative/[content-slug]-brief.md` |
| Lore research and consistency | `production/narrative/[content-slug]/lore-[topic].md` | `design/narrative/lore/[topic].md` |
| Dialogue and player-facing text | `production/narrative/[content-slug]/dialogue-[scene-slug].md` | `design/narrative/dialogue/[scene-slug].md` |
| art direction | `production/narrative/[content-slug]/visual-direction.md` | `design/narrative/[content-slug]-visual-direction.md` |
| level design | `production/narrative/[content-slug]/level-integration.md` | `design/narrative/[content-slug]-level-integration.md` |
| Localization review | `production/narrative/[content-slug]/i18n-review.md` | stays in `production/` — a review, not a design document |

> **The final destination is not a free choice.** `design/narrative/` is read by
> `$asset-spec`, `$design-review`, `$localize`, `$onboard`,
> `$assess-project-stage`, `$develop-level` and the `cd-narrative` director gate.
> An artifact written anywhere else is invisible to all seven.
>
> The `[path]` contract above has a precondition: the path is one *you* named. A
> skill that states the contract but names no concrete destination leaves every
> run to invent one, which defeats it. `$run-qa-cycle` Phase 4 carries the same
> requirement for the same reason.

> **Approval:** An approved scope authorizes its listed work and outputs. Pause for a new creative decision, a scope change, or a release approval.

Launch independent agents in parallel where the pipeline allows it (e.g., Phase 2 agents can run simultaneously).

## Pipeline

### Phase 1: Narrative Direction
Delegate to **narrative direction**:
- Define the narrative purpose of this content: what story beat does it serve?
- Identify characters involved, their motivations, and how this fits the overall arc
- Set the emotional tone and pacing targets
- Specify any lore dependencies or new lore this introduces
- Output: narrative brief with story requirements

### Phase 2: World Foundation (parallel)
Delegate in parallel — issue all three subagent calls simultaneously before waiting for any result:
- **Lore research**: Create or update lore entries for factions, locations, and history relevant to this content. Cross-reference existing lore for contradictions and set canon level for new entries.
- **Dialogue writing**: Draft character dialogue using voice profiles. Ensure all lines are under 120 characters, use named placeholders for variables, and are localization-ready.
- **art direction**: Define character visual design direction for key characters appearing in this content (silhouette, visual archetype, distinguishing features). Specify environmental visual storytelling elements for each key space (prop composition, lighting notes, spatial arrangement). Define tone palette and cinematic direction for any cutscenes or scripted sequences.

**Phase gate:** collect all three Phase 2 outputs, then apply the Decision Points
rule before starting Phase 3 — present the lore, dialogue, and visual direction
summaries and capture approval via `ask the user` in `collaborative` mode
(auto-advance in `guided` unless a result is BLOCKED; `log_decision` in
`autonomous`).

### Phase 3: Level Narrative Integration
Delegate to **level design**:
- Review the narrative brief and lore foundation
- Design environmental storytelling elements in the level
- Place narrative triggers, dialogue zones, and discovery points
- Ensure pacing serves both gameplay and story

### Phase 4: Review and Consistency
Use a built-in `explorer` to review the project against gate **ND-CONSISTENCY**
(`<studio-package>/resources/studio/docs/director-gates/nd-consistency.md`). This phase runs in every review
mode — it is this pipeline's own review, not an optional director gate. Pass the
context that gate lists (the Phase 2–3 draft paths, the narrative bible or tone
guide, the world rules, the affected character and faction profiles) — named
here, so do not read the gate file in this session — and add:
- Confirm narrative pacing aligns with level design
- Check that all mysteries have documented "true answers"

Act on the verdict: **APPROVE** → Phase 5. **CONCERNS** → show the listed
inconsistencies and ask via `ask the user` whether to revise them (re-spawn the
agent that owns each) or accept them. **REJECT** → do not start Phase 5; the
contradictions are fixed first. **NOT ASSESSED [missing input]** → name the
missing input, then supply it and re-run the gate, or carry
`ND-CONSISTENCY: NOT ASSESSED — [input]` into the report's consistency review
results; it is never read as APPROVE (`<studio-package>/resources/studio/docs/director-gates.md`).

**At `team.size: individual`** the parallel review is skipped, so the
gate is not run. Review the drafts against the same criteria, and
the output says so by name: "ND-CONSISTENCY not run — narrative direction is not
active at `team.size: individual`; consistency self-checked by writer." A
self-check is not the gate's verdict, and the report must not present it as one.

### Phase 5: Polish (parallel)
Delegate in parallel — issue every subagent call before waiting for any result:
- **Dialogue review**: Verify no line exceeds dialogue box constraints, all text uses string keys (not raw strings), and placeholder variable names are consistent.
- **Localization review**: Check string key naming, hardcoded formatting, character limit headroom, and locale-specific assumptions.
- **Lore review**: Finalize canon levels for all new lore entries.

### Write the finals
Compile and write the requested narrative documents to `design/narrative/`.
The skill invocation authorizes these deliverables. Ask only for a new creative
decision, scope change, or overwrite of existing user work.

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

## File Write Protocol

Write approved artifacts to the paths assigned in each bounded task. The skill
invocation authorizes its requested deliverables and checks. Ask before changing
scope, overwriting existing user work, publishing, releasing, or changing Git history.

## Output

A summary report covering: narrative brief status, lore entries created/updated, dialogue lines written, level narrative integration points, consistency review results, and any unresolved contradictions — including any localization issue the user chose to leave unfixed, by string key.

Verdict: **COMPLETE** — narrative content delivered.

If ND-CONSISTENCY answered NOT ASSESSED and that was carried into the report
(Phase 4), the verdict says so — never a plain COMPLETE:

Verdict: **COMPLETE — consistency NOT ASSESSED ([input])** — narrative content delivered; the consistency review could not run for want of [input].

If the pipeline stops because a dependency is unresolved (e.g., lore contradiction or missing prerequisite not resolved by the user):

Verdict: **BLOCKED** — [reason]

## Next Steps

- Run `$design-review` on the narrative documents for consistency validation.
- Run `$localize extract` to extract new strings for translation after dialogue is finalized.
- Run `$implement-story` to implement dialogue triggers and narrative events in-engine.
