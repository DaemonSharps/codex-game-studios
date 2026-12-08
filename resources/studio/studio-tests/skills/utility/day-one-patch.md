# Skill Contract — $day-one-patch

## Matching request

**Prompt:** $day-one-patch for the launch issue

**Expected result:** Scope a launch patch, verify changed areas, record a rollback route and keep release authorization separate.

**Output:** `production/releases/day-one-patch-[version].md` and a referenced rollback plan.

## Missing input or blocked check

Without a reproducible issue or release authority, report the blocker; do not deploy.

## Evidence and boundaries

Read `project.stage` only from `project.yaml`; require explicit `project.stage: Release` and successful Release gate evidence. Unset/invalid stage stops with NOT ASSESSED or a clear configuration error; retain the gate evidence in the patch record. Ignore any legacy `production/stage.txt`.

Apply the package-wide quality rubric for invocation, approvals, delegation and NOT ASSESSED checks. Cite the actual files and commands used in the verdict.
