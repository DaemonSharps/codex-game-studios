# Studio Tests — Codex Instructions

This package-local catalog and its specs validate Codex Game Studios skills.
They are not installed into game projects.

## Key files and paths

- Read `catalog.yaml` first. Its `spec:` entry is the authoritative path for a
  skill contract.
- Specs live at `resources/studio/studio-tests/skills/[category]/[name].md`.
- `quality-rubric.md` defines package-wide and category-specific checks. Read
  the applicable rubric section when running a category review.
- Results belong in `results/` only when the package checkout is writable.

## Skill contract format

Each skill spec is a concise contract with exactly these sections:

1. `## Matching request` — a realistic prompt or invocation and its unique
   expected result and artifact, based on the current skill instructions.
2. `## Missing input or blocked check` — what must be asked, reported as
   NOT ASSESSED, or stopped when required inputs are absent.
3. `## Evidence and boundaries` — evidence expected, allowed writes, required
   bounded delegation or independent review, and important outcome boundaries.

Keep the skill-specific contract focused. Shared frontmatter, local-link,
approval, verdict, and reporting checks belong in `quality-rubric.md` and the
package validator; do not copy them into every spec. Do not retain obsolete
cases just to preserve their count. A complex workflow may add one focused
scenario when it tests a distinct behavior not covered by its contract.

Specs describe intended behavior. Compare them with `skills/<name>/SKILL.md`
and the files it references. Correct stale specs to the approved design; do not
weaken criteria only to make a current implementation pass.

## Engine reference fixtures

Engine/page names such as `godot/modules/physics.md` identify individual
reference pages. The game's `.game-studios/engine-reference/<engine>/<page>`
takes precedence over the same page in the installed plugin's
`resources/engine-reference/`. Resolve pages separately using the read-only
`$setup-engine reference <engine> [page]` lookup. Project pin updates belong in
the game; bundled pages are read-only.

## Test workflow

1. Read `catalog.yaml` for the skill's spec path and category.
2. Read the corresponding `skills/<name>/SKILL.md`, its referenced material,
   and applicable game instructions if a project fixture is involved.
3. Assess the skill-specific contract and applicable package-wide rubric.
4. Report PASS, FAIL, PARTIAL, or NOT ASSESSED with evidence. Keep static
   validation, text review, observed Codex invocation, and gameplay evidence
   distinct.
5. In a writable source checkout, record results under `results/` and update
   catalog tracking fields as the skill directs. In a read-only installation,
   report results in chat without writing.

## Skill categories

See `catalog.yaml` for the current inventory. Do not maintain a second list of
skills here.

## Improving a skill

Use `$skill-improve [name]` for the test → diagnose → propose → rewrite → retest
loop. Preserve independent review and required evidence where applicable.
