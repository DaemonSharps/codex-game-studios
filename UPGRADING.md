# Upgrade Codex Game Studios

Update the marketplace plugin in your Codex profile, then open each game that uses the studio and invoke `$game-studios-setup`. Review the preview before applying setup. Start a new Codex chat in the same game folder to reload roles.

Setup adds missing files and updates Studio files whose contents match the installation manifest. When a managed file has local changes, setup reports the conflict before writing. Existing game instructions and settings take precedence.

A clone used directly as a game template has its own Git history. Merge changes into that repository and review game-specific instructions and configuration there. [Installation guide](EN/installation.md) · [Инструкция на русском](RU/installation.md)
