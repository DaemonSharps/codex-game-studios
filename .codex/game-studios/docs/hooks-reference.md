# Project hooks

`$game-studios-setup` can install the hooks declared in `.codex/hooks.json` when
you request `--with-hooks`. Review the handlers in Codex and trust the ones you
want enabled. Run the following check in the game repository after installation.

```sh
python scripts/codex/hooks.py --self-test
```

| Event | Handler behavior |
| --- | --- |
| `SessionStart` | Reads local Git status and reports whether the project configuration exists. |
| `PreToolUse` | Checks supported shell commands for selected destructive operations. |
| `PostToolUse` | Reports patches to skill definitions and role files that warrant review. |

The handlers depend on Git and Python. The self-test exercises their input and
output with fixtures. To verify that Codex dispatches the events, check the
trusted hooks in the game project and start a fresh session there.
