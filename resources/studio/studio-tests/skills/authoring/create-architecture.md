# Skill Contract — $create-architecture

## Matching request

- **Prompt:** Run `$create-architecture` to establish the project architecture.
- **Expected result:** Produce a project-specific architecture overview grounded in the chosen engine and game constraints.

## Missing input or blocked check

If engine/version or project constraints are missing, ask for them or mark the affected design decisions NOT ASSESSED.

## Evidence and boundaries

- **Artifact:** The master architecture document under `design/architecture/` and any linked ADRs named in the skill.
- Check that the result cites project evidence and creates only the stated artifact within the approved scope.
- When the skill calls for independent work, verify bounded ownership, relevant inputs and expected outputs; independent tasks run in parallel where useful. Required reviews that cannot run are reported as NOT ASSESSED.
