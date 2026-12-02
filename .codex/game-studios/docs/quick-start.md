# Start a game project in Codex

Install the marketplace plugin once per Codex profile.

```sh
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

1. Open the game repository in Codex. Invoke `$game-studios-setup`, review the
   changes and ask Codex to apply them. Include `--with-hooks` when you want the
   optional [project hooks](hooks-reference.md).
2. Start a new chat in the same project so Codex can load the installed roles.
3. Run `$prototype` to build a browser prototype from an idea, `$start` for
   guided onboarding or `$next-step` for the next task in an existing game.

Inside a configured game, `project.yaml` holds shared settings and
`project.local.yaml` can hold developer overrides. `$project-settings` shows
the resolved values. The plugin supplies the [studio skills](skills-reference.md).
Project-local roles live in `.codex/agents/` and studio references and helpers
in `.codex/game-studios/`.

Run `$game-studios-setup` again after updating the plugin to refresh files in
each game. [Setup requirements](setup-requirements.md)
