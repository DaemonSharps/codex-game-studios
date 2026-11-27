# Codex Game Studios

Use this repository as a game studio template. Game workflows are Codex skills in `.agents/skills/` and studio roles are Codex custom subagents in `.codex/agents/`. Read [Codex workflow conventions](docs/codex-port.md) when a skill references project settings, a helper, a named role, or a review gate.

- **Start from an idea** with `$prototype` for a browser prototype or `$start` to choose a workflow for a new or existing game. Use `$next-step` for a project status and recommendation.
- **Resolve the project settings and engine** before choosing a code directory, test runner, or engine role. Shared settings live in `project.yaml` and local overrides in `project.local.yaml`. The engine table is [.claude/engines/engines.tsv](.claude/engines/engines.tsv).
- **Read the applicable studio rules** before editing gameplay, engine code, data, scenes, design documents, tests, or studio definitions. Use the [rules index](docs/codex-rules.md) to choose the files for the paths and domains you will touch.
- **Treat workflow gates as user decisions.** Get explicit approval before implementing a draft or prototype brief, releasing, or publishing. Use the approved task as the scope of changes. Ask in chat when a decision is needed. Commit, push, or deploy when the user authorizes that action.
- **Delegate by ownership.** Use named studio subagents when available and appropriate. Give each role the inputs, question, and file boundaries. Run independent work in parallel and collect the findings before dependent phases. Label required reviews that could not run and surface their effect on the verdict.
- **Report evidence.** Distinguish design review, static validation, automated game tests, and observed playtests. Report the commands and scenarios actually used.
- **Maintain the port.** `.claude/` is the source of the original workflow bodies, roles, templates, and Bash helpers. Regenerate the Codex skills and roles with `python scripts/codex/build_port.py` after changing those source definitions. Run `python scripts/codex/build_port.py --check` to verify a clean regeneration.
