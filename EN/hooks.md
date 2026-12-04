# Codex hooks

[Home](README.md) · [Русский](../RU/hooks.md)

The `.codex/hooks.json` file defines three project hooks. Request them through `$game-studios-setup --with-hooks`, review the planned files and approve setup. Open `/hooks` in Codex to review and trust the handlers you want to run. Repeat the trust review after changes to the hook definitions. Codex settings govern command execution and access. [Installation and setup](installation.md) · [Codex hooks documentation](https://learn.chatgpt.com/docs/hooks)

The handlers run locally. They require Git and Python. On Windows, `commandWindows` uses the repository root returned by Git and runs `python`. On other platforms, `command` invokes `python3`.

## Events

| Event | Handler behavior |
| --- | --- |
| `SessionStart` | Reports the Git branch, number of changed paths and presence of the project configuration. |
| `PreToolUse` | Checks supported shell commands before execution, including selected forced Git operations and recursive removals. |
| `PostToolUse` | Reminds the developer to review skill and role definitions changed through `apply_patch`. |

## Verification

Run the unit tests from the root of a project with the hooks installed:

```powershell
python scripts/codex/hooks.py --self-test
```

The tests cover Git status reads, selected destructive commands, pass-through of echoed text and repeated flags, patch path detection, and JSON handling for all three events. Package validation also checks that the Windows and Unix hook definitions point to the matching handlers.

In a disposable Git project, start a trusted Codex chat and check the branch summary. Run a read-only shell command and apply a test patch to a temporary skill to check event delivery. Record the platform and what the client reports.
