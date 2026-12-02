---
name: game-studios-setup
description: Set up or refresh a game project and register Game Studios subagent roles in the Codex profile after marketplace installation.
---

# Set up Codex Game Studios in a game project

Use the active game repository root, or the existing folder the user explicitly names. Find `scripts/codex/setup_project.py` relative to **this skill's installed path**. Starting from the folder containing this `SKILL.md`, go up three directories to the plugin package root. Run that installed script with Python 3.11 or newer:

```text
python "<absolute path to the installed script>" --project "<absolute game project path>"
```

The default run previews project additions, updates, and removals, along with role registration in the Codex profile. Present the preview, including conflicts. Use `--apply` when the user approves the setup. Add `--with-hooks` only when the user chooses project hooks. If the script reports a conflict, show it and wait until the user resolves it. Run setup again after upgrading the plugin.

Setup writes the project launcher, game configuration, and editable templates. It links the Codex profile to the packaged role directory once for all games using that profile. Shared skills, roles, documentation, and helpers are read from the installed plugin. Upgrade setup removes unchanged project copies from earlier installations and preserves edited or game-local files. Reload the project or start a new chat after applying setup, then invoke `$next-step` or `$start` in the game project.
