# Upgrade Codex Game Studios

Update the marketplace plugin in your Codex profile, then open each game that uses the studio and invoke `$game-studios-setup`. Review the preview before applying setup. Start a new Codex chat in the same game folder to reload roles.

For a game previously configured with version 0.1.0, setup uses its recorded installation state to identify files it can retire. Review any retained files the installer reports. Compare local edits with the new instructions, templates or helpers and carry over changes you need. Preserve files whose ownership is unclear.

### Engine reference pages

Earlier setups copied the full collection into `docs/engine-reference/`. Run the
new setup preview against the game and inspect the proposed changes. On apply,
setup retires recognized stock pages and carries recognized local edits to
`.game-studios/engine-reference/<engine>/` under their original relative names.
If a destination conflicts or a file's ownership is unclear, inspect the reported
paths and reconcile the versions you want to keep. Preserve user-authored files
while resolving conflicts.

For example, after upgrading a Godot game, run `$setup-engine reference godot VERSION.md` and `$setup-engine reference godot modules/input.md`. Each request
resolves its own page. A project version pin can therefore coexist with the latest
input reference supplied by the installed plugin.

If the game's own `AGENTS.md` still links to the old reference directory, update
the instruction immediately below `<!-- ENGINE-REFERENCE -->` to use the skill
lookup for its configured engine. For a web game the line reads:

```text
Use $setup-engine reference web VERSION.md for engine-specific guidance.
```

A clone used directly as a game template has its own Git history. Merge changes into that repository and review game-specific instructions and configuration there. [Installation guide](EN/installation.md) · [Инструкция на русском](RU/installation.md)
