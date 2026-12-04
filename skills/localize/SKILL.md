---
name: localize
description: "Localization pipeline — find hardcoded strings, extract string tables, cultural review, VO, RTL, enforce string freeze."
---

## Codex invocation and environment

Use the [Studio package context](../../resources/package-context.md) for shared resources and commands.

Invoke this workflow as `$localize`. Treat any text following the skill name as its arguments (expected form: `[scan|extract|validate|status|brief|cultural-review|vo-pipeline|rtl-check|freeze|qa]`).
Ask when a workflow decision needs user input. Delegate independent work to Codex built-in subagents with a concrete task, relevant inputs and file boundaries. Report reviews that could not run.

Resolve `automation` with `studio.py resolve-config --keys automation`; pass keys as data. If unavailable, read `project.local.yaml` then `project.yaml`.
# Localization Pipeline

Localization is not just translation — it is the full process of making a game
feel native in every language and region. Poor localization breaks immersion,
confuses players, and blocks platform certification. This skill covers the
complete pipeline from string extraction through cultural review, VO recording,
RTL layout testing, and localization QA sign-off.

**Modes:**
- `scan` — Find hardcoded strings and localization anti-patterns (read-only)
- `extract` — Extract strings and generate translation-ready tables
- `validate` — Check translations for completeness, placeholders, and length
- `status` — Coverage matrix across all locales
- `brief` — Generate translator context briefing document for an external team
- `cultural-review` — Flag culturally sensitive content, symbols, colours, idioms
- `vo-pipeline` — Manage voice-over localization: scripts, recording specs, integration
- `rtl-check` — Validate RTL language layout, mirroring, and font support
- `freeze` — Enforce string freeze; lock source strings before translation begins
- `qa` — Run the full localization QA cycle before release

If no subcommand is provided, output usage and stop. Verdict: **FAIL** — missing required subcommand.

---

Apply the workflow and interaction rules in `<studio-package>/resources/studio/docs/automation-modes.md`.

## Workflow routing

Choose the mode from the user's request. Read only the matching reference before
working; each file contains that mode's inputs, checks and output format.

| Mode | Read |
| --- | --- |
| `scan` | `references/scan.md` |
| `extract` | `references/extract.md` |
| `validate` | `references/validate.md` |
| `status` | `references/status.md` |
| `brief` | `references/brief.md` |
| `cultural-review` | `references/cultural-review.md` |
| `vo-pipeline` | `references/vo-pipeline.md` |
| `rtl-check` | `references/rtl-check.md` |
| `freeze` | `references/freeze.md` |
| `qa` | `references/qa.md` |

If no subcommand is provided, show the mode list and stop with `FAIL — missing required subcommand`.

## Phase 3: Rules and Next Steps

### Rules
- English (en) is always the source locale
- Every string table entry must include a `context` field with translator notes, character limits, and placeholder meaning
- Never modify translation files directly — generate diffs for review
- Character limits must be defined per-UI-element and enforced in validate mode
- String freeze must be called before sending strings to translators — never translate a moving target
- RTL support must be designed in from the start — retrofitting RTL layout is expensive
- Cultural review is required for any locale where the game will be sold commercially
- VO scripts must include director notes — raw dialogue lines produce flat recordings

### Recommended Workflow

```
$localize scan            → find hardcoded strings
$localize extract         → build string table
$localize freeze          → lock source before sending to translators
$localize brief           → generate translator briefing document
[Send to translators]
$localize validate        → check returned translations
$localize cultural-review → flag culturally sensitive content
$localize rtl-check       → if shipping Arabic / Hebrew / Persian
$localize vo-pipeline     → if shipping dubbed VO
$localize qa              → full localization QA pass
```

After `qa` returns PASS or PASS WITH CONDITIONS for every translated locale you ship, include the QA report paths when running `$check-stage-readiness release`.
