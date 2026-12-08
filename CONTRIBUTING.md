# Contributing to Codex Game Studios

The package contains exactly four game-facing skills and supports Web, Godot, Unity, and Unreal. Keep instructions centered on the user's requested game result and use the smallest package surface that supports it.

## Where changes belong

- Edit a skill in `skills/<name>/SKILL.md`; validate its links and frontmatter.
- Keep engine-specific game workflows and fixtures under `resources/studio/engines/<engine>/`.
- Keep only helpers with a live consumer and behavior checks. Do not add project hooks or a general lifecycle/configuration layer.
- Keep game work in the user's game repository, not the plugin package.

## Verify package changes

Run from the package root:

```sh
python scripts/codex/validate_package.py
python -m unittest scripts.codex.test_validate_package
```

For Web starter changes, run the helper behavior test and the fixture's build, unit/browser tests, and observed input scenario when the environment permits. Distinguish source-skill/manual review from installed-plugin invocation. Native editor/build checks must be reported as NOT ASSESSED when the editor or required tools are unavailable.

Follow [the collaboration principles](docs/COLLABORATIVE-DESIGN-PRINCIPLE.md). An approved design plus an implementation request authorizes implementation and relevant checks; publishing or releasing still requires a separate request.
