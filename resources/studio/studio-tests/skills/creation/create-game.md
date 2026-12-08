# Skill Contract — $create-game

## Matching request

**Prompt:** Create a browser game about a lighthouse keeper redirecting shadows to guide ships.

**Expected result:** Create a fresh Web project, implement a small playable version directly from the prompt, run its build and relevant checks, then demonstrate real browser input and save a screenshot.

**Output:** Web project files, `project.yaml`, launch instructions, test results, and `evidence/initial-play.png`.

## Existing files and failures

On a generated-path collision or partial write failure, preserve all pre-existing files, leave no newly created project files, and report exact paths. Do not claim a complete project. Existing projects are not overwritten.

## Missing input or blocked check

Ask only for a material choice that changes the game. If dependencies or a browser cannot be used, report the exact reason; gameplay is **NOT ASSESSED** unless actual game input was observed.

## Evidence and boundaries

Run in a disposable game fixture. Do not publish, deploy, install non-Web editors, or require another Studio skill. Distinguish scaffold/helper behavior tests, game automated tests, and observed browser play. Cite actual commands and screenshot evidence.
