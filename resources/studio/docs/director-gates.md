# Shared Review Gates

This index maps gate IDs to reusable review criteria in
`resources/studio/docs/director-gates/`. Skills that use a gate pass its criteria
and required context to a built-in Codex `explorer` subagent. The gate file is
review material, not an installed role definition.

## Gate Index

| Prefix | Review perspective |
|---|---|
| `CD-` | Creative direction and player experience |
| `TD-` | Technical architecture, engine risk and performance |
| `PR-` | Production scope and feasibility |
| `AD-` | Art direction and visual identity |
| `LP-` | Code architecture and implementation |
| `QL-` | QA coverage and release risk |
| `ND-` | Narrative consistency |

Gate files live in `resources/studio/docs/director-gates/` and keep their
existing IDs so workflows can refer to shared criteria. Each file names the
trigger, context to review, prompt and verdict vocabulary.

## Parallel Gate Protocol

When a workflow requires multiple perspectives, create one bounded review task
per applicable gate. Give each task the gate criteria, source documents and
required output. Start independent tasks together, collect every report, then
apply the workflow's verdict rules. A perspective that did not run must be
reported as `NOT ASSESSED` with the reason; it cannot be counted as a pass.

## Combining Verdicts

- Any `NOT READY` or `REJECT` makes the overall verdict at least `FAIL`.
- Any `CONCERNS` makes the overall verdict at least `CONCERNS`.
- Any `NOT ASSESSED`, with no known failure or concern, makes the overall
  verdict at most `NOT ASSESSED`.
- All `READY` or `APPROVE` results make the workflow eligible for `PASS`, subject
  to its artifact checks.

The coordinating skill presents the combined result. A review subagent does not
approve publication, release, or a new creative decision on the user's behalf.
