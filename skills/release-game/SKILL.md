---
name: release-game
description: "Prepare and execute an approved game release, from candidate checks through deployment and post-release review. Use when shipping a version."
---

## Invocation and shared behavior

Use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) when resolving package paths, configuration, approvals, or delegation.

Invoke as `release-game`; arguments: `[version number or 'next'] [--review full|lean|solo]`.


Resolve `review_mode,automation,team.size,workflow,project.stage` with `studio.py resolve-config`; use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) for precedence and fallback.
# Release Game

**Argument check:** If no version number is provided:
1. Read `production/session-state/active.md` and the most recent file in `production/milestones/` (if they exist) to infer the target version.
2. If a version is found: report "No version argument provided — inferred [version] from milestone data. Proceeding." Then confirm with `ask the user`: "Releasing [version]. Is this correct?"
3. If no version is discoverable: use `ask the user` to ask "What version number should be released? (e.g., v1.0.0)" and wait for user input before proceeding. Do not default to a hardcoded version string.

When this skill is invoked, orchestrate the release team through a structured pipeline.

**Decision points:** Ask about new creative choices, scope changes, and required gate decisions. Once the user approves the design and asks for implementation, continue through the agreed work and checks without asking for each phase or file write. Ask separately before publishing, deployment, release, overwriting existing content, or changing Git history.
## Phase 0: Resolve Config

Apply `--review` to override the resolved `review_mode`.

`review_mode` controls whether independent gate reviews run. Use a built-in `explorer` to check a gate file against the relevant project artifacts and return the gate's stated verdict. Mark any required review that did not run as NOT ASSESSED.

`team.size` controls parallelism only: `individual` keeps work sequential, `small` parallelizes independent work where useful, and `studio` may assign one built-in subagent to each independent workstream. It never selects a named role pool. Use `worker` for bounded authoring and implementation, and `explorer` for read-only reviews.

Follow shared skill guidance for approval boundaries. Ask about new creative decisions and scope changes; after the approved scope is clear, complete its deliverables and checks without per-phase or per-file permission prompts. Publishing, deployment, release, overwrite and Git history changes require their own approval.

## Project stage preflight

Before delegating or writing release artifacts, resolve `project.stage` with `studio.py resolve-config --keys project.stage` and record the value and source. Only `project.yaml` is authoritative; `project.local.yaml` cannot override it and `production/stage.txt` is ignored.

- If the value is unset, report `NOT ASSESSED — project stage is unset` and stop the release workflow. Ask the owner to run `$check-stage-readiness release` and confirm the transition before retrying.
- If the value is invalid, report the configured value and allowed stages (`Concept`, `Pre-production`, `Production`, `Polish`, `Release`) and stop. Never infer `Concept` or use a legacy file.
- Proceed only when the resolved value is `Release`. Require the most recent stage-gate record to show PASS, or CONCERNS explicitly accepted by the user. If it is absent or not successful, report `NOT ASSESSED` or the recorded failure and stop. Preserve this gate evidence in the release plan and go/no-go record.
- If `production/stage.txt` exists, state that it was ignored and did not affect the decision.
## Workstreams

- Release planning, quality, security, localization, deployment, and post-release checks.

## How to Delegate

Use built-in `worker` subagents for bounded, independent tasks:
- Built-in `worker` task: Release tag, versioning, changelog, patch notes, deployment
- Built-in `worker` task: Test sign-off, regression suite, release quality gate
- Built-in `worker` task: Build pipeline, artifacts, deployment automation
- Built-in `worker` task: Security audit for online/multiplayer/data features
- Built-in `worker` task: Telemetry event verification and dashboard readiness
- Built-in `worker` task: Launch communication, written from the patch notes
- Built-in `worker` task: Go/no-go decision, stakeholder communication
- Built-in `worker` task: Netcode stability sign-off (invoke if game has multiplayer)
- Built-in `worker` task: Translation completeness sign-off (Phase 4)
- Built-in `worker` task: Performance benchmarks against targets (Phase 4)

**Brief each agent — do not dump context.** Read the shared inputs **once** and pass a distilled brief inline: the lines each agent actually needs, never a file path for a document you have already read (an agent handed a path re-reads the whole file). Pass a path only for a document you have not read and only that agent needs.

**Return contract:** Return artifact paths, a concise decision summary, and blockers. Name writable files in the task; an approved scope authorizes those writes.

**Substitute a real path for `[path]`.** One file per agent under
`production/releases/`, except the two whose homes are fixed elsewhere. An active
agent standing in for one outside the active set writes that agent's file:

| Phase / agent | Writes to | Destination fixed by |
|---|---|---|
| 1 scope review | `production/releases/release-plan-[version].md` | this skill |
| 2 release planning | `production/releases/release-checklist-[version].md` | `$release-checklist` |
| 3 QA planning | `production/releases/qa-gate-[version].md` | this skill |
| 3 deployment automation | `production/releases/build-[version].md` | this skill |
| 3 security review | `production/releases/security-signoff-[version].md` | this skill |
| 3 networking review | `production/releases/netcode-signoff-[version].md` | this skill |
| 4 localization review | `production/releases/localization-signoff-[version].md` | this skill |
| 4 performance profiling | `production/releases/performance-signoff-[version].md` | this skill |
| 4 analytics planning | `production/releases/analytics-signoff-[version].md` | this skill |
| 5 go/no-go | `production/releases/go-no-go-[version].md` | this skill |
| 6 release planning | `docs/patch-notes/[version].md` | `$patch-notes` |
| 6 community communications | `production/releases/announcement-[version].md` | this skill |
| 7 release planning | `production/releases/release-report-[version].md` | this skill |

> **Every one of those thirteen outputs needs a stated destination.**
> `production/releases/` is where `$release-checklist` already writes, and
> `docs/patch-notes/[version].md` is where `$patch-notes` already writes, so the
> release record lands in one place regardless of which skill produced it.
>
> **A separate file per agent, not one appended record.** Phase 3 and Phase 4
> spawn agents in parallel; two agents appending to one file race, and the loser's
> section vanishes silently.

> **Approval:** An approved scope authorizes its listed work and outputs. Pause for a new creative decision, a scope change, or a release approval.

Launch independent agents in parallel where the pipeline allows it (e.g., Phase 3 agents can run simultaneously).

## Pipeline

### Phase 1: Release Planning
Delegate to **scope review**:
- Include the resolved stage (`Release`, source `project.yaml`) and the successful Release gate record path, verdict and date in `production/releases/release-plan-[version].md`.
- Confirm all milestone acceptance criteria are met
- Identify any scope items deferred from this release
- Set the target release date and communicate to team
- Output: release authorization with scope confirmation

### Phase 2: Release Candidate
Delegate to **release planning**:
- Bump version numbers in all relevant files on `main`; the commit carrying the bump is the release candidate. Development is trunk-based — a release is a tag on `main` (applied in Phase 6), not a branch
- Confirm the release checklist from Polish (`$release-checklist`, run before `$check-stage-readiness release`) is complete for this candidate; run it now only if none exists
- Cut a `release/[version]` branch from the candidate only if this release needs stabilising (a freeze, platform certification) — bug fixes only there, and every fix lands on `main` as well
- Output: release candidate commit (plus the `release/*` branch, if one was cut) and checklist

### Phase 3: Quality Gate (parallel)
Delegate in parallel:
- **QA planning**: Execute full regression test suite. Test all critical paths. Verify no open bugs at the severities `$check-stage-readiness release` blocks for this `workflow`: S1 at every tier, S2 and S3 too at `full`. Sign off on quality.
- **deployment automation**: Build release artifacts for all target platforms. Verify builds are clean and reproducible. Run automated tests in CI.
- **security review** *(if game has online features, multiplayer, or player data)*: Conduct pre-release security audit. Review authentication, anti-cheat, data privacy compliance. Sign off on security posture.
- **networking review** *(if game has multiplayer)*: Sign off on netcode stability. Verify lag compensation, reconnect handling, and bandwidth usage under load.

When either agent is in the active set, decide its condition from `platform.online` and `platform.multiplayer` in `project.yaml`, plus whether the game stores player data. A key that is absent is not a `false`: ask the user rather than assume an offline game. An agent skipped on these grounds says so by name in the Phase 3 output — e.g. `security review: not spawned — platform.online: false, platform.multiplayer: false, no player data`.

### Phase 4: Localization, Performance, and Analytics
Delegate (can run in parallel with Phase 3 if resources available):
- Verify all strings are translated (delegate to **localization review** if available)
- Run performance benchmarks against targets (delegate to **performance profiling** if available)
- **analytics planning**: Verify all telemetry events fire correctly on release build. Confirm dashboards are receiving data. Check that critical funnels (onboarding, progression, monetization if applicable) are instrumented.
- Output: localization, performance, and analytics sign-off — one file per agent (table above)

### Phase 5: Go/No-Go
Before delegating, get the **independent technical review** release sign-off. The scope review
cannot spawn agents, so the orchestrator does: spawn `independent technical review` at
`review_mode: full` only — this is a director review, not a PHASE-GATE, so `lean`
and `solo` skip it. Ask for GO, CONCERNS or NO-GO on the release candidate's
technical state, or NOT ASSESSED naming what it could not read. When it is not
spawned, the go/no-go record says `independent technical review sign-off: not run
(review_mode: <mode>)` instead of listing it as given; a NOT ASSESSED answer is
recorded as such and never counted as a sign-off.

Delegate to **scope review**, passing every sign-off collected so far:
- Include `project.stage: Release` (source: `project.yaml`) and the Release gate record path, verdict and date in `production/releases/go-no-go-[version].md`.
- Collect sign-off from: QA planning, release planning, deployment automation, security review (if spawned in Phase 3), networking review (if spawned in Phase 3), and independent technical review (if spawned above)
- Carry a stage-check override, if there was one, into the go/no-go record as its `Stage override:` line
- Evaluate any open issues — are they blocking or can they ship?
- Make the go/no-go call
- Output: release decision with rationale

**If scope review declares NO-GO:**
- Surface the decision immediately: "PRODUCER: NO-GO — [rationale, e.g., S1 bug found in Phase 3]."
- Use `ask the user` with options:
  - Fix the blocker and re-run the affected phase
  - Defer the release to a later date
  - Override NO-GO with documented rationale (user must provide written justification)
- **Skip Phase 6 entirely** — do not tag, deploy to staging, deploy to production, or spawn community communications.
- Produce a partial report summarizing Phases 1–5 and what was skipped (Phase 6) and why.
- Verdict: **BLOCKED** — release not deployed.

After the user selects "Override NO-GO with documented rationale":
- Ask (plain text, not widget): "Please describe the justification for overriding the NO-GO verdict. This will be embedded in the release record."
- Wait for the user's written justification.
- Embed the justification text in the partial approval record before Phase 6: append a "⚠️ Override Justification: [user's text]" field.
- Only then proceed to Phase 6.

### Phase 6: Deployment (if GO)

**This phase always requires explicit user approval regardless of
`modes.automation` — including `autonomous` mode.** Production deployment is
irreversible and high-stakes; it is NOT covered by the configurable
`automation_always_ask` categories, so this skill guards it unconditionally.
Before tagging or deploying, use `ask the user`:
- Prompt: "Producer verdict is GO. Execute Phase 6 — tag, deploy to staging,
  deploy to production?"
- Options: `[A] Yes, deploy` / `[B] Staging only — hold production` / `[C] Stop here`

Only after explicit approval, delegate to **release planning** + **deployment automation**:
- Tag the release in version control
- Finalize the changelog drafted in Polish (`$write-changelog`), adding what changed since the gate
- Deploy to staging for final smoke test
- Deploy to production (only if the user approved production above)
- Human team action: Monitor dashboards and error rates for 48 hours post-release. Schedule a follow-up retrospective using `$retrospective` at the 48-hour mark.

In parallel with deployment, delegate to **release planning**:
- Finalize the patch notes drafted in Polish using `$patch-notes [version]` — release planning carries that skill and the Bash access its `git log` step needs; `community communications` has neither

Then hand those patch notes to **community communications**:
- Prepare launch announcement (store page updates, social media, community post)
- Draft known issues post if any S3+ issues shipped
- Output: all player-facing release communication, ready to publish on deploy confirmation

### Phase 7: Post-Release
- **release planning**: Generate release report (what shipped, what was deferred, metrics)
- **scope review**: Update milestone tracking, communicate to stakeholders
- **QA planning**: Monitor incoming bug reports for regressions
- **community communications**: Prepare all player-facing communication and monitor community sentiment
- **analytics planning**: Confirm live dashboards are healthy; alert if any critical events are missing
- Keep the 48-hour monitoring window from Phase 6: bugs, dashboards and community sentiment are watched for 48 hours after release (release planning's own watch runs to its 72h report)
- Schedule post-release retrospective if issues occurred

Before publishing any player-facing communication, present the exact text and
destination to the user and obtain explicit approval for that publication. The
Phase 6 approval covers the release tag and the selected deployment targets only;
it does not authorize public announcements or store-page changes. If publication
is declined or not approved, leave the communications as drafts.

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
partial report.** Full procedure: `<studio-package>/resources/studio/docs/error-recovery-protocol.md`.

Common blockers:
- Input file missing (story not found, GDD absent) → redirect to the skill that creates it
- ADR status is Proposed → do not implement; accept it with `$architecture-decision accept ADR-NNNN` once decided
- Scope too large → split into two stories via `$create-stories`
- Conflicting instructions between ADR and story → surface the conflict, do not guess

## File Write Protocol

Write approved internal release artifacts to the paths assigned in each bounded
task. This skill does not authorize outward-facing or irreversible actions;
publishing, deployment, release, and Git history changes require explicit approval.

## Output

A summary report covering: release version, scope, quality gate results, go/no-go decision, deployment status, and monitoring plan.

Verdict: **COMPLETE** — release executed and deployed.
Verdict: **BLOCKED** — release halted; the stage check stopped it, go/no-go was NO, or a hard blocker is unresolved.

## Next Steps

- Monitor post-release dashboards for 48 hours.
- Run `$retrospective` if significant issues occurred during the release.
- `$check-stage-readiness release` is the Polish → Release readiness gate and must record its result before this skill. This skill resolves `project.stage` only from `project.yaml`, never writes it, and ignores `production/stage.txt`. `Release` is the terminal stage in the enum — there is no post-launch stage value. Record live/post-launch status in the release report, not in `project.stage`.
