---
name: next-step
description: "Names the one next step: make a game, change it after play, grow it, or the next studio-mode step. Use when asked what to do next, or stuck."
---

## Invocation and shared behavior

Use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) when resolving package paths, configuration, approvals, or delegation.

Invoke as `next-step`; arguments: `[optional: what you just finished, e.g. 'finished design-review' or 'stuck on ADRs']`.


Resolve `project.stage,workflow` with `studio.py resolve-config`; use [shared skill guidance](../../resources/studio/docs/skill-operating-guidance.md) for precedence and fallback.
# Next Step — What Do I Do Next?

This skill is read-only — it reports findings but writes no files.

This skill figures out where the project is and tells you the one thing to do
next. The main path comes first: make a game (`$prototype`), change it after you
play it, then grow it into a project you keep building. The stages below, with
their design documents, delegated agents, specialist workflows and stage gates, are **studio
mode**, the path at `workflow` `standard` or `full`. It is **lightweight** — not a full
audit. For a full gap analysis, use `$assess-project-stage`.

## Live Project State

Use the output of the resolve-config command in the invocation instructions.

- **`project.stage`** from the config block is the authoritative phase for Step 2;
  it comes from `project.yaml` and preserves values containing spaces (`Systems Design`).
- **`workflow`** from the config block is the tier for Steps 2 and 5 — do not re-read it.
- If the helper fails, resolve the same keys from project settings as described above.

## Stage-Unset Entry Route

Before choosing either the phase ladder or the minimal path, read the `stage`,
`source_files`, `concept`, `gdd_files`, `adr`, `story`, `sprint`, and `prototype`
rows from this helper:

```
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper project-state.sh
```

When `stage` is `unset`, determine whether any
candidate artifact has meaningful content: inspect source files and the listed
game documents/plans, ignoring zero-byte or whitespace-only installer files.
The helper's counts are observations, not proof that a game artifact has content.
If the code root is unresolved or a candidate cannot be inspected, say the
classification is NOT ASSESSED and ask for the missing location or access.

- No meaningful code or game/design/production artifact: recommend work on the
  concept, without assigning `project.stage`. At `minimal`, use the playable
  `$prototype` route; at `standard` or `full`, use the Concept phase workflow.
- Any meaningful source code, game concept/brief, GDD, ADR, or sprint plan:
  recommend `$audit-existing-game` before normal phase routing. A prototype,
  story, or milestone with meaningful content also counts as existing work.
- If `project.stage` is explicitly `Concept`, it stays authoritative even when
  code or documents exist. Report the disagreement briefly; do not send the user
  to audit automatically or alter settings. On the minimal path, keep the
  minimal route while reporting this discrepancy.

An invalid explicit stage is a configuration error; report it and the supported
stage values. Never infer a replacement stage.

---

## Select the Route

Use the already-resolved `workflow` value and the Stage-Unset Entry Route before loading phase guidance. At
`minimal`, skip Steps 1 and 2, read session context in Step 3, then follow
Step 4m. The minimal route does not use phase gates, so do not read the phase
catalog or enumerate installed skill metadata on this path. At `standard` or
`full`, continue to Step 1.

## Step 1: Read the Catalog

Read `<studio-package>/resources/studio/docs/workflow-catalog.yaml`. This is the authoritative list of all
phases, their steps (in order), whether each step is required or optional, and
the artifact globs that indicate completion.

---

## Additional Skills (only on request)

When the user explicitly asks which other Studio skills are installed, list
their names and descriptions from `$STUDIO_SKILLS/*/SKILL.md`, then surface at
most the 10 most relevant to the current project stage. Do not enumerate skill
metadata during ordinary next-step routing.

## Step 2: Determine the Current Stage

**First, apply the Stage-Unset Entry Route.** If it identifies existing work,
recommend `$audit-existing-game` unless `project.stage` is explicitly `Concept`.
If the stage is unset and there is no meaningful work, recommend concept work
without setting the stage. Then take `workflow` from the config block above. If
it is `minimal`, the
project is on the minimal path, not the phase ladder: skip the rest of this step,
read the session context (**Step 3**), then go to **Step 4m**. At that tier, do
not use the phase ladder. An unset `project.stage` remains unset; use the
Stage-Unset Entry Route to distinguish a fresh project from existing work. This
keeps a game that already has stories on its actual minimal-path build order.

Otherwise, check in this order:

1. **Take `project.stage` from the config block above** — it is already resolved. Map its value to a catalog phase key:
   - "Concept" → `concept`
   - "Systems Design" → `systems-design`
   - "Technical Setup" → `technical-setup`
   - "Pre-Production" → `pre-production`
   - "Production" → `production`
   - "Polish" → `polish`
   - "Release" → `release`

2. **If `project.stage` is unset**, the Stage-Unset Entry Route has already
   classified the project. Existing work goes to `$audit-existing-game`; an
   empty project starts with concept work. Do not assign a stage from artifacts.

3. **`workflow`** was taken at the top of this step (per
   `<studio-package>/resources/studio/docs/workflow-modes.md`). It controls whether optional docs are
   surfaced as next steps (Step 5).

---

## Step 3: Read Session Context

Read `production/session-state/active.md` if it exists — but only its STATUS
and CHECKPOINT blocks (schema: `<studio-package>/resources/studio/docs/templates/session-state.md`); the
narrative below them can be long. Find the markers
(search `production/session-state/active.md` for `<!-- /?(STATUS|CHECKPOINT) -->`, with line numbers)
and read from the first to the last. A file with no markers predates the schema: read its
last `## Session Extract` block instead. Extract:
- What was most recently worked on
- Any in-progress tasks or open questions
- Current epic/feature/task from STATUS block (if present)

This tells you what the user just finished or is stuck on — use it to personalize
the output. It runs at every tier: at `minimal` it is the only read of the
checkpoint Step 4m relies on (a checkpoint saying "Next step: $complete-story" means
the work is written). From here, `minimal` goes to **Step 4m**, not Step 4.

---

## Step 4: Check Step Completion for the Current Stage

For each step in the current stage (from the catalog):

### Artifact-based checks

**Resolve these deterministically — one call, not a glob per step:**

```
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper artifact-check.sh --phase [current-phase]
```

Run the package launcher with an absolute package path and pass the game root
with `--project`, as shown above.

It evaluates every `glob`, `pattern`, `min_count` and `any_of` in the catalog
against the working tree and reports one line per step. Map its statuses:

| status | Report as |
|---|---|
| `PRESENT` | **Complete** |
| `ABSENT` | **Incomplete** |
| `SHORT` | **Incomplete** — say how far short (`count=`/`min=` are given) |
| `PATTERN_MISS` | **Incomplete** — the file exists but lacks its marker; say so, since "missing" would send the user to recreate a file they already have |
| `NO_CHECK` | **MANUAL** if the step carries a `note=`, else **UNKNOWN** — completion is not trackable (e.g. repeatable implementation work) |

Do not re-derive any of this by searching the files yourself. `any_of` in particular is a list of
**alternatives** — one match is enough — and hand-evaluating it risks a false
"incomplete": `engine-setup` is satisfied by `engine.name`
in `project.yaml` **or** by the legacy `Engine:` line in
`project.yaml`, and the script reports which alternative
matched (`alt=`/`match=`).

**`NO_CHECK` never means done.** The script prints a `NO_CHECK:` total before the
rows; if most of a phase is NO_CHECK, say that plainly rather than implying the
phase is nearly complete.

### Special case: the Production stage — read `sprint-status.yaml`

When the current stage is `production`, check for `production/sprint-status.yaml`
before doing any glob-based story checks. If it exists, read it directly:

- Stories with `status: in-progress` → surface as "currently active"
- Stories with `status: ready-for-dev` → surface as "next up"
- Stories with `status: done` → count as complete
- Stories with `status: blocked` → surface as blocker with the `blocker` field

This gives precise per-story status without markdown scanning. Skip the glob
artifact check for the `implement` and `complete-story` steps — the YAML is authoritative.

### Special case: `repeatable: true` (non-production)

For repeatable steps outside production (e.g. "System GDDs"), the artifact
check tells you whether *any* work has been done, not whether it's finished.
Label these differently — show what's been detected, then note it may be ongoing.

---

## Step 4m: The Minimal Path (`workflow: minimal` only)

At `minimal`, use the package's lightweight route: engine → `design/game-brief.md`
→ stories → `$implement-story` ↔ `$complete-story`. The helper reads `resources/workflow-paths.yaml`
from the active package. Resolve the lightweight artifacts in one call:

```
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper artifact-check.sh --path minimal
```

Map the statuses exactly as in Step 4. `implement` and `complete-story` are
`NO_CHECK` by design — the story status lines below are their check.

Look for `prototypes/*/index.html` before deciding that the user needs a new
concept. If the user asks to change a prototype, or says they love it or hate
it, recommend `$prototype` with their words. It handles the change, Keep line,
or fix/pivot/kill decision.

If the standalone prototype is the current playable build and there are no
active stories or grown game, follow the prototype route. Recommend playing
it first when there is no play evidence. Use the user's account, concrete
player observations in a `feel-log.md` or `REPORT.md`, or an observation in
its brief under `After play:` or `## Keep`. A report marked `NOT ASSESSED`,
an empty section or automated smoke results alone leave play unverified.
After play, recommend `$prototype` with “grow it” for a Web
project or an unset engine. With a different engine selected, recommend
carrying the played prototype into that engine via `$setup-engine <engine>`.
Use the story order below when the project already has active stories.

For everything else, take the first applicable step:

1. `engine-setup` not PRESENT and no stories exist → the main path first:
   - code root holds fewer than 10 source files → no game
     yet: `→ Next up` is `$prototype` (make a game you can play),
     with `$setup-engine` under "Coming up after that" as the way to start
     on an engine instead. With design documents in `design/gdd/`, it is
     built from their concept doc, as in Step 5's **A design with nothing to play**
     (its first case)
   - code root holds 10 or more source files → `$setup-engine`, as before
2. `game-brief` not PRESENT → `$reverse-document design [code root]` when the
   code root already holds the game (10 or more source files, the test Step 2
   uses for `production`): at `minimal` it writes `design/game-brief.md` from
   what is built. Otherwise, with nothing under `prototypes/` yet, the main
   path first: `→ Next up` is `$prototype` (say the game in one line; on Web it
   is playable, and writes the brief, on an engine it is a quick
   throwaway build), with `$brainstorm` under "Coming up after that" for
   someone with no idea yet. Follow the records in step 4 if stories already exist.
3. `create-stories` not PRESENT:
   - **a grown game** (a `production/qa/evidence/grow-*/replay.args` file) → `→ Next up` is one feature a sitting:
     say the next feature in your own words to `$prototype` (the brief's first
     `[ ]` Features line is the suggestion, when there is one); it is built,
     checked and committed in one sitting. `$reduce-scope` goes under "Coming up after
     that". Stories, epics and gates only when the person asks for them (then
     `$create-stories`, as below)
   - otherwise `$create-stories` with no argument (at `minimal` it builds the
     stories straight from the brief's Features list). When the brief has no
     `[ ]` Features item and its `## Your systems` list has no `thin stand-in`
     or `later` system, `→ Next up` is: every feature in the brief is built, so
     say what to add next, in your own words, and `$create-stories` adds it to
     the brief's Features (with your yes) and makes its stories. `$reduce-scope` goes
     under "Coming up after that"
4. Stories exist → run `python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" helper story-status.sh`. Its output has one line per unfinished story, **already in
   the route's order** — `IN_REVIEW`, then `IN_PROGRESS`, then `TODO` (a
   `Ready` or `Not Started` story) in build order — then `BLOCKED`, `OTHER`,
   `NO_STATUS` and the `COMPLETE` count:

**Next up is the story on the first `IN_REVIEW`, `IN_PROGRESS` or `TODO`
   line.** The list is already current; do not run the script again, and do
   not re-read or re-rank the story files:
   an `In Review` story is closed before an `In Progress` one continues — its
   work is written, and `$complete-story` is quick.
   - `IN_REVIEW` → its work is written and waiting to be closed:
     `$complete-story [path]`
   - `IN_PROGRESS` → it is **not** done — whatever the code or commits
     suggest, only `$complete-story` makes a story Complete. Recommend
     `$complete-story [path]` only if the user, `active.md` or the git log says
     its implementation is written; otherwise `$implement-story [path]` to carry on
   - `TODO` → `$implement-story [path]`
   - **a story that deepens a system** (a `TODO` story, or an `IN_PROGRESS` one
     with nothing written yet, whose header reads `> **Build step**: deepen —
     <system>`): look for that system's design doc, `design/gdd/<system>.md`
     (the name lowercased, a leading a, an or the dropped, spaces as hyphens:
     `shop.md` for "a shop"). None there → Next up is `$design-game-system <system>`
     first, and say why in one plain line: "Story NNN builds <system> out in
     full, and there is no design for it yet. `$design-game-system <system>` writes
     one, for this one system, so the story is built from your choices and not
     the AI's guesses." The story goes first under Coming up after that. The doc
     is there → `$implement-story [path]` as for any story, with no design line
   - a `BLOCKED` story → name it and its blocker; it is never Next up
   - **no `IN_REVIEW`, `IN_PROGRESS` or `TODO` line, but `BLOCKED`, `OTHER` or
     `NO_STATUS` lines remain** → nothing can be built next, and the build
     order is **not** done. Name each of those stories with its status as
     written, and a blocked story's blocker (read it from that story's file).
     Next up is clearing the first of them: resolve its blocker, or give an
     `OTHER` or `NO_STATUS` story a `Status:` line the route reads (`Ready`
     once it can be built)
   - **every story `Complete` (or `Done`)** → the brief's build order is done.
     Say so, and offer three ways on: play the build; the next feature: on a grown game, `$prototype` builds it, one feature a sitting; otherwise
     say what to add next, in your own words, and `$create-stories` adds it to the brief's Features
     (with your yes) and makes its stories; or, if the game has outgrown a one-page
     brief, `$project-settings` to raise `modes.rigor`.

   **A game past the light path's size.** With stories, read the brief's Features
   list (count its `[x]` and `[ ]` items, not a cut `[-]`) and its Skeleton line, if
   it has one. The game has outgrown the light path when `M` on the `COMPLETE`
   line is 9 or more, the Features list has 9 or more items, or the Skeleton line
   names four or more systems. Nine is `<studio-package>/resources/studio/docs/settings-guidance.md` § 4's
   "about 9 systems"; four systems is the brief's own mark for a systemic game.
   Then add the **Studio mode** line to the `minimal` shape in Step 7, naming the
   count that passed. It is a suggestion: Next up stays the story, and nothing
   waits on it. Show it once: only while the `COMPLETE` line reads `0 of M` (no
   story built yet, when switching costs least), and never twice in one
   conversation. Once it shows, leave out Step 9's rigor line.

**At `minimal`, never present any of these as required or as a blocker:** the
game concept doc, art bible, systems map, GDDs, `$create-epics`, a sprint plan,
`$check-stage-readiness`, or sprint close-out (`$smoke-check`, `$run-qa-cycle`,
`$retrospective`). The brief replaces the design documents and its build order
replaces the sprint plan (`<studio-package>/resources/studio/docs/workflow-modes.md` — `minimal` floor).
Every one of them still runs if the user asks for it; mention one only when the
user's argument asks about it. The one exception is a deepen story's design doc
above: one system's, named before that story only.

Then skip Steps 5 and 8, and present with the `minimal` shape in Step 7.

---

## Step 5: Find Position and Identify Next Steps

From the completion data, determine:

1. **Last confirmed complete step** — the furthest completed required step
2. **Current blocker** — the first incomplete *required* step (this is what the
   user must do next)
3. **Optional opportunities** — incomplete *optional* steps that can be done
   before or alongside the blocker. **Surface these per the workflow tier**: at
   `full`, list all of them; at `standard`, list an optional doc only if it is
   required for the current system/phase (do not flag genuinely-optional docs as
   gaps). At `minimal` this step does not run — Step 4m replaces it
4. **Upcoming required steps** — required steps after the current blocker
   (show as "coming up" so user can plan ahead)

If the user provided an argument (e.g. "just finished design-review"), use that
to advance past the step they named even if the artifact check is ambiguous.

**A design with nothing to play.** When `design/gdd/` holds a `.md` file and
Glob finds no `prototypes/*/index.html`, check `engine.name` in `project.yaml`:

- No engine set, or `web`: `→ Next up` is a playable first, `$prototype` built
  from their concept doc (`$prototype design/gdd/game-concept.md`; with no
  concept doc, the GDD that describes the whole game). Say in one line: "Your
  design documents stay the source of truth; the brief `$prototype` writes is
  only a summary for the build." The blocker found above goes first under
  "Coming up after that", with `$assess-project-stage` and `$audit-existing-game` after it.
- An engine other than `web`: the blocker stays `→ Next up`. Add under "Also
  available" that `$prototype --path html` is the fast option: a browser sketch
  of the core game, thrown away when the engine build starts.

---

## Step 6: Check for In-Progress Work

If `active.md` shows an active task or epic:
- Surface it prominently at the top: "It looks like you were working on [X]"
- Suggest continuing it or confirm if it's done

---

## Step 7: Present Output

Keep it **short and direct**. This is a quick orientation, not a report.

```
## Where You Are: [Phase Label]
Studio mode (`workflow: [value]`): the design documents, delegated agents and specialist workflows. It fits a team, a long project, or someone who wants the paperwork.

**In progress:** [from active.md, if any]

### ✓ Done
- [completed step name]
- [completed step name]

### → Next up (REQUIRED)
**[Step name]** — [description]
Command: `[/command]`

### ~ Also available (OPTIONAL)
- **[Step name]** — [description] → `/command`
- **[Step name]** — [description] → `/command`

### Coming up after that
- [Next required step name] (`/command`)
- [Next required step name] (`/command`)

---
Approaching the **[next stage]** stage gate → run `$check-stage-readiness` when ready.
```

The studio-mode line under the heading labels the path and changes no step.

**At `minimal`** use this shape instead — no phase label, no gate line. `N`
counts only stories whose status line says `Complete` or `Done`, and only those
go under ✓ Done. `N` and `M` are the two numbers on the `COMPLETE` line; it
names no finished story, so ✓ Done gives their count, not their titles:

```
## Where You Are: Minimal path — [N] of [M] stories complete

**In progress:** [from active.md, if any]

### ✓ Done
- Engine: [engine] · Game brief · [N] stories

### → Next up
**[Story NNN: title]** — [what it delivers]
Command: `$complete-story [story-path]` for an In Review story, or an In Progress one whose work is written; otherwise `$implement-story [story-path]`, or `$design-game-system <system>` first for a deepen story whose system has no design doc (Step 4m), with its one line of why

### Coming up after that
- [the next Ready stories in build order, at most 3]

### ~ Studio mode (only when Step 4m's size check passed)
[M stories / N features / N systems]: past the size one brief fits. Studio mode adds a design doc per system and architecture decisions; `$project-settings` switches it on. Optional: the stories build as they are either way.
```

A grown game with no stories: the heading reads `Minimal path — grown game, [N] of [M] Features
built` (the brief's `[x]` and `[ ]` lines), ✓ Done names the grow, and Next up is the next
feature, with `$prototype` as its command.

**Formatting rules:**
- `✓` for confirmed complete
- `→` for the current required next step (only one — the first blocker)
- `~` for optional steps available now
- Show commands inline as backtick code
- If a step has no command (e.g. "Implement Stories"), explain what to do instead of showing a slash command
- For MANUAL steps, ask the user: "I can't tell if [step] is done — has it been completed?"

Verdict: **COMPLETE** — next steps identified.

---

## Step 8: Gate Warning (if close)

Skip this step at `minimal` — the minimal path has no stage gates.

After the current stage's steps, check if the user is likely approaching a gate:
- If all required steps in the current stage are complete (or nearly complete),
  add: "You're close to the **[Current] → [Next]** gate. Run `$check-stage-readiness` when ready."
- If multiple required steps remain, skip the gate warning — it's not relevant yet.

---

## Step 9: Escalation Paths

After the recommendations, if the user seems stuck or confused, add:

```
---
Need more detail?
- `$assess-project-stage` — full gap analysis with all missing artifacts listed
- `$check-stage-readiness` — formal readiness check for your next stage
- `$start` — re-orient from scratch
- `$project-settings` — if the process feels mismatched to your project, adjust
  `modes.rigor`. Apply the change-triggers in
  `<studio-package>/resources/studio/docs/settings-guidance.md § 4`: a **lower** tier when the user sounds
  overwhelmed by process (and rigor isn't already `minimal`), or a **higher** tier
  when the project has outgrown it (many systems, or in Production on
  `workflow: minimal`)
```

Only show this if the user's input suggested confusion (e.g. "I don't know", "stuck",
"lost", "not sure"). Don't show it for simple "what's next?" queries. Show the
`$project-settings` rigor line only when a `settings-guidance.md § 4` trigger actually
fires — the user sounds overwhelmed (and rigor isn't already `minimal`), or the
project has outgrown its tier — not on every confused query. At `minimal`, leave
out the `$check-stage-readiness` line: the minimal path has no stage gates (Step 4m).

---

## Collaborative Protocol

- **Never auto-run the next skill.** Recommend it, let the user invoke it.
- **Ask about MANUAL steps** rather than assuming complete or incomplete.
- **Match the user's tone** — if they sound stressed ("I'm totally lost"), be
  reassuring and give one action, not a list of six.
- **One primary recommendation** — the user should leave knowing exactly one thing
  to do next. Optional steps and "coming up" are secondary context.
