# Verification and delivery

Read this reference in Stage 3 before previz and in Stage 6 before delivery. A failed gate blocks delivery. Record every check in `verification.md`.

## Three gates

| Gate | Checks | Method |
|---|---|---|
| 1. Content and claims | Input provenance and hashes. Every factual spoken line and on-screen factual value has a claim or source tag. Spoken numbers, directions, units, and qualifiers match the ledger or exports. Analogies and simplifications have limits. Strict prose passes the linter. The opening frame precedes cases. A listener without pictures and a muted viewer with captions both get the explanation. | `check_plan.py`, `clear-guide-writing` linter, author read-through, and a source-backed reviewer when available |
| 2. Plan, continuity, timing, narration, and captions | Schema, unique IDs, script agreement, continuity references, state inheritance, transition carriers, integer milliseconds, non-overlapping lines, target runtime, narration hashes, audio file presence, caption text and timing, reading rate, and SRT agreement. Visual continuity holds across boundary stills. | `check_plan.py`, `ffprobe`, loudness and silence checks, boundary stills, and recorded listening review |
| 3. Rendered output and accessibility | The project builds and lists the composition. Encoded format, resolution, fps, duration, frame count, codecs, and audio stream match the plan. Sampled stills at scene starts, line landings, guards, transition midpoints, and the final frame are free of blank frames, clipping, overlap, collisions, and unreadable values. Contrast, text size, motion safety, captions, and audio hold in the encoded file. Licenses and attribution are recorded. | Remotion CLI, `ffprobe`, frame extraction, visual review, full watch with sound and muted with captions, and `verification.md` |

## Run the deterministic check

The validator lives in `scripts/check_plan.py`. Run it from the skill folder or through its installed path.

```bash
python3 scripts/check_plan.py /path/to/.mimesis/<slug>/plan.json
```

The checker defaults to `script.md` beside the plan. Use `--script` to name another file. Run `--self-test` after editing the checker.

The checker enforces:

- plan version, metadata, effort value, target runtime, and numeric fields
- claims registry, claim tags, on-screen claim tags, and line kinds
- screenplay headings, line IDs, exact spoken text, visual action, on-screen text, and tags
- unique scene and line IDs, scene boundaries, overlap subtraction, and line order
- continuity registry, anchors, transition carriers, transition arithmetic, and enter and exit state inheritance
- narration config shape, audio file presence, exact text hash, voice config hash, measured speech fit, and timing lock
- caption coverage, text agreement, bounds, minimum duration, reading rate, ordering, and SRT agreement

The checker cannot judge meaning, claim fidelity, analogy truth, narrative order, scene purpose, pronunciation, prosody, caption phrase quality, pixels, accessibility, or rights. The remaining judgments need recorded human or reviewer evidence.

## Locked and silent modes

In silent mode, the plan uses estimated timing and `narration` is null on every line. Run the plan and script checks. If captions exist, the checker validates them. Label the timing estimated in the delivery note.

In ElevenLabs mode, every spoken line needs current audio, matching hashes, and measured duration inside its window. The plan also needs `timing.mode: "locked"`, a positive `timing.lock`, and matching JSON and SRT captions. A stale hash, missing audio file, or caption mismatch blocks delivery.

Never print the API key. Scan the run folder, logs, and output folder for its literal value after generation. A match blocks delivery.

## Previz review

Before full animation, review three artifacts: the beat board, the greybox animatic, and the scene-boundary stills. Then run two watches.

- Watch once sound only. Write the argument as heard. Fix missing links in the script or narration.
- Watch once muted with captions. Write the argument as seen. Fix missing visual relations in the plan or scene design.

For each scene boundary, inspect the last frame of scene A, the transition midpoint, and the first frame of scene B. Confirm that the carrier keeps its identity and position. Confirm that the stated relation is visible and that no text moves while being read. A boundary that only works because the narrator explains it fails continuity review.

## Final watch

Watch the encoded file twice.

1. With sound and captions off. Check the argument, pronunciation, pace, holds, audio seams, and cue landing.
2. Muted with captions on. Check that the visual explanation and captions stand alone.

Then sample frames from the encoded file, not from Studio. Use the plan to pick frames at every scene start, line landing, guard, transition midpoint, and final frame. Record any blank frame, clipping, collision, or unreadable label.

Check audio in the encoded file. Confirm loudness with a meter, true peak at or below -1 dBTP, and no clipped endings, audible seams, or unintended silence. Choose a loudness target for the destination and state it.

## `verification.md` template

```markdown
# Mimesis verification: {{Title}}

- **Run folder:** {{.mimesis/<slug>/}}
- **Plan and timing lock:** {{plan.json, estimated or locked at lock N}}
- **Narration:** {{off, or provider, voice id, model id, output format}}
- **Rendered file:** {{videos/<slug>.mp4, or not rendered}}

| Gate | Check | Result | Command, artifact, or reviewer | Note |
|---|---|---|---|---|
| 1 | Plan and script check | {{Pass or fail}} | {{command and output}} | {{note}} |
| 1 | Claim and source audit | {{Pass or fail}} | {{reviewer or author path}} | {{note}} |
| 1 | Prose linter | {{Pass or fail}} | {{command and output}} | {{note}} |
| 1 | Audio-only comprehension | {{Pass or fail}} | {{reviewer notes}} | {{note}} |
| 2 | Continuity and transition review | {{Pass or fail}} | {{boundary still paths}} | {{note}} |
| 2 | Muted greybox watch | {{Pass or fail}} | {{reviewer notes}} | {{note}} |
| 2 | Narration and caption check | {{Pass or fail}} | {{command, audio files, listening notes}} | {{note}} |
| 3 | Build and container probe | {{Pass or fail}} | {{command and output}} | {{note}} |
| 3 | Encoded frame samples | {{Pass or fail}} | {{frame paths}} | {{note}} |
| 3 | Full watch with sound | {{Pass or fail}} | {{reviewer}} | {{note}} |
| 3 | Full watch muted with captions | {{Pass or fail}} | {{reviewer}} | {{note}} |
| 3 | Rights and attribution | {{Pass or fail}} | {{license record}} | {{note}} |

## Skipped checks and limits

{{Any check not run, why it was skipped, and what remains unproven}}
```

Keep one row per check. A pass needs a command, artifact path, or named reviewer.

## Delivery note

Report the runtime, format, narration mode and voice, captions, output path, and verification evidence. State every skipped check and any provisional status. If a deterministic check fails, fix the artifact and rerun the affected gate. Deliver a file only after every gate passes. A provisional delivery requires the user's request and a named gap for every missing check.
