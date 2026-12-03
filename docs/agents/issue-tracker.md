# Issue tracker

Issues and specs live in GitHub Issues for `DaemonSharps/codex-game-studios`.

Use the GitHub connection in Codex to search, read, create, update, comment on
and label issues. When a needed operation is unavailable through the connection,
use `gh` if installed and authenticated. Pass `--repo DaemonSharps/codex-game-studios`
to issue commands, or use the full repository path with `gh api`.

When a skill asks you to publish a ticket, create an issue in this repository.
When it asks you to fetch a ticket, read its body, status, labels and comments.

Use native GitHub sub-issues and dependencies when available. Otherwise, use
`Part of #<parent>` and `Blocked by: #<issue>` in the issue body.
A ticket is unblocked when all its blockers are closed.

For Wayfinder, create the map as an issue with the `wayfinder:map` label and
link its tickets as sub-issues or in a task list. When selecting the next
ticket, follow map order and choose the first open, unassigned, unblocked
ticket. Assign it when claimed. Record the outcome and close it when resolved.

**PRs as a request surface: no.**
