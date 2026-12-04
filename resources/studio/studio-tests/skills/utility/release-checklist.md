# Skill Contract — $release-checklist

## Matching request

**Prompt:** Prepare a release readiness checklist.

**Expected result:** Assess build, certification, store metadata and support readiness with evidence.

**Output:** `production/releases/release-checklist-[version].md`.

## Missing input or blocked check

A missing platform or unrun check is NOT ASSESSED; checklist completion is not publication approval.

## Evidence and boundaries

The stage source is `project.stage` in `project.yaml`. If unset, stage-dependent items are NOT ASSESSED; invalid values stop the readiness verdict. A legacy `production/stage.txt` is ignored.

Apply the package-wide quality rubric for invocation, approvals, delegation and NOT ASSESSED checks. Cite the actual files and commands used in the verdict.
