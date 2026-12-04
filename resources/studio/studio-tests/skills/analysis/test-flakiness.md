# Skill Contract — $test-flakiness

## Matching request

- **Prompt:** `$test-flakiness scan`

**Expected result and artifact:** Aggregate per-test outcomes and classify flakiness; report confidence, likely cause, remediation, and update the quarantine registry/report when requested.

## Missing input or blocked check

Fewer than three runs means suspected only; no result data asks for a source or stops without quarantine changes.

## Evidence and boundaries

Cite runs and affected test paths; never delete tests. Quarantine/report changes follow the user's selected remediation,.
