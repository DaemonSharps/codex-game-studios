# Setup requirements

Use a Codex installation with marketplace plugins and access to a local game
folder. Install the plugin with the Codex CLI. Open the game repository as a
trusted project in Codex to run `$game-studios-setup`.

| Tool | Purpose |
| --- | --- |
| Python 3.11 or later | Runs the setup script, studio launcher and optional hook handlers. |
| Bash | Runs studio helpers. Git for Windows includes Git Bash. |
| Git | Supplies repository status to workflows and optional hooks. |

From the project's shell, check `python --version` (or `python3 --version`),
`bash --version` and `git --version`. The selected engine and its build or test
tools depend on the game. `$setup-engine` records those project choices.

See the [quick start](quick-start.md) for installation and first use.
