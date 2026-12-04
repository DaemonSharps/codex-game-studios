# Skill Contract — $next-step

## Matching request

**Prompt:** What should we do next with this game?

**Expected result:** Use actual project state to give one next action and its reason.

**Output:** chat recommendation; no file is required.

## Missing input or blocked check

Missing project state is named, and the next step is based only on available evidence.

## Evidence and boundaries

Apply the package-wide quality rubric for invocation, approvals, delegation and NOT ASSESSED checks. Cite the actual files and commands used in the verdict.

## Stage-routing scenarios

- **Empty project, stage unset:** ignore zero-byte and whitespace-only installer files. Recommend Concept work (`$prototype` at `minimal`, the Concept workflow at `standard`/`full`) and leave `project.stage` unset.
- **Existing game with code, stage unset:** even one meaningful source file is evidence of existing work. Recommend `$audit-existing-game` before normal phase routing.
- **Existing game with documents only, stage unset:** a substantive concept/brief, GDD, ADR or sprint plan routes to `$audit-existing-game` even with no source code.
- **Explicit `project.stage: Concept` with code/documents:** report the artifact disagreement, keep Concept authoritative and do not route to audit automatically.
- Never treat `production/stage.txt` as a source of stage.
