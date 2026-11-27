# Studio workflow diagrams

[Home](README.md) · [Русский](../RU/workflow-diagrams.md)

These diagrams show the order of work and where decisions are needed. The starting workflow depends on whether you are creating a new game or continuing an existing one. [Studio workflows](workflows.md)

## Prototype in `minimal` mode

```mermaid
flowchart TD
    A["$prototype<br/>Game idea"] --> B["Approve the brief<br/>design/game-brief.md"]
    B --> C["Playable prototype<br/>prototypes/name/"]
    C --> D["Play it and choose a change"]
    D -->|Another change is needed| C
    D -->|Ready to grow| E["Grow the prototype into a web project"]
    E --> F["Add a feature and check the gameplay scenario"]
    F -->|Next feature| F
    F -->|Prepare a release| G["$cut and $release-checklist"]
```

## Stages in `standard` and `full` modes

```mermaid
flowchart TD
    A["Concept<br/>$brainstorm, $setup-engine, $map-systems"]
    A --> B["Systems design<br/>$design-system, $design-review"]
    B --> C["Technical setup<br/>$create-architecture, $test-setup"]
    C --> D["Pre-production<br/>$ux-design, $vertical-slice, $create-stories"]
    D --> E["Production<br/>$sprint-plan, $dev-story, $story-done"]
    E --> F["Polish<br/>$perf-profile, $balance-check, $team-qa"]
    F --> G["Release<br/>$release-checklist, $launch-checklist, $team-release"]
```

`$next-step` helps identify the stage. `$gate-check` reviews readiness where the project's workflow calls for it.

## System and interface design

```mermaid
flowchart LR
    A["$map-systems<br/>Choose a system"] --> B["$design-system<br/>Rules and acceptance criteria"]
    B --> C["$design-review<br/>Check against the game concept"]
    C --> D["$ux-design<br/>Design the affected screens"]
    D --> E["$ux-review<br/>Review the interaction flows"]
```

The approved interface specification is an input to `$team-ui`. Use `$review-all-gdds` to check consistency across systems.

## Story implementation and checks

```mermaid
flowchart TD
    A["$story-readiness<br/>Check the story scope and criteria"] --> B["$qa-plan<br/>Define the checks"]
    B --> C["$dev-story<br/>Implement the approved story"]
    C --> D["$smoke-check and planned checks"]
    D -->|Issues remain| C
    D -->|Criteria verified| E["$story-done<br/>Record the result"]
```

`$test-evidence-review` reviews the quality of the evidence, and `$regression-suite` helps identify regression gaps. Use `$playtest-report` to collect observations from an actual playtest.

## Bring in an existing game

```mermaid
flowchart LR
    A["$start or $adopt"] --> B["Identify the engine, code, and documentation state"]
    B --> C["Agree on the adoption scope"]
    C --> D["$next-step<br/>Choose work for the current stage"]
```

[Original Claude Code diagrams](../docs/skill-flow-diagrams.md)
