# Skill Contract — $tech-debt

## Matching request

- **Prompt:** `$tech-debt scan`

**Expected result and artifact:** Run the requested operation on the debt register; scan reports categorized findings and coverage, add records one user-defined debt item, prioritize scores entries, report summarizes the register.

## Missing input or blocked check

No subcommand shows usage. Empty source root or missing register is reported without inventing entries; report unscanned scope as NOT ASSESSED.

## Evidence and boundaries

Preserve existing entries; append/update only the requested operation. Present proposed debt wording when it contains a new judgment. No extra file-write confirmation.
