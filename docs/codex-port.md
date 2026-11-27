# Using Game Studios in Codex

## Установка из маркетплейса

Для установки нужен Codex CLI. Для настройки игры и запуска скриптов нужны Python 3.11+ и Bash. На Windows Bash входит в Git for Windows.

1. Добавить маркетплейс и установить плагин в терминале. Команды выполняются один раз для профиля Codex.

   ```powershell
   codex plugin marketplace add DaemonSharps/codex-game-studios
   codex plugin add codex-game-studios@codex-game-studios
   ```

2. Открыть **корневую папку игры** в Codex как доверенный локальный проект. В новом чате вызвать `$game-studios-setup`. Скилл покажет, какие файлы добавит или обновит. Для записи файлов достаточно попросить применить настройку к этой игре.
3. Открыть ещё один чат в той же папке и вызвать `$next-step`. Если нужна первичная настройка движка, использовать `$start`.

Настройка добавляет скрипты, шаблоны и роли субагентов в папку игры и сохраняет существующие `AGENTS.md` и `project.yaml`. Если настройки сталкиваются с изменённым скриптом или шаблоном, скилл покажет путь к нему и остановится до записи. Хуки добавляются отдельно опцией `--with-hooks`.

Codex хранит плагин в своём кэше. После установки и проверки игры отдельный клон `codex-game-studios` можно удалить. После обновления плагина нужно повторить `$game-studios-setup` в каждой игре, где используются его скрипты и роли.

## Install from the marketplace

Installation requires Codex CLI. Project setup and helper scripts require Python 3.11 or newer and Bash. On Windows, Bash comes with Git for Windows.

1. Add the marketplace and install the plugin from a terminal. Run these commands once per Codex profile.

   ```powershell
   codex plugin marketplace add DaemonSharps/codex-game-studios
   codex plugin add codex-game-studios@codex-game-studios
   ```

2. Open your **game's root folder** as a trusted local project in Codex. Start a new chat and invoke `$game-studios-setup` to preview the files it will add or update. Ask it to apply the setup to that game when ready.
3. Start another chat in the same folder and invoke `$next-step`. Use `$start` if you still need to configure the engine.

Setup installs the scripts, templates, and subagent roles in the game folder and preserves existing `AGENTS.md` and `project.yaml` files. If a path conflicts with your own file, setup reports it before writing. Add `--with-hooks` if you want the optional project hooks, then review them in Codex.

Codex keeps the plugin in its cache. After installing it and checking your game project, you can remove the separate `codex-game-studios` checkout. After a plugin update, run `$game-studios-setup` again in each game project that uses its scripts and roles.

## Use the repository as a project template

Open a clone of `codex-game-studios` as a project in Codex Desktop, or start Codex CLI in the repository root. Codex discovers `.agents/skills/` and custom roles in `.codex/agents/`. Use `$prototype`, `$start`, `$next-step`, or select a skill in the skill picker. Give the skill its options, files, or engine in the same message.

```text
$prototype a puzzle game where shadows reveal paths the player can walk
```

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
