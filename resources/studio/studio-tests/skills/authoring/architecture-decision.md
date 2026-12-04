# Skill Contract — $architecture-decision

## Matching request

- **Prompt:** Run `$architecture-decision <decision>` to document a technical choice.
- **Expected result:** Compare options and trade-offs, recommend a decision, and record its status and consequences.

## Missing input or blocked check

If key constraints or engine information are unavailable, ask or mark the decision NOT ASSESSED; do not invent project facts.

## Evidence and boundaries

- **Artifact:** A numbered ADR under `design/architecture/` using the package ADR template.
- Check that the result cites project evidence and creates only the stated artifact within the approved scope.
- When the skill calls for independent work, verify bounded ownership, relevant inputs and expected outputs; independent tasks run in parallel where useful. Required reviews that cannot run are reported as NOT ASSESSED.
