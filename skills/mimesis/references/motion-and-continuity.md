# Motion, continuity, and visual beats

Read this reference in Stage 3 to author scenes, anchors, visual beats, cues, and transitions. Art direction is locked in Stage 1. Remotion build rules are in Stage 5.

## Visual beat palette (`visualBeat`)

Vary `visualBeat` across scenes for visual pattern interrupts instead of static slides:

| `visualBeat` | Editorial job | Motion treatment |
|---|---|---|
| `kinetic-type` | Cold-open hook, sharp thesis, or vocal punchline | Full-bleed bold typography on open canvas; zero boxes |
| `diagram-build` | Introduce a structure, graph, array, or equation | Stroke-draw paths and spring pieces in one by one on cue |
| `spotlight-push` | Isolate one active node, edge, or term | Smooth `perceptual-scale` zoom onto subject; context dims to 25–35% |
| `contrast-split` | Compare naive vs. true model, before vs. after | Side-by-side layout separated by negative space or one hairline |
| `metaphor-motion` | Show a physical or analogical mechanism | Continuous physical motion synced to presenter cadence |
| `pause-prompt` | Lean-in prediction or reflection moment | Crisp visual cue (subtle pulsing `?` or bracket) on focal object |
| `title-card` | Chapter opener | Full-bleed editorial chapter title for 1.2–2.0 s, then clear |
| `reveal` | Payoff, solved value, or transformed state | Decisive single-element state flip landing on cue word |

## Continuity, multi-cue beats, and transitions

Build continuity around shared **anchor** entities (`continuity[]`) whose identity, semantic colors, and positions stay stable while camera or state evolves. Keep natural speech intact as one **spoken beat** and attach multiple timed reveals via `cues[]` (`[{"word", "occurrence", "visual"}]`); pure narrative bridges may use `cue: null`.

| `transitionIn.kind` | Relation asserted | Speech bridge default (`allowSpeechBridge`) |
|---|---|---|
| `cut` | Next beat in same thread (`ms: 0`) | `true` (except `reset: true`) |
| `camera` | Same visual world, attention moves or zooms | `true` |
| `match` | Same carrier enters a new scale, role, or view | `true` |
| `morph` | Continuous transformation with truthful mid-frames | `true` |
| `dissolve` | Short time skip or before/after in same place | `true` |
| `push` | Explicit spatial or sequential order | `false` |
| `wipe` | Directional sweep carries literal meaning | `false` |

Set `reset: true` only for a genuine visual and audio break. Non-reset `cut` boundaries preserve all anchor states; non-cut transitions may change only their named `carrier` (present on both sides). Use `audioOverlapMs` only for optional non-speech room tone or sound bridges.

- **Transition speech-overlap invariant:** Because an overlapping scene starts at `prevScene.endMs - transitionIn.ms`, adjacent lines never overlap when **`prevLine.holdAfterMs + prevScene.tailMs + nextLine.leadInMs >= transitionIn.ms`**. For example, a `600 ms` `match` transition after a normal line (`holdAfterMs: 200`, `next.leadInMs: 150`) needs `prevScene.tailMs >= 250` (or equivalent padding across those three fields). `check_plan.py` reports the exact millisecond deficit when this invariant is broken.
- **Pause-prompt beats:** Chapter checks are optional (`checkLineIds: []` is valid). When a check is used, the line asks for a shared guess and the hold after it lasts at least `1200 ms`.
- **Caption-safe visuals:** Leave the bottom title-safe band clear for burned subtitles or sidecar controls. Final geometry floors are in the Stage 5 reference.
