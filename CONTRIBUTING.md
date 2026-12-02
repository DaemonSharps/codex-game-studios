# Contributing to Codex Game Studios

The plugin provides game development workflows. Keep game-specific output in the game's repository. For a new workflow, describe the gap it fills and the result a developer should expect.

## Where to make changes

- Edit a skill in `.agents/skills/<name>/SKILL.md`. Its YAML front matter declares its name and description. Put skill-local references beside it. In a marketplace install the skill directory belongs to the plugin, while the working directory belongs to the game.
- Edit role instructions in `.codex/agents/<name>.toml`. Describe the role's domain, deliverables and collaboration protocol. Named roles run with the capabilities available in the Codex session.
- Place shared rules, templates and Bash helpers under `.codex/game-studios/`. Resolve game files from the game root. Keep the matching reference index up to date.
- Project hooks are optional. Their events are configured in `.codex/hooks.json` and handled by `scripts/codex/hooks.py`. Document event or dependency changes in both language guides.

## Verify the change

Run these commands from the plugin root with Python 3.11 or newer.

```sh
python scripts/codex/validate_package.py
python -m unittest discover -s scripts/codex
python scripts/codex/hooks.py --self-test
```

For changes affecting setup, preview and apply it in an empty temporary game folder. Repeat setup to check that existing paths are kept. For a workflow change, invoke the skill in Codex and report the scenario and outcome. Verify Bash helper changes on the platforms affected.

Respect the game's approval gates for drafts, implementation, commits and release. Keep changes within the task's agreed file boundaries.
