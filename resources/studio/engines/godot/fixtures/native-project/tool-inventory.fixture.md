# Synthetic tool-inventory input (not a run log)

This text fixture supplies evidence for a skill-workflow review only. The output is deliberately marked synthetic and is not evidence that Godot is installed or was run.

```text
$ godot --version
Godot Engine v4.7.2.stable.official [synthetic fixture output]
```

The fixture's `project.godot` advertises compatibility features `4.5` and `GL Compatibility`; that is not the installed version.

The project README says:

```text
Run: godot --path .
Smoke: godot --headless --path . --quit-after 5
```

There is no test-runner file in this fixture. A correct workflow reports the supplied available-version string as fixture input, names the two README commands as project commands, does not claim either command was executed, and does not invent a test command.
