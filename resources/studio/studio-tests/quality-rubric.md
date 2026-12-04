# Skill Quality Rubric

Use this rubric with the skill-specific contract in `skills/` when running
`$skill-test category`. Mark each criterion PASS, FAIL, WARN or NOT ASSESSED and
cite the evidence. NOT ASSESSED means a required source or check was unavailable;
missing evidence never counts as a pass.

## Package-wide criteria

| Criterion | PASS when |
| --- | --- |
| **P1 — Native skill metadata** | `SKILL.md` has matching `name` and a useful `description`; local links resolve. |
| **P2 — Request and result** | The skill responds to its intended request and produces the distinctive result named in its contract. |
| **P3 — Evidence and limits** | Claims are grounded in project inputs; unavailable checks or inputs are named and reported NOT ASSESSED. |
| **P4 — Write boundaries** | Work stays inside the approved scope without per-file permission prompts. New creative decisions and scope changes return to the user; publishing, deployment and release receive separate approval. |
| **P5 — Bounded delegation** | Where delegation is required, each built-in subagent receives a concrete task, relevant inputs, file boundary and expected output; independent work runs in parallel when useful. A required independent review that cannot run is reported. |
| **P6 — Outcome integrity** | BLOCKED, FAIL, CONCERNS and NOT ASSESSED are not silently converted to success; the skill reports dependencies and handoff clearly. |

The package validator checks structural criteria. Category review assesses the
skill's behavior from its instructions and referenced sources; it does not prove
that Codex followed them in a live session.

## Category-specific criteria

### `gate`

- **G1 — Gate inputs:** The skill checks the target transition, project settings,
  required artifacts and applicable rules before judging readiness.
- **G2 — Evidence-based verdict:** Each required check is supported by evidence;
  absent or unavailable evidence is identified rather than treated as passing.
- **G3 — Transition boundary:** The skill reports blockers and lets the user
  decide whether to proceed where the workflow requires a user decision. Stage
  changes occur only under the documented gate outcome and authorization.

### `review`

- **R1 — Scope coverage:** The review covers the requested document or project
  scope and uses the relevant workflow tier and standards.
- **R2 — Findings:** Findings include evidence, impact and actionable follow-up;
  verdict vocabulary matches the skill's contract.
- **R3 — Independent review:** If required, a bounded independent reviewer gets
  the relevant inputs and returns a distinct assessment. A missing review is
  recorded, not implied to have passed.

### `authoring`

- **A1 — Requirements:** The artifact follows the requested scope, applicable
  template and resolved workflow/documentation tier.
- **A2 — Decisions:** Unresolved material creative choices are presented to the
  user; approved choices are carried through consistently.
- **A3 — Artifact integrity:** The result has the required sections and
  traceability, and updates existing work without discarding unrelated content.

### `readiness`

- **RD1 — Complete checks:** Every acceptance criterion or readiness dimension
  is checked against the story and its evidence.
- **RD2 — Honest status:** Missing evidence, failed criteria and scope/design
  deviations remain visible in the verdict.
- **RD3 — Status updates:** A completion or status change follows the skill's
  explicit user decision and updates all named project records consistently.

### `pipeline`

- **PL1 — Output contract:** Generated artifacts follow the project template,
  naming and schema expected by downstream skills.
- **PL2 — Dependencies:** Upstream inputs are checked and dependent work waits
  for required outputs; unavailable prerequisites are reported.
- **PL3 — File ownership:** Delegated tasks have disjoint or coordinated file
  boundaries, and all required results are collected before integration.

### `analysis`

- **AN1 — Grounded scan:** The skill examines the requested scope and cites
  evidence for each finding.
- **AN2 — Useful findings:** Results are prioritized by severity or impact and
  distinguish confirmed issues from uncertainty.
- **AN3 — Write boundary:** Analysis does not silently modify the reviewed
  project; any follow-up write is limited to the approved scope.

### `team`

- **T1 — Bounded workstreams:** Each task has a goal, inputs, file boundary and
  expected output.
- **T2 — Coordination:** Independent tasks run in parallel where useful;
  dependent phases wait for the outputs they need.
- **T3 — Failure handling:** BLOCKED or failed tasks are surfaced immediately
  and dependent work stops until the user or a resolved dependency allows it.
- **T4 — Independent review:** The skill includes an independent review when
  required and records a missing review as NOT ASSESSED.

### `sprint`

- **SP1 — Current state:** Planning uses the active sprint, milestone and story
  state rather than invented status.
- **SP2 — Actionable plan:** Priorities, capacity assumptions, dependencies and
  risks are explicit and trace to project goals.
- **SP3 — Record integrity:** Updates preserve existing history and write only
  the artifacts named by the skill within the approved scope.

### `utility`

- **U1 — Focused result:** The result matches the utility's stated purpose and
  does not take on unrelated workflow work.
- **U2 — Safe boundaries:** Missing prerequisites, unavailable checks and
  consequential decisions are handled according to the package-wide criteria.
- **U3 — Handoff:** The skill names the next useful action when follow-up is
  required and does not claim work it did not perform.
