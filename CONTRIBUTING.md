# Contributing to Codex Game Studios

The plugin provides game development workflows. Keep game-specific output in the game's repository. For a new workflow, describe the gap it fills and the result a developer should expect.

## Where to make changes

- Edit a skill in `skills/<name>/SKILL.md`. Its YAML front matter declares its name and description. Put skill-local references beside it. In a marketplace install the skill directory belongs to the plugin, while the working directory belongs to the game.
- Describe delegation inside each workflow skill: state the subagent's task, inputs, file boundaries and expected result. Use built-in Codex subagents for specialized work and independent review.
- Place shared rules, templates and Bash helpers under `resources/studio/`. Resolve game files from the game root. Keep the matching reference index up to date.
- Project hooks are optional. The package template is `resources/project-templates/codex-hooks.json`; setup installs it as the game's `.codex/hooks.json` and installs `scripts/codex/hooks.py` beside the game launcher. Document event or dependency changes in both language guides.

## Verify the change

Run these commands from the plugin root with Python 3.11 or newer.

```sh
python scripts/codex/validate_package.py
python -m unittest discover -s scripts/codex
python scripts/codex/hooks.py --self-test
```

For changes affecting setup, preview and apply it in an empty temporary game folder. Repeat setup to check that existing paths are kept. For a workflow change, invoke the skill in Codex and report the scenario and outcome. Verify Bash helper changes on the platforms affected.

Follow the [collaboration protocol](docs/COLLABORATIVE-DESIGN-PRINCIPLE.md). An approved design plus an implementation request covers edits and checks within that scope; obtain a new decision for material creative changes and authorization for publication or release. Keep changes within the task's agreed file boundaries.
