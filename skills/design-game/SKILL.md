---
name: design-game
description: "Shape a game idea or one mechanic into a concise, playable direction. Identify important open choices, ask only focused questions, and return a clear game loop, controls, visual direction, and a sensible first scope without creating a game or production documents."
---

## Use this skill

Use `design-game` when the user wants to shape a new game idea, decide how a mechanic should work, or check whether a proposed direction is coherent. It can be selected from an ordinary request or invoked explicitly. It is an independent entry point: do not require onboarding, a project stage, or another Studio skill.

Read the [active package context](../../resources/package-context.md) and [shared creative-work guidance](../../resources/studio/docs/creative-work-guidance.md). The package containing this loaded skill is the active package. Resolve its resources relative to this skill; do not search for a second installation or call the legacy YAML configuration helper.

When the user wants a Unity game, retain the requested engine in the direction and first scope; do not route them to a Web prototype. Use [Unity project workflows](../../resources/studio/engines/unity/game-workflows.md) for what Unity project evidence and version-aware claims can support.
For a Godot project, also follow the [Godot workflows](../../resources/studio/engines/godot/game-workflows.md) for native project facts and version-sensitive claims.

When the user wants an Unreal game, retain Unreal in the direction and first scope; do not route them to a Web prototype. Use [Unreal project workflows](../../resources/studio/engines/unreal/game-workflows.md) for what project evidence and version-aware claims can support.

## Work from the user's request

1. Identify the player's role, intended experience, and the decision or question the user wants to resolve. Reuse details already given in the conversation or project; do not ask for them again.
2. Check for contradictions between established facts and proposed choices. Point to the conflicting details and ask which one should govern before treating either as settled.
3. Decide whether a material choice is still open. Ask a small number of focused questions only when the answer would change the game or mechanic meaningfully. Offer concrete options when that helps, without steering the user toward an unrequested direction. Leave harmless details as explicit assumptions.
4. Once the direction is clear, describe the result in chat. Tailor the outline to the request; do not force irrelevant headings:
   - player promise or fantasy;
   - the repeated player action and its consequence (the core loop);
   - controls and feedback when relevant;
   - visual direction when it helps distinguish the experience;
   - a first playable scope with the main exclusions;
   - settled decisions, assumptions, and remaining questions.
5. For a request about one mechanic, stay with its trigger, player choice, outcome, feedback, and important edge cases. Do not expand it into a full game design.
6. State the next useful step briefly when it follows from the user's request. Do not launch creation, implementation, testing, or publishing from a design request.

## Boundaries

- Return the design in the conversation. Do not create a GDD, registry, project scaffold, game files, production state, or other persistent artifact unless the user separately asks for that artifact.
- Preserve the user's stated preferences and exclusions. Mark assumptions as assumptions; do not present invented details as decisions the user made.
- New material creative choices require the user's answer. After the user settles them, carry those decisions forward without asking again.
- Do not claim a mechanic was implemented, playtested, or validated in a running game. This skill produces a design proposal only.
