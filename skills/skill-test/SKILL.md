---
name: skill-test
description: "Check Codex skills for packaging, instruction coverage and catalogued quality criteria. Use to validate this plugin's skills."
---

Use this skill only for the plugin source checkout. Find its root by locating `.codex-plugin/plugin.json` and `skills/`.

## Modes

- `static [name|all]`: run `python scripts/codex/validate_package.py` and report structural findings.
- `spec [name]`: compare one skill with its test specification in `<studio-package>/resources/studio/studio-tests/`.
- `category [name|all]`: review skills against the category rubric in `<studio-package>/resources/studio/studio-tests/quality-rubric.md`.
- `audit`: report the skills and specifications covered by the package catalog.

If the user gives no mode, use `audit`. If the checkout or required input is unavailable, report `NOT ASSESSED` and name the missing path. Do not copy the catalog or test results into a game project.

## Run

1. Resolve the package root from `.codex-plugin/plugin.json`; verify `skills/` exists there.
2. For `static`, run the package validator. Report its exit code and each finding. A passing validator proves package structure only.
3. For `spec`, read the selected `skills/<name>/SKILL.md`, its referenced files, the matching catalog entry, and its spec. Evaluate each assertion against the text; do not claim that Codex followed the instructions at runtime.
4. For `category`, read the skill and the applicable rubric. Mark each criterion PASS, FAIL, or NOT ASSESSED and cite the evidence or missing input.
5. For `audit`, compare the current `skills/*/SKILL.md` set with the package catalog. Name uncatalogued skills and catalog entries that point to missing skills or specs.
6. Write results to `<studio-package>/resources/studio/studio-tests/results/` only when the package checkout is writable. If it is read-only, report the result in the conversation without changing the installed package.

## Report

Include the mode, skill name or scope, checks actually run, findings, and unavailable checks. Keep structural checks, text review, observed Codex invocation, and gameplay evidence distinct. A static or spec pass is not proof of runtime behavior.