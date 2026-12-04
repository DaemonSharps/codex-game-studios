# Start a game project in Codex

Install the marketplace plugin once per Codex profile:

```sh
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

Open the game repository in Codex. Start with `$prototype` for a browser game
idea, `$start` for onboarding, or `$next-step` for a project already underway.
Use `$game-studios-setup` when the game needs starter files. Review its preview
before creating files. Add project hooks only when you want the optional
[project hooks](hooks-reference.md).

`project.yaml` holds shared game project-settings; `project.local.yaml` can hold local
overrides. `$project-settings` shows the resolved values. Shared skills,
references and helpers come from the installed plugin package. Game-owned files
created under `.game-studios/` belong in Git. [Setup requirements](setup-requirements.md)
