# Skill Contract — $audit-existing-game

## Matching request

**Prompt:** Audit this existing game and plan adoption.

**Expected result:** Check whether code and design artifacts work together, then give a numbered adoption plan.

**Output:** docs/adoption-plan-<date>.md.

## Missing input or blocked check

Missing engine or inaccessible build evidence is reported as NOT ASSESSED, not as compliant.

## Evidence and boundaries

Apply the package-wide quality rubric for invocation, approvals, delegation and NOT ASSESSED checks. Cite the actual files and commands used in the verdict.

## Fresh-project scenario

With no meaningful game artifacts, treat the project as fresh and offer `$start`; zero-byte or whitespace-only installer files do not count. Read a configured stage only from `project.yaml`, and do not assign an inferred stage.

If the stage is unset, ask the owner to confirm a target before proposing `$check-stage-readiness`; the observed maturity alone does not authorize setting `project.stage`.
