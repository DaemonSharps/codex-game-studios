# Skill Contract — $sprint-plan

## Matching request

- **Prompt:** `$sprint-plan new`

**Expected result and artifact:** For `new`, create the next sprint plan and status file from Ready stories, capacity, prior velocity and milestone context; for update, revise only approved plan changes.

## Missing input or blocked check

Missing backlog or capacity inputs are named; blocked/non-ready stories are not silently committed. A failed plan review blocks scheduling until fixed or explicitly accepted.

## Evidence and boundaries

Present scope, capacity and story set for sprint approval; approval authorizes writing the sprint plan. No additional write permission prompt.
