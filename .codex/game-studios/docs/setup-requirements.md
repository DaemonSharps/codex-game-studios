# Setup requirements

Install the marketplace plugin with the Codex CLI and open the game repository
in Codex. `$start`, `$prototype` and `$next-step` can be used without first
running `$game-studios-setup`. Use that skill when the project needs starter
templates, selected project-scoped roles or optional hooks; review its preview
before applying files.

| Tool | Purpose |
| --- | --- |
| Python 3.11 or later | Runs the package launcher, setup script and optional hook handlers. |
| Bash | Runs studio helpers. Git for Windows includes Git Bash. |
| Git | Supplies repository status to workflows and optional hooks. |

From the project's shell, check `python --version` (or `python3 --version`),
`bash --version` and `git --version`. The selected engine and its build or test
tools depend on the game. `$setup-engine` records those project choices.

See the [quick start](quick-start.md) for installation and first use.
