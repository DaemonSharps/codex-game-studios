# Models for studio work

Choose a role by the work it owns. The package defines the supplied Studio
roles, and the project can register selected roles as project-scoped Codex
agents. [Studio roster](agent-roster.md)

## Project roles

List available Studio roles from the game root with:

```sh
python "<plugin-root>/scripts/codex/project_roles.py" list
```

Preview and install only the roles the game needs:

```sh
python "<plugin-root>/scripts/codex/project_roles.py" install \
  --project . --roles qa-tester,game-designer
python "<plugin-root>/scripts/codex/project_roles.py" install \
  --project . --roles qa-tester,game-designer --apply
```

The command never overwrites a project role definition. A matching existing
definition is kept. A definition with different contents is reported as a
conflict and preserved. Installing a role in one project does not register it
in the shared Codex profile or another project. Existing profile-wide roles
remain the profile owner's responsibility.

Before migrating existing roles, locate their definitions from the game root:

```sh
python "<plugin-root>/scripts/codex/project_roles.py" inspect --project . --roles qa-tester,game-designer
```

The command reports project files, files in the active profile and files found
through the old `agents/codex-game-studios` profile link. The reported resolved
path identifies the cache copy behind a legacy link. If several definitions
exist, inspect them before changing the project definition or its model. Open a
fresh trusted session and verify which role and model Codex actually runs.

## Project defaults and overrides

Codex reads `[agents].default_subagent_model` from the trusted game's
`.codex/config.toml`. Game Studios sets it to `gpt-6-luna` (Luna-6) during clean
setup. Open a new Codex session after editing that file.

Set individual Studio roles in the game's `project.yaml`:

```yaml
subagents:
  models:
    qa-tester: gpt-6-sol
    technical-director: gpt-6.2-astra
```

Before delegation, the Studio coordinator reads this map from `project.yaml`
and passes the selected role as `agent_type` and its configured model ID as
`model` to `spawn_agent`. It omits `model` for roles without an override. The
models must be available in the active Codex session. Report unavailable models
with the role and model ID. Codex resolves a custom role's own TOML `model`
before the explicit spawn model, then the project's default subagent model, and
then the parent model. A TOML-pinned role model therefore takes precedence over
the per-role project override passed by the coordinator. Report the model and
role when Codex cannot start that agent.
