---
name: run-live-ops
description: "Plan a live game season or event, including content, economy, analytics, communications and review. Use when preparing or operating live content."
---

## Invocation and shared behavior

Use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) when resolving package paths, configuration, approvals, or delegation.

Invoke as `run-live-ops`; arguments: `[season name or event description] [--review full|lean|solo]`.


Resolve `review_mode,automation,team.size,workflow` with `studio.py resolve-config`; use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) for precedence and fallback.
# Run Live Ops

**Argument check:** If no season name or event description is provided, output:
> "Usage: `$run-live-ops [season name or event description] [--review full|lean|solo]` — Provide the name or description of the season or live event to plan."
Then stop immediately without spawning any subagents or reading any files.

When this skill is invoked with a valid argument, orchestrate the live-ops team through a structured planning pipeline.

**Decision points:** Ask about new creative choices, scope changes, and required gate decisions. Once the user approves the design and asks for implementation, continue through the agreed work and checks without asking for each phase or file write. Ask separately before publishing, deployment, release, overwriting existing content, or changing Git history.
## Phase 0: Resolve Config

Apply `--review` to override the resolved `review_mode`.

`review_mode` controls whether independent gate reviews run. Use a built-in `explorer` to check a gate file against the relevant project artifacts and return the gate's stated verdict. Mark any required review that did not run as NOT ASSESSED.

`team.size` controls parallelism only: `individual` keeps work sequential, `small` parallelizes independent work where useful, and `studio` may assign one built-in subagent to each independent workstream. It never selects a named role pool. Use `worker` for bounded authoring and implementation, and `explorer` for read-only reviews.

Follow shared skill guidance for approval boundaries. Ask about new creative decisions and scope changes; after the approved scope is clear, complete its deliverables and checks without per-phase or per-file permission prompts. Publishing, deployment, release, overwrite and Git history changes require their own approval.
## Workstreams

- Season scope, theme, economy, analytics, player communications, and review.

## How to Delegate

Use built-in `worker` subagents for bounded, independent tasks:
- Built-in `worker` task: Season/event structure and retention mechanics
- Built-in `worker` task: Live economy balance and reward pricing
- Built-in `worker` task: Success metrics, A/B tests, event instrumentation
- Built-in `worker` task: Player-facing communication and messaging
- Built-in `worker` task: Seasonal theme and narrative framing
- Built-in `worker` task: All player-facing text: event descriptions, item names, copy

**Brief each agent — do not dump context.** Read the shared inputs **once** and pass a distilled brief inline: the lines each agent actually needs, never a file path for a document you have already read (an agent handed a path re-reads the whole file). Pass a path only for a document you have not read and only that agent needs.

**Return contract:** Return artifact paths, a concise decision summary, and blockers. Name writable files in the task; an approved scope authorizes those writes.

**Substitute a real path for `[path]`.** Working artifacts go under
`production/live-ops/[season-slug]/`, where `[season-slug]` is the argument as a
slug — lowercase, spaces → hyphens. One file per agent, so the parallel phases
never share one:

| Phase / agent | Writes to |
|---|---|
| 1 live-ops design | `production/live-ops/[season-slug]/brief.md` |
| 2 narrative direction | `production/live-ops/[season-slug]/narrative.md` |
| 3 economy analysis | `production/live-ops/[season-slug]/economy.md` |
| 4 analytics planning | `production/live-ops/[season-slug]/analytics.md` |
| 5 narrative direction | `production/live-ops/[season-slug]/narrative-text.md` |
| 5 writer | `production/live-ops/[season-slug]/copy.md` |
| 6 community communications | `production/live-ops/[season-slug]/comms.md` |

These are working drafts; the final documents under `design/live-ops/seasons/`
are compiled from them (Output Documents).

> **Approval:** An approved scope authorizes its listed work and outputs. Pause for a new creative decision, a scope change, or a release approval.

Launch independent agents in parallel where the pipeline allows it (Phases 3 and 4 can run simultaneously).

## Pipeline

### Phase 1: Season/Event Scoping
Delegate to **live-ops design**:
- Define the season or event: type (seasonal, limited-time event, challenge), duration, theme direction
- Outline the content list: what's new (modes, items, challenges, story beats)
- Define the retention hook: what brings players back daily/weekly during this season
- Identify resource budget: how much new content needs to be created vs. reused
- Output: season brief with scope, content list, and retention mechanic overview

### Phase 2: Narrative Theme
Delegate to **narrative direction**:
- Read the season brief from Phase 1
- Design the seasonal narrative theme: how does this event connect to the game world?
- Define the central story hook players will discover during the event
- Identify which existing lore threads this season can advance
- Output: narrative framing document (theme, story hook, lore connections)

### Phase 3: Economy Design (parallel with Phase 4)
Delegate to **economy analysis**:
- Read the season brief and existing economy rules from `design/live-ops/economy-rules.md`
- Design the reward track: free tier progression, premium tier value proposition
- Plan the in-season economy: seasonal currency, store rotation contents, pricing
- Define pity timer mechanics and bad-luck protection for any random elements
- Verify no pay-to-win items in premium track
- Output: economy design doc with reward tables, pricing, and currency flow

### Phase 4: Analytics and Success Metrics (parallel with Phase 3)
Delegate to **analytics planning**:
- Read the season brief
- Define success metrics: participation rate target, retention lift target, battle pass completion rate
- Design any A/B tests to run during the season (e.g., different reward cadences)
- Specify new telemetry events needed for this season's content
- Output: analytics plan with success criteria and instrumentation requirements

### Phase 5: Content Writing (parallel)
Start only after both Phase 3 and Phase 4 results are collected. Delegate in parallel:
- **narrative direction** (if needed): Write any in-game narrative text (cutscene scripts, NPC dialogue, world event descriptions) for the season
- **writer**: Write all player-facing text — event names, reward item descriptions, challenge objective text, seasonal flavor text
- Both should read the narrative framing doc from Phase 2

### Phase 6: Player Communication Plan
Delegate to **community communications**:
- Read the season brief, economy design, and narrative framing
- Draft the season launch announcement (tone, key highlights, platform-specific versions)
- Plan the communication cadence: pre-launch teaser, launch day post, mid-season reminder, final week FOMO push
- Draft known-issues section placeholder for day-1 patch notes
- Output: communication calendar with draft copy for each touchpoint

### Phase 7: Review and Sign-off
Collect outputs from all phases and present a consolidated season plan:
- Season brief (Phase 1)
- Narrative framing (Phase 2)
- Economy design and reward tables (Phase 3)
- Analytics plan and success metrics (Phase 4)
- Written content inventory (Phase 5)
- Communication calendar (Phase 6)

Present a summary to the user with:
- **Content scope**: what is being created
- **Economy health check**: does the reward track feel fair and non-predatory?
- **Analytics readiness**: are success criteria defined and instrumented?
- **Ethics review**: check the Phase 3 economy design against `design/live-ops/ethics-policy.md`
  - If the file does not exist: flag "ETHICS REVIEW SKIPPED: `design/live-ops/ethics-policy.md` not found. Economy design was not reviewed against an ethics policy. Recommend creating one before production begins." Include this flag in the season design output document. Add to next steps: create `design/live-ops/ethics-policy.md`.
  - If the file exists and a violation is found: flag "ETHICS FLAG: [element] in Phase 3 economy design violates [policy rule]. Approval is blocked until this is resolved." Do NOT issue a COMPLETE verdict or write output documents. Use `ask the user` with options: revise economy design / override with documented rationale / cancel. If user chooses to revise: re-spawn economy analysis to produce a corrected design, then return to Phase 7 review. If user selects Cancel: end with Verdict: BLOCKED — "Live ops design cancelled due to unresolved ethics violation. Resolve the flagged issues and re-run $run-live-ops."
- **Open questions**: decisions still needed before production begins

Ask the user to approve the season plan before delegating to production teams. Issue the COMPLETE verdict only after the user approves and no unresolved ethics violations remain. If an ethics violation is unresolved, end with Verdict: **BLOCKED**.

## Output Documents

Write the requested live-ops documents to `design/live-ops/` within the
approved scope. Ask about new creative decisions or scope changes, and ask
separately before overwriting existing user work, publishing, or release.

Paths:
- `seasons/S[N]_[name].md` — Season design document (from Phase 1-3)
- `seasons/S[N]_[name]_analytics.md` — Analytics plan (from Phase 4)
- `seasons/S[N]_[name]_comms.md` — Communication calendar (from Phase 6)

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

If a BLOCKED state is unresolvable, end with Verdict: **BLOCKED** instead of COMPLETE.

## File Write Protocol

Write each requested artifact to the path assigned in its bounded task. The
skill invocation authorizes its requested deliverables and checks. Ask before
changing scope, overwriting existing user work, publishing, releasing, or changing Git history.

## Output

A summary covering: season theme and scope, economy design highlights, success metrics, content list, communication plan, and any open decisions needing user input before production.

Verdict: **COMPLETE** — season plan produced and handed off for production.

## Next Steps

- Run `$design-review` on the season design document for consistency validation.
- Run `$sprint-plan` to schedule content creation work for the season (at `workflow: minimal`, which has no sprints, add it to the brief's build order instead).
- Run `$release-game` when the season content is ready to deploy.
- If the run ended **BLOCKED** on an ethics flag: revise the economy design against
  `design/live-ops/ethics-policy.md` and re-run `$run-live-ops`; the three steps
  above wait for a COMPLETE plan.
