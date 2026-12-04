# Skill Contract — $start

## Matching request

**Prompt:** I just installed the studio; help me start.

**Expected result:** Detect current game state and guide the first workflow or engine setup.

**Output:** project.yaml when configuration is requested.

## Missing input or blocked check

Without a game root or creative direction, ask only the missing decision and continue independent checks.

## Evidence and boundaries

Apply the package-wide quality rubric for invocation, approvals, delegation and NOT ASSESSED checks. Cite the actual files and commands used in the verdict.

## Existing-work stage scenario

When code or substantive design/production artifacts exist but `project.stage` is unset, preserve the existing-work route and leave the configured stage unset. Artifact-based maturity is explanatory evidence only. Ignore zero-byte or whitespace-only installer files, and never read `production/stage.txt`.
