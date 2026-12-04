---
name: develop-audio
description: "Develop audio for a game feature, from sound direction and asset specifications through engine integration and validation. Use when planning or implementing audio."
---

## Invocation and shared behavior

Use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) when resolving package paths, configuration, approvals, or delegation.

Invoke as `$develop-audio`; arguments: `[feature or area to design audio for] [--review full|lean|solo]`.


Resolve `review_mode,automation,team.size` with `studio.py resolve-config`; use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) for precedence and fallback.
# Develop Audio

If no argument is provided, output usage guidance and exit without spawning any agents:
> Usage: `$develop-audio [feature or area to design audio for] [--review full|lean|solo]` — specify the feature or area to design audio for (e.g., `combat`, `main menu`, `forest biome`, `boss encounter`). Do not use `ask the user` here; output the guidance directly.

When invoked with an argument, produce the audio design and implementation plan through these workstreams.

**Decision points:** Ask about new creative choices, scope changes, and required gate decisions. Once the user approves the design and asks for implementation, continue through the agreed work and checks without asking for each phase or file write. Ask separately before publishing, deployment, release, overwriting existing content, or changing Git history.
## Phase 0: Resolve Config

Apply `--review` to override the resolved `review_mode`.

`review_mode` controls whether independent gate reviews run. Use a built-in `explorer` to check a gate file against the relevant project artifacts and return the gate's stated verdict. Mark any required review that did not run as NOT ASSESSED.

`team.size` controls parallelism only: `individual` keeps work sequential, `small` parallelizes independent work where useful, and `studio` may assign one built-in subagent to each independent workstream. It never selects a named role pool. Use `worker` for bounded authoring and implementation, and `explorer` for read-only reviews.

Follow shared skill guidance for approval boundaries. Ask about new creative decisions and scope changes; after the approved scope is clear, complete its deliverables and checks without per-phase or per-file permission prompts. Publishing, deployment, release, overwrite and Git history changes require their own approval.
## How to Delegate

Use built-in `worker` subagents for bounded, independent tasks:
- Built-in `worker` task: Sonic identity, emotional tone, audio palette
- Built-in `worker` task: SFX specifications, audio events, mixing groups
- Built-in `worker` task: Visual fallbacks and subtitles for critical audio, auditory sensitivity
- Built-in `worker` task: Audio middleware, bus structure, memory budgets
- Built-in `worker` task: Validate audio integration patterns for the engine
- Built-in `worker` task: Audio manager, gameplay triggers, adaptive music

**Brief each agent — do not dump context.** Read the shared inputs **once** and pass a distilled brief inline: the lines each agent actually needs, never a file path for a document you have already read (an agent handed a path re-reads the whole file). Pass a path only for a document you have not read and only that agent needs.

**Return contract:** Return artifact paths, a concise decision summary, and blockers. Name writable files in the task; an approved scope authorizes those writes.

**Substitute a real path for `[path]`.** Working artifacts go under
`production/audio/[feature]/`, where `[feature]` is the argument as a slug —
lowercase, spaces → hyphens (`boss encounter` → `boss-encounter`), the same slug
the "Save to" step uses. One file per agent, so parallel steps never share one:

| Step / agent | Writes to |
|---|---|
| 1 audio direction | `production/audio/[feature]/direction.md` |
| 2 sound design | `production/audio/[feature]/sfx-spec.md` |
| 2 accessibility review | `production/audio/[feature]/accessibility.md` |
| 3 technical integration | `production/audio/[feature]/integration-plan.md` |
| 3 engine integration review | `production/audio/[feature]/engine-notes.md` |
| 4 gameplay implementation | the code root and the engine's test root — the files the one implementation ask lists (File Write Protocol), outside the approved scope |

These are working drafts; the durable record is the audio design document you
compile from them.

> **Approval:** An approved scope authorizes its listed work and outputs. Pause for a new creative decision, a scope change, or a release approval.

3. **Complete the audio workstreams** in sequence:

### Step 1: Audio Direction (audio direction)
Use a built-in `worker` for this bounded task to:
- Define the sonic identity for this feature/area
- Specify the emotional tone and audio palette
- Set music direction (adaptive layers, stems, transitions)
- Define audio priorities and mix targets
- Establish any adaptive audio rules (combat intensity, exploration, tension)

### Step 2: Sound Design and Audio Accessibility (parallel)
Use a built-in `worker` for this bounded task to:
- Create detailed SFX specifications for every audio event
- Define sound categories (ambient, UI, gameplay, music, dialogue)
- Specify per-sound parameters (volume range, pitch variation, attenuation)
- Plan audio event list with trigger conditions
- Define mixing groups and ducking rules

Use a built-in `worker` subagent in parallel to review accessibility:
- Identify which audio events carry critical gameplay information (damage received, enemy nearby, objective complete) and require visual alternatives for hearing-impaired players
- Specify subtitle requirements: which audio events need captions, what text format, on-screen duration
- Check that no gameplay state is communicated by audio alone (all must have a visual fallback)
- Review the audio event list for any that could cause issues for players with auditory sensitivities (high-frequency alerts, sudden loud events)
- Output: audio accessibility requirements list integrated into the audio event spec

A gameplay-critical audio event with no visual cue or subtitle is labelled
**BLOCKING** in the report, not advisory. Step 3 does not start until the user
resolves it or explicitly accepts it at the Step 2 decision point, which offers
the fix (a visual cue, subtitle or haptic fallback) and a stop; an accepted gap
is listed among the open questions in the summary.

### Step 3: Technical Implementation (parallel)
Use a built-in `worker` for this bounded task to:
- Design the audio middleware integration (Wwise/FMOD/native)
- Define audio bus structure and routing
- Specify memory budgets for audio assets per platform
- Plan streaming vs preloaded asset strategy
- Design any audio-reactive visual effects

Use a built-in `explorer` to validate the integration approach against engine docs and project code:
- Is the proposed audio middleware integration idiomatic for the engine? (e.g., Godot's built-in AudioStreamPlayer vs FMOD, Unity's Audio Mixer vs Wwise, Unreal's MetaSounds vs FMOD)
- Any engine-specific audio node/component patterns that should be used?
- Known audio system changes in the pinned engine version that affect the integration plan?
- Output: engine audio integration notes to merge with the technical integration's plan

If no engine is configured, skip the engine review. **Record ``Engine validation: NOT ASSESSED — no engine configured (`engine.name` unset in `project.yaml`)`` in this run's output.** A skipped check that says nothing is indistinguishable from a check that passed; the reader cannot tell engine guidance was never sought.

### Step 4: Code Integration (gameplay implementation)
Use a built-in `worker` for this bounded task to:
- Implement audio manager system or review existing
- Wire up audio events to gameplay triggers
- Implement adaptive music system (if specified)
- Set up audio occlusion/reverb zones
- Write unit tests for audio event triggers

4. **Compile the audio design document** combining all team outputs.

5. **Save to** `design/audio/audio-[feature].md`. `design/` is
   NOT one of the three directories the bounded write exception covers
   (`production/`, `docs/`, `tests/`), so a sub-agent handed this path must
   Write the requested audio design to `design/audio/audio-[feature].md` within
   the approved scope. Subagent working artifacts remain under `production/`.

   Note: If `design/audio/` does not exist, writing the file creates it.

6. **Output a summary** with: audio event count, estimated asset count,
   implementation tasks, and any open questions between team members.

Verdict: **COMPLETE** — audio design document produced and team pipeline finished.

If the engine validation was skipped (no engine configured), the verdict says
so — never a plain COMPLETE:

Verdict: **COMPLETE — engine validation NOT ASSESSED ([reason])** — audio design document produced; the engine review did not run the integration plan.

If the pipeline stops because a dependency is unresolved (e.g., critical accessibility gap or missing GDD not resolved by the user):

Verdict: **BLOCKED** — [reason]

## File Write Protocol

Write approved outputs to the paths assigned in each bounded task. The skill
invocation authorizes its requested deliverables and checks. Ask before changing
scope, overwriting existing user work, publishing, releasing, or changing Git history.

## Next Steps

- Review the audio design doc before implementation begins.
- Use `$implement-story` to implement the audio manager and event system once the design is approved.
- Run `$asset-audit` after audio assets are created to verify naming and format compliance.
- If there was no sound bible, use a built-in `worker` with sound design expertise
  to draft `design/audio/sound-bible.md` from
  `<studio-package>/resources/studio/docs/templates/sound-bible.md`, starting from this run's Step 1 direction.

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
