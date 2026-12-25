# Scenes, continuity, and timing

Read this reference in Stage 3 and before any visual review. Plan the visual world before animation. Lock speech before animating to it.

## Units

Use these units consistently across the script, plan, and Remotion project.

| Unit | Meaning |
|---|---|
| Beat | One narrative unit, usually 30 to 90 seconds and one row of the segment map |
| Line | One screenplay row with a stable ID and one visible state change, usually one to three sentences |
| Scene | One visual world and one question, usually one to five lines |
| Shot | One camera framing inside a scene |
| Slide | A full-frame replacement that shares nothing with what came before. Treat it as an anti-pattern. |

Each line names a kind, an anchor, a visual action, a state change, and an invariant. If a line has no state change, give it a text or highlight change. A deliberate recap hold is the only exception.

Group lines into a scene while they share an anchor and layout. Start a new scene when the view of the anchor needs a transition or a new question begins. Write the boundary as one sentence that states the relation between the scenes.

## Continuity stack

Continuity comes from one persistent visual object that keeps its identity while the camera, state, or representation changes around it. For abstract material, make the concept the setting and change one attribute at a time.

| Level | Device | Rule |
|---|---|---|
| 1 | Persistent anchor | Use one array, tree, graph, number line, or state diagram. Render it once and vary its state. |
| 2 | Continuous camera | Move attention inside one world instead of replacing the frame. |
| 3 | Stable state identity | Keep object roles, colors, symbols, and positions stable. Color follows role, not decoration. |
| 4 | Action continuity | Let an action finish into the next state instead of restarting after a cut. |
| 5 | Shared-element match cut | Preserve a carrier across a scale, role, or representation change, such as a loop becoming a recursion tree. |
| 6 | Type and label system | Use type to label, not transcribe. Keep names, units, and symbols fixed. |
| 7 | Sound bridge | Keep narration continuous across picture changes. Never cut speech mid-word. |
| 8 | Rhythm and callback | Return to the opening anchor with a changed state. Vary line length. |

Give every continuity entity one row in `plan.json`: an id, a learner-facing label, allowed symbols, and a visual token. A visual token is the shared name a Remotion component reads. The same id must name the same object in every scene.

Register every line anchor in `plan.json`. Every line anchor must appear in its scene enter or exit state. Every transition carrier must be a registered continuity id.

Use these anti-patterns as review flags:

- A new background on every step.
- A full-frame fade between every step.
- Layout positions reassigned from scene to scene.
- Decorative motion during a definition.
- Two names or symbols for one object.
- Captions that move or change during a transition.
- Continuity that hides a new definition or edge case.

Signaling matters. Make the new rule, boundary, or edge case visible. Continuity should keep the setting stable while the idea changes.

## Transitions carry meaning

Every transition must assert a relation that the narration also makes. Prefer the weakest transition that carries that relation. If a hard cut preserves the relation, use the hard cut.

In `plan.json`, each scene after the first has one `transitionIn` record with `kind`, `meaning`, `carrier`, and `ms`. A hard cut has `ms` 0. A non-cut transition has positive `ms` and overlaps the previous scene.

| `kind` | Relation it asserts | Use when |
|---|---|---|
| `cut` | "Now this, same thread." | Default between steps of one argument. State changes on the same anchor. |
| `camera` | "Same world, look here now." | Attention moves between parts of one anchor layout. |
| `match` | "Same thing, new view or role." | Representation change, equivalence, or scale change through a shared carrier. |
| `morph` | "This shape becomes that shape by these steps." | The concept is a continuous transformation with truthful intermediate states. |
| `push` | "Next item in this order." | Literal spatial or temporal order, such as the next layer or cell. |
| `dissolve` | "Same place, time passed." | A time skip or simple before-and-after view. Keep it short. |
| `wipe` | "A front sweeps across and replaces the old view." | Sweep geometry means something, such as scan direction or flood fill. |
| `type` | "We name this now." | A definition or term arrives as a label on the anchor. |
| `sound` | "The voice carries across the picture change." | Most narrated scene boundaries. Pair with a visual carrier where possible. |

Accept a transition only when all five checks pass:

1. The relation can be written in one sentence.
2. At least one carrier exists and keeps its identity on both sides.
3. Every mid-transition frame is truthful to the concept.
4. The midpoint stays readable and no text moves while it is being read.
5. The transition starts after the prior hold and finishes by the next landing word.

Vary transitions at consecutive boundaries unless the relation repeats intentionally. Use a morph only when every intermediate frame depicts a real step. Otherwise use a cut.

## State in the plan

`plan.json` is the single machine source of truth after Stage 3. The plan holds authored choices and measured data. Keep timing in this plan alone.

- Each scene has `startMs`, `endMs`, `enter`, `exit`, and optional `reset`.
- Scene 1 starts at 0. Each later scene starts at the previous `endMs` minus its `transitionIn.ms`.
- A later scene inherits the previous exit state. A different enter state needs a hard cut or `reset: true`.
- Each line stays inside one scene and has a start and end in milliseconds.
- Line windows never overlap across scenes or lines.
- The final `endMs` must match `targetSeconds` within `toleranceSeconds`.
- Every claim, anchor, carrier, and continuity key must exist in its registry.

Use frames only through one pure timeline builder. Read the measured plan, convert milliseconds to frames once, and let Remotion metadata, scenes, and captions consume that derived timeline. Keep authored text, timings, captions, and audio in the plan. Visual style edits in the Studio may stay in project code when they do not change meaning or timing.

Prefer one continuous narration track or adjacent per-line clips with no gap across a hard cut. The picture may cut while the voice carries the sentence. Read the Remotion routing document for implementation mechanics.

## Time visuals to words

Give each line five clock marks on the narration timeline: speech start, motion start, landing word, speech end, and guard. The plan stores the cue word. The timeline builder derives the marks.

| Event | Starting budget |
|---|---|
| Small state change | 8 to 16 frames at 30 fps |
| Medium move | 16 to 30 frames |
| Large camera or layout move | 30 to 60 frames |
| Motion lead before the cue word | 4 to 12 frames, so motion is underway as the word lands |
| Hold after a state change | 15 to 30 frames |
| Hold after a definition, derivation, or answer | 30 to 75 frames |
| Gap between sentences | 6 to 12 frames |
| Prediction silence after a question | 30 to 60 frames |
| J-cut or L-cut overlap for separate clips | 4 to 10 frames |

Set the landing mark at the end of the cue word. Start animation before the word so the change is already visible when the learner hears it. Hold still after the change. Use silence at the biggest reveal or question, not on decorative transitions. Captions must not straddle a transition midpoint or landing frame.

Treat these values as calibration starting points. Check them against the encoded audio.

## Previz before full animation

Use the smallest previsualization pack that answers the open timing and continuity questions.

1. **Beat board table.** Write one row per line with anchor, state change, invariant, and cue. The beat board is the first place to catch a line with no visible change.
2. **Greybox animatic.** Use the real plan, real narration, real type sizes, and flat placeholder shapes. Omit decorative motion. For abstract topics, still frames at each line landing can serve as the storyboard.
3. **Boundary strip.** Capture three stills at each scene boundary: last frame of scene A, transition midpoint, and first frame of scene B. Overlay anchor ids and check that the carrier stays in place.

Run two diagnostic watches before full animation.

- **Sound-only listen.** Write down the argument as you hear it. Missing links belong in the script or narration.
- **Muted greybox watch.** Write down the argument as you see it. If the frames look like unrelated slides, fix continuity or transitions before adding polish.

Start full animation only after the script IDs, state transitions, transition criteria, cue landing, and hold budget pass.

## Handoff to Remotion

Pass these items to the Remotion builder:

- the locked `plan.json`
- `captions.json` and the SRT sidecar
- narration files and their measured line windows
- continuity entities and shared anchor components
- the timeline builder contract and composition id
- the explicit render intent

The builder returns implementation notes about any API constraint that changes scene or transition durations. Any such change returns to `plan.json`, increments `timing.lock`, and reruns the plan check before render.
