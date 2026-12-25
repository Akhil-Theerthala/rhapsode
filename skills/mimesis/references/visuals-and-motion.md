# Visual direction, motion choreography, and Remotion routing

Read this reference in Stage 1 to set `presentation.styleBrief`, in Stage 3 to author scenes, anchors, visual beats, and transitions, and in Stage 5 before building in Remotion.

Every lesson targets **clean frame** cinema: full-bleed 16:9 visual storytelling (3Blue1Brown, Vox, Cleo Abram, Apple Keynote editorial craft) that amplifies a **presenter voice** rather than boxing it into slideware.

## Clean frame contract

Build every shot as an uncluttered editorial stage:

- **One focal visual per beat** with **35–45% open negative space** so the eye lands immediately on what the voice is explaining.
- **Progressive on-canvas reveals**: rules, steps, and diagram pieces enter on their spoken cue, do their visual job, and dim or recede when the beat moves on.
- **Minimal on-screen text**: `onScreen: ""` is the default when the visual carries the beat. Add a crisp anchor label (at most 6 words) only when a name, formula, or value sharpens comprehension. Never transcribe spoken sentences onto the canvas.
- **Chapter signaling**: announce chapter shifts with a brief full-bleed `title-card` (1.2–2.0 s) or a clean kinetic wipe that leaves the stage completely clear afterward.

### Cognitive craft grounding (Mayer multimedia principles)

Clean-frame minimalism is empirical learning science, not decoration:

- **Redundancy**: pairing narration with verbatim on-screen text overloads the visual channel—hence `onScreen: ""` by default and **sidecar captions** for narrated videos.
- **Coherence**: extraneous HUD chrome, decorative cards, and competing music drain working memory—every pixel and sound must serve comprehension.
- **Modality and contiguity**: carry explanation in audio while visuals show structure; place short labels (`<=6` words) directly beside the element they name and sync onset to the spoken cue.
- **Signaling**: guide attention with spotlight dimming (25–35%), progressive stroke draws, and visual hierarchy rather than static walls of information.

### Hard zero-HUD guardrail (`presentation.chrome: "none"`)

Final video pixels carry only the visual explanation—never player chrome or LMS wrappers. Keep all of the following out of final frames (anchor IDs or frame counters are allowed only behind `debug={true}` in throwaway Stage 5 greybox strips):

- Progress bars, scrubbers, or timeline tracks.
- Clocks, elapsed timestamps (`03:55`), or caption status badges (`CAPTIONS ON`, `CC`).
- Persistent `SCENE X/Y` or `CHAPTER X/Y` counters, chapter steppers (`01..08`), or persistent corner slugs (`CH 03`).
- Persistent header/footer chrome trays, persistent reference panels, or multi-sentence procedure cards.
- Boxes-inside-boxes dashboard layouts, uniform rounded SaaS cards, tracked ALL-CAPS eyebrows, and `A · B · C` metadata strings.

## Art direction brief (Stage 1 / Stage 3)

Lock visual identity before Stage 5 and store a concise summary in `record.md` and `plan.json` (`presentation.styleBrief`). Ground every choice in the subject matter rather than a generic dark-mode template:

- **4-token palette**: canvas ground (warm editorial paper or matte cinema ink), crisp primary ink, muted secondary tone, and one semantic focal accent reserved exclusively for the active concept under attention.
- **Typography**: one expressive display face paired with a clean body or monospace face loaded via `@remotion/google-fonts`. Use scale, weight, and spacing for hierarchy instead of boxes and borders.
- **Surface language**: consistent stroke weight and clean negative space; use subtle hairlines or opacity contrast rather than glowing outlines or nested cards.

## Visual beat palette (`visualBeat`)

Vary `visualBeat` across scenes so the video carries YouTube pacing and visual pattern interrupts instead of static slides:

| `visualBeat` | Editorial job | Motion treatment |
|---|---|---|
| `kinetic-type` | Cold-open hook, sharp thesis, or vocal punchline | Full-bleed bold typography on an open canvas; zero chrome or boxes |
| `diagram-build` | Introduce a structure, graph, array, or equation | Stroke-draw paths and spring elements in one piece at a time on cue—never pre-dump the full figure |
| `spotlight-push` | Isolate one active node, edge, or term | Smooth `perceptual-scale` camera zoom onto the subject while surrounding context dims to 25–35% opacity |
| `contrast-split` | Compare naive vs. true model, before vs. after | Clean side-by-side layout separated by negative space or a single hairline—no card borders |
| `metaphor-motion` | Show a physical or analogical mechanism | Continuous physical animation synchronized to the presenter's cadence |
| `pause-prompt` | Lean-in prediction or reflection moment | Place a crisp visual cue (e.g., subtle pulsing `?` or bracket) directly on the focal object while the canvas breathes |
| `title-card` | Chapter opener | Full-bleed editorial chapter title for 1.2–2.0 s, then clear completely |
| `reveal` | Payoff, solved value, or transformed state | Decisive single-element state flip or answer landing on the cue word |

## Continuity, multi-cue beats, and transitions

Build continuity around shared **anchor** entities (`continuity[]`) whose identity, colors, and positions stay stable while the camera or state evolves. Register anchors in `plan.json` and track scene `enter`/`exit` states when a persistent visual carries across scenes; leave `anchors: []` on standalone `kinetic-type` or `title-card` beats.

### Multi-cue spoken beats

Keep natural presenter speech intact as one fluid **spoken beat** (one line, one ElevenLabs call) and attach multiple timed visual events via `cues[]` (`[{"word", "occurrence", "visual"}]`). Never chop a conversational paragraph into isolated micro-lines just to trigger separate animations. Pure narrative bridges may use `cue: null`.

### Semantic transitions (`transitionIn`)

Choose the lightest transition that states the real conceptual relation:

| `kind` | Relation asserted | Speech bridge default (`allowSpeechBridge`) |
|---|---|---|
| `cut` | Next beat in the same thread (`ms: 0`) | `true` (except `reset: true`) |
| `camera` | Same visual world, attention moves or zooms | `true` |
| `match` | Same carrier enters a new scale, role, or view | `true` |
| `morph` | Continuous transformation with truthful mid-frames | `true` |
| `dissolve` | Short time skip or before/after in the same place | `true` |
| `push` | Explicit spatial or sequential order | `false` |
| `wipe` | Directional sweep carries literal meaning | `false` |

Set `reset: true` only for a genuine visual and audio break (such as a new chapter world). State rules enforced by `check_plan.py`:

- A scene's `enter` inherits the previous scene's `exit`.
- Non-reset `cut` boundaries preserve all anchor states; non-cut transitions may change only their named `carrier` (which must exist on both sides).
- Keep transitions truthful: the carrier keeps its identity, every mid-transition frame stays conceptually valid, and readable text stays still during motion.
- Use `audioOverlapMs` only for optional non-speech room tone or sound bridges.

### Editorial motion and timing budget (30 fps)

| Event | Starting budget |
|---|---|
| Visual anticipation before vocal `cueFrame` | 4–8 frames |
| Micro-reveal, text highlight, or focal color shift | 8–14 frames |
| Diagram element draw or spring settle | 12–22 frames |
| `spotlight-push` camera move or layout shift | 18–32 frames |
| Editorial `title-card` chapter opener | 36–60 frames (1.2–2.0 s) |
| Gap between linked **spoken beats** | 80–250 ms |
| `pause-prompt` prediction or reflection hold | 1,200–3,500 ms |

### Motion and typography craft floor

- **Visual rhythm**: evolve the visual state every **4–7 seconds**—never hold a frozen canvas `>7 s` under continuous speech.
- **1080p and mobile typography floor**: headlines **`72–110 px`**, focal anchor labels **`42–58 px`**, smallest diagram annotation **`>= 28–32 px`**, contrast **`>= 7:1`**, passing the Squint Test (one unmistakable typographic boss per frame).
- **Motion discipline**: enforce the Rule of One Moving Focus (secondary elements stay still or dim), stagger sibling reveals by **`2–4` frames**, and use **Snap-then-Hold** (`0.4–1.0 s` crisp build followed by still absorption).
- **Audio-visual SFX sync**: place airy transition swishes **`4–8` frames ahead** of `cueFrame` (matching visual anticipation), land dry clicks or chimes on the **exact impact/settle frame**, and lay looping room tone at **`-36` to `-40 dBFS`** (`volume: 0.03–0.06`) underneath narrated timelines.

## Skill routing and ownership

| Concern | Skill owner | How Mimesis uses it |
|---|---|---|
| Verified claims and models | `rhapsode` | Tier C briefs and content defects return to Rhapsode; keep inputs read-only |
| Remotion project, markup, timing, transitions, fonts, preview, render | `remotion-best-practices` | **Always load** in Stage 5; follow its router to `remotion-markup` (timing, transitions, `text-highlights`, `@remotion/google-fonts`), `remotion-captions`, `remotion-studio`, and `remotion-render` |
| Aesthetic direction, palette, and typography | `frontend-design` | **Always apply** for Stage 1/5 art direction, adapted to full-bleed 16:9 motion cinema (anti-slop typography and palette, zero web-UI chrome) |
| Structured diagrams (4/10 density) | `diagram-design` | Route when the lesson uses schematic/architecture/ER/data figures; strip standalone web framing and adopt the video's 4-token palette |
| Tactile physical mechanisms | `anatomy` | Route when an isometric physical metaphor explains the concept; **strip web-card chrome** (`Fig n`, title/hint/readout bars, onboarding prompts) and render full-bleed in the video's palette |
| ElevenLabs voice synthesis and vocal direction | `text-to-speech` | Reference for `eleven_v4` voice settings, inline audio tags, `audio_effects`, and CLI/SDK setup; execute API calls through `scripts/narrate.py` so `.env` stays isolated |
| ElevenLabs micro-SFX and looping room tone | `sound-effects` | Reference for `eleven_text_to_sound_v3` prompt craft, duration, `prompt_influence`, and seamless looping; execute API calls through `scripts/narrate.py --generate-sfx` |

If `remotion-best-practices` is missing, ask the user to install it with `npx skills add remotion-dev/skills --skill remotion-best-practices`.

## Stage 5 loading order and Remotion craft contract

Load Stage 5 inputs in order:

1. Read `plan.json`, `timeline.json`, `captions.json`, and any open critique notes.
2. Load `remotion-best-practices` and follow its router to `remotion-markup` (timing, transitions, `text-highlights`, `@remotion/google-fonts`), `remotion-captions` (only if `captionsMode === "burned"`), `remotion-studio`, and `remotion-render`.
3. Apply `frontend-design` (adapted to full-bleed 16:9 cinema) to execute `presentation.styleBrief`, plus `diagram-design` or `anatomy` (web-card chrome stripped) when figures fit.
4. Preserve user edits in existing Remotion files and ask before adding dependencies or restructuring a project.

`plan.json`, `timeline.json`, `captions.json`, and `narration/` are the single source of truth for text, timing, cues, presentation flags, and audio—edit timing in `plan.json` and regenerate `timeline.json` rather than hand-coding frame numbers in components (manual visual styling constants may stay inline for Studio editing).

- **Data-driven composition**: read `presentation` (`chrome`, `captionsMode`, `styleBrief`), scene windows, audio starts, resolved `cueFrame`s, and `sfxEvents` (`frame`, `file`, `volumeDb`) from `timeline.json`. Keep narration, room tone, and micro-SFX audio on the absolute timeline outside scene overlap sequences. Render persistent continuity anchors in a composition-level layer driven by the global frame so transitions stay seamless. Copy `narration/*` into `video/public/narration/` and `sfx/*` into `video/public/sfx/` before preview or render (and re-copy after any regeneration).
- **Captions layer**: render `<CaptionsLayer>` **only** when `presentation.captionsMode === "burned"` (default for silent videos; opt-in only for narrated videos). Drive it from the `@remotion/captions`-compatible `captions.json` as clean floating subtitles (subtle text shadow or light translucent scrim, max 2 lines, zero letterbox tray, zero status badge). In `"sidecar"` mode, render zero caption elements in the composition.
- **Motion physics**: drive all animation with `useCurrentFrame()` and `interpolate()` (never CSS transitions/animations). Default to `Easing.spring({damping: 200})` for crisp editorial settles and `Easing.bezier(0.16, 1, 0.3, 1)` for smooth camera moves; set `output: 'perceptual-scale'` on scale/zoom animations. Start visual reveals **4–8 frames before** each vocal `cueFrame` for natural anticipation.
- **Living frame**: keep subtle continuous life during sustained **spoken beats** (gentle camera drift, progressive stroke draw, or animated underlines/highlights from `remotion-markup/text-highlights.md`) while keeping definitions crisp and readable. Use `<TransitionSeries>` with subtle `motionBlur` for non-cut transitions when motion benefits.

## Two-pass build and previsualization

1. **Greybox animatic**: build flat-shape scenes from real `timeline.json` and audio to verify pacing, cue landings, and transitions. Capture boundary strips (last frame of A, midpoint, first frame of B; `debug={true}` allowed here only) and a contact sheet from `sampleFrames`. Run a muted greybox watch and, when audio exists, a sound-only listen.
2. **Full clean-frame build**: disable `debug`, apply the art direction brief and motion choreography, and inspect a settled-frame contact sheet against the **clean frame** contract before opening Remotion Studio. Confirm output path and runtime before running a full MP4 render, and render only when the user explicitly requests it.
