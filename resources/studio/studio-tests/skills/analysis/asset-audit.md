# Skill Contract — $asset-audit

## Matching request

- **Prompt:** `$asset-audit`

**Expected result and artifact:** Read-only audit of assets under the configured engine asset root, checked against the applicable asset standards; report violations and sections that are NOT ASSESSED.

## Missing input or blocked check

A missing asset root or unavailable measurement is reported as NOT ASSESSED with the missing path or command; never infer a pass.

## Evidence and boundaries

No files written. Report the engine/root, standards read, categories scanned, evidence paths, and unverified checks.
