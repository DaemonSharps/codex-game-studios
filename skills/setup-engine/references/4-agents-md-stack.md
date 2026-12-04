# $setup-engine — Section 4: Update AGENTS.md Technology Stack

> Part of `$setup-engine`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## 4. Update AGENTS.md Technology Stack

### Language Selection (Godot only)

If Godot was chosen, ask the user which language to use **before** showing the proposed Technology Stack:

> "Godot supports two primary languages:
>
>   **A) GDScript** — Python-like, Godot-native, fastest iteration. Best for beginners, solo devs, and teams coming from Python or Lua.
>   **B) C#** — .NET 8+, familiar to Unity developers, stronger IDE tooling (Rider / Visual Studio), slight performance advantage on heavy logic.
>   **C) Both** — GDScript for gameplay/UI scripting, C# for performance-critical systems. Advanced setup — requires .NET SDK alongside Godot.
>
> Which will this project primarily use?"

Record the choice. It determines the AGENTS.md template, naming conventions, specialist routing, and which agent writes code files throughout the project.

### Primary Language (Unreal)

If Unreal was chosen, ask: "Will most gameplay logic live in
C++ or in Blueprints?" — `[A] C++ (Blueprints for tuning and prototyping)` /
`[B] Blueprint-primary (C++ only where needed)`. Default to C++ if the user has no
preference. The answer sets `engine.language` (`"C++"` or `"Blueprint"`).

---

Read `AGENTS.md` and show the user the proposed Technology Stack changes.
Show the proposed values when an engine decision remains open. After the user approves that scope, update the Technology Stack and verify it without asking again.

Update the Technology Stack section with the selected engine, language, build system and asset pipeline. If a custom `AGENTS.md` has no such section, include a new `## Technology Stack` section in the proposed edit. Preserve all unrelated instructions.

**For Godot** — use the template matching the language chosen above. See `references/godot-language-config.md` (**A1**) for all three variants (GDScript, C#, Both).

**For Unity:**
```markdown
- **Engine**: Unity [version]
- **Language**: C#
- **Build System**: Unity Build Pipeline
- **Asset Pipeline**: Unity Asset Import Pipeline + Addressables
```

**For Web** — the four lines in `references/web.md` (W3).

**For Unreal:**
```markdown
- **Engine**: Unreal Engine [version]
- **Language**: [C++ (primary), Blueprint (gameplay prototyping) | Blueprint (primary), C++ where needed]
- **Build System**: Unreal Build Tool (UBT)
- **Asset Pipeline**: Unreal Content Pipeline
```
The Language line follows the primary-language answer above: the first form for
`[A]` (`engine.language: "C++"`), the second for `[B]` (`"Blueprint"`).

### Engine reference

Under the `<!-- ENGINE-REFERENCE -->` marker in `AGENTS.md`, add or update this instruction, substituting the lowercase engine directory:

```markdown
Use $setup-engine reference <engine> VERSION.md for engine-specific guidance.
```

If the file has no marker, include the marker and the instruction on the next line in the same proposed edit. Preserve unrelated project instructions and links. Section 7 checks coverage for the project pin.

---
