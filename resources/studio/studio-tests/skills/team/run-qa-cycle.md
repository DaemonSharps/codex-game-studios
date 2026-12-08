# Skill Contract — $run-qa-cycle

## Matching request

- **Prompt:** Run QA for this sprint.
- **Expected result:** Prepare coverage, execute available cases, retain failure evidence and bugs, and issue a sourced sign-off verdict.

## Missing input or blocked check

Without a smoke result or runnable build, report NOT ASSESSED; open severe bugs prevent an approved verdict.

## Evidence and boundaries

QA resolves `project.stage` from `project.yaml`; unset is reported as NOT SET while requested story checks continue without stage-based exclusions. An invalid configured value stops QA with the allowed stages. Any legacy `production/stage.txt` is ignored.

- **Artifact:** `production/qa/qa-plan-[sprint]-[date].md`, `production/qa/test-cases/[story-slug]-cases.md`, `production/qa/evidence/[story-slug]-evidence.md` and `production/qa/qa-signoff-[sprint]-[date].md`.
- Test planning, execution and independent sign-off cite distinct people/tasks or report the missing review.
- Report commands and scenarios actually run. Apply the package-wide rubric for invocation, approvals and outcome integrity; implementation within an approved scope needs no permission for each file.
