# Skill Contract — $create-epics

## Matching request

- **Prompt:** `$create-epics`

**Expected result and artifact:** Create one `production/epics/[slug]/EPIC.md` per approved system and maintain `production/epics/index.md`; map each epic to its GDD, module, ADRs and requirements.

## Missing input or blocked check

Missing GDD/architecture/ADR/TR inputs are named and the affected epic is blocked or marked NOT ASSESSED; preserve an existing EPIC Stories table when updating.

## Evidence and boundaries

Present each epic's scope for design approval. After approval, write the artifact; no per-epic write permission prompt. Record skipped systems and unresolved risks.
