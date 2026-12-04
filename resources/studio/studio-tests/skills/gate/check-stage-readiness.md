# Skill Contract — $check-stage-readiness

## Matching request

- **Prompt:** Run `$check-stage-readiness <target-phase>` against the game project.
- **Expected result:** Assess required artifacts and checks for the requested transition; return PASS, CONCERNS, FAIL or NOT ASSESSED with evidence and blockers.

## Missing input or blocked check

If the target phase or required evidence is unavailable, ask for the missing choice or mark that check NOT ASSESSED; do not treat absent evidence as a pass.

## Evidence and boundaries

- **Artifact:** `production/gate-checks/` report; on PASS, update `project.yaml` stage and `production/stage.txt` as specified.
- Check that the result cites project evidence and creates only the stated artifact within the approved scope.
- When the skill calls for independent work, verify bounded ownership, relevant inputs and expected outputs; independent tasks run in parallel where useful. Required reviews that cannot run are reported as NOT ASSESSED.
