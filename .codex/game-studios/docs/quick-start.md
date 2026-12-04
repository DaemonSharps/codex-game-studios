# Start a game project in Codex

Install the marketplace plugin once per Codex profile.

```sh
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

1. Open the game repository in Codex. Begin directly with `$prototype` to build
   a browser prototype from an idea, `$start` for guided onboarding, or
   `$next-step` for the next task in an existing game. None requires running
   `$game-studios-setup` first.
2. Use `$game-studios-setup` when the game needs its starter templates or
   selected project-scoped roles. Review its preview and approve the files to
   create. Include `--with-hooks` only when you want the optional
   [project hooks](hooks-reference.md). Start a new chat after installing role
   TOMLs if Codex does not yet list those roles.

Inside a configured game, `project.yaml` holds shared settings and
`project.local.yaml` can hold developer overrides. `$project-settings` shows
the resolved values. The plugin supplies the [studio skills](skills-reference.md).
Selected game-specific roles live in `.codex/agents/`; installing them there
does not change profile-wide roles. Shared skills, references and helpers come
from the installed plugin package. [Setup requirements](setup-requirements.md)
