# Studio tests

These specifications exercise the Codex Game Studios workflows and roles. The installed plugin supplies shared specs, skills and roles. The game supplies its test catalog, results and any local overrides under `.codex/game-studios/studio-tests/`, plus its own role overrides under `.codex/agents/`.

| Path | Contents |
| --- | --- |
| `catalog.yaml` | Skill and agent names, categories, project-relative spec paths and previous test results |
| `skills/` and `agents/` | Fixtures, expected behavior and assertions |
| `quality-rubric.md` | Criteria used by category checks |
| `templates/` | Templates for new skill and agent specs |
| `results/` | Saved spec reports, created when requested |

## Run checks

- `$skill-test static all` checks the native packages, role definitions and dependencies.
- `$skill-test spec <name>` evaluates the assertions for a skill or role.
- `$skill-test category <name>` applies the matching category rubric.
- `$skill-test audit` compares the actual definitions against the catalog and lists coverage gaps.
- `$skill-improve <name>` diagnoses and retests a skill in a writable studio source checkout.

A static pass describes the written workflow. Record an observed run separately when a case requires game execution or an actual tool result.

## Add a spec

Copy the corresponding template, add a catalog entry with its path from the game root, and run `$skill-test spec <name>`. Save the results when requested. Each of the 76 canonical skills (including project setup) and 49 roles has a spec. The three forwarding aliases reuse their canonical workflows.
