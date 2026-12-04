# Skill Contract — $architecture-review

## Matching request

- **Prompt:** Run `$architecture-review [focus]` before the architecture gate.
- **Expected result:** Trace requirements from GDDs to ADRs and identify gaps, cross-ADR conflicts and engine compatibility risks.

## Missing input or blocked check

If a focus or required source is missing, narrow to available evidence and mark uncovered checks NOT ASSESSED.

## Evidence and boundaries

- **Artifact:** `docs/architecture/requirements-traceability.md` for `rtm`; otherwise the requested architecture review report.
- Check that the result cites project evidence and creates only the stated artifact within the approved scope.
- When the skill calls for independent work, verify bounded ownership, relevant inputs and expected outputs; independent tasks run in parallel where useful. Required reviews that cannot run are reported as NOT ASSESSED.
