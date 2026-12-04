# Docs Directory

When authoring or editing files in this directory, follow these standards.

## Architecture Decision Records (`docs/architecture/`)

Locate the ADR template with `path docs/templates/architecture-decision-record.md` using the active package launcher and the game root.

**Required sections:** Title, Status, Context, Decision, Consequences,
ADR Dependencies, Engine Compatibility, GDD Requirements Addressed

**Status lifecycle:** `Proposed` → `Accepted` → `Superseded`
- Never skip `Accepted` — stories referencing a `Proposed` ADR are auto-blocked
- Use `$architecture-decision` to create ADRs through the guided flow

**TR Registry:** `docs/architecture/tr-registry.yaml`
- Stable requirement IDs (e.g. `TR-movement-001`) that link GDD requirements to stories
- Never renumber existing IDs — only append new ones
- Updated by `$architecture-review` Phase 8

**Control Manifest:** `docs/architecture/control-manifest.md`
- Flat programmer rules sheet: Required / Forbidden / Guardrails per layer
- Date-stamped `Manifest Version:` in header
- Stories embed this version; `$complete-story` checks for staleness

**Validation:** Run `$architecture-review` after completing a set of ADRs.

## Engine reference

Take the engine from `engine.name` in `project.yaml` and use its lowercase name
(`godot`, `unity`, `unreal` or `web`). Request `$setup-engine reference <engine> VERSION.md` to read the effective version page, then check it against the engine
installed in the game. Project-specific pages belong under
`.game-studios/engine-reference/<engine>/`. Each missing page is supplied by
`resources/engine-reference/<engine>/` in the installed plugin.
