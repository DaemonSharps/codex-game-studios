# Domain Review Lenses

Use the checks that fit the GDD's content. Read this reference at Section C or
for Visual/Audio requirements; apply them in the current conversation. They are
review lenses, not a subagent roster.

For each applicable lens, write a short block of additions, risks and open
questions. Show conflicts with another lens, a pillar or a dependency GDD as
explicit options for the user to resolve before drafting.

## Player experience

Check the core loop, player decisions, constraints and whether the rules deliver
the stated Player Fantasy.

## Systems

Check precise rules, states and valid transitions, interaction matrices and
feedback loops. Use `lens-systems-designer.md` for formulas and tuning.

## Economy and progression

Check faucets and sinks, prices against progression, dominant purchases,
reward value, unlock pacing and player choice.

## AI and behavior

Check perception, decisions, targeting, telegraphs, reaction windows and
behavior cost.

## Implementation and engine

Check frame-rate independence, input buffering, data-driven rules, loading,
save formats, threading, engine integration and existing engine facilities.

## UX and UI

Check flow steps, information hierarchy, feedback, accessibility, state
transitions, data binding and localization room in text fields.

## Visual direction and technical art

Check event feedback, style constraints, art bible principles, render/shader/rig
constraints and performance budgets.

## Narrative and player-facing text

Check story beats, world and character consistency, voice and text content.

## Audio

Check what each event sounds like, why, and the mix priority of warning cues.

## Level and world

Check required spaces, pacing and consistency of names, factions and places.

## Visual/Audio section

Read `design/art/art-bible.md` sections 1–4 by heading when it exists. Specify
VFX and feedback for system events, animation or style constraints, and relevant
art bible principles by name. Without an art bible, say so and draft from the
pillars; a required Visual/Audio section must not remain `[To be designed]`.

## Limits

These lenses advise the draft; the user decides. This reference does not delegate
work or authorize file changes outside the skill's approved section cycle.
