# Shared skill guidance

Read this file when a skill needs package or game paths, configuration lookup, approval rules, or delegation.

## Paths and configuration

Read [`resources/package-context.md`](../../package-context.md) to locate the active package, game root, and runtime commands. Resolve only the keys named by the skill with `studio.py resolve-config`; `project.local.yaml` overrides `project.yaml`. If the helper is unavailable, follow the package's `docs/config-resolution.md` and report any unresolved key as unconfigured.

Shared package materials live under `resources/studio/`. Game-owned first-use files live under `.game-studios/`. Do not treat `.game-studios/` as the location for package docs, rules, engines, genres, scripts, or test catalogues.

## Invocation and approvals

Codex may select gameplay skills from ordinary requests when their descriptions match. A skill's explicit command and argument form remain available. Skills that change service or package settings can require explicit invocation through their `agents/openai.yaml` policy. Skill selection does not authorize publication or release.

Follow the collaboration protocol for creative decisions and release gates. Guided and autonomous modes may resolve routine implementation details inside an approved scope; ask about every new creative decision or scope change. An approved design plus an implementation request authorizes its writes and checks without another prompt. Ask separately before publishing, deployment, release, or Git history changes such as tags.

## Delegation

Use built-in Codex `explorer` for read-only repository investigation. Use built-in `worker` for bounded implementation or review tasks that need to produce or change artifacts. Describe the needed domain expertise in the task brief; do not select a subagent by a Studio role name. Give each subagent the task, relevant inputs, owned file paths, and expected evidence. Report any required review that could not run.
