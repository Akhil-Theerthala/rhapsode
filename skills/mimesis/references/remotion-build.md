# Remotion build, broadcast floors, and skill routing

Read this reference in Stage 5 before building in Remotion. Art direction is locked in Stage 1. Motion and continuity rules are in Stage 3.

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
| `episteme` | Owns `.lesson/<slug>/spine/` verified claims and optional `visualHandoff`; request spine changes through Episteme and keep spine files read-only. |
| `rhapsode` | Reads the same verified spine when a web lesson shares the project; presentation changes never edit the spine directly. |
| `remotion-best-practices` | **Always load** in Stage 5; follow router to `remotion-markup`, `remotion-captions` (`burned` only), `remotion-studio`, `remotion-render`. |
| `frontend-design` | **Always apply** for Stage 1/5 art direction with **zero web-UI chrome** (no navbars, cards, scrollbars, badges; `>= 35–45%` open space, `>= 7:1` contrast, EBU Title Safe). |
| `diagram-design` | Use `size: slide-16x9`, `detail: simplified` (`<= 7` nodes), **strip standalone HTML wrapper/headers/cards/dotted paper**, scale type `>= 28–32 px`, thicken strokes `>= 2.5 px` / `>= 3.5 px`, export clean semantic `<g>` layers for frame-driven progressive reveals. |
| `anatomy` | **Strip all web-card chrome** (`plateHtml`, `Fig n`, title/hint/readout bars, caption footer); render full-bleed on video `ground`, thicken silhouette strokes `>= 2 px`, drive model deterministically from `useCurrentFrame()` (no `requestAnimationFrame`). |
| `text-to-speech` / `sound-effects` | Provider references for `eleven_v4` and `eleven_text_to_sound_v3`; execute all API calls through `scripts/narrate.py`. |

Silent video projects do not load the ElevenLabs provider skills.

## Stage 5 Remotion build contract & two-pass workflow

1. Bootstrap `video/src/` from the [Remotion starter](../assets/remotion-starter/README.md). Load `remotion-best-practices` and `remotion-markup` and apply the 16:9 Cinema Adapter. Preserve user edits in existing Remotion files.
2. Drive scenes, speech, cues, `roomTone`, and `sfxEvents` from `timeline.json`. Never import `plan.json` into the bundle. Keep audio on the absolute timeline outside overlapping transitions. Convert `volumeDb` to gain with `Math.pow(10, volumeDb / 20)`. Before each preview or render, follow the starter's asset sync instructions.
3. Render `<CaptionsLayer>` only when `timeline.captionMode === "burned_in"`. Float at most two subtitle lines in the bottom safe zone without a tray or badge. Leave sidecar frames clear.
4. Animate with `useCurrentFrame()` and `interpolate()`. Use `spring()` with `config: {damping: 200}` for settles and `Easing.bezier(0.16, 1, 0.3, 1)` for camera moves.
5. **Two-pass previsualization:** Use real timing and audio in the greybox. Capture settled beats and three-frame transition strips with `qa_video.py --contact-sheet plan.json --remotion-dir video --composition <id> --out-dir qa/greybox/`. Listen without pictures and watch muted. Disable debug overlays for the clean build. Audit `qa/final/` contact sheets before opening Studio. Render only on explicit request. From `.lesson/<slug>/video/video/`, write the raw MP4 four levels up:

   ```bash
   npx remotion render <id> ../../../../videos/<slug>.raw.mp4 --color-space=bt709 --image-format=png
   ```

   The same project-root `videos/` directory receives the SRT and verification target. Record a preview-only run as `completion: "preview"` with no MP4 path.
