# Skill Contract — $complete-story

## Matching request

- **Prompt:** Run `$complete-story <story-path>` for a story marked ready to close.
- **Expected result:** Verify every acceptance criterion against evidence, report deviations, and mark Complete only after the user confirms the close.

## Missing input or blocked check

If no story path or in-progress story can be resolved, ask for the path. Do not mark complete when any criterion is unverified.

## Evidence and boundaries

- **Artifact:** Update the story completion notes/status and `production/sprint-status.yaml`; update optional tracked docs only when selected.
- Check that the result cites project evidence and creates only the stated artifact within the approved scope.
- When the skill calls for independent work, verify bounded ownership, relevant inputs and expected outputs; independent tasks run in parallel where useful. Required reviews that cannot run are reported as NOT ASSESSED.
