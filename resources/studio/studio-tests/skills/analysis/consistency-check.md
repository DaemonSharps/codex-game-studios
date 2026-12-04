# Skill Contract — $consistency-check

## Matching request

- **Prompt:** `$consistency-check full`

**Expected result and artifact:** Compare in-scope GDD values to `design/registry/entities.yaml`; report CONFLICT, STALE REGISTRY or UNVERIFIABLE findings and a PASS/CONFLICTS FOUND verdict.

## Missing input or blocked check

Empty registry, unknown requested entity or no in-scope GDD yields NOT ASSESSED with the missing input named.

## Evidence and boundaries

Cite owning GDD and conflicting values. Update registry/failure log only when the requested run includes correction; show the exact proposed change first.
