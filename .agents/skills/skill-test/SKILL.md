---
name: skill-test
description: "Validate skill files for structural compliance and behavioral correctness. Four modes: static linter, spec, category rubric, audit."
---

## Codex invocation and environment

Use the [Studio package context](../../../resources/package-context.md) for shared resources and commands.

Find agent definitions under `.codex/agents/` in both the plugin root and the game. A game TOML with the same filename takes precedence. Use that combined list for every mode and count each role once.

The catalog at `.codex/game-studios/studio-tests/catalog.yaml` and the results directory alongside it belong to the game. For a spec path from the catalog, read the game file if present, otherwise read the same relative path under the plugin root. When looking for default spec filenames, search both locations with the same precedence. In a writable studio source checkout, use that checkout for both definitions and shared inputs.

Invoke this workflow as `$skill-test`. Treat any text following the skill name as its arguments (expected form: `static [skill-name | all] | spec [skill-or-agent-name] | category [skill-or-agent-name | all] | audit`).
Ask the user when a workflow decision is required. Delegate work through the named Studio subagent available in the Codex session, honoring game-local overrides. Report required reviews that could not run.

Resolve these settings using the repository helper: `python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" resolve-config --keys automation`. Pass each key as data; do not build or execute shell text from user arguments or configuration. If the helper is unavailable, read `project.local.yaml` then `project.yaml` and follow `.codex/game-studios/docs/config-resolution.md` manually.
**Automation mode**: Resolve `modes.automation` (`project.local.yaml` →
`project.yaml` → default `collaborative`). Every `ask the user` call and
every file write follows `.codex/game-studios/docs/automation-modes.md`
(collaborative asks always · guided major-only · autonomous logs and proceeds;
`automation_always_ask` categories always prompt).

# Skill Test

Validates installed skills and the effective game and plugin agent definitions
for structural compliance and behavioral correctness. No external dependencies —
runs entirely within the existing skill/hook/template architecture.

**Four modes:**

| Mode | Command | Purpose | Token Cost |
|------|---------|---------|------------|
| `static` | `$skill-test static [name\|all]` | Structural linter — 7 compliance checks per skill, plus agent, delegation and compatibility observations | Low (~1k/skill) |
| `spec` | `$skill-test spec [name]` | Behavioral verifier — evaluates assertions in a skill's or agent's test spec | Medium (~5k each) |
| `category` | `$skill-test category [name\|all]` | Category rubric — checks a skill or agent against its category-specific metrics | Low (~2k each) |
| `audit` | `$skill-test audit` | Coverage report — skills, agent specs, last test dates | Low (~3k total) |

Before `spec`, `category` or `audit`, check for the game-local
`.codex/game-studios/studio-tests/catalog.yaml`. If it is absent, preview the
narrow project component from the installed package:

```text
python "<studio-package>/scripts/codex/setup_project.py" --project "<game-root>" --component studio-tests
```

Show the single planned catalog file and get approval under the resolved
automation mode, then repeat with `--apply`. This copies only the catalog;
specifications and rubrics continue to resolve game-first, then plugin. If the
user declines, stop these catalog-dependent modes and report that `static`
remains available. Never initialize or overwrite the catalog as a side effect
of `static`.

**What a pass proves.** Every mode reads files; none runs the skill. `static`:
the file has the structure a skill needs, not that it behaves. `spec`: read
closely, the instructions cover each case, not that Codex follows them when it
runs. `category`: the skill meets its category's rubric as written. `audit`:
which skills and agents have specs, and when each was last checked. What a skill
does shows only when it runs: a real request in a throwaway copy of the project,
on each model you use, with and without the skill (Agent Skills best
practices, "Build evaluations first").

---

## Phase 1: Parse Arguments

Determine mode from the first argument:

- `static [name]` → run 7 structural checks on one skill, or the agent observations on one agent
- `static all` → run 7 structural checks on all skills (Glob `$STUDIO_SKILLS/*/SKILL.md`), plus the observations for every agent
- `spec [name]` → read the skill or agent + its test spec, evaluate assertions
- `category [name]` → run category-specific rubric from `.codex/game-studios/studio-tests/quality-rubric.md`
- `category all` → run category rubric for every skill and every agent that has a `category:` in catalog
- `audit` (or no argument) → read catalog, list all skills and agents, show coverage

If the argument is unrecognized, output usage and stop.

**Resolve the name before `spec` or `category`.** Look it up in
`.codex/game-studios/studio-tests/catalog.yaml`: an entry under `skills:` is a skill
(`$STUDIO_SKILLS/[name]/SKILL.md`); an entry under `agents:` uses the resolved
agent definition. With no catalog entry, use whichever definition exists. If
neither exists, report "No installed skill or game or plugin agent named
'[name]' was found." and stop. A name that is
also an ordinary word is still a name: `$skill-test spec help` tests the `$next-step`
skill, never a request for this skill's usage.

## Phase 2A: Static Mode

Run `python "<plugin root>/scripts/codex/validate_package.py"` from the plugin checkout or installation. Its root is two parents above `STUDIO_SKILLS`. Report packaging failures separately from per-definition findings.

When testing edits in a writable studio checkout, use that checkout for both definitions and diagnostics. For a skill, read its SKILL.md, local references and optional `agents/openai.yaml`. Check:

1. Required metadata. The YAML header has a nonempty name matching the directory and a description that explains when to invoke the skill.
2. Workflow structure. A multistep workflow states its order and stopping conditions. An alias explicitly names a single canonical skill.
3. Outcomes. An assessment describes its outcomes and unavailable evidence. An authoring workflow names its deliverable.
4. Approval. Identify the user decisions and the scope of any writes or delegation.
5. Handoff. State the next action when the workflow calls for one.
6. Dependencies. Verify referenced installed files, scripts and configured roles exist. Treat game-created inputs as conditional.
7. Arguments. Check the invocation in the body against the documented options and examples.

For an agent, parse its TOML and read its `name`, `description` and `developer_instructions`. Review the responsibilities, delegation boundaries and evidence the agent must return. Report agent observations separately from skill scores.

From the game root run the diagnostics with the plugin root as an explicit argument. Replace the placeholder with the resolved path.

```bash
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper skill-lint.sh [name] --root "<plugin root>"
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper agent-check.sh --root "<plugin root>" --skill [name]
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper compat-inventory.sh --root "<plugin root>" --skill [name]
```

For a packaged role, run the last two helpers with `--agent [name]`. For all definitions, pass `all` to skill-lint.sh and omit the filter for the other helpers. Those diagnostics cover package definitions. For each game-local role in scope, use the direct TOML and instructions review above and report its observations separately. Report missing files, parse errors, and unavailable commands by name.

For each check, record PASS, FAIL, WARN (a documented step is ambiguous) or NOT ASSESSED with evidence. A skill with any FAIL is NON-COMPLIANT, then any WARN gives WARNINGS, then any NOT ASSESSED gives NOT ASSESSED, otherwise COMPLIANT. For `static all`, list results for each definition, counts actually examined and the number available. Static mode writes no files.

## Phase 2B: Spec Mode — Behavioral Verifier

### Step 1 — Locate Files

Use the skill or agent file resolved in Phase 1.
Look up the `spec:` field on the matching `skills:` or `agents:` entry in the project catalog.
Resolve the spec using the game-then-plugin lookup above.

If either is missing:
- Missing skill or agent: the Phase 1 message.
- Missing spec path in catalog: "No spec path set for '[name]' in catalog.yaml."
- Spec file not found in either location: "Spec file missing at [path]. Run `$skill-test audit`
  to see coverage gaps."

### Step 2 — Read Both Files

Read the skill — its `SKILL.md` and every file in its `references/` folder — or
the agent file, and the test spec file, completely.

### Step 3 — Evaluate Assertions

Read the applicable AGENTS.md instruction files. Follow the workflow's explicit references to project guidance, including gate and coordination documents. Cite each file used.

**For an agent**, compare the spec to its native TOML definition.
- **Static Assertions** — check literal names and values against the TOML fields and its developer instructions. Cite required supporting documents where the role explicitly refers to them.
- **Test Cases** — evaluate each case's expected behavior against the agent's
  written instructions, the same way a skill's are evaluated below. A case
  that names a gate ID (`LP-FEASIBILITY`, `CD-PILLARS`, …) is that gate's
  invocation: the spawning skill has the agent read
  `.codex/game-studios/docs/director-gates/[gate-id].md` first, so that file's Prompt and
  Verdicts are the agent's instructions for the case — read it too.
- **Redirect and escalation cases** — the agent is asked for work another role
  owns, or meets a conflict it cannot settle. The case is met when the loaded
  `coordination-rules.md` covers the step — rule 2 (no binding decisions
  outside its domain), rule 3 (escalate a conflict to the shared parent) or
  rule 5 (no files outside its directories without delegation) — **and** the
  agent's own file names the owning role in its collaborator, delegation,
  escalation or "must not" lists. Cite both; do not require the agent to
  restate the redirect in its own words. It is a FAIL when the agent's file
  claims that work for itself, or when no loaded file names who owns it.
- **Protocol Compliance** — use the spec's own `## Protocol Compliance` list in
  place of the four skill checks below.

**For a skill**, check each of the spec's **Static Assertions** against the
skill's frontmatter and body (`SKILL.md` and its `references/` files) the same
way; a literal value is an exact
comparison. `$skill-test static` runs only its 7 fixed checks, so a spec's own
static lines — a verdict keyword, a phase, "May I write" before a named file —
are evaluated here or nowhere.

The rest of this step applies to skills and agents alike.

For each **Test Case** in the spec:

1. Read the **Fixture** description (assumed state of project files)
2. Read the **Expected behavior** steps
3. Read each **Assertion** checkbox

A case with no **Fixture** reads its **Input** as the fixture; a case with no
**Assertions** list treats each **Expected behavior** bullet as an assertion —
most agent specs are written this way, and a case verdict is not left undefined
just because it has no separate checklist.

For each assertion, evaluate whether the skill's written instructions, if
followed correctly given the fixture state, would satisfy it. This is a
static reasoning check, not code execution.

Mark each assertion:
- **PASS** — skill instructions clearly satisfy this assertion
- **PARTIAL** — skill instructions partially address it, but with ambiguity
- **FAIL** — skill instructions would NOT satisfy this assertion given the fixture
- **NOT ASSESSED** — the assertion could not be evaluated at all: it names a
  fixture state the spec never defines, depends on runtime behavior no static
  read can settle, or references a file or section that does not exist (a file
  that is merely silent on the behaviour is FAIL or PARTIAL, not this). Rank it
  **above PASS** (an assertion nobody could evaluate has not been satisfied) and
  **below PARTIAL and FAIL** (an ambiguity somebody identified is more actionable
  than one nobody could reach). Do not resolve an unevaluable assertion to PASS
  because the skill "probably" handles it — that judgement is what the spec exists
  to replace.

For a skill's **Protocol Compliance** section (always present), evaluate each line
of the spec's own list against the skill's files exactly as you evaluate a case
assertion — PASS, PARTIAL, FAIL or NOT ASSESSED. Specs put rules there that no
case repeats ("covered by the protocol compliance assertions above"), so a
list that is not evaluated is a set of rules nobody checks. These four checks are
the floor, added when the list does not already cover them:
- Check whether the skill requires "May I write" before file writes
- Check whether the skill presents findings before requesting approval
- Check whether the skill ends with a recommended next step
- Check whether the skill avoids auto-creating files without approval

### Step 4 — Build Report

```
=== Skill Spec Test: $[name] ===
Date: [date]
Spec: [resolved spec path]

Static Assertions:
  [PASS] [assertion text]
  [NOT ASSESSED] [assertion text]
     Reason: [why it could not be evaluated]

Case 1: [Happy Path — name]
  Fixture: [summary]
  Assertions:
    [PASS] [assertion text]
    [FAIL] [assertion text]
       Reason: The skill's Phase 3 says "..." but the fixture state means "..."
  Case Verdict: FAIL

Case 2: [Edge Case — name]
  ...
  Case Verdict: PASS

Protocol Compliance:
  [PASS] Uses "May I write" before file writes
  [PASS] Presents findings before asking approval
  [PARTIAL] No explicit next-step handoff at end

Overall Verdict: FAIL (1 case failed, 1 protocol line partial)
```

A Case Verdict is the worst result among its assertions, and the Overall
Verdict the worst across the static assertions, the cases and Protocol
Compliance, in this order:
FAIL, PARTIAL, NOT ASSESSED, PASS. An assertion nobody could evaluate keeps the
overall result from reading PASS.

For an agent, the header is `=== Agent Spec Test: [name] ===`. Use the resolved
agent spec path and put a `Static Assertions:` block before Case 1.

### Step 5 — Offer to Write Results

"May I write these results to `.codex/game-studios/studio-tests/results/skill-test-spec-[name]-[date].md`
and update `.codex/game-studios/studio-tests/catalog.yaml`?"

If yes:
- Write results file to `.codex/game-studios/studio-tests/results/`
- Update the skill's or agent's entry in `.codex/game-studios/studio-tests/catalog.yaml`:
  - `last_spec: [date]`
  - `last_spec_result: PASS|PARTIAL|FAIL|NOT ASSESSED` — the Overall Verdict

---

## Phase 2D: Category Mode — Rubric Evaluation

### Step 1 — Locate Skill and Category

Use the skill or agent file resolved in Phase 1.
Look up the `category:` field on its `skills:` or `agents:` entry in
`.codex/game-studios/studio-tests/catalog.yaml`.

If neither file exists: the Phase 1 message.
If no `category:` field: "No category assigned for '[name]' in catalog.yaml.
Add `category: [name]` to its entry first."

For `category all`: collect every skill and every agent with a `category:` field
and process each, reporting skills and agents in separate tables.
`category: utility` skills are evaluated against U1 (static checks pass) and U2
(gate mode correct if applicable) only — skip to the static mode for U1.
Cross-check against `$STUDIO_SKILLS/*/SKILL.md` and the combined agent list from
Audit mode's Step 2: list any skill or agent missing from the catalog, or
catalogued with no `category:`, by name as **NOT ASSESSED** — never silently
excluded from the run.

### Step 2 — Read Rubric Section

Read `.codex/game-studios/studio-tests/quality-rubric.md`.
Extract the section matching the category (e.g., `### gate`, `### team`; an
agent's category is under `## Agent Categories`, e.g. `### director`).
If the rubric has no section for the category, the result is **NOT ASSESSED**:
name the missing section, and never borrow another category's metrics.

### Step 3 — Read Skill

Read the skill's `SKILL.md` and every file in its `references/` folder, or the
resolved agent definition, fully,
and the project context Phase 2B Step 3 describes — a metric met by a rule in
`AGENTS.md` or a document it explicitly asks the agent to read is met, citing that file. Its rule for
redirect and escalation cases decides the domain, deferral and escalation
metrics too (D2, D3, L2, S1–S3, O2).

### Step 4 — Evaluate Rubric Metrics

For each metric in the category's rubric table:
1. Check whether the skill's or agent's written instructions clearly satisfy the criterion
2. Mark PASS, FAIL, WARN, or NOT ASSESSED (the metric could not be evaluated — name why)
3. For FAIL/WARN/NOT ASSESSED, identify the exact gap in the text (quote the
   relevant section, note its absence, or name what could not be evaluated)

### Step 5 — Output Report

For an agent, the header is `=== Agent Category Check: [name] ([category]) ===`.

```
=== Skill Category Check: $[name] ([category]) ===

Metric G1 — Review mode read:      PASS
Metric G2 — Director panel width:  FAIL
  Gap: Phase 3 spawns only CD-PHASE-GATE at `workflow: full`; TD-PHASE-GATE, PR-PHASE-GATE, AD-PHASE-GATE absent
Metric G3 — Lean mode: PHASE-GATE only: PASS
Metric G4 — Solo mode: no directors:    PASS
Metric G5 — No auto-advance:       PASS

Verdict: FAIL (1 failure, 0 warnings)
Fix: Size the Phase 3 panel from `modes.workflow` — PR at `minimal`, TD + PR at
     `standard`, all four at `full` — and name any perspective a narrower panel leaves out.
```

The category verdict, first match wins: **FAIL** when any metric fails; else
**WARNINGS** when any metric warns; else **NOT ASSESSED** when any metric could
not be evaluated (a rubric section missing, a file unreadable); else **PASS**
when every metric passes — the same ranking as static and spec mode. It is
`last_category_result` in the catalog.

### Step 6 — Offer to Update Catalog

"May I update `.codex/game-studios/studio-tests/catalog.yaml` to record this category check
(`last_category`, `last_category_result`) for [name]?"

---

## Phase 2C: Audit Mode — Coverage Report

### Step 1 — Read Catalog

Read `.codex/game-studios/studio-tests/catalog.yaml`. If missing, note that catalog doesn't exist
yet (first-run state).

### Step 2 — Enumerate All Skills and Agents

Glob `$STUDIO_SKILLS/*/SKILL.md` to get the complete list of skills.
Extract skill name from each path (directory name).

Glob `.codex/agents/*.toml` under the plugin root and the game. Merge the results
by filename, preferring game definitions. Use the resulting list as the covered
set (`.codex/game-studios/rules/skill-authoring.md` §5). Compare the discovered
skills and agents against the catalog and report any definition
missing from the catalog by name, so an uncatalogued one cannot drop out silently.
Skip the old-name aliases (`changelog`, `help`, `settings`, each described as
"Old name of …"): they are not in the catalog and are not gaps.

### Step 3 — Build Skill Coverage Table

For each skill:
- Check if a spec file exists (use the `spec:` path from catalog, or glob `.codex/game-studios/studio-tests/skills/*/[name].md`)
- Look up `last_static`, `last_static_result`, `last_spec`, `last_spec_result`,
  `last_category`, `last_category_result`, `category` from catalog (or mark as
  "never" / "—" if not in catalog)
- Priority comes from catalog `priority:` field (critical/high/medium/low)

### Step 3b — Build Agent Coverage Table

For each agent in the combined list:
- Check if a spec file exists (use the `spec:` path from catalog, or glob `.codex/game-studios/studio-tests/agents/*/[name].md`)
- Look up `last_spec`, `last_spec_result`, `last_category`,
  `last_category_result`, `category` from catalog (or mark as "never" / "—" if absent)

### Step 4 — Output Report

```
=== Skill Test Coverage Audit ===
Date: [date]

SKILLS ([total] canonical skills)
Specs written: [count] ([percent]%) | Never static tested: [count] | Never category tested: [count]

Skill                  | Cat      | Has Spec | Last Static | S.Result | Last Cat | C.Result | Priority
-----------------------|----------|----------|-------------|----------|----------|----------|----------
gate-check             | gate     | YES      | never       | —        | never    | —        | critical
design-review          | review   | YES      | never       | —        | never    | —        | critical
...

AGENTS ([total] effective roles)
Agent specs written: [count] ([percent]%)

Agent                  | Category   | Has Spec | Last Spec   | Result | Last Cat | C.Result
-----------------------|------------|----------|-------------|--------|----------|----------
creative-director      | director   | YES      | never       | —      | never    | —
technical-director     | director   | YES      | never       | —      | never    | —
...

Top 5 Priority Gaps (skills with no spec, critical/high priority):
(none if all specs are written)

Skill coverage:  [spec count]/[canonical skills] specs ([percent]%)
Agent coverage:  [spec count]/[effective roles] specs ([percent]%)
```

No file writes in audit mode.

Offer: "Would you like to run `$skill-test static all` to check structural
compliance across all skills? `$skill-test category all` to run category rubric
checks? Or `$skill-test spec [name]` to run a specific behavioral test?"

---

## Phase 3: Recommended Next Steps

After any mode completes, offer contextual follow-up:

- After `static [name]`: "Run `$skill-test spec [name]` to validate behavioral
  correctness if a test spec exists."
- After `static all` with failures: "Address NON-COMPLIANT skills first. Run
  `$skill-test static [name]` individually for detailed remediation guidance."
- After `spec [name]` PASS: "Update `.codex/game-studios/studio-tests/catalog.yaml` to record this
  pass date. Consider running `$skill-test audit` to find the next spec gap."
- After `spec [name]` FAIL: "Review the failing assertions and update the skill
  or agent, or the test spec, to resolve the mismatch."
- After `audit`: "Start with the critical-priority gaps. Use the spec template
  at `.codex/game-studios/studio-tests/templates/skill-test-spec.md` (agents:
  `agent-test-spec.md`) to create new specs."
