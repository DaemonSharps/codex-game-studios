# Skill Contract — $create-control-manifest

## Matching request

- **Prompt:** `$create-control-manifest`

**Expected result and artifact:** Build `docs/architecture/control-manifest.md` from Accepted ADRs, project settings and engine references, grouped by architectural layer; validate the result.

## Missing input or blocked check

Proposed ADRs are excluded. If no Accepted ADRs or required config is available, state the gap and do not manufacture rules. A failed gate blocks the manifest until resolved.

## Evidence and boundaries

Show rule summary and gate findings. TD-MANIFEST is an independent bounded review task in full mode. The requested manifest is written after its rule content is approved; no standalone write ask.
