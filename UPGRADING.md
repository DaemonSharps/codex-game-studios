# Upgrade Codex Game Studios

Update the marketplace plugin in your Codex profile, then open each game that uses the studio and invoke `$game-studios-setup`. Review the preview before applying setup. Start a new Codex chat in the same game folder to reload roles.

Starting with 0.2.1, setup removes old copies of shared resources whose contents still match the installation manifest. It keeps modified copies and files it did not install. The launcher reads the shared resources from the installed plugin, so review any saved edits to those resources if you relied on them. If you customized your game's `AGENTS.md`, update any references to shared resources to use `python scripts/codex/studio.py path <resource>`.

Setup updates the Codex profile's `agents/codex-game-studios` link to the installed version before removing old copies of studio roles. Review any reported name conflicts with personal roles before applying. Edited and independent role files remain available as game-specific overrides.

Setup adds missing project files and updates managed files whose contents match the installation manifest. When a managed file that stays in the game has local changes, setup reports the conflict before writing. Existing game instructions and settings take precedence.

A clone used directly as a game template has its own Git history. Merge changes into that repository and review game-specific instructions and configuration there. [Installation guide](EN/installation.md) · [Инструкция на русском](RU/installation.md)
