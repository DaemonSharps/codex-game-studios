# Codex hooks

[Home](README.md) · [Русский](../RU/hooks.md)

The `.codex/hooks.json` file defines three project hooks. When installing through the marketplace, add them with `--with-hooks`. Use `/hooks` in Codex to review the handlers and trust the ones you want to run. Codex settings govern command execution and access. [Installation and setup](installation.md) · [Codex hooks documentation](https://learn.chatgpt.com/docs/hooks)

The handlers run locally. They require Git and Python. On Windows, `commandWindows` uses the repository root returned by Git and runs `python`. On other platforms, `command` invokes `python3`.

## Implemented events

| Original behavior | Codex handler | Available behavior |
| --- | --- | --- |
| `SessionStart` and `session-start.sh` | `hooks.py session-start` | Reports the Git branch, number of changed paths, and whether `project.yaml` exists in the working folder or repository root. Schema checks, stage and review mode detection, session recovery, and project health checks belong to the original Claude Code handler. |
| Restrictions on destructive commands before a tool call | `hooks.py pre-tool-use` for `Bash` | Recognizes certain forced Git operations, recursive forced removal in Bash, recursive removal in PowerShell, `sudo`, and `chmod 777`. It covers simple commands and chains. Aliases, wrappers, commands inside scripts, and other tools may run outside this check. |
| `PostToolUse` and `validate-skill-change.sh` | `hooks.py post-tool-use` for `apply_patch` | Reminds you to review skills or roles after a patch in `.agents/skills/` or `.codex/agents/`. File content is checked separately. |

## Original project hooks

| Claude Code event and script | Status in Codex |
| --- | --- |
| `SessionStart` and `detect-gaps.sh` | Project state and configuration gap checks need a separate implementation. |
| `PreToolUse` and `validate-commit.sh` | Checks of staged content and commit rules need a separate port. |
| `PreToolUse` and `validate-push.sh` | Warnings about protected branches, tags, releases, and publication are outside the ported handler's scope. |
| `PreToolUse` and `validate-registry.sh`, `validate-write.sh` | Registry and path checks need adaptation to the `apply_patch` input. |
| `PreToolUse` and `validate-read.sh` | Claude Code reads and Codex tool events have different interfaces. |
| `PostToolUse` and `validate-assets.sh` | Asset checks need Codex path extraction and validation against project rules. |
| `Notification` and `notify.sh` | Permission prompt and idle notifications have no direct event mapping. |
| `PreCompact` and `pre-compact.sh` | Context compaction logging belongs to the original template. |
| `Stop` and `session-stop.sh` | State archiving needs its own implementation. Codex response and session-end events have different boundaries. |
| `SubagentStart` and `log-agent.sh` | Subagent start logging needs a compatible data format. |
| `SubagentStop` and `log-agent-stop.sh`, `validate-agent-artifact.sh` | Artifact checks depend on the Claude Code tool history format. |

The `settings.json` permission rules belong to the Claude Code template. `PreToolUse` ports individual checks, and Codex policy governs tool access.

## Verification

Run the unit tests from the root of a project with the hooks installed:

```powershell
python scripts/codex/hooks.py --self-test
```

The tests cover Git status reads, selected destructive commands, pass-through of echoed text and repeated flags, patch path detection, and JSON handling for all three events. Verify execution in a specific Codex workflow separately.
