---
name: playtest
description: "Run a focused Web, Godot, or available Unity playtest, or analyze real player notes."
---

# Playtest a game

For Godot, follow the [Godot workflows](../../resources/studio/engines/godot/game-workflows.md) and distinguish a headless check from observed play.

Answer one question about a game's behavior from a real session or supplied player notes. For Web, use a browser session. For Unity, use [Unity project workflows](../../resources/studio/engines/unity/game-workflows.md); for Godot, follow the linked workflows and distinguish headless checks from observed play. Analyze supplied real player notes as notes; if a live run needs an unavailable Editor or tool, state the exact blocker and report gameplay **NOT ASSESSED** without inventing observations.

For Unreal, use [Unreal project workflows](../../resources/studio/engines/unreal/game-workflows.md). Analyze supplied real player notes as notes; if a live run needs an unavailable Editor or tool, name the exact blocker and report gameplay **NOT ASSESSED** without inventing observations.

## Choose the evidence source

- If the user asks to run a Web game and a usable browser is available, do a short live browser scenario. For Godot, use the Godot-specific route below.
- If the user supplies player notes, analyze those notes and name them as the source. Do not imply you ran the game.
- If both are available, clarify which source answers the user's question when that is material; otherwise use the requested source.
- If neither a runnable game with a usable display path nor real notes are available, report **NOT ASSESSED** and the exact missing access or input. Do not fill gaps with imagined observations.

## Live browser scenario

1. State the question as a concrete hypothesis about a behavior. If the goal is subjective (such as fun or clarity), treat that as a player-reported question; a technical run cannot establish how a player felt.
2. Choose a brief scenario that exercises the relevant control and game situation. Record the starting state, actual browser input, and visible result. A test hook or direct function call alone is not player input.
3. Inspect the rendered game and capture available evidence, such as a screenshot. A screenshot without exercising input does not establish that controls work.
4. Report observations as facts, then label interpretations separately. Include what could not be assessed. Do not call a mechanical check proof of enjoyment or usability.

## Godot scenario

Use the linked Godot workflows. Run the project command only if an executable is available; distinguish a headless check from visible, player-facing input. If no visible run is possible, state the blocker and mark observed play **NOT ASSESSED**.

## Supplied notes

Read the notes provided by the user. Base findings only on their content; distinguish what a player explicitly reported from your interpretation. Preserve uncertainty and conflicting accounts. If the notes do not answer the question, say **NOT ASSESSED** for that question rather than inferring a result. Do not claim to have observed a session.

## Finish

Give the finding, evidence source, limits, and one concrete next change that follows from the evidence. Stop before making that change; the user asked to investigate, not to modify the game. Keep the report concise and in the conversation. Do not create a report tree or route findings through another skill.
