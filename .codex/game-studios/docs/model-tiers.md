# Models for studio work

Choose a role by the work it owns. The supplied `.codex/agents/*.toml` files
define each specialist's instructions. [Studio roster](agent-roster.md)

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
with the role and model ID. A custom role TOML can also pin `model`, which takes
precedence over the spawn argument in Codex.
