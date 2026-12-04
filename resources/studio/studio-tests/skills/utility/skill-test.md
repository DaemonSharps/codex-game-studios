# Skill Contract — $skill-test

## Matching request

- **Prompt:** `$skill-test static`, `$skill-test spec <name>`, `$skill-test category <name>`, or `$skill-test audit` in the plugin source checkout.
- **Expected result:** Run the selected check against package-local skills, specs and rubrics; distinguish static structure, text review, observed Codex invocation and gameplay evidence. Static mode reports the validator exit code and findings. Spec/category modes cite evidence for PASS, FAIL, PARTIAL or NOT ASSESSED. Audit compares `skills/*/SKILL.md` with `catalog.yaml`.
- **Artifact:** When the package checkout is writable, write result reports under `resources/studio/studio-tests/results/` and update the matching catalog tracking fields. If read-only, report in chat without writing.

## Missing input or blocked check

If the plugin checkout, selected skill, catalog entry, spec, rubric section or referenced input is missing or unreadable, name the exact path and mark the affected check NOT ASSESSED. Continue with unrelated checks when possible. Do not infer missing skill behavior from a role file or from runtime claims unsupported by evidence.

## Evidence and boundaries

- For `static`, resolve the source checkout from `.codex-plugin/plugin.json` and run `python scripts/codex/validate_package.py`; a passing result proves package structure only.
- For `spec`, read the selected `skills/<name>/SKILL.md`, its referenced files, the catalog entry and its package-local spec; assess each contract claim against its source text.
- For `category`, apply the category section in `resources/studio/studio-tests/quality-rubric.md` and cite the evidence or missing input for each finding.
- For `audit`, compare all direct-child skill files and every catalog skill/spec path; identify both uncatalogued skills and stale catalog entries.
- The workflow is read-only unless it records results in a writable package checkout. It never writes into a game project.
