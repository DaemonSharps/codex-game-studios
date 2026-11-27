# Codex hook port

The staged `.codex/hooks.json` registers three project-local handlers. Codex
requires a user to review and trust non-managed hooks before it runs them; use
`/hooks` to review or disable them. This trust step is the opt-in gate. The
handlers are local and offline: SessionStart reads Git status, while PreToolUse
checks a narrow set of destructive command patterns. They do not call upstream
Bash scripts, make network requests, or write project files.

For a Windows client, `commandWindows` invokes the same Python handler using
the repository root returned by Git. On other platforms, `command` uses
`python3`. Both commands expect Python and Git to be available locally.

## Implemented events

| Upstream source behavior | Codex behavior | Status and limits |
| --- | --- | --- |
| `SessionStart` → `session-start.sh` | `SessionStart` → `hooks.py session-start` | Partial. Reports branch, clean/changed path count, and whether `project.yaml` exists at the session `cwd` or Git root. It does not reproduce the upstream's schema checks, stage/review-mode resolution, session recovery, metrics, update notice, or project-wide health scan. It does not search arbitrary parent directories. |
| `PreToolUse` permissions deny rules for destructive shell commands | `PreToolUse` matcher `^Bash$` → `hooks.py pre-tool-use` | Partial. Denies recognizable forced Git push, hard reset, forced clean, `rm` recursive/force, `sudo`, `chmod 777`, and recursive PowerShell removal patterns when they appear in a Bash tool command. It splits simple shell command chains and ignores commands whose first token is `echo`, `printf`, `Write-Output`, or `Write-Host`. This is a narrow heuristic, not a shell parser or security boundary: compound commands, aliases, scripts, quoted wrappers, or direct tools outside `Bash` may not be recognized. |
| `PostToolUse` → `validate-skill-change.sh` | `PostToolUse` matcher `^apply_patch$` → `hooks.py post-tool-use` | Partial, advisory only. When the native patch payload names `.agents/skills/` or `.codex/agents/`, it reminds the model to review and validate the changed instructions. It does not run the upstream `/skill-test` framework or validate content. |

## Upstream hooks not ported

The following behaviors remain Claude-only or require a separate Codex-specific
implementation. No handler calls the corresponding upstream script.

| Upstream event and script | Status | Reason |
| --- | --- | --- |
| `SessionStart` → `detect-gaps.sh` | Not ported | Depends on project lifecycle/configuration interpretation not recreated here. |
| `PreToolUse` → `validate-commit.sh` | Not ported | Checks staged content and project-specific commit requirements; no parity implementation yet. |
| `PreToolUse` → `validate-push.sh` | Not ported | Its warning behavior covers protected branches, tags, merges, releases, and deploy commands; the narrow dangerous-command deny above is not equivalent. |
| `PreToolUse` → `validate-registry.sh`, `validate-write.sh` | Not ported | Claude Write/Edit inputs and Codex `apply_patch` inputs are different. No equivalent registry or path policy has been validated. |
| `PreToolUse` → `validate-read.sh` | Not ported | Claude Read requests do not have a one-to-one local Codex tool event; Codex hook coverage differs by tool path. |
| `PostToolUse` → `validate-assets.sh` | Not ported | Requires validated path extraction from Codex write/edit calls and parity checks for the underlying project rules. |
| `Notification` → `notify.sh` | No direct event mapping | Codex does not expose the same permission-prompt/idle-prompt notification event. |
| `PreCompact` → `pre-compact.sh` | Not ported | The upstream writes a feature-gated compaction log. No Codex version is included. |
| `Stop` → `session-stop.sh` | Not ported | Claude's Stop fires per response and archives active state. Codex `Stop` is a turn-end hook; `SessionEnd` has different lifecycle semantics and must not be substituted without redesign. |
| `SubagentStart` → `log-agent.sh` | Not ported | Audit format and identity fields differ; no Codex audit-log contract has been validated. |
| `SubagentStop` → `log-agent-stop.sh`, `validate-agent-artifact.sh` | Not ported | Artifact validation reads Claude transcript structure, which is not a stable Codex hook interface. |

The source `settings.json` also has Claude permission allow/deny rules. Only a
small subset of its dangerous-command deny patterns is represented by the
PreToolUse handler. The remaining permission rules are not silently translated
into Codex configuration.

## Verification

Run the offline fixture tests with:

```powershell
python scripts/codex/hooks.py --self-test
```

The tests cover SessionStart payload behavior, read-only operation, supported
dangerous-command cases, echoed-text and repeated-flag pass-through, PostToolUse
patch-path detection, and stdin/stdout fixtures for all three registered
events. They do not prove that a particular Codex release invokes these hooks
on every execution path.
