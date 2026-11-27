# Using Game Studios in Codex

## Install from the marketplace

```powershell
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

1. Open your game folder as a Codex project and invoke `$game-studios-setup` to preview the project setup. Ask it to apply the setup to that folder when ready.
2. Open the game as a trusted local project and start a new chat to load its subagent roles. Invoke `$next-step` to see the project status, or use `$start` to configure the game.
3. After upgrading the plugin, invoke `$game-studios-setup` again to refresh the project runtime.

The plugin supplies the skills from the Codex cache. Setup copies the shared scripts, templates, and native roles into the game project. It keeps existing `AGENTS.md`, engine settings, and game files. Future setup runs update previously installed files whose content still matches the recorded version. If a managed path contains a different file, setup reports the path before making changes. Ask for `--with-hooks` if you want the project hooks, then review them in Codex.

## Use the repository as a project template

Open a clone of `codex-game-studios` as a project in Codex Desktop, or start Codex CLI in the repository root. Codex discovers `.agents/skills/` and custom roles in `.codex/agents/`. Use `$prototype`, `$start`, `$next-step`, or select a skill in the skill picker. Give the skill its options, files, or engine in the same message.

## How to run a workflow

| You want to | Start with |
| --- | --- |
| Explore an original game idea or make a browser prototype | `$brainstorm` or `$prototype` |
| Set up an engine or continue an existing game | `$start`, `$setup-engine`, or `$next-step` |
| Design gameplay, levels, art, UX, or a technical system | `$quick-design`, `$design-system`, `$art-bible`, `$team-level`, `$ux-design`, or `$create-architecture` |
| Plan a sprint or implement an approved story | `$create-epics`, `$create-stories`, `$sprint-plan`, or `$dev-story` |
| Verify a build or organize playtest evidence | `$qa-plan`, `$smoke-check`, `$playtest-report`, or `$test-evidence-review` |
| Coordinate concurrent roles or prepare a release | Pick the relevant `$team-*` skill or use `$release-checklist` |

Codex owns tool calls, permissions, and subagent availability. If Codex cannot run an independent role review, report which review is pending. A solo review can still report observations from the available evidence. Claude model tiers have no fixed mapping in this fork. The active Codex session chooses its models.

`$qa-plan` follows the studio's story-based workflow. Give it a story file, a feature with matching stories, or an existing sprint. On a fresh template, create the relevant story with `$create-stories` first.

## Project settings and helpers

Use Python 3.11 or newer for the Codex helper and build scripts. The upstream helper library uses Bash. Install Git for Windows with Git Bash on Windows. On macOS or Linux, use the system Bash. Game-specific workflows additionally require their engine and toolchain. Browser QA needs an available browser and a running game.

Run these commands from the repository root:

```sh
python scripts/codex/studio.py resolve-config --keys engine,review_mode,workflow
python scripts/codex/studio.py helper project-state.sh
```

Use `python3` on systems where that is the Python 3.11+ executable. The launcher chooses Bash without using the Windows WSL shim and forwards arguments directly. A skill names the helper and its arguments. For other upstream Bash examples, use Git Bash on Windows. If the session cannot run Bash, use the [configuration precedence and defaults](../.claude/docs/config-resolution.md) and read `project.yaml` and `project.local.yaml` directly for the settings the task needs. State which helper checks could not run. The engine table and template files are shared with the upstream workflows.

## Hooks and review

Use Codex's hook trust review before enabling the project hooks. `.codex/hooks.json` contains the native handlers. For the coverage of the original hooks, see [hook migration](codex-hooks.md). Codex reads the retained `.claude` material as references when a workflow asks for it. Use Codex sandbox and approval settings for enforcement. See [Codex hooks](https://learn.chatgpt.com/docs/hooks) and [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

## Updating the port

`python scripts/codex/build_port.py` regenerates the native skill and role definitions from the source snapshot. `python scripts/codex/build_port.py --check` compares them with a clean regeneration and checks counts, native TOML files, and hook JSON. The generation check is structural. Engine and live Codex behavior still need their respective workflow tests.

The upstream [MIT license](../LICENSE) applies to the original workflows and their adapted copies. The original assets, templates, [upstream framework tests](../studio-tests/README.md), and Claude Code guide remain available for provenance and future merges.
