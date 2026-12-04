# Skill Contract — $check-stage-readiness

## Matching request

- **Prompt:** Run `$check-stage-readiness <target-phase>` against the game project.
- **Expected result:** Assess required artifacts and checks for the requested transition; return PASS, CONCERNS, FAIL or NOT ASSESSED with evidence and blockers.

## Missing input or blocked check

If the target phase or required evidence is unavailable, ask for the missing choice or mark that check NOT ASSESSED; do not treat absent evidence as a pass.

## Evidence and boundaries

- **Artifact:** `production/gate-checks/` report; on confirmed PASS or accepted CONCERNS, update only `project.yaml` stage as specified.
- Check that the result cites project evidence and creates only the stated artifact within the approved scope.
- When the skill calls for independent work, verify bounded ownership, relevant inputs and expected outputs; independent tasks run in parallel where useful. Required reviews that cannot run are reported as NOT ASSESSED.


## Stage decision and writeback scenarios

- With no target and no `project.stage`, assess maturity from substantive game artifacts, cite the evidence, and ask the user to confirm the estimated stage and transition before running the gate. The assessment alone does not write `project.yaml`.
- If the user declines that estimate, stop without writing a stage.
- On PASS, ask for explicit advancement confirmation; on accepted CONCERNS, record each accepted risk and require explicit consent. Then invoke `set-stage.sh` and verify its `stage_yaml` readback.
- On FAIL or NOT ASSESSED, never invoke the stage writer.
- When writing a confirmed transition, `production/stage.txt` must remain byte-for-byte unchanged (and must not be created when absent).
