---
name: game-studios-setup
description: Set up or refresh Codex Game Studios support files and subagent roles in the active game project after marketplace installation.
---

# Set up Codex Game Studios in a game project

Use the active game repository root, or the existing folder the user explicitly names. Find `scripts/codex/setup_project.py` relative to **this skill's installed path**. Starting from the folder containing this `SKILL.md`, go up three directories to the plugin package root. Run that installed script with Python 3.11 or newer:

```text
python "<absolute path to the installed script>" --project "<absolute game project path>"
```

The default run previews additions, updates, and removals, and lists conflicts. Use `--apply` if the user explicitly requested setup, otherwise present the preview. Add `--with-hooks` only when the user chooses project hooks. If the script reports a conflict, show the file and keep the project's version in place until the user resolves it. Run setup again after upgrading the plugin.

Setup writes the project launcher, game configuration and templates that the game edits, and native subagent roles. Shared skills, documentation, and helpers are read from the installed plugin. Upgrade setup removes unchanged copies of shared resources from earlier installations. Existing project instructions, configuration, and edited copies are preserved. Reload the project or start a new chat after applying setup, then invoke `$next-step` or `$start` in the game project.
