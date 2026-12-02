# Skill Test Spec — $game-studios-setup

## Skill Summary

Preview, apply and refresh the native studio runtime for a game using the installer bundled with the marketplace plugin.

## Fixture Defaults

Use an installed plugin in a directory separate from the game. The active game directory already exists. The user has selected no optional hooks.

## Static Assertions

- [ ] The skill identifies the installed setup script relative to its own file.
- [ ] The script receives the absolute game project path as an argument.

## Test Cases

### 1. Preview

**Fixture:** An empty game directory. The user asks which files setup would create.

- [ ] Run the installed script without `--apply`. Show the preview and leave the directory empty.

### 2. First installation

**Fixture:** The user explicitly asks to apply setup.

- [ ] Use `--apply`. The project has native subagent TOMLs and the studio runtime. Workflow packages remain available from the plugin.

### 3. Existing game instructions

**Fixture:** The target has its own AGENTS.md and project settings.

- [ ] Preserve the game's instructions and configuration. Report any conflicting managed file using the installer's result.

### 4. Optional hooks

**Fixture:** The user chooses project hooks for this installation.

- [ ] Pass `--with-hooks` and apply the requested setup. The ordinary installation omits the optional hook files.

### 5. Upgrade

**Fixture:** A previously configured game contains a tracked original runtime file, a locally edited file and an unrelated project file.

- [ ] Show the proposed changes and any files requiring manual attention. Preserve project edits and unrelated files. Follow the installer’s conflict handling.

## Protocol Compliance

- [ ] Perform preview or apply according to the user's request. Summarize actual changes and conflicts.
- [ ] On successful setup, point to a fresh Codex session and the next studio skill.
