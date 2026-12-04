# $audit-existing-game — Phase 5: Present Summary and Ask to Write

> Part of `$audit-existing-game`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## Phase 5: Present Summary and Ask to Write

Present a compact summary before writing:

```
## Adoption Audit Summary
Phase detected: [phase]
Engine: [configured / NOT CONFIGURED]
GDDs audited: [N] ([X] fully compliant, [Y] with gaps)
ADRs audited: [N] ([X] fully compliant, [Y] with gaps)
Stories audited: [N]

Gap counts:
  BLOCKING: [N] — template skills will malfunction without these fixes
  HIGH:     [N] — unsafe to run $create-stories or $story-readiness
  MEDIUM:   [N] — quality degradation
  LOW:      [N] — optional improvements

Estimated remediation: [X blocking items × ~Y min each = roughly Z hours]
```

Before writing, show a **Gap Preview**:
- List every BLOCKING gap as a one-line bullet describing the actual problem.
- Show HIGH / MEDIUM / LOW as counts only.

This gives the user a concise summary of audit findings before the plan is recorded.

If a prior adoption plan was detected in Phase 1, add a note that the new plan
reflects current project state rather than diffing against the prior run.

After presenting the gap preview, write the requested migration plan. If the user
asks to see the full plan first or changes its scope, show or revise it before saving.
---
