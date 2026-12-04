# Studio skills

Invoke a skill in Codex by its `$name`. The installed plugin supplies its
instructions and bundled references. `$next-step`, `$project-settings` and `$write-changelog`
are aliases for `$next-step`, `$project-settings` and `$write-changelog`.

## Onboarding & Navigation

| Skill | Purpose |
|---------|---------|
| `$game-studios-setup` | Initialize a game and link the cached roles to the Codex profile |
| `$start` | First-time onboarding — asks where you are, then guides you to the right workflow |
| `$next-step` | Context-aware "what do I do next?" — reads current stage and surfaces the required next step |
| `$assess-project-stage` | Full project audit — detect phase, identify existence gaps, recommend next steps |
| `$setup-engine` | Configure the engine and version pin, or inspect effective reference pages with the read-only `$setup-engine reference <engine> [page]` |
| `$audit-existing-game` | Brownfield format audit — checks internal structure of existing GDDs/ADRs/stories, produces migration plan |
| `$project-settings` | View or change project config — the effective merged values, or a local override in `project.local.yaml` |

## Game Design

| Skill | Purpose |
|---------|---------|
| `$brainstorm` | Guided ideation using professional studio methods (MDA, SDT, Bartle, verb-first) |
| `$map-systems` | Decompose game concept into systems, map dependencies, prioritize design order |
| `$design-game-system` | Guided, section-by-section GDD authoring for a single game system |
| `$quick-design` | Lightweight design spec for small changes — tuning, tweaks, minor additions |
| `$review-game-design` | Cross-GDD consistency and game design holism review across all design docs |
| `$propagate-design-change` | When a GDD is revised, find affected ADRs and produce an impact report |

## Art & Assets

| Skill | Purpose |
|---------|---------|
| `$art-bible` | Guided, section-by-section Art Bible authoring — creates visual identity spec before asset production begins |
| `$asset-spec` | Generate per-asset visual specifications and AI generation prompts from GDDs, level docs, or character profiles |
| `$asset-audit` | Audit assets for naming conventions, file size budgets, and pipeline compliance |

## UX & Interface Design

| Skill | Purpose |
|---------|---------|
| `$ux-design` | Guided section-by-section UX spec authoring (screen/flow, HUD, or pattern library) |
| `$ux-review` | Validate UX specs for GDD alignment, accessibility, and pattern compliance |

## Architecture

| Skill | Purpose |
|---------|---------|
| `$create-architecture` | Guided authoring of the master architecture document |
| `$architecture-decision` | Create an Architecture Decision Record (ADR) |
| `$architecture-review` | Validate all ADRs for completeness, dependency ordering, and GDD coverage |
| `$create-control-manifest` | Generate flat programmer rules sheet from accepted ADRs |

## Stories & Sprints

| Skill | Purpose |
|---------|---------|
| `$create-epics` | Translate GDDs + ADRs into epics — one per architectural module |
| `$create-stories` | Break a single epic into implementable story files |
| `$implement-story` | Read a story and implement it — routes to the correct programmer agent |
| `$sprint-plan` | Generate or update a sprint plan; initializes sprint-status.yaml |
| `$sprint-status` | Fast 30-line sprint snapshot (reads sprint-status.yaml) |
| `$story-readiness` | Validate a story is implementation-ready before pickup (READY/NEEDS WORK/BLOCKED) |
| `$complete-story` | 8-phase completion review after implementation; updates story file, surfaces next story |
| `$estimate` | Structured effort estimate with complexity, dependencies, and risk breakdown |

## Reviews & Analysis

| Skill | Purpose |
|---------|---------|
| `$design-review` | Review a game design document for completeness and consistency |
| `$code-review` | Architectural code review for a file or changeset |
| `$balance-check` | Analyze game balance data, formulas, and config — flag outliers |
| `$content-audit` | Audit GDD-specified content counts against implemented content |
| `$scope-check` | Analyze feature or sprint scope against original plan, flag scope creep |
| `$perf-profile` | Structured performance profiling with bottleneck identification |
| `$tech-debt` | Scan, track, prioritize, and report on technical debt |
| `$check-stage-readiness` | Validate readiness to advance between development phases (PASS/CONCERNS/NOT ASSESSED/FAIL) |
| `$consistency-check` | Scan all GDDs against the entity registry to detect cross-document inconsistencies (stats, names, rules that contradict each other) |
| `$security-audit` | Audit the game for security vulnerabilities: save tampering, cheat vectors, network exploits, data exposure, and input validation gaps |

## QA & Testing

| Skill | Purpose |
|---------|---------|
| `$qa-plan` | Generate a QA test plan for a sprint or feature |
| `$smoke-check` | Run critical path smoke test gate before QA hand-off |
| `$soak-test` | Generate a soak test protocol for extended play sessions |
| `$regression-suite` | Map test coverage to GDD critical paths, identify fixed bugs without regression tests |
| `$test-setup` | Scaffold the test framework and CI/CD pipeline for the project's engine |
| `$test-helpers` | Generate engine-specific test helper libraries for the test suite |
| `$test-evidence-review` | Quality review of test files and manual evidence documents |
| `$test-flakiness` | Detect non-deterministic (flaky) tests from CI run logs |
| `$skill-test` | Validate skill files for structural compliance and behavioral correctness |
| `$skill-improve` | Improve a skill using a test-fix-retest loop — diagnose, propose fix, rewrite, verify |

## Production

| Skill | Purpose |
|---------|---------|
| `$milestone-review` | Review milestone progress and generate status report |
| `$retrospective` | Run a structured sprint or milestone retrospective |
| `$bug-report` | Create a structured bug report |
| `$bug-triage` | Read all open bugs, re-evaluate priority vs. severity, assign owner and label |
| `$reverse-document` | Generate design or architecture docs from existing implementation |
| `$playtest-report` | Generate a structured playtest report or analyze existing playtest notes |
| `$reduce-scope` | Finish the game: proposes cuts from the brief and what is built (you pick each), keeps a polish list, and for a game to sell records a release date and a feature freeze |

## Release

| Skill | Purpose |
|---------|---------|
| `$release-checklist` | Generate and validate a pre-release checklist for the current build |
| `$launch-checklist` | Complete launch readiness validation across all departments |
| `$write-changelog` | Auto-generate write-changelog from git commits and sprint data |
| `$patch-notes` | Generate player-facing patch notes from git history and internal data |
| `$hotfix` | Emergency fix workflow with audit trail, bypassing normal sprint process |
| `$day-one-patch` | Prepare a focused day-one patch for known issues discovered after gold master but before or at public launch |

## Creative & Content

| Skill | Purpose |
|---------|---------|
| `$prototype` | A few questions, a one-page brief, then a playable browser game built from it at the session's effort and given a short scripted check before handover; with an engine set, a throwaway engine or paper prototype (Phase 1) |
| `$vertical-slice` | Pre-Production validation — production-quality end-to-end build before committing to Production (Phase 4) |
| `$onboard` | Generate contextual onboarding document for a new contributor or agent |
| `$localize` | Localization workflow: string extraction, validation, translation readiness |

## Coordinated workflows

These skills may divide independent work across built-in Codex subagents. Each
delegated task carries its domain context, inputs, owned paths and expected
report. The coordinating skill collects results and keeps the final decision.

| Skill | Work coordinated |
|---------|-------------|
| `$develop-combat` | Combat implementation, design consistency and QA |
| `$develop-narrative` | Narrative content and world consistency |
| `$develop-ui` | UX design, implementation and accessibility review |
| `$release-game` | Release preparation, technical checks and release readiness |
| `$polish-game` | Performance, presentation and regression checks |
| `$develop-audio` | Audio design, integration and validation |
| `$develop-level` | Level layout, encounter design and playability checks |
| `$run-live-ops` | Event planning, economy and community operations |
| `$run-qa-cycle` | Test coverage, evidence and issue follow-up |
