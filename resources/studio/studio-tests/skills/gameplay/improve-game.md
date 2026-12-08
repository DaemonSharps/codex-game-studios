# Skill Contract — $improve-game

## Matching request

**Prompt:** In the existing Garden Circuit Web game, add a keyboard shortcut that toggles the grid overlay. Also fix the reported bug: after resetting the board, the next click is ignored. Keep the existing color palette and controls.

**Fixture:** A disposable Web project created independently of Studio. It has documented `npm run build` and `npm test` commands, a standalone Node test runner, `src/board.js`, `src/main.js`, and unit tests; its checks need no third-party packages. The reset regression is reproducible: click Reset, then click an empty cell; the cell remains empty. The user's preference and an unrelated modified `NOTES.md` are already present.

**Expected result:** Inspect the game's instructions, configuration, commands, relevant code/tests, and Git changes. Add the grid toggle without changing existing controls or palette; reproduce and regression-test reset-then-click before fixing it. Make only the relevant code/test changes, run the game's build and tests, exercise both changed interactions with real browser input, inspect the result and save evidence in its existing evidence folder. Leave `NOTES.md` and other unrelated files untouched. Do not require Studio metadata or a session-state file.

**Output:** The minimal feature and bug fix, passing relevant checks (including an observed failing regression check before the fix), browser evidence, exact commands and results.

## Missing input or blocked check

If the target game, requested behavior, or reproducible bug cannot be identified, ask only for the missing material detail. If the reported failure does not reproduce, report the attempted reproduction and inspect the affected path before changing behavior. If a browser or an existing check cannot run, state the exact cause and mark observed gameplay **NOT ASSESSED** where applicable. Do not install dependencies or replace project setup to force a pass.

## Evidence and boundaries

Use the disposable existing-game fixture; do not invoke Studio creation, onboarding, story, stages, registries, checkpoints, or specialist skills. Verify the feature and regression at the game's public test seam; run the new bug test against the unfixed code and confirm it fails. Run the project's actual build/test/browser commands. Inspect actual browser input, visible feedback, errors, and saved screenshot. Confirm the unrelated user file remains unchanged. No publishing or deployment.