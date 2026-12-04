# $setup-engine — Sections 8 and 8.5: Verify and Read Back

> Part of `$setup-engine`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## 8. Verify the AGENTS.md Engine Link

**This reference was already written in Section 4 — do not edit it again and do not
ask again.** Section 4 sets it as part of the same AGENTS.md write, anchored to
the `ENGINE-REFERENCE` marker. This step only confirms the result.

Read `AGENTS.md` and confirm the line under the marker reads:

```markdown
Use $setup-engine reference <engine> VERSION.md for engine-specific guidance.
```

with `<engine>` the engine just configured. If there is no such line, or it still
points at a different engine, Section 4 did not complete — go back and finish it rather than patching
the line here.

> **Why this is a check and not a second write.** Repeating the edit here with
> its own approval prompt would ask the user twice for one change, and the second
> ask would be for work already done. Locate the line by its marker, never by the
> `## Engine Version Reference` heading — the marker exists precisely so the line
> can still be found when the heading moves or is reworded.

---

## 8.5 Read Back What You Just Wrote

Section 5.5.1's rendering/physics table warns against the two mistakes most
often made here, and it is still easy to make **both** of them, writing
`Forward+` and `Jolt` for a 2D browser game. Include Section 3's observed binary version in the summary, then verify the project files:

```bash
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper project-coherence.sh --plugin-root "$STUDIO_SKILLS/../.."
```

It compares `project.yaml` against the effective VERSION.md resolved from the plugin and project,
against `project.godot`, and against the engine binary actually on PATH, and it
checks that the files `commands.build` and `commands.test` name exist.

**Report every `[DIFFERS]` line to the user and resolve it before finishing.**
If the packaged reference targets another version, check the project pin against the installed engine and official guidance before proposing any override.

One is expected on a new Godot project: `commands.test` names the gdUnit4
runner under `addons/gdUnit4/`, which `$test-setup` installs later. Report that
line as expected, name `$test-setup` as the step that clears it, and never edit
`commands.test` to make it go away. Every other `[DIFFERS]` line is resolved here.

**`[NOT CHECKED]` is not a pass.** Each such line names why a comparison could
not be made -- an absent binary, a missing `project.godot`. Say which ones
applied. A comparison that could not run has not established agreement.

The script emits observations and never a verdict, per the convention in
AGENTS.md. The judgement is yours and the user's.

---
