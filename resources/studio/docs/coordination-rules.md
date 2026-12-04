# Delegating work in Codex

Use Codex's built-in `explorer` for bounded investigation and `worker` for
bounded implementation. State the question, relevant inputs, owned paths and
expected report in each assignment. Run independent assignments together and
collect their findings before dependent work. Keep design decisions and final
synthesis with the coordinating agent. Report work that could not run and its
impact.

Use the game's configured subagent model when `project.yaml` provides one;
otherwise let Codex select its default. Give each worker enough context to act
without relying on another worker's private notes.

Use `$bug-report` to prepare a draft when a finding belongs to an engine,
plugin or vendor.
