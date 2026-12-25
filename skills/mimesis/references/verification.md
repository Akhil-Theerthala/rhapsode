# Verification and delivery

Read this reference in Stage 4 for the lock check, Stage 5 before animation, and Stage 6 before delivery. Read [Critique](critique.md) for the critique gate after Stage 3. A failed gate blocks delivery. Record every check in `verification.md`.

## Three gates

| Gate | Checks | Methods |
|---|---|---|
| 1. Content, coverage, and claims | Source hashes. Coverage matrix and `plan.insights` account for every core insight. Every factual line and on-screen value has valid provenance. Spoken numbers, directions, units, and qualifiers match the ledger or exports. Simplifications and analogies have limits. Chapters each map a core insight and a check. Every promise maps to a later delivery line. Notation contract covers every cross-notation label. The critique log records the critic, findings, and resolutions. | `check_plan.py`, prose linter, coverage audit, notation audit, promise audit, critique log audit, source-backed review when available |
| 2. Plan, continuity, timeline, narration, and captions | Schema, IDs, script order, scene order, evidence registries, insight mapping, promise order, chapter checks, anchors, carrier state changes, audio bridges, speech overlap, transition midpoint clearance, derived timeline, narration hashes, audio files, captions, SRT agreement, and key-leak scan. Boundary and continuity stills hold. | `check_plan.py --stage lock`, `narrate.py` checks, boundary strip, audio probes, listening handoff |
| 3. Rendered output and accessibility | Project builds. Encoded format, resolution, fps, duration, frame count, codecs, and audio stream match `timeline.json`. Contact sheet shows truthful labels, no clipping, no overlap, readable values, and valid notation. Captions, contrast, audio loudness, and sidecar match hold in the encoded file. Licenses and attribution are recorded. | Remotion CLI, `ffprobe`, `ffmpeg` loudness and silence checks, contact sheet, full watch with sound, muted watch with captions, `verification.md` |

## Commands

Run from the run folder. `$MIMESIS` names the installed Mimesis skill folder. Relative outputs such as `timeline.json` and `script-prose.md` resolve against the plan folder.

```bash
python3 "$MIMESIS/scripts/check_plan.py" --script-prose script.md --extract-prose script-prose.md
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage plan --write-timeline timeline.json
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage lock --write-captions
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage deliver --write-timeline timeline.json
```

Run the `clear-guide-writing` linter on `script-prose.md` with `--pedantic`. Fix every hard error and review advisories.

The checker enforces allowed fields, schema, metadata, effort, evidence registries, insight mapping, promise order, chapters, roles, cue holds, anchors, continuity, transitions, and audio overlap. The checker also enforces derived speech timing, non-overlapping speech, transition midpoint clearance, script order, and spoken prose limits. The checker validates numeric text agreement, narration hashes, file hashes, caption rules, and SRT agreement.

`check_plan.py` cannot judge meaning, claim truth, coverage quality, analogy truth, notation correctness, pronunciation, prosody, caption phrase quality, pixels, accessibility contrast, or rights. The remaining checks need audit and user review.

## Lock and silent modes

Narration off: the plan stays `timing.mode: "estimated"`. Captions are required from Stage 4 onward. The delivery is a captioned explainer.

ElevenLabs on: every spoken line needs audio, alignment, measured duration, cue time, and matching hashes. The plan uses `timing.mode: "locked"`. Run `narrate.py` and never open `.env`. After generation, confirm the run folder has no literal key hit.

A stale hash, missing or empty audio file, reused audio path, or caption mismatch blocks lock and delivery.

## Agent checks and user sign-off

The agent runs every deterministic and inspectable check. The agent does not claim to hear or watch like a person.

### Agent-executable

- Run every `check_plan.py` stage command and the prose linter.
- Confirm the critique log records the critic, every must-fix finding, and its resolution.
- Audit the coverage matrix against every supplied resource.
- Audit every promise in the promise ledger against real line IDs.
- Audit every label in rendered frames against the notation contract.
- Inspect the contact sheet from `sampleFrames`: every scene start frame, every transition midpoint, and the final frame. Add a settled frame after each non-cut transition.
- Inspect boundary stills: last frame of scene A, transition midpoint, first frame of scene B.
- Run `ffprobe` on audio and video. Confirm codecs, duration, frame count, fps, and audio stream.
- Measure loudness and true peak with `ffmpeg ebur128`.
- Run `silencedetect` on the final mix.
- Compare automatic transcripts with `ttsText` when a transcriber is available.
- Verify caption file, SRT sidecar, and delivered SRT match.
- Run the key-leak scan. No match may appear in the run folder, logs, or output.

### User sign-off

- Voice identity, taste, and pronunciation listening.
- Full watch with sound and captions off.
- Muted watch with captions on.
- Acceptance of any remaining limitations.

Ask the user to review these items and record their response. When the user cannot review, mark the delivery provisional. Record every check not performed.

## Coverage audit

Open `record.md` beside every supplied resource. For each core insight, confirm a coverage row, insight ID, chapter, line range, and check or non-core reason. Check the ID appears in `plan.insights` with status `core` or `deferred`, and that every core ID is mapped in `chapters[].insightIds`. The checker fails an unmapped core insight. Then confirm the mapped scenes and check lines exist. A core insight cannot be cut for length, effort, or scene count.

## Notation audit

Use the notation contract from `record.md`. For every cardinality, formula, equation, graph label, or cross-notation translation, compare the contract row with the spoken line, on-screen label, and rendered frame. A single swapped label fails Gate 3.

## Promise audit

For every promise in the promise ledger, confirm `plan.promises` carries its ID, spoken line, and later delivering line IDs. The checker fails missing lines or delivery that comes before the promise. Also confirm the delivering lines exist in `script.md`. A promised self-test, derivation, or comparison without real lines fails Gate 1.

## Boundary and contact-sheet review

For each non-cut boundary, inspect three frames: last frame of the previous scene, transition midpoint, and first frame of the next scene. The carrier keeps identity and position. The stated relation is visible. No text moves while being read.

Build a contact sheet from `sampleFrames`: every scene start frame, every transition midpoint, and the final frame. Add one settled frame after each non-cut transition. Check label truth, overlap, clipping, caption collisions, and unreadable values. Do not extract a frame at every line landing.

## Audio QA

Run these deterministic checks before handoff:

```bash
ffprobe -v error -show_entries format=duration:stream=codec_name,codec_type,width,height,r_frame_rate -of json video.mp4
ffmpeg -hide_banner -i video.mp4 -af ebur128=peak=true -f null -
ffmpeg -hide_banner -i video.mp4 -af silencedetect=noise=-45dB:d=0.4 -f null -
```

Use a web speech target near -16 LUFS and true peak at or below -1 dBTP. Pick another destination target only when the user names a broadcast or platform requirement. Normalize with `loudnorm` before final encode when the mix misses the target.

## `verification.md` template

```markdown
# Mimesis verification: {{Title}}

- **Run folder:** {{.mimesis/<slug>/}}
- **Effort and content scope:** {{low, medium, or high; coverage summary}}
- **Timeline:** {{timeline.json; runtime and frame count}}
- **Narration:** {{off, or provider, voice id, model id, output format}}
- **Captions:** {{captions.json and captions.srt; delivered sidecar path}}
- **Rendered file:** {{videos/<slug>.mp4, or not rendered}}

| Gate | Check | Result | Command, artifact, or reviewer | Note |
|---|---|---|---|---|
| 1 | Plan, script, and evidence checks | {{Pass or fail}} | {{command and output}} | {{note}} |
| 1 | Critique gate | {{Pass or fail}} | {{critic, model, and record.md critique log}} | {{note}} |
| 1 | Source coverage audit | {{Pass or fail}} | {{coverage matrix rows reviewed}} | {{note}} |
| 1 | Promise audit | {{Pass or fail}} | {{promise line IDs}} | {{note}} |
| 1 | Prose linter | {{Pass or fail}} | {{command and output}} | {{note}} |
| 2 | Continuity and boundary review | {{Pass or fail}} | {{boundary still paths}} | {{note}} |
| 2 | Lock check and caption agreement | {{Pass or fail}} | {{command and output}} | {{note}} |
| 2 | Key-leak scan | {{Pass or fail}} | {{narrate.py result}} | {{note}} |
| 3 | Build and container probe | {{Pass or fail}} | {{ffprobe output}} | {{note}} |
| 3 | Notation audit on frames | {{Pass or fail}} | {{contact sheet and contract rows}} | {{note}} |
| 3 | Contact sheet and boundary stills | {{Pass or fail}} | {{frame paths}} | {{note}} |
| 3 | Count, caption, and sidecar match | {{Pass or fail}} | {{checker and ffprobe}} | {{note}} |
| 3 | Audio loudness and silence | {{Pass or fail}} | {{ffmpeg output}} | {{note}} |
| 3 | User voice and pronunciation sign-off | {{Pass, fail, or provisional}} | {{user response path}} | {{note}} |
| 3 | User full watch with sound | {{Pass, fail, or provisional}} | {{user response path}} | {{note}} |
| 3 | User muted watch with captions | {{Pass, fail, or provisional}} | {{user response path}} | {{note}} |
| 3 | Rights and attribution | {{Pass or fail}} | {{license record}} | {{note}} |

## Skipped checks and limits

{{Any check not run, why it was skipped, and what remains unproven}}
```

Keep one row per check. A pass needs a command, artifact path, or named reviewer.

## Delivery note

Report runtime, format, narration and caption mode, output path, effort and coverage summary, and verification evidence. State every skipped check and any provisional status. Fix failed automated checks and rerun the affected gate. Deliver a file only after every gate passes. A provisional delivery requires the user's request and a named gap for every missing check.
