---
name: game-studios-setup
description: Initialize a game project with Codex Game Studios files and optional local hooks.
---

# Set up Codex Game Studios

Run this skill only when the user asks to initialize or update a game project.

1. Resolve the game root from the current repository or the path the user names.
2. Preview the project files:

   ```text
   python "<studio-package>/scripts/codex/setup_project.py" --project "<game-root>"
   ```

3. Show the planned files and conflicts. Apply the plan only after the user approves it:

   ```text
   python "<studio-package>/scripts/codex/setup_project.py" --project "<game-root>" --apply
   ```

4. Offer project-local hooks only when useful. Add `--with-hooks` to preview or apply only after the user chooses them.

Setup writes project configuration and editable starter documents. It does not install role files or copy the shared Studio resource library into the game. Engine checks and browser checks create only their required versioned files under `.game-studios/` when first used. Keep those files in Git. Project-local Codex configuration and optional hooks live under `.codex/`.

Project setup is optional before `$start`, `$prototype`, or `$next-step`; those skills can use the installed package directly.
