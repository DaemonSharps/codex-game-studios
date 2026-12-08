# Codex Game Studios

This repository packages four independent game skills: `design-game`, `create-game`, `improve-game`, and `playtest`. Preserve support for Web, Godot, Unity, and Unreal.

- Keep user-facing skill instructions concise and focused on their result. Do not add a Studio lifecycle, aliases, migration, project hooks, or another configuration framework.
- Keep game files in the user's game root. Inspect local instructions and current changes before editing; preserve unrelated work and verify the requested behavior.
- Engine workflow guidance lives under `resources/studio/engines/<engine>/`. Do not claim a native build or gameplay without running it.
- Before changing package composition or metadata, read issue/spec context and update related links and validator expectations.
- For package changes, run `python scripts/codex/validate_package.py` and relevant behavior tests. Report static checks, automated tests, installed-skill invocation, and observed gameplay separately.
- No publish, deployment, or release occurs without an explicit request.
