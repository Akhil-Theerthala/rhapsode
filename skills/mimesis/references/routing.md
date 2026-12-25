# Routing and ownership

Mimesis coordinates the lesson video. Other skills own their parts. Give each skill the artifact it needs and do not copy its rules into this skill.

## Owners

| Concern | Owner | Input from Mimesis | Output Mimesis accepts |
|---|---|---|---|
| Verified concepts, claims, models, and source evidence | `rhapsode` | Topic, learner, scope, and source material | Lesson plan, ledger, reference model, claim records, exports, and verification evidence |
| Prose in motivation, definitions, procedures, and warnings | `clear-guide-writing` | Script draft and target mode for each block | Linted script and captions text |
| New Remotion project, compositions, scene sequencing, animation, audio, captions, Studio preview, render, and frame extraction | `remotion-best-practices` router and the sub-reference it names | Locked `plan.json`, `captions.json`, narration files, asset list, composition id, render intent, and output path | Remotion project, preview, render, and notes on any timing constraint |
| Visual identity, color, typography, layout, and explanatory diagrams | `frontend-design`, `diagram-design`, or `anatomy`, as appropriate | Concept, states, labels, values, units, and change direction from `plan.json` | Visual system and scene components |
| Narrative, screenplay, continuity meaning, timing policy, narration state, and completion gates | `mimesis` | Verified content and user options | `record.md`, `script.md`, `plan.json`, and `verification.md` |
| Repeated critique and refinement of a finished lesson or video | `parable` or a user-requested review loop | Artifacts and review rubric | Findings and a refinement brief |

Keep each rule in its owner's skill. If a video rewrite exposes a wrong claim or a missing prerequisite, return it to Rhapsode. Keep the source lesson read-only during a Mimesis run.

## Dependencies

Require these skills for a full build:

- `rhapsode` for Tier C raw briefs and for returning content defects.
- `clear-guide-writing` for prose and captions.
- `remotion-best-practices` for every Remotion project and composition.

If `remotion-best-practices` is missing, ask the user to install it:

```bash
npx skills add remotion-dev/skills --skill remotion-best-practices
```

Use an existing Remotion skills install when present. Build with Remotion rather than a static slide deck or an ad hoc renderer.

## Stage 5 loading order

1. Read `plan.json`, `captions.json`, and `verification.md` open items.
2. Load `remotion-best-practices`.
3. Follow the router to the current sub-reference for creating a video, multi-scene markup, timing, audio, captions, Studio preview, and render.
4. For visual identity, load one design skill when the user asked for a distinct look or the default is weak. Use `frontend-design` for the overall visual system.
5. For explanatory figures, load `diagram-design` or `anatomy` when their output fits the concept. A persistent state diagram in Remotion may need neither.
6. Report any API or layout constraint that changes planned timing before editing `plan.json`.

The Remotion skill controls how a composition is built. Mimesis controls what the video must explain, when each cue lands, and how scenes stay continuous. Route any change to scene duration, transition overlap, audio, or captions through `plan.json`: update the plan, increment `timing.lock`, and rerun the checker.

## Preview and render

Build in two passes when the project is new. A greybox or single-scene preview checks timing and continuity. The full composition checks the complete lesson. Open the Studio preview once the project can run.

Render only when the user explicitly requests the final file. A clear request such as "render the MP4" or "make the final video" counts. An ambiguous request to plan or build the lesson does not. Before a full render, confirm the output path and runtime.

## Scope limits

Mimesis effort uses Parable's low, medium, and high content scopes. Effort changes content scope and depth only. Animation, choreography, scene count, and verification quality stay the same across levels. Mimesis does not provide review councils, scoring, checkpoints, music composition, sound-effect libraries, or non-ElevenLabs narration. Use Parable for a critique loop. Add another provider or audio pipeline only when a user asks for it.
