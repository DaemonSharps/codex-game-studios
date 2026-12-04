---
name: game-studios-setup
description: Initialize a game project and install selected Game Studios subagent roles after marketplace installation.
---

# Set up Codex Game Studios in a game project

Use the active game repository root, or the existing folder the user explicitly names. Resolve the installed plugin package from this skill's path: the plugin root is three directories above the folder containing this `SKILL.md`. Use Python 3.11 or newer.

First preview the project-specific starter files:

```text
python "<plugin root>/scripts/codex/setup_project.py" --project "<absolute game project path>"
```

The preview creates nothing. After the user approves the listed files, repeat with `--apply`. Add `--with-hooks` only when the user chooses the optional project hooks. Setup creates missing project configuration, editable templates and session-state placeholders; it does not install shared runtime files or role definitions.

List the packaged Studio roles, then ask which should be available to this game:

```text
python "<plugin root>/scripts/codex/project_roles.py" list
```

Preview only the selected names:

```text
python "<plugin root>/scripts/codex/project_roles.py" install --project "<absolute game project path>" --roles qa-lead,game-designer
```

Show the create/keep/conflict plan. After approval, repeat the same command with `--apply`; it creates missing project-local role TOMLs and preserves identical existing ones. A conflicting project role stops the apply without overwriting it. Do not link or copy the whole role directory into the Codex profile.

Project initialization is optional before `$start`, `$prototype` or
`$next-step`; those skills use the installed package directly. After installing
new project role TOMLs, start a new chat only if Codex does not yet list the
selected roles.
