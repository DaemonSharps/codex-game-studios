# $setup-engine — Section 11: Upgrade Subcommand

> Part of `$setup-engine`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## 11. Upgrade Subcommand

**In this file:**

- Step 1 — Read Current Version State
- Step 2 — Fetch Migration Guide
- Step 3 — Pre-Upgrade Audit
- Step 4 — Confirm Before Updating
- Step 5 — Update VERSION.md
- Step 6 — Post-Upgrade Reminder

If invoked as `$setup-engine upgrade [old-version] [new-version]`:

### Step 1 — Read Current Version State

Read `engine.name` and `engine.version` in `project.yaml`. Default the old version to that pin. If the supplied old version differs, clarify the intended transition. Read the effective VERSION.md for risk and sources. Verify any claim about another documented version against the actual upgrade span.

### Step 2 — Fetch Migration Guide

Search the web for the official migration guide between
`old-version` and `new-version`:

- Search: `"[engine] [old-version] to [new-version] migration guide"`
- Search: `"[engine] [new-version] breaking changes changelog"`
- Fetch the migration guide URL from VERSION.md if one is already recorded,
  or use the URL found via search.

Extract: renamed APIs, removed APIs, changed defaults, behavior changes, and
any "must migrate" items.

### Step 3 — Pre-Upgrade Audit

Scan the **code root** (resolve per `<studio-package>/resources/studio/docs/code-root-resolution.md`) for code that uses APIs known to be deprecated or changed in the
target version:

- Search it for deprecated API names extracted from the migration
  guide (e.g., old function names, removed node types, changed property names)
- List each file that matches, with the specific API reference found

Present the audit results as a table:

```
Pre-Upgrade Audit: [engine] [old-version] → [new-version]
==========================================================

Files requiring changes:
  File                              | Deprecated API Found       | Effort
  --------------------------------- | -------------------------- | ------
  src/gameplay/player_movement.gd   | old_api_name               | Low
  src/ui/hud.gd                     | removed_node_type          | Medium

Breaking changes to watch for:
  - [change description from migration guide]
  - [change description from migration guide]

Recommended migration order (dependency-sorted):
  1. [system/layer with fewest dependencies first]
  2. [next system]
  ...
```

If no deprecated APIs are found in the code root, report: "No deprecated API usage
found in the code root — upgrade may be low-risk."

### Step 4 — Confirm Before Updating

Ask the user before making any changes:

> "Pre-upgrade audit complete. Found [N] files using deprecated APIs.
> Proceed with updating the project pin to [new-version] and recording these verified migration notes in [affected pages]?"

### Step 5 — Update the pin and relevant pages

After approval, update `engine.version` in `project.yaml` and preserve its other settings. Apply Section 7's per-page override rules to the new findings: record the migration URL, relevant breaking changes and the affected project files. Use the existing shared pages when they already cover the new pin. Modify only pages with additional or different guidance. Resolve each modified page again and verify the project pin and sources for the target version.

### Step 6 — Post-Upgrade Reminder

After verifying the upgrade, report:

```
Project pin updated: [engine] [old-version] → [new-version]

Next steps:
1. Migrate deprecated API usages in the [N] files listed above
2. Run $setup-engine refresh after upgrading the actual engine binary to
   verify no new deprecations were missed
3. Run $architecture-review — the engine upgrade may invalidate ADRs that
   reference specific APIs or engine capabilities
4. If any ADRs are invalidated, run $propagate-design-change to update
   downstream stories
```

---
