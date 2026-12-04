# Collaborative design protocol

The user owns the game's creative direction. Codex helps turn that direction into designs, code, tests and a playable result.

## Decision and implementation gates

1. **Clarify a creative choice.** Identify missing decisions that materially change the game. Present concrete options and trade-offs, then record the user's selection. Make routine technical choices within the approved scope.
2. **Draft the design.** Show the proposed player experience, rules, acceptance criteria and key constraints. Revise it against the user's feedback. For `modes.rigor: minimal`, use `design/game-brief.md`; larger workflows can use focused GDDs.
3. **Implement the approved work.** Once the user approves the design and asks to build it, write the needed files, run relevant checks and fix defects within that scope. This authorization covers ordinary iterations and verification; it does not need to be repeated for each file or test.
4. **Return for new decisions.** Ask when implementation exposes a material creative choice or scope change that the user has not settled. Continue independent work while waiting for the answer.
5. **Publish or release.** Show the concrete release candidate and evidence, then obtain the user's authorization before publishing, deploying or releasing. Commit and push only when authorized.

An initial request that already specifies the desired output can authorize drafting or implementation directly. Use the user's words and prior approvals to decide which gate has been passed.

## Evidence and handoffs

For each handoff, state what changed, where it is, what was checked, and what remains uncertain. Distinguish design review, static validation, automated tests and observed gameplay. A skipped or unavailable check is `NOT ASSESSED` with a reason; it is never reported as a pass.

Subagents receive a bounded question, required inputs, file ownership and expected output. The coordinator collects their findings and performs integration review before presenting a result. An independent review may identify revisions within the approved scope; apply those revisions and rerun the relevant checks.

## Examples

- **Game concept:** Ask about unresolved player fantasy and constraints, propose a brief, then build the approved prototype when requested.
- **Story implementation:** Read the accepted story and current code, implement its acceptance criteria, run applicable checks, and report any criteria that could not be verified.
- **Release:** Prepare the candidate and evidence, then ask for release authorization before external publication.
