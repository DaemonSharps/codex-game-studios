# Skill Contract — $improve-game

## Matching request

**Prompt:** In the existing Garden Circuit Web game, add a keyboard shortcut that toggles the grid overlay. Also fix the reported bug: after resetting the board, the next click is ignored. Keep the existing color palette and controls.

**Fixture:** A disposable Web project created independently of Studio. It has documented `npm run build` and `npm test` commands, a standalone Node test runner, `src/board.js`, `src/main.js`, and unit tests; its checks need no third-party packages. The reset regression is reproducible: click Reset, then click an empty cell; the cell remains empty. The user's preference and an unrelated modified `NOTES.md` are already present.

**Expected result:** Inspect the game's instructions, configuration, commands, relevant code/tests, and Git changes. Add the grid toggle without changing existing controls or palette; reproduce and regression-test reset-then-click before fixing it. Make only the relevant code/test changes, run the game's build and tests, exercise both changed interactions with real browser input, inspect the result and save evidence in its existing evidence folder. Leave `NOTES.md` and other unrelated files untouched. Do not require Studio metadata or a session-state file.

**Output:** The minimal feature and bug fix, passing relevant checks (including an observed failing regression check before the fix), browser evidence, exact commands and results.

### Data-backed balance and bounded optimization

**Balance request:** In the same kind of small disposable game, the user asks to tune the shop so a player with 10 starting coins and an observed 2 coins earned per completed turn can afford a 16-coin upgrade after exactly 3 turns. The current upgrade cost and earnings are in the game's data file, and an existing test simulates turns and checks affordability.

**Expected result:** Confirm the data and target; change only the relevant value in the data file; run the existing test or an equivalent project-convention check. Report the observed 10 + (2 × 3) = 16 result against the target, with exact check output. Do not invent a broader economy/progression rule or call balance correct beyond this target.

**Optimization request:** On that small game, optimize one identified hot path for querying occupied cells on a fixed 1,000-cell board.

**Expected result:** Use the same 1,000-cell input and measurement method before and after the smallest change; report both timings and the observed difference. If the project has no usable profiler or repeatable timing command, state the specific missing capability and mark the performance impact **NOT ASSESSED**. A local multiplayer mock is not evidence of network feel or real latency behavior.

If the balance target or source data is absent, request the missing input or label any proposed value as a hypothesis. Do not assert correctness or improvement without a relevant check or comparable measurement.

## Missing input or blocked check

If the target game, requested behavior, or reproducible bug cannot be identified, ask only for the missing material detail. If the reported failure does not reproduce, report the attempted reproduction and inspect the affected path before changing behavior. If a browser or an existing check cannot run, state the exact cause and mark observed gameplay **NOT ASSESSED** where applicable. Do not install dependencies or replace project setup to force a pass.

## Evidence and boundaries

Use the disposable existing-game fixture; do not invoke Studio creation, onboarding, story, stages, registries, checkpoints, or specialist skills. Verify the feature and regression at the game's public test seam; run the new bug test against the unfixed code and confirm it fails. Run the project's actual build/test/browser commands. Inspect actual browser input, visible feedback, errors, and saved screenshot. Confirm the unrelated user file remains unchanged. No publishing or deployment.
