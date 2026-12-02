# Skill Test Spec — $game-studios-setup

## Skill Summary

Preview and initialize a game using the installer bundled with the marketplace plugin.

## Fixture Defaults

Use a plugin installed in a separate Codex profile and an existing game directory. The user has selected no optional hooks.

## Static Assertions

- [ ] The skill identifies the installed setup script relative to its own file.
- [ ] The script receives the absolute game project path as an argument.

## Test Cases

### 1. Preview

**Fixture:** An empty game directory. The user asks which files setup would create.

- [ ] Run the installed script without `--apply`. Show the planned profile link and leave the game and profile untouched.

### 2. First installation

**Fixture:** The user explicitly asks to apply setup.

- [ ] Use `--apply`. The Codex profile links to the cached role directory and its roles are available in a new session. The project receives the launcher and game files.

### 3. Existing game instructions

**Fixture:** The target has its own AGENTS.md and project settings.

- [ ] Preserve the game's instructions and configuration. Create the missing setup files.

### 4. Optional hooks

**Fixture:** The user chooses project hooks for this installation.

- [ ] Pass `--with-hooks` and apply the requested setup. The ordinary installation omits the optional hook files.

### 5. Repeat setup

**Fixture:** Setup has already been applied to the game and profile.

- [ ] Report zero new project files. Leave the existing files and role link as they are.

## Protocol Compliance

- [ ] Perform preview or apply according to the user's request. Summarize new files and role registration.
- [ ] On successful setup, point to a fresh Codex session and the next studio skill.
