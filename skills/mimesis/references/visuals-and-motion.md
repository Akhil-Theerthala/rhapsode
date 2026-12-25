# Visual direction, motion choreography, and Remotion routing

Read this reference in Stage 1 to set `presentation.styleBrief`, in Stage 3 to author scenes, anchors, visual beats, and transitions, and in Stage 5 before building in Remotion.

Every lesson targets **clean frame** cinema: full-bleed 16:9 visual storytelling (3Blue1Brown, Vox, Cleo Abram, Apple Keynote editorial craft) that amplifies a **presenter voice** rather than boxing it into slideware.

## Clean frame contract

Build every shot as an uncluttered editorial stage grounded in Mayer's *Multimedia Learning* (Coherence $d=0.86$, Redundancy $d\approx0.86$, Signaling $g^+=0.53$, Temporal Contiguity $d=1.22\text{–}1.31$, Segmenting $d=0.67$) and Tufte's data-ink ratio:

- **One focal visual per beat** with **35–45% open negative space** so the eye lands immediately on what the voice explains.
- **Progressive on-canvas reveals**: rules, steps, and diagram pieces enter on their spoken cue (`cues[]`), do their visual job, and dim to 25–35% opacity when the beat moves on.
- **Minimal on-screen text**: `onScreen: ""` is the default when the visual carries the beat. Add a crisp anchor label (`<= 6` words) directly beside the element it names only when a term, equation, or value sharpens comprehension. Never transcribe spoken sentences onto the canvas.
- **Chapter signaling**: announce chapter shifts with a brief full-bleed `title-card` (1.2–2.0 s) or clean kinetic wipe that leaves the stage completely clear afterward.

### Hard zero-HUD guardrail (`presentation.chrome: "none"`)

`check_plan.py` strictly enforces `presentation.chrome === "none"`. Final video pixels carry only the visual explanation—never player chrome or web-card wrappers (anchor IDs or frame counters are permitted only behind `debug={true}` in throwaway Stage 5 greybox strips):

- Zero progress bars, scrubbers, timeline tracks, clocks, elapsed timestamps, or `CAPTIONS ON`/`CC` badges.
- Zero persistent `SCENE X/Y` or `CHAPTER X/Y` counters, chapter steppers, corner slugs, header/footer trays, or persistent reference panels.
- Zero multi-sentence procedure cards, boxes-inside-boxes dashboard layouts, uniform rounded SaaS cards, tracked ALL-CAPS eyebrows, or `A · B · C` metadata strings.

## Art direction brief and `spine.json::visualHandoff` (Stage 1 / Stage 3)

Lock visual identity before Stage 5 and store a concise summary in `record.md` and `plan.json` (`presentation.styleBrief`). When ingesting a Tier A `.lesson/<slug>/spine/spine.json` containing optional `visualHandoff`:

- **Carry over verbatim:** visual metaphors (`metaphors[].id` -> `continuity[].id`, `visualToken`), semantic `symbolRoles` color bindings, and display/body/mono font families (loaded via `@remotion/google-fonts`).
- **Recalibrate for 4:2:0 video & `>= 7:1` contrast:** keep the same hue family while adjusting luminance so primary ink clears `>= 7:1` (WCAG AAA) and focal accents clear `>= 4.5:1` on the video `ground`. Discard all web chrome (`paper-2` containers, card borders, `Fig n` frames, 8–12 px web font ramps).

When designing fresh, lock a subject-grounded **4-token palette** (`ground`, crisp primary `ink`, `muted` secondary, and **one** semantic focal `accent`) plus one expressive display face and one clean body/mono face.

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

## Broadcast-safe 1080p craft floors (ITU-R BT.709-6 / 4:2:0 / EBU R 95)

YouTube transcodes all uploads to **YUV 4:2:0** (one chroma sample per 2×2 pixel block) using BT.709 luma ($Y' = 0.2126 R' + 0.7152 G' + 0.0722 B'$), and mobile/embedded players downscale 1080p frames to ~0.4×:

- **Typography floor (1920×1080):** headlines **`72–110 px`**, focal anchor labels **`42–58 px`**, smallest diagram annotation **`>= 28–32 px`** hard floor; apply `font-variant-numeric: tabular-nums` on animated counters/values; pass the Squint Test (one unmistakable typographic boss per frame).
- **Contrast & 4:2:0 stroke floors:** primary ink **`>= 7:1`** luma contrast; focal colored text/strokes **`>= 4.5:1`** (never put low-luma saturated red/blue directly on dark grounds); structural strokes **`>= 2.5 px`** and colored focal arrows/paths **`>= 3.5 px`** (spanning a full 2×2 chroma block). Render final encodes with **`npx remotion render --color-space=bt709 --image-format=png`** so BT.709 color conversion and tagging happen before H.264 encode (avoiding video re-encodes during audio mastering).
- **EBU R 95 / SMPTE ST 2046-1 safe areas (1920×1080):** Action Safe (93%) `67 px` L/R, `38 px` T/B; **Title Safe (90%) `96 px` L/R, `54 px` T/B**; keep the bottom **`140–160 px`** clear of critical diagram labels so YouTube controls, sidecar SRT, or burned subtitles never collide.
- **Visual rhythm & motion physics (30 fps):** evolve visual state every **4–7 s** (`<= 7000 ms` drought ceiling); start reveals **4–8 frames** ahead of `cueStartFrame` (so motion leads spoken cue onset, settling cleanly by `cueFrame`/`settledFrame`); micro-reveals `8–14 f`, diagram builds `12–22 f`, camera moves `18–32 f`, `title-card` `36–60 f`; stagger siblings **2–4 frames**; enforce Rule of One Moving Focus and **Snap-then-Hold** (`0.4–1.0 s` build + still absorption).
- **Audio-visual SFX sync & exact gain math:** place airy swishes **4–8 frames ahead** of `cueStartFrame`; land dry taps/chimes on exact impact/settle frames; convert `volumeDb` to Remotion `<Audio volume>` with **`Math.pow(10, volumeDb / 20)`** (room tone default `-22 dB` ≈ `0.079` linear gain; micro-SFX `-14` to `-22 dB` ≈ `0.200–0.079`).

## Skill routing: the 16:9 Cinema Adapter

| Skill owner | How Mimesis applies the 16:9 Cinema Adapter |
|---|---|
| `rhapsode` | Owns `.lesson/<slug>/spine/` verified claims and optional `visualHandoff`; keep spine files read-only. |
| `remotion-best-practices` | **Always load** in Stage 5; follow router to `remotion-markup`, `remotion-captions` (`burned` only), `remotion-studio`, `remotion-render`. |
| `frontend-design` | **Always apply** for Stage 1/5 art direction with **zero web-UI chrome** (no navbars, cards, scrollbars, badges; `>= 35–45%` open space, `>= 7:1` contrast, EBU Title Safe). |
| `diagram-design` | Use `size: slide-16x9`, `detail: simplified` (`<= 7` nodes), **strip standalone HTML wrapper/headers/cards/dotted paper**, scale type `>= 28–32 px`, thicken strokes `>= 2.5 px` / `>= 3.5 px`, export clean semantic `<g>` layers for frame-driven progressive reveals. |
| `anatomy` | **Strip all web-card chrome** (`plateHtml`, `Fig n`, title/hint/readout bars, caption footer); render full-bleed on video `ground`, thicken silhouette strokes `>= 2 px`, drive model deterministically from `useCurrentFrame()` (no `requestAnimationFrame`). |
| `text-to-speech` / `sound-effects` | Provider references for `eleven_v4` and `eleven_text_to_sound_v3`; execute all API calls through `scripts/narrate.py`. |

## Stage 5 Remotion build contract & two-pass workflow

1. Bootstrap `video/src/` from [remotion-starter](assets/remotion-starter/README.md) (`types.ts`, `Root.tsx`, `LessonComposition.tsx`, `AudioTrack.tsx`, `CaptionsLayer.tsx`, `SceneVisual.tsx`). Load `remotion-best-practices` + `remotion-markup` and apply the 16:9 Cinema Adapter. Preserve user edits in existing Remotion files.
2. Drive every scene window (`durationFrames`), dialogue clip (`lines[].audioFile`, `speechStartFrame`), pre-cue beat (`cueStartFrame`, `cueFrame`, `onScreen`), `roomTone`, and `sfxEvents` (`startFrame`, `audioFile`, `volumeDb` -> `Math.pow(10, volumeDb / 20)`) directly from `timeline.json`—**never import `plan.json` into Remotion code**. Keep `<Audio>` tracks on the absolute timeline outside overlapping `<TransitionSeries>` sequences; render persistent continuity anchors composition-wide. Sync `narration/` + `sfx/` into `video/public/` and `captions.srt` into `videos/<slug>.srt` via `python3 "<mimesis-dir>/scripts/qa_video.py" --sync-assets plan.json --remotion-dir video`.
3. Render `<CaptionsLayer>` **only** when `timeline.captionMode === "burned_in"` (clean floating 2-line max subtitles in the bottom safe zone, zero tray/badge). In `"sidecar"` or `"off"` mode, render zero caption pixels.
4. Animate strictly via `useCurrentFrame()` + `interpolate()` (never CSS transitions): default `Easing.spring({damping: 200})` for settles, `Easing.bezier(0.16, 1, 0.3, 1)` for camera moves, `output: 'perceptual-scale'` for zooms.
5. **Two-pass previsualization:** (a) Greybox animatic from real `timeline.json` + audio; capture settled beats and 3-frame transition strips via `qa_video.py --contact-sheet plan.json --remotion-dir video --composition <id> --out-dir qa/greybox/` (`debug={true}` allowed here only), plus sound-only listen and muted watch. (b) Full **clean frame** build with `debug` off; capture and audit `qa/final/` contact sheets before opening Remotion Studio. Render final MP4 only when explicitly requested, using `npx remotion render <id> ../../../videos/<slug>.raw.mp4 --color-space=bt709 --image-format=png`.
