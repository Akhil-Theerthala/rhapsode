---
name: mimesis
description: >-
  Create, edit, or audit narrated lesson videos in computer science, math, and
  adjacent technical fields, including Feynman-style explanations. Use for a
  lesson screenplay, Remotion scene plan, visual continuity, or optional
  ElevenLabs narration from a verified lesson or brief.
---

# Mimesis

Mimesis turns one verified content scope into one lesson video built with Remotion. Mimesis owns the source coverage record, chapter and narrative plan, spoken screenplay, scene plan, continuity, derived timeline, narration state, and delivery gates. Rhapsode owns verified claims. `clear-guide-writing` owns prose. `remotion-best-practices` and installed design skills own Remotion mechanics and visual presentation.

There is **no video length limit**. Effort changes content scope and depth only. Animation, choreography, scene count, voice work, previsualization, and verification stay at the same standard.

- **New video:** follow all six stages and run the critique gate between Stages 3 and 4.
- **Edit:** inspect existing artifacts, start from the earliest invalidated stage, and verify the whole result.
- **Audit:** evaluate existing artifacts against the stages and gates, report findings, and leave files unchanged.

If `remotion-best-practices` is missing, ask the user to install it with `npx skills add remotion-dev/skills --skill remotion-best-practices`. Keep the video build in Remotion.

## Workspace

Store working files in `.mimesis/<slug>/` under the workspace unless the caller names another folder. Add a suffix when that folder exists.

- `record.md`: run options, source coverage matrix, chapter map, narrative decisions, Feynman fit, procedure and notation contracts, promises, and time budget. Copy [the narrative record](assets/narrative-record.md).
- `script.md`: the five-column screenplay with line IDs and provenance tags.
- `plan.json`: the single authored source for insights, promises, chapters, scenes, lines, roles, holds, cues, continuity, provenance, and narration metadata. Start from [the example plan](assets/plan.example.json) and [matching screenplay](assets/script.example.md).
- `timeline.json`: derived by `check_plan.py`. Holds scene windows, line speech windows, cue landings, frames, transition midpoints, audio bridge windows, and `sampleFrames` for contact sheets.
- `script-prose.md`: extracted spoken lines for the prose linter.
- `captions.json` and `captions.srt`: caption cues. Captions carry the explanation when narration is off.
- `narration/`: generated audio and alignment files when narration is enabled.
- `video/`: the Remotion project.
- `verification.md`: evidence for every gate. Fill the template in [Verification](references/verification.md).

Write the completed video to `videos/<slug>.mp4` and its caption sidecar to `videos/<slug>.srt` unless the user names another path. Keep other files inside `.mimesis/<slug>/`. `record.md`, `script.md`, and `plan.json` form a portable, secret-free planning package.

## Run options

Resolve these before Stage 1 and write them in `record.md`.

- **Effort:** Default to `medium`. Choose `low`, `medium`, or `high` for the content scope, using Parable's content scopes. Load [Effort](references/effort.md) for the content contract. Low includes every core insight across all supplied resources and never applies Parable's Pareto cutoff. Effort sets no length limit, scene quota, or production tier.
- **Content tier and ownership:** Tier A is a verified Rhapsode lesson with its ledger, model, claim records, exports, and verification evidence. Tier B is a ledger and claim records without a finished lesson. Tier C is a raw topic, notes, or brief. For Tier C, run Rhapsode stages 1 through 4 before narrative work. Keep Rhapsode inputs read-only and return content defects to Rhapsode. If the user refuses Rhapsode, label every artifact and the delivery note unverified.
- **Scope, format, and captions:** Set the learner, objective, format, and sources. Default to 1920 by 1080 at 30 fps. Captions are always part of delivery. When narration is off, the video is a captioned explainer whose burned-in captions and SRT carry the spoken explanation. Derive length from the source coverage and spoken script.
- **Narration and secrets:** Default narration to `off`. Enable ElevenLabs only when the user asks for it and names an `.env` file, in words or as `--narrate elevenlabs --env-file /path/to/.env`. If no path is given, ask and wait. **The agent never opens the `.env` file.** `scripts/narrate.py` reads it in a separate process and returns only safe metadata. Record the env path, model, output format, settings, and normalization defaults before Stage 1, and the voice profile or supplied voice ID in Stage 4.
- **Render intent:** Build and preview first unless the user explicitly asks to render or asks for the final MP4. Confirm an ambiguous request.

Run the six stages in order, with the critique gate after Stage 3. Each stage ends at a concrete gate, and so does the critique gate. A failed gate blocks the next stage and delivery. When a change invalidates an earlier artifact, redo the stage that owns it. Because the timeline is derived from the plan, text, hold, and audio changes update timing without hand-edited millisecond fields.

Run commands from the run folder. `$MIMESIS` names this skill's installed folder. Commands resolve relative outputs such as `timeline.json` and `script-prose.md` against the plan folder.

## 1. Decide the narrative and source coverage

Load [Narrative decisions and spoken screenplay](references/narrative-and-script.md) for the coverage matrix, chapter model, spine choices, Feynman checks, and topic fit.

- Copy [the narrative record](assets/narrative-record.md) to `record.md`.
- Audit and hash every supplied resource. Build the **source coverage matrix** with an ID for every core insight. Each maps to a chapter and a check, or has an explicit non-core deferral reason.
- Define one through-line and at least one chapter. Each chapter has one main idea, one question, one Feynman cycle, and at least one check.
- Give every promise an ID with its spoken line and later delivering lines.
- Choose the lightest spine that serves the objective and record one rejected alternative.
- Record the procedure card, persistent reference panel, notation contract, and promise ledger where the lesson needs them.
- Label every simplification, analogy, dated explanation, and contested claim with its limit.

**Ready when:** Every core insight across all supplied resources has an ID and a coverage-matrix row. The row names a chapter and a check or a documented non-core reason. Every promise names its spoken line and later delivery lines. Every factual beat has evidence. The opening gives a concrete entry point and the overall frame before any case applies it. Every new claim names its source and verification step.

## 2. Write the screenplay

Use the screenplay format and spoken-form tables in the narrative reference to write `script.md`.

- Give each spoken line one stable ID and provenance tags. Use `claim:<id>`, `ledger:<id>`, and `source:<id>`. Non-claim lines carry one kind tag: `narrative`, `analogy`, or `boundary`. Non-claim lines may also carry evidence tags.
- Write for one pass through the ear. State meaning before notation, expand symbols into `ttsText` when needed, and keep one term per concept.
- Apply `clear-guide-writing`: guide voice for motivation and transitions, strict technical mode for definitions and procedures.
- Include every check, worked trace, and promised item from the chapter map and promise ledger.
- Check the Spoken column, then estimate runtime in `record.md` from the words and holds. Split a long lesson into complete parts when comprehension benefits.

Run the screenplay prose gate before building the plan:

```bash
python3 "$MIMESIS/scripts/check_plan.py" --script-prose script.md --extract-prose script-prose.md
```

Run the `clear-guide-writing` `lint_style.py` on `script-prose.md` with `--pedantic`. Ask a fresh context to retell the through-line and chapter checks from the Spoken column alone.

**Ready when:** Every line appears once with valid provenance or kind tags. Every on-screen factual value is evidence-tagged. Spoken numbers match exports or recorded calculations. Both the built-in spoken check and the prose linter pass. A fresh reader recovers the through-line and every chapter check without confusion.

## 3. Plan chapters, scenes, and continuity

Load [Scenes, continuity, and timing](references/scenes-and-continuity.md) for the state model, transition meanings, cue timing, and beat board. Build `plan.json` from the example plan.

- Copy every coverage-matrix insight into `insights` with status `core` or `deferred`. Give every deferred insight a reason. Map each core insight through one or more `chapters[].insightIds`.
- Copy every promise into `promises` with `spokenBy` and later `deliveredBy` line IDs.
- Declare chapters and assign every scene to one chapter. Point each chapter at real `check` lines inside its scenes.
- Register continuity entities and anchors. Give every line a role, anchors, visual action, state change, invariant, cue word, lead-in, and hold. Check lines need at least 3 seconds of hold.
- Give every scene `enter` and `exit` states. A cut preserves state unless `reset` is true. A non-cut transition may change only its carrier.
- Make every transition state its relation and name its carrier. Put non-speech audio bridges in `audioOverlapMs`, separate from picture overlap.
- Keep visual choreography in `plan.json`. `script.md` owns spoken words and on-screen display text.

Run the planning checks and derive the timeline:

```bash
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage plan --write-timeline timeline.json
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage plan --extract-prose script-prose.md
```

Review the beat board before animation. Leave captions unset at this stage. Stage 4 creates them.

**Ready when:** The plan-stage checker passes every structural, insight, promise, chapter, provenance, prose, continuity, and speech-overlap check. Every core insight maps to a chapter. Every chapter has a real check line and an answer follows it. The beat board shows one visible change and one invariant per line.

## Critique gate

Run this gate after Stage 3 and before Stage 4. The gate reviews the planning package while every change is still cheap. Load [Critique](references/critique.md) for the critic choices, review checklist, findings, and triage loop.

- Use one critic: self-critique, a fresh-context reviewer, another model, the user, or Parable when installed and requested. Fresh context or another model gives stronger independence. Use the critic the user names.
- Give the critic the sources plus `record.md`, `script.md`, `plan.json`, and `timeline.json`. Withhold the author's reasoning from a fresh-context critic.
- Ask for findings, not rewrites. Each finding needs a severity, one target ID, evidence, and one proposed correction.
- Resolve every must-fix finding or reject it with a reason. Redo the owning stage after an accepted edit, then rerun the Stage 3 checks and timeline.
- Record the critic, findings, and resolutions in the `record.md` critique log.

**Ready when:** Every must-fix finding is resolved or rejected with a reason. Accepted edits are in their owning stage, and the Stage 3 checks pass again. Typos, examples, checks, and narrative are clean enough to lock voice and build.

## 4. Lock voice, timeline, and captions

Add `captions` paths (`captions.json`, `captions.srt`) to `plan.json`. The delivery format is always captioned.

**Narration off:** Keep `timing.mode: "estimated"`. Generate captions from the derived timeline:

```bash
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage lock --write-captions
```

The result is a complete captioned explainer.

**ElevenLabs on:** Load [Narration, timing, and captions](references/narration-and-timing.md). Choose a reusable voice profile or test a supplied voice ID with `--sample-text`. Never open the `.env` file. Generate audio through the helper:

```bash
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage lock --write-captions
```

`narrate.py` reads the key in its own process and saves audio, alignment, cue time, measured duration, and hashes after each line. The helper skips lines that are already current and sets `timing.mode: "locked"` only when every line is current. The helper also scans the run folder and outputs for a key leak. Use `--line ID` to regenerate one line, `--force` for every line, or `--voice-id ID` to lock a supplied voice. For a cue-only edit, use `--sync-cues` to recompute cue times from existing alignment with no API calls.

**Ready when:** The lock-stage checker passes. Narration files are current and hashed when ElevenLabs is on. Captions match the spoken text verbatim, fit the timing, and match the SRT sidecar. The key scan reports no leak.

## 5. Previsualize and build in Remotion

Load [Routing](references/routing.md), then follow it to load `remotion-best-practices` and any design owner the visuals need. Build the project under `.mimesis/<slug>/video/`.

Before full animation, render a greybox animatic from `timeline.json` and the locked or captioned audio. Capture a boundary still strip for each non-cut transition. Review the contact sheet built from `sampleFrames`. When audio exists, run a sound-only listen and a muted greybox watch.

Follow the Remotion contract in [Routing](references/routing.md). Keep generated text, timing, captions, and audio in the plan, render anchors in one composition-level layer, and keep audio and captions on the absolute timeline.

Open the Studio preview once the project runs. Render only when the run options allow it.

**Ready when:** Every scene has an implemented component and no placeholder remains. Composition frame count and fps match `timeline.json`. Narration and captions land on their cue frames. Greybox review and boundary strips pass. Studio previews the complete video.

## 6. Verify and deliver

Load [Verification](references/verification.md) and run its three gates: content and coverage, plan and media agreement, rendered output and accessibility. Run:

```bash
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage deliver --write-timeline timeline.json
```

Run every agent-executable check: prose lint, coverage, notation, and promise audits, contact-sheet inspection, audio probes, and secret scan. Hand off voice taste, pronunciation listening, and the final watch to the user. Without that sign-off, label the delivery provisional.

Record every check in `verification.md`. Write the delivery note with runtime, format, narration and caption mode, output path, evidence, skipped checks, and any provisional status.

**Done when:** All three gates pass with recorded evidence, and the user sign-off is recorded or the delivery is explicitly provisional. The encoded file matches the timeline. Every core insight and promised payoff is accounted for.
