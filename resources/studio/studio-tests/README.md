# Studio tests

These specifications exercise Codex Game Studios skills. The catalog, specs and reports belong to the plugin package under `resources/studio/studio-tests/`; games do not receive a copy.

| Path | Contents |
| --- | --- |
| `catalog.yaml` | Skill names, categories, package-relative spec paths and previous test results |
| `skills/` | Fixtures, expected behavior and assertions |
| `quality-rubric.md` | Criteria used by category checks |
| `templates/` | Template for new skill specs |
| `results/` | Saved spec reports, created when requested |

## Run checks

- `$skill-test static all` checks the native skill packages and dependencies.
- `$skill-test spec <name>` evaluates the assertions for a skill.
- `$skill-test category <name>` applies the matching category rubric.
- `$skill-test audit` compares the actual definitions against the catalog and lists coverage gaps.
- `$skill-improve <name>` diagnoses and retests a skill in a writable studio source checkout.

A static pass describes the written workflow. Record an observed run separately when a case requires game execution or an actual tool result.

## Add a spec

Copy the corresponding template, add a catalog entry with its path from the package root, and run `$skill-test spec <name>`. Save results in the package checkout. The three duplicate entry points were removed; each remaining skill has its own outcome.
