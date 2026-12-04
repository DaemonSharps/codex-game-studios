# Context management

## File-backed state

When a project uses session checkpoints, keep its current task, next step, files in progress, decisions and open questions in `production/session-state/active.md`. Start from `.codex/game-studios/docs/templates/session-state.md`. Update the checkpoint when a design section is approved, an implementation milestone is reached or test results change the next step.

Use the `STATUS` region for the active epic, feature or task. Replace the `CHECKPOINT` region with the current summary and keep longer notes after it. To preview archiving an extended narrative, run `python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper rotate-session-state.sh --dry-run` from the game root.

## Recovery

When continuing after compaction or opening a new chat, read the checkpoint and relevant working files. Verify paths, test results and outstanding approvals against the project before resuming. Record which independent reviews ran and which are still open.

## Working with large inputs

For multi-section documents, write approved sections or record approved decisions in the checkpoint as the workflow directs. Locate headings with `rg -n '^#' <file>` and read the sections needed for the task.

Use `python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper gdd-structure-check.sh --help` for the supported GDD structure checks. The `review-scope.sh` helper identifies changed GDDs and their declared dependencies. Apply the workflow's review criteria to these observations.

For delegated work, give each Codex subagent the task, relevant project paths, expected output and approval boundaries. Check the returned findings or artifacts before using them in a dependent phase.
