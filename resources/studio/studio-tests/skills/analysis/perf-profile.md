# Skill Contract — $perf-profile

## Matching request

- **Prompt:** `$perf-profile combat`

**Expected result and artifact:** Analyze source for performance hotspots and compare metrics only with committed budgets; return OK/WARNING/OVER or NOT ASSESSED rows and a dated report at `production/polish/[scope]-report-[date].md`.

## Missing input or blocked check

Missing engine/root/budget is named; unbudgeted metrics are NOT ASSESSED, never estimated. No runtime profiler export means findings are static-analysis candidates.

## Evidence and boundaries

Cite source paths and budget values. Do not call static analysis observed runtime performance. Write the requested report without standalone file approval.
