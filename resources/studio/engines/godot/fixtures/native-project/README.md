# Godot workflow fixture

This tiny `project.godot` tree checks that a skill recognizes a Godot project from its native marker, and does not mistake `config/features` for the installed engine version.

The fixture's project instructions list these commands (they are examples, not run evidence):

```text
Run: godot --path .
Smoke: godot --headless --path . --quit-after 5
```

`tool-inventory.fixture.md` is synthetic skill-review input. It includes a marked fake CLI version output and test-runner absence so a skill can demonstrate how it extracts facts without claiming that the fixture ran. It is not an engine test log.

This fixture contains no Godot binary. When the real environment has no executable, report “Godot CLI/editor executable unavailable; engine checks and observed gameplay NOT ASSESSED.” Continue any source-only work that can be done safely.
