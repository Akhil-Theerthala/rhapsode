# Scenes, continuity, and timing

Read this reference in Stage 3 before building `plan.json`, in Stage 5 before animation, and in Stage 6 before the continuity review. Authors write holds, roles, cue words, and states. One checker derives every millisecond and frame.

## Units

Use these units consistently across the record, script, plan, and Remotion project.

| Unit | Meaning |
|---|---|
| Chapter | One main idea, one question, one Feynman cycle, and at least one check line |
| Line | One screenplay row with a stable ID, a role, and one visible state change |
| Scene | One visual world and one question, usually one to five lines |
| Shot | A framing choice inside a scene, recorded as `framing` when it matters |
| Slide | A full-frame replacement that shares nothing with what came before. Treat it as an anti-pattern. |

A long lesson has as many chapters and scenes as the content needs. Effort sets no scene quota.

Each line names a kind, role, anchors, visual action, state change, invariant, cue word, lead-in, and hold. If a line has no visible state change, give it a text or highlight change. A deliberate recap hold is the only exception.

Group lines into a scene while they share an anchor and layout. Start a new scene when the view of the anchor needs a transition or a new question begins. Write each boundary as one sentence that states the relation between the scenes.

## Coverage before visuals

Every scene belongs to one chapter. Every chapter has at least one scene and at least one line with role `check`. The checker refuses a chapter without a check and a check line with less than 3 seconds of hold.

A chapter check must be visible and answerable from the chapter. Do not call a recap sentence a check.

## Continuity stack

Build continuity around one persistent visual object that keeps its identity while the camera, state, or representation changes around it. For abstract material, make the concept the setting and change one attribute at a time.

| Level | Device | Rule |
|---|---|---|
| 1 | Persistent anchor | Use one array, tree, graph, number line, or state diagram. Render it once and vary its state. |
| 2 | Persistent reference panel | Keep concise rules, a notation matrix, or a mapping formula visible when procedures recur. Register it as a continuity entity and reserve space. |
| 3 | Continuous camera | Move attention inside one world instead of replacing the frame. |
| 4 | Stable state identity | Keep object roles, colors, symbols, and positions stable. Color follows role, not decoration. |
| 5 | Action continuity | Let an action finish into the next state instead of restarting after a cut. |
| 6 | Shared-element match cut | Preserve a carrier across a scale, role, or representation change, such as a loop becoming a recursion tree. |
| 7 | Type and label system | Use type to label and state rules, not transcribe narration. Keep names, units, and symbols fixed. |
| 8 | Sound bridge | Keep narration continuous across picture changes. Use `audioOverlapMs`, separate from picture overlap. |

A persistent reference panel carries short labels, rules, or notation rows. Register it as a continuity entity and keep it clear of captions and the anchor.

Give every continuity entity one row in `plan.json`: id, learner-facing label, allowed symbols, and a visual token. A visual token is the shared name a Remotion component reads. The same id must name the same object in every scene.

Register every line anchor in `anchors`. Every anchor must appear in its scene enter or exit state. Every non-cut transition needs a registered carrier that exists on both sides of the boundary. A cut also needs a registered carrier unless `reset` is true.

Review flags:

- A new background on every step.
- A full-frame fade between every step.
- Layout positions reassigned from scene to scene.
- Decorative motion during a definition.
- Two names or symbols for one object.
- Captions that move or change during a transition.
- Continuity that hides a new definition or edge case.
- A cross-notation label that contradicts the notation contract.

Signaling matters. Make the new rule, boundary, or edge case visible. Continuity keeps the setting stable while the idea changes.

## Transitions carry meaning

Every transition must assert a relation that the narration also makes. Prefer the weakest transition that carries the relation. If a hard cut preserves the relation, use the hard cut.

In `plan.json`, each scene after the first has one `transitionIn` record with `kind`, `meaning`, `carrier`, `ms`, and optional `audioOverlapMs`. A hard cut has `ms` 0. A non-cut transition has positive `ms` and overlaps the previous scene.

| `kind` | Relation it asserts | Use when |
|---|---|---|
| `cut` | "Now this, same thread." | Default between steps of one argument. State stays the same unless `reset` is true. |
| `camera` | "Same world, look here now." | Attention moves between parts of one anchor layout. |
| `match` | "Same thing, new view or role." | Representation change, equivalence, or scale change through a shared carrier. |
| `morph` | "This shape becomes that shape by these steps." | The concept is a continuous transformation with truthful intermediate states. |
| `push` | "Next item in this order." | Literal spatial or temporal order, such as the next layer or cell. |
| `dissolve` | "Same place, time passed." | A time skip or simple before-and-after view. Keep it short. |
| `wipe` | "A front sweeps across and replaces the old view." | Sweep geometry means something, such as scan direction or flood fill. |

Keep two relations outside `transitionIn.kind`:

- **Type label:** A term arrives on the anchor as a line-level visual action timed to its cue word. A type label is not a scene overlap.
- **Sound bridge:** A non-speech narration bed or room tone crossfades across a boundary for `audioOverlapMs`. A hard cut can have an audio bridge. The timeline emits `audioBridgeStartMs` and `audioBridgeEndMs` centered on the transition midpoint. Keep the bridge within both adjacent scene durations and inside the video timeline. The bridge never moves speech starts, captions, or scene timing.

Accept a transition only when all five checks pass:

1. The relation can be written in one sentence.
2. At least one carrier exists and keeps its identity on both sides.
3. Every mid-transition frame is truthful to the concept.
4. The midpoint stays readable and no text moves while it is being read.
5. The transition starts after the prior hold and finishes by the next landing word.

Vary transitions at consecutive boundaries unless the relation repeats intentionally. Use a morph only when every intermediate frame depicts a real step. Otherwise use a cut.

## State model

`plan.json` is the single authored source after Stage 3. The plan holds chapters, scenes, lines, roles, holds, cues, anchors, states, and narration metadata. `timeline.json` is derived and never edited by hand.

- Each scene has `enter` and `exit` maps from continuity id to state token.
- A later scene's `enter` inherits the previous `exit` state.
- A `cut` boundary preserves state unless `reset: true`.
- A non-cut transition may change only its `carrier` state. Every other continuity state stays equal.
- With `reset: true`, the scene may change any state.
- A line's anchors must appear in its scene enter or exit state.

The checker enforces these rules. A match cut can therefore change the carrier from `window: full` to `window: middle-check` while every other entity keeps its state.

## Derived timing model

Authors never write line start or end times. `check_plan.py` derives them from the plan.

Each line has:

- `role`: `hook`, `claim`, `definition`, `example`, `contrast`, `step`, `check`, or `recap`.
- `leadInMs`: hold before speech starts inside the line window. Default 0.
- `holdAfterMs`: hold after speech ends. Required, non-negative.
- `cue`: the word or phrase where the visual change lands.
- `cueOccurrence`: optional 1-based occurrence when a cue appears more than once. Default 1.

Each scene has `tailMs`, a hold after its last line. Default 0.

The timeline builder computes:

1. Scene start: 0 for the first scene, then previous end minus `transitionIn.ms`.
2. Line window start: current cursor inside the scene.
3. Speech start: line window start plus `leadInMs`.
4. Speech end: speech start plus estimated or measured speech duration.
5. Line window end: speech end plus `holdAfterMs`.
6. Next line cursor: line window end.
7. Scene end: last line window end plus `tailMs`.
8. Cue landing: speech start plus `cueMs` from narration, or proportional word position in estimated timing.

The five clock marks map as follows: `speechStartMs`, motion lead from `cueLandMs`, `cueLandMs`, `speechEndMs`, and line end as the guard. Motion begins before the landing word so the change is underway when the word lands.

| Event | Starting budget |
|---|---|
| Small state change | 8 to 16 frames at 30 fps |
| Medium move | 16 to 30 frames |
| Large camera or layout move | 30 to 60 frames |
| Motion lead before the cue word | 4 to 12 frames |
| Hold after a state change | 15 to 30 frames |
| Hold after a definition, derivation, or answer | 30 to 75 frames |
| Gap between sentences | 6 to 12 frames |
| Check hold after a prediction question | At least 3 seconds, around 90 frames |
| J-cut or L-cut audio bridge | 4 to 10 frames, stored in `audioOverlapMs` |

Speech intervals may not overlap across lines or scenes. Line windows may overlap during a transition hold, but spoken audio never overlaps. Captions may not straddle a transition midpoint.

Treat these values as calibration starting points. Check them against the encoded audio and timeline.

## Build the plan

Start from `assets/plan.example.json` and `assets/script.example.md`.

1. Declare chapters with question, main idea, and `checkLineIds`.
2. Assign every scene to one chapter and list its enter and exit states.
3. Give every line a role, anchors, evidence tags, cue, lead-in, hold, and visual state change.
4. Set transition kind, meaning, carrier, visual overlap, and optional non-speech audio bridge.
5. Run the plan-stage checker and write `timeline.json`. Confirm no speech interval straddles a transition midpoint.

## Previsualization

Previsualization has two stages because the greybox needs final voice timing or silent captions.

1. **Beat board, Stage 3:** one row per line with role, anchor, state change, invariant, and cue. Catch lines with no visible change before building.
2. **Greybox animatic, Stage 5:** use the real plan, timeline, captions, and narration with flat placeholder shapes. Omit decorative motion.
3. **Boundary strip, Stage 5:** capture three stills at each non-cut boundary. Use the last frame, midpoint, and first frame. Overlay anchor ids.
4. **Contact sheet, Stage 5 and 6:** use `sampleFrames` from `timeline.json`. The list holds one frame per scene start, every transition midpoint, and the final frame. Review labels against the notation contract.

Run these reviews before full animation:

- **Sound-only listen, when audio exists:** write the argument as heard. Missing links belong in the script or narration.
- **Muted greybox watch:** write the argument as seen. If frames look like unrelated slides, fix continuity or transitions before polish.
- **Fresh-context retell:** give the Spoken column alone to a fresh context and ask for the through-line and chapter checks.

Without user review of voice and final watch, mark delivery provisional.

## Handoff to Remotion

[Routing](routing.md) owns the Remotion contract and the loading order. Pass these items to the builder: `plan.json`, `timeline.json`, captions, narration files or silent timing, continuity entities, composition id, render intent, and output path.
