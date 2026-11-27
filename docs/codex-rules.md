# Studio rules by task

Before editing, read the rules for the file type or domain you will touch. Each source file describes its path scope. For an engine code root configured in `project.yaml`, match the subsystem to its configured location. Codex uses this index through `AGENTS.md`.

| File or task | Studio reference |
| --- | --- |
| Game logic, pacing, controls, combat, progression | [Gameplay code](../.claude/rules/gameplay-code.md) |
| Core systems, engine integration, frame loops | [Engine code](../.claude/rules/engine-code.md) |
| NPC behavior and game AI | [AI code](../.claude/rules/ai-code.md) |
| Game networking and synchronized state | [Network code](../.claude/rules/network-code.md) |
| Player interface and input focus | [UI code](../.claude/rules/ui-code.md) |
| JSON game data | [Data files](../.claude/rules/data-files.md) |
| Shaders | [Shader code](../.claude/rules/shader-code.md) |
| Engine scenes, prefabs, resources | [Scene files](../.claude/rules/scene-files.md) |
| Browser or engine prototypes | [Prototype code](../.claude/rules/prototype-code.md) |
| GDDs and acceptance criteria | [Design documents](../.claude/rules/design-docs.md) |
| Story, dialogue, lore | [Narrative](../.claude/rules/narrative.md) |
| Unit, integration, browser, engine tests | [Test standards](../.claude/rules/test-standards.md) |
| Skills, roles, and workflow review gates | [Skill authoring](../.claude/rules/skill-authoring.md) |
| Explicit workflow checkpoints and durable notes | [Agent memory conventions](../.claude/rules/agent-memory.md) |

Follow the Codex approval and tool conventions in [AGENTS.md](../AGENTS.md) for every write or command. The linked files can mention Claude-specific triggers or paths. Use those passages for the underlying domain rules, and use the [Codex guide](codex-port.md) for execution.
