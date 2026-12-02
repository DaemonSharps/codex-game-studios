---
name: game-studios-setup
description: Initialize a game project and register Game Studios subagent roles in the Codex profile after marketplace installation.
---

# Set up Codex Game Studios in a game project

Use the active game repository root, or the existing folder the user explicitly names. Find `scripts/codex/setup_project.py` relative to **this skill's installed path**. Starting from the folder containing this `SKILL.md`, go up three directories to the plugin package root. Run that installed script with Python 3.11 or newer:

```text
python "<absolute path to the installed script>" --project "<absolute game project path>"
```

The default run previews new project files and the profile role link. Use `--apply` when the user approves setup. Add `--with-hooks` when the user chooses project hooks.

Setup creates missing project files, including the launcher, configuration, and editable templates. It links the Codex profile to the packaged role directory once for all games using that profile. Existing files and the existing profile role path are kept. Shared skills, roles, documentation, and helpers are read from the installed plugin. Start a new chat after applying setup, then invoke `$next-step` or `$start`.
