# Record project conventions

Save machine-readable engine, language, version, naming, performance, platform and command settings in `project.yaml` using `5.5-project-yaml.md` as the schema. Put per-developer overrides in `project.local.yaml`.

Keep durable conventions and constraints in the existing scoped documents:

- Code restrictions and permitted libraries belong in the applicable `resources/studio/rules/` document or its game-owned equivalent.
- Required frameworks, commands and evidence belong in the project QA plan and test setup.
- Decisions that affect architecture or future implementation belong in an ADR under `docs/architecture/`.

Inspect these files before adding information. Update an existing document where the new decision belongs; avoid creating a second configuration record. Ask the user only when a required value is missing and cannot be derived from the project or engine reference. After approval, write and verify the agreed files without asking again for the same scope.

For engine-specific naming conventions, use `godot-language-config.md` for Godot and `web.md` for Web. Select a built-in Codex subagent by expertise for an independent technical review, and give it a focused question and expected evidence.