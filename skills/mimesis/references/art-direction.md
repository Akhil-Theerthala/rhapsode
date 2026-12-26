# Visual direction and style brief

Read this reference in Stage 1 to lock the visual style brief and `record.md` art direction. Motion, continuity, and Remotion build rules live in the Stage 3 and Stage 5 references.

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

## Art direction brief and `spine.json::visualHandoff`

Lock visual identity before Stage 5 and store a concise summary in `record.md` and `plan.json` (`presentation.styleBrief`). When ingesting a Tier A `.lesson/<slug>/spine/spine.json` containing optional `visualHandoff`:

- **Carry over verbatim:** visual metaphors (`metaphors[].id` -> `continuity[].id`, `visualToken`), semantic `symbolRoles` color bindings, and display/body/mono font families (loaded via `@remotion/google-fonts`).
- **Recalibrate for 4:2:0 video and `>= 7:1` contrast:** keep the same hue family while adjusting luminance so primary ink clears `>= 7:1` (WCAG AAA) and focal accents clear `>= 4.5:1` on the video `ground`. Discard all web chrome (`paper-2` containers, card borders, `Fig n` frames, 8–12 px web font ramps).

When designing fresh, lock a subject-grounded **4-token palette** (`ground`, crisp primary `ink`, `muted` secondary, and **one** semantic focal `accent`) plus one expressive display face and one clean body/mono face.
