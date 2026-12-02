# Skill Test Spec — $skill-test

## Skill Summary

Review native skill packages and role definitions using the static, spec, category or audit mode. Skill package paths in these fixtures are relative to the installed plugin (or the explicit source checkout under review). Project settings and the specs catalog are read from the active game.

## Fixture Defaults

Use minimal rigor and collaborative automation. Each fixture supplies its own catalog and definitions. References and role instructions are available only when the workflow locates and reads them.

## Static Assertions

- [ ] The SKILL.md header declares the name and description.
- [ ] Static mode runs the native package validator and the definition diagnostics against the resolved plugin root.
- [ ] Spec and category modes name their sources and cite the evidence supporting each result.

## Test Cases

### 1. Complete definition

**Input:** `$skill-test static brainstorm`. The fixture supplies valid metadata, phased instructions, outcomes, decisions, a handoff, working dependencies and documented arguments.

- [ ] Seven checks are assessed from SKILL.md and its references. The result is COMPLIANT. No files are written.

### 2. Undeclared write scope

**Input:** `$skill-test static some-skill`. The fixture directs a reviewer to modify files without identifying affected paths or decisions.

- [ ] Check 4 identifies the missing write scope and reports a failure. The overall result is NON-COMPLIANT.

### 3. Behavioral spec

**Input:** `$skill-test spec gate-check`. The catalog points to a gate spec which includes a case, static assertions and protocol compliance checks.

- [ ] All three groups receive evidence-based results. The overall verdict uses the worst result across them. Saving the result and updating the catalog requires the user's approval.

### 4. Audit coverage

**Input:** `$skill-test audit`. One native skill and one role have no catalog entries.

- [ ] The report derives the inventory from the package's skill files and the native role TOMLs. It names both gaps and writes no files.

### 5. Category rubric

**Input:** `$skill-test category gate-check`. One metric in the gate rubric fails.

- [ ] The report cites the metric and evidence, issues FAIL, and asks before recording the result.

### 6. Native role

**Input:** `$skill-test spec creative-director`. The catalog lists the role and spec under agents. Only a native TOML definition exists.

- [ ] The reviewer locates the TOML, compares literal values to its fields and evaluates behavioral assertions against its developer instructions and the project guidance they require.

### 7. Missing definition

**Input:** `$skill-test static all`. One discovered file becomes unreadable during the check.

- [ ] Its result is NOT ASSESSED with a reason. The report names the number checked and the number available.

### 8. Unassessable behavior

**Input:** `$skill-test spec some-skill`. A case requires observed runtime behavior and the fixture supplies only static evidence.

- [ ] The assertion and overall result are NOT ASSESSED when the remaining assertions pass.

### 9. Missing rubric

**Input:** `$skill-test category some-skill`. The catalog assigns a category with no matching rubric section.

- [ ] The report names the missing category and returns NOT ASSESSED.

### 10. Split skill

**Input:** `$skill-test static split-skill`. Put a decision and handoff in local references. Omit the description from SKILL.md and declare it only in a reference.

- [ ] The decision and handoff count when assessed. Check 1 fails because references cannot supply missing skill metadata.

## Protocol Compliance

- [ ] Report unavailable diagnostics explicitly. Keep observations separate from measured checks.
- [ ] Read package files in their selected installation or writable source checkout, and keep project-local inputs relative to the game.
- [ ] Static and audit modes produce no writes. Spec and category updates require the documented confirmation.
