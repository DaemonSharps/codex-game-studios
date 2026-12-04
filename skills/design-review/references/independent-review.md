## Phase 3b: Independent Review (full mode only)

Skip this phase in `lean` or `solo` mode. In `full`, run it before the verdict.
Announce that the review will use parallel Codex subagents and takes extra time.

### Build bounded review tasks

Using the GDD already loaded in Phase 1, identify the domains it covers. Create
only tasks relevant to its content:

| GDD content | Review task |
| --- | --- |
| Costs, prices, drops, rewards, economy | Check faucets, sinks, progression and degenerate strategies |
| Combat stats, damage, health, DPS | Check player experience, formulas and boundary values |
| AI behaviour, pathfinding, targeting | Check perception, decisions, targeting and fairness |
| Level layout, spawning, waves | Check pacing, layout and encounter readability |
| Progression, XP, unlocks | Check rewards, pacing, player choice and economy effects |
| UI, HUD, menus | Check user flows, state transitions and readability |
| Dialogue, quests, story, lore | Check narrative consistency and character voice |
| Animation, feel, timing | Check responsiveness, feedback and timing requirements |
| Multiplayer, sync, replication | Check authority, state synchronization and failure cases |
| Audio cues, music triggers | Check cue coverage, timing and player feedback |
| Performance, draw calls, memory | Check budgets and measurable acceptance criteria |
| Engine-specific patterns or APIs | Check against `engine.name`/`engine.version` and `$setup-engine reference` pages |
| Acceptance criteria, test coverage | Check each criterion is independently testable |
| Data schema, resource structure | Check ownership, relationships and boundary cases |
| Any gameplay system | Check whether rules deliver the stated player fantasy |

Use a built-in Codex `explorer` subagent for each independent review task. Give
each one the GDD path, only the relevant section ranges, the relevant review
lens, and a request for evidence-backed findings. Parallelize independent tasks.
Do not delegate the same GDD or question twice.

Use this adversarial prompt:

> "Review the GDD for [system] and the structural findings already identified.
> Find problems rather than validating the design. Identify what is wrong,
> underspecified, likely to cause trouble, or missing. Be specific and cite the
> GDD section. Read only the relevant section ranges."

Add task-specific checks:

- **Player experience:** anchor findings to the Player Fantasy in Section B;
  identify rules that undermine the intended feeling.
- **Formulas:** test minimum and maximum plausible inputs; flag negative,
  infinite, undefined or otherwise degenerate outputs.
- **Acceptance criteria:** identify criteria that cannot be tested independently
  and suggest concrete rewrites.

### Independent synthesis

Give a fresh built-in Codex `explorer` subagent the GDD and all findings. Ask it
to identify the most important issues, reconcile disagreements and return one
verdict: `APPROVED`, `NEEDS REVISION` or `MAJOR REVISION NEEDED`. Its verdict is
the final verdict for Phase 4; do not substitute a stage-gate verdict.

Surface disagreements between reviewers or with the synthesis in Phase 4. Name
each finding's task source and let the user resolve unresolved design choices.
