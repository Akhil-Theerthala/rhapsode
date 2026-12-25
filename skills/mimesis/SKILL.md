---
name: mimesis
description: >-
  Create, edit, or audit narrated lesson videos in computer science, math, and
  adjacent technical fields, including Feynman-style explanations. Use for a
  lesson screenplay, Remotion scene plan, visual continuity, or optional
  ElevenLabs narration from a verified lesson or brief.
---

# Mimesis

Mimesis turns one verified lesson into one narrated video built with Remotion. Mimesis owns the narrative record, spoken screenplay, scene plan, continuity, timing lock, narration state, and delivery gates. Rhapsode owns verified claims. `clear-guide-writing` owns prose. `remotion-best-practices` and installed design skills own Remotion mechanics and visual presentation.

If `remotion-best-practices` is missing, ask the user to install it with `npx skills add remotion-dev/skills --skill remotion-best-practices`. Keep the video build in Remotion.

## Workspace

Store working files in `.mimesis/<slug>/` under the workspace unless the caller names another folder. Add a numeric suffix when that folder exists. Keep these anchors:

- `record.md`: run options, narrative decisions, Feynman fit, claim scope, and time budget. Copy [the narrative record](assets/narrative-record.md).
- `script.md`: the audio-visual screenplay with line IDs and claim tags.
- `plan.json`: the single source of truth for scenes, lines, timing, continuity, narration metadata, and captions. Start from [the example plan](assets/plan.example.json).
- `captions.json`, `captions.srt`, and `narration/`: captions and generated line audio.
- `video/`: the Remotion project.
- `verification.md`: evidence for every gate. Fill the template in [Verification](references/verification.md).

Write the completed video to `videos/<slug>.mp4` and its caption sidecar to `videos/<slug>.srt` unless the user names another path. Keep every other file inside `.mimesis/<slug>/`. `record.md`, `script.md`, and `plan.json` form a portable, secret-free planning package.

## Run options

Resolve these before Stage 1 and write them in `record.md`.

- **Effort:** Default to `medium`. Choose `low`, `medium`, or `high` for the content scope, using the same scopes as Parable. Load [Effort](references/effort.md) for the content contract and depth rules. There is no video length limit. Runtime follows full coverage of the content scope, and production quality stays unchanged.
- **Content tier and ownership:** Tier A is a verified Rhapsode lesson with its ledger, model, claim records, exports, and verification evidence. Tier B is a ledger and claim records without a finished lesson. Tier C is a raw topic, notes, or brief. For Tier C, run Rhapsode stages 1 through 4 before narrative work. Keep Rhapsode inputs read-only and return content defects to Rhapsode. If the user refuses Rhapsode, label every artifact and the delivery note unverified.
- **Scope, format, and captions:** Set the learner, objective, and format. Default to 1920 by 1080 at 30 fps. Use burned-in captions plus an SRT sidecar when narration exists. Use estimated timing when narration is off. Derive the runtime from the content plan and spoken script.
- **Narration and secrets:** Default narration to `off`. Enable ElevenLabs only when the user asks for it and names an `.env` file. Use `--narrate elevenlabs --env-file /path/to/.env`, or resolve a natural-language request naming the provider and path to the same choice. If no path is given, ask and wait. Read only that named file, and keep the API key in memory. Store the env path, voice id, model id, output format, and settings in the plan.
- **Render intent:** Build and preview first unless the user explicitly asks to render or asks for the final MP4. Confirm an ambiguous request.

Run the six stages in order. Each stage ends at a concrete gate. A failed gate blocks the next stage and delivery. When a change invalidates an earlier artifact, redo the stage that owns it.

## 1. Decide the narrative

Load [Narrative decisions and spoken screenplay](references/narrative-and-script.md) for the backward decision order, spine choices, Feynman checks, and topic fit.

- Copy [the narrative record](assets/narrative-record.md) to `record.md`.
- Audit and hash the content input. Map every retained concept to its ledger row and every factual beat to its claim ID or source.
- Choose the lightest spine that serves the objective and record one rejected alternative.
- Label every simplification, analogy, dated explanation, and contested claim with its limit.
- State the opening promise and the payoff. Ground tension in a real constraint or failed prediction.

**Ready when:** Every retained concept has a ledger row and every factual beat has a claim ID or source. Every cut concept has a reason. The provisional time budget covers every retained beat and its holds. The opening gives the overall frame before any case applies it. Every new claim names its source and verification step.

## 2. Write the screenplay

Use the screenplay format and spoken-form tables in the narrative reference to write `script.md`.

- Give each spoken line one stable ID and claim or kind tags.
- Write for one pass through the ear. State the meaning before an equation or symbol, expand notation into spoken words, and keep one term per concept.
- Apply `clear-guide-writing`: guide voice for motivation and transitions, strict technical mode for definitions and procedures.
- Estimate runtime at the recorded planning pace plus holds. Record it as `targetSeconds` with a tolerance. Keep all core content, remove restatement, and split the lesson when comprehension benefits.
- Run a cold read or audio-only listen before accepting the script.

**Ready when:** Every factual spoken line and on-screen factual value carries a claim tag or source. Every spoken number matches the model export or a recorded calculation. The linter reports no hard errors. The script sets a planned runtime and tolerance. A cold listener can restate the through-line, and the read needs no rushing.

## 3. Plan scenes and continuity

Load [Scenes, continuity, and timing](references/scenes-and-continuity.md) for the anchor stack, transition meanings, cue timing, and previz pack. Build `plan.json` from [the example plan](assets/plan.example.json).

- Register each persistent anchor once with its label, symbols, and visual token.
- Give every line an anchor, visual action, state change, invariant, and cue word.
- Give every scene a purpose, enter state, exit state, and inbound transition.
- Make every transition state its relation and name a carrier. Use the weakest transition that carries the relation.
- Time motion to the cue word. Run the beat board and boundary previsualization before full animation.

Run the plan check from this skill's folder:

```bash
python3 scripts/check_plan.py /path/to/.mimesis/<slug>/plan.json
```

**Ready when:** Every script line appears once in `plan.json`. Every visual and transition references a registered continuity entity. Timings are integer milliseconds, and the timeline builder converts them to whole frames at the declared fps. Scene timing and transition overlaps sum to target. Every non-cut boundary preserves the enter state. The checker passes.

## 4. Lock voice and timing

If narration is off, keep estimated timing, write captions only if requested, and label the delivery silent.

If ElevenLabs is enabled, load [Narration, timing, and captions](references/narration-and-timing.md) for key handling, voice audition, model settings, timestamp mapping, and caption limits.

- Read only the user-named `.env` file into memory. Keep the key out of logs, props, and artifacts.
- Lock the voice from the audition protocol.
- Generate narration line by line with `with-timestamps`. Save audio under `narration/`, and replace estimated windows with measured timing and holds.
- Write `captions.json` and `captions.srt`. Store `textSha256`, `voiceConfigHash`, and `measuredMs` on each narrated line. Set `timing.mode` to `locked` and increment `timing.lock`.

Rerun the Stage 3 plan check after every regeneration.

**Ready when:** Narrated runs have current audio, matching hashes, and measured duration inside each window on every spoken line. Narrated runs also have locked timing and matching JSON and SRT captions. Silent runs keep estimated timings and claim no narration files. A missing or invalid key, stale hash, or caption mismatch blocks the lock.

## 5. Build in Remotion

Load [Routing](references/routing.md), then follow it to load `remotion-best-practices` and any design owner the visuals need. Build the project under `.mimesis/<slug>/video/`.

- Read the locked plan, captions, and narration through one derived timeline.
- Render each continuity anchor with a shared component. Keep text, timing, captions, and audio in the plan. Studio edits change visual style only.
- Open the Studio preview once the project runs. Use a greybox preview first when timing or continuity is still open. Render only when the run options allow it.

**Ready when:** Every scene has an implemented component and no placeholder remains. The composition frame count and fps match the plan. Narration and captions land at planned frames. The project builds and Studio previews the complete video.

## 6. Verify and deliver

Load [Verification](references/verification.md) and run its three gates: content and claims, plan and media agreement, rendered output and accessibility.

- Run the plan check, prose linter, audio QA, boundary review, and encoded-output checks.
- Watch the final file once with sound and once muted with captions.
- Record every check in `verification.md`. Write the delivery note with runtime, format, narration mode and voice, captions, output path, verification evidence, skipped checks, and any provisional status.

**Done when:** All three gates pass with recorded evidence. The encoded file matches the plan. Any provisional delivery names every skipped check and has user acceptance.
