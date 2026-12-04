# Skill Contract — $launch-checklist

## Matching request

**Prompt:** Check whether this game is ready to launch.

**Expected result:** Assess build, content, store, infrastructure and sign-offs with sourced status per area.

**Output:** `production/releases/launch-checklist-[date].md`.

## Missing input or blocked check

Unknown or unrun checks are NOT ASSESSED; no launch is authorized by the checklist alone.

## Evidence and boundaries

The stage source is `project.stage` in `project.yaml`. If unset, stage-dependent rows and overall status are NOT ASSESSED; invalid values stop the readiness verdict. A legacy `production/stage.txt` is ignored.

Apply the package-wide quality rubric for invocation, approvals, delegation and NOT ASSESSED checks. Cite the actual files and commands used in the verdict.
