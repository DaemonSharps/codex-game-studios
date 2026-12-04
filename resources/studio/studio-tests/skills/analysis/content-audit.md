# Skill Contract — $content-audit

## Matching request

- **Prompt:** `$content-audit combat`

**Expected result and artifact:** Compare planned content in systems index, registry and GDDs with implementation files; return the specified/found/gap/status table and high-priority summary. Full mode writes `docs/content-audit-[date].md`.

## Missing input or blocked check

Missing index, registry, GDD or code root is called out and affected rows are NOT ASSESSED; `--summary` produces no file.

## Evidence and boundaries

Cite planned and found paths and the resolved workflow tier. A requested full audit writes its report without a second file permission prompt.
