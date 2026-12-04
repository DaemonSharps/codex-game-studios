# Skill Contract — $assess-project-stage

## Matching request

**Prompt:** Where are we in development?

**Expected result:** Inspect actual project artifacts, infer the current stage, identify gaps and recommend the next step.

**Output:** production/project-stage-report.md when a written assessment is requested.

## Missing input or blocked check

Missing project files or conflicting stage evidence are named; uncertain stage is NOT ASSESSED.

## Evidence and boundaries

Apply the package-wide quality rubric for invocation, approvals, delegation and NOT ASSESSED checks. Cite the actual files and commands used in the verdict.

## Configured-stage scenario

Report artifact-derived maturity separately from the configured stage. If `project.stage` is unset, say so and do not write an inferred value. Ignore zero-byte or whitespace-only installer files; never read `production/stage.txt`.
