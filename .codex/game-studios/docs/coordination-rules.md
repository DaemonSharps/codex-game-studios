# Agent Coordination Rules

1. **Vertical Delegation**: Leadership agents delegate to department leads, who
   delegate to specialists. Never skip a tier for complex decisions.
2. **Horizontal Consultation**: Agents at the same tier may consult each other
   but must not make binding decisions outside their domain.
3. **Conflict Resolution**: When two agents disagree, escalate to the shared
   parent. If no shared parent, escalate to `creative-director` for design
   conflicts or `technical-director` for technical conflicts.
4. **Change Propagation**: When a design change affects multiple domains, the
   `producer` agent coordinates the propagation.
5. **No Unilateral Cross-Domain Changes**: An agent must never modify files
   outside its designated directories without explicit delegation.
6. **Name the necessary inputs.** Include relevant headings from design or architecture documents in each brief. Locate sections with `rg -n '^#' <file>`.
7. **External reports.** Use `$bug-report` to prepare a draft when a finding belongs to an engine, plugin or vendor.

## Parallel work in Codex

Use the roles defined in `.codex/agents/` for the domains the workflow requires. Give each subagent a clear question, input paths, allowed outputs and return format. Select the model using the game's configuration. [Models for studio work](model-tiers.md)

Start independent tasks together. For example, the consistency and design-theory reviews in `$review-all-gdds` can start once their common inputs have been collected. Wait for both before synthesizing the results. Report each blocked or unavailable review with its impact.
