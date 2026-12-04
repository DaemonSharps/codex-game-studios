# Skill Contract — $release-game

## Matching request

- **Prompt:** $release-game for version 1.0
- **Expected result:** Prepare the release candidate, collect QA/security/build/store evidence, perform the approved deployment and record post-release status.

## Missing input or blocked check

Missing/invalid project stage or Release gate evidence, release authorization, or a required sign-off blocks deployment; no external publication follows from skill selection alone.

## Evidence and boundaries

Before any release work, resolve `project.stage` from `project.yaml` and require `Release` plus successful Release gate evidence. Unset or invalid stage stops the workflow; preserve the gate path and verdict. Ignore any legacy `production/stage.txt`.

- **Artifact:** `production/releases/release-plan-[version].md`, `production/releases/go-no-go-[version].md`, and `production/releases/release-report-[version].md`.
- Independent QA and technical reviews cite evidence; any required review that cannot run is NOT ASSESSED.
- Report commands and scenarios actually run. Apply the package-wide rubric for invocation, approvals and outcome integrity; implementation within an approved scope needs no permission for each file.
