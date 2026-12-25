# Routing and ownership

Mimesis coordinates the lesson video. Other skills own their parts. Give each skill the artifact it needs and keep each rule in its owner's skill.

## Owners

| Concern | Owner | Input from Mimesis | Output Mimesis accepts |
|---|---|---|---|
| Verified concepts, claims, models, and source evidence | `rhapsode` | Topic, learner, scope, and source material | Lesson plan, ledger, reference model, claim records, exports, and verification evidence |
| Prose in motivation, definitions, procedures, and warnings | `clear-guide-writing` | Extracted Spoken column in guide and strict blocks | Linted prose and spoken lines |
| New Remotion project, compositions, scene sequencing, animation, audio, captions, Studio preview, render, and frame extraction | `remotion-best-practices` router and the sub-reference it names | `plan.json`, `timeline.json`, captions, narration files, continuity entities, asset list, composition id, render intent, and output path | Remotion project, preview, render, and notes on any timing or layout constraint |
| Visual identity, color, typography, layout, and explanatory diagrams | `frontend-design`, `diagram-design`, or `anatomy`, as appropriate | Concept, states, labels, values, units, and change direction from `plan.json` and the notation contract | Visual system and scene components |
| Narrative, coverage, screenplay, continuity, timeline policy, narration state, and completion gates | `mimesis` | Verified content and user options | `record.md`, `script.md`, `plan.json`, `timeline.json`, captions, and `verification.md` |
| Critique and refinement of the source lesson | `parable` | Source lesson and its rubric | Findings and a refinement brief |
| Critique of the planning package before lock | Self-critique, fresh-context critic, another model, user, or `parable` when available and requested | Sources, `record.md`, `script.md`, `plan.json`, and `timeline.json` | Findings with target IDs, evidence, severity, and proposed corrections |
| Critique and refinement of the finished video | Fresh-context review under `verification.md`, then user sign-off | Video artifacts and the three gates | Findings and a refinement brief |

Parable reviews lessons and never replaces the video verification gates.

## Dependencies

Require these skills for a full build:

- `rhapsode` for Tier C raw briefs and for returning content defects.
- `clear-guide-writing` for prose and captions.
- `remotion-best-practices` for every Remotion project and composition.

If `remotion-best-practices` is missing, ask the user to install it:

```bash
npx skills add remotion-dev/skills --skill remotion-best-practices
```

Use an existing Remotion skills install when present. Build the video with Remotion.

## Stage 5 loading order

1. Read `plan.json`, `timeline.json`, `captions.json`, and verification open items.
2. Load `remotion-best-practices`.
3. Follow the router to the current sub-reference for creating a video, multi-scene markup, timing, audio, captions, Studio preview, and render.
4. Use one design skill when the user asked for a distinct look or the default is weak.
5. Use `diagram-design` or `anatomy` when an explanatory figure fits the concept. A persistent state diagram in Remotion may need neither.
6. Report any API or layout constraint that changes timing before editing the plan.

## Remotion contract

The Remotion skill controls how a composition is built. Mimesis controls what the lesson teaches, when each cue lands, and how scenes stay continuous.

- For generated text, timing, captions, and audio, this contract takes precedence over the Remotion interactivity default to keep values inline. Manual visual constants may stay inline.
- Text, timing, captions, and audio come from `plan.json`, `timeline.json`, and generated media files.
- Edit those values in the plan. Studio edits change visual style only.
- Timing changes return to the plan, regenerate `timeline.json` with the plan-stage checker, rerun Stage 4 checks, and rerun the affected gates.
- Render continuity anchors in one composition-level layer driven by the global frame.
- Keep audio and captions on the absolute timeline outside scene overlap sequences.
- Copy narration audio from `.mimesis/<slug>/narration/` into `video/public/narration/` before render. Re-copy after regeneration.
- Preserve user changes in existing project files. Ask before a dependency or project-structure change.

## Preview and render

Build in two passes. The greybox animatic checks timing and continuity with flat placeholders. The full composition checks the complete lesson. Open the Studio preview once the project runs.

Render only when the user explicitly requests the final file. A clear request such as "render the MP4" or "make the final video" counts. An ambiguous request to plan or build does not. Before a full render, confirm the output path and runtime.

## Critique gate

Run the critique gate between Stages 3 and 4 under [Critique](critique.md). The gate catches typos, wrong examples, and narrative problems before Stage 4 locks voice and captions. Parable can review the planning package as a lesson draft. Self-critique, a fresh-context critic, another model, or the user can run the same gate. The gate never replaces the three video verification gates.

## Video review

Run the three gates in [Verification](verification.md). Use a fresh-context review for coverage, notation, promise, and contact-sheet checks when available. Hand voice taste, pronunciation listening, and the final watch to the user. Without user sign-off, label the delivery provisional.

## Scope limits

Mimesis effort uses Parable's low, medium, and high content scopes. Low covers every core insight and never applies Parable's Pareto cutoff. Effort changes content scope and depth only. Animation, choreography, scene count, and verification quality stay at the same standard. The critique gate uses one critic per round unless the user names more.

Mimesis does not provide review councils, scoring, checkpoints, music composition, sound-effect libraries, or non-ElevenLabs narration. Add another provider or audio pipeline only when a user asks for it.
