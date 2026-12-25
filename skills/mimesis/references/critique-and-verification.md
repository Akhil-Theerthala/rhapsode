# Critique gate and verification

Read Part 1 at Stage 3.5 (before Stage 4 locks voice). Read Part 2 in Stage 6 before delivery. A failed gate blocks the next stage and delivery.

Mimesis aligns directly with Parable's **Core-7 (`C1–C7`) + Video-Plan Pack (`V1–V3`)** rubric, 3-tier severities (**`HARD_FAULT | MUST_FIX | POLISH`**), and compact 10-code defect vocabulary (**`FACT`, `SCOPE`, `ORDER`, `GROUND`, `LOAD`, `PRACTICE`, `VISUAL`, `ACCESS`, `PACING`, `AUDIO_SPEC`**).

## Part 1: Critique gate (Stage 3.5)

Review the planning package while edits cost seconds instead of TTS credits or render time.

### Critics and blind-review inputs

- **Technical & Craft Critic (all efforts):** Dispatch a fresh-context **blind review** (or user-named Parable advisor/council) given only the supplied sources (`spine.json` if linked), `record.md`, `script.md`, `plan.json`, and `timeline.json`—withholding earlier drafts and author rationale.
- **Mandatory Novice-Viewer Script Check (`entry_profile == "novice"`, including `ultra` default):** Dispatch a separate fresh-context reviewer given *only* the learner-facing screenplay (`Spoken line`, `Visual action`, `On-screen text` from `script.md`), briefed to read with **general literacy and everyday arithmetic only** (zero domain background). Every unexplained term, unintroduced symbol, skipped prerequisite, or analogy missing an explicit breaking point is a **`MUST_FIX`** finding. (If no fresh context is available, record the limit and mark delivery **`PROVISIONAL`**.)

Ask for **evidence-first findings only (no rewrites, no rigid JSON)**. Each finding states: `[ID] [HARD_FAULT|MUST_FIX|POLISH] [CODE]`, dimension (`C1–C7` or `V1–V3`), one `target` ID (`S01-L02`, `CH01`, `I01`, `S02`), concrete `evidence`, learner consequence, and one proposed fix.

### Stage 3.5 Video-Plan checklist (Core-7 + `V1–V3`)

| Dimension / Area | Defect codes | Pass standard (`>= 4`) | Blocking triggers (`MUST_FIX` / `HARD_FAULT`) |
|---|---|---|---|
| **Verified Spine & Rigor (`C1–C4`, `C6`)** | `FACT`, `SCOPE`, `GROUND` | Every core insight maps to a chapter; examples, numbers, notation, and limits match sources/`spine.json`; analogies stay truthful with explicit boundaries (`ultra`: zero unexplained jargon). | Wrong claim/calculation, unmapped core insight, notation drift, unlabeled misleading simplification (`HARD_FAULT` on false central claim). |
| **Story, Hook & Delivery (`C5`, `C7`, `V1`)** | `ORDER`, `LOAD`, `PACING`, `PRACTICE` | 0–5 s hard hook -> 5–15 s pattern interrupt -> 15–30 s curiosity promise; varied WPM & guided `Delivery` shifts; natural presenter voice (zero manual stiffness/AI-slop); 1-sentence resonant ending (`<= 1.2 s` settle). | Syllabus Cold Open (`"In this video we will..."`), flat monotone cadence, `> 35%` dead-air ratio, disruptive pop-quiz pauses, broken promise, or *"In conclusion"* ending. |
| **Clean Frame & Motion Plan (`V2`)** | `VISUAL`, `LOAD` | Visual state changes every 4–7 s, `chrome: "none"`, `>= 35%` negative space, `onScreen: ""` default, progressive reveals on `cues[]`, valid continuity anchors. | Static droughts `> 7 s`, HUD chrome (`chrome != "none"`), persistent reference panels, procedure walls, or on-screen text duplicating narration. |
| **Telemetry & Sound Spec (`V3`)** | `ACCESS`, `AUDIO_SPEC` | `check_plan.py --stage plan` passes clean; when narrated, continuous room tone (`-22 dB` default relative gain) + `<= 2` micro-SFX/scene; clear human sign-off plan. | `check_plan.py` failure, SFX clutter (`> 2`/scene, melodic music over dense math), missing room tone when narrated. |

### Triage and rerun

1. Resolve every `HARD_FAULT` and `MUST_FIX` finding (or reject with written deterministic/source evidence in `record.md`).
2. Edit the owning stage (Stage 1 narrative/coverage/analogies, Stage 2 wording/delivery, Stage 3 scenes/cues/continuity).
3. Rerun `python3 "<mimesis-dir>/scripts/check_plan.py" plan.json --stage plan --write-timeline timeline.json`.
4. Run a second round only if round one changed claims, examples, chapters, or many lines. Stop after two rounds and escalate open disagreements to the user.

**Critique gate is ready when:** zero open `HARD_FAULT` or `MUST_FIX` findings remain across both the technical critic and (when `entry_profile == "novice"`) the Novice-Viewer Script Check, and `check_plan.py --stage plan` passes clean.

---

## Part 2: Verification and delivery (Stage 6)

Run all three gates from `.lesson/<slug>/video/` and record evidence in `verification.md`.

### Modality honesty rule (`V3` & human gate)

Deterministic scripts and vision inspection verify structure, timing, loudness telemetry, caption sync, and still pixels—**never** acoustic warmth, micro-prosody, pronunciation nuance, subtle TTS/SFX artifacts, or full-motion watch feel. Therefore:
- Stage 6 `V3` caps at **`4` (`PROVISIONAL` / `HUMAN_GATE_PENDING`)** until explicit human listening and watch sign-off is recorded.
- Never claim audio taste or full-motion watch quality passed based on transcripts or metrics alone.

| Gate | What must hold | Verification method |
|---|---|---|
| **1. Content, spine & presenter craft** | `spinePath`/`spineRef` (or source hashes) match; coverage matrix & `plan.insights` cover all core insights; promises pay off; simplifications state limits; Stage 3.5 critique log closed (including Novice-Viewer Check when `novice`); spoken script passes. | `check_plan.py --script-prose script.md`, coverage & promise audit, critique log check, fresh-reader retell. |
| **2. Plan, audio & caption telemetry** | `check_plan.py --stage deliver` passes; narration hashes/alignments current; `narrate.py --scan-leaks` has zero hits; `qa_video.py --verify` confirms `ffprobe` streams, fps, resolution, BT.709 color tags, and duration match `timeline.json`; when narrated, `ebur128` hits `-16` to `-14 LUFS`, `<= -1.0 dBTP`, `LRA 4–8 LU` (max `<= 10 LU`), dialogue-stem silence check finds zero dropped lines (skipped in silent mode; never run raw `-45 dB` `silencedetect` on a room-tone-mixed master), and `captions.json` matches delivered `videos/<slug>.srt`. | `check_plan.py --stage deliver`, `narrate.py --scan-leaks`, `qa_video.py --sync-assets`, `qa_video.py --verify` (and `--master-audio` if loudness needs two-pass linear adjustment). |
| **3. Clean frame visual audit & human sign-off** | Contact sheet (`sampleFrames` settled beats) + 3-frame transition `boundaryFrames` strips (`qa_video.py --contact-sheet`) confirm `chrome: "none"`, truthful notation, `>= 28–32 px` type floor, `>= 2.5 px` / `>= 3.5 px` 4:2:0 strokes, `>= 7:1` luma contrast, EBU Title Safe (`96×54 px` + `140–160 px` bottom buffer), `>= 35%` breathing room, zero clipping/overlap; `captionsMode` pixel compliance verified; rights/attribution recorded; **human listening, pronunciation & watch sign-off recorded or explicitly marked `PROVISIONAL`**. | `qa_video.py --contact-sheet`, player SRT/caption check, user sign-off. |

### Deterministic commands

```bash
python3 "<mimesis-dir>/scripts/check_plan.py" plan.json --stage deliver --write-timeline timeline.json
python3 "<mimesis-dir>/scripts/qa_video.py" --sync-assets plan.json --remotion-dir video
python3 "<mimesis-dir>/scripts/qa_video.py" --contact-sheet plan.json --video videos/<slug>.mp4 --out-dir qa/final
python3 "<mimesis-dir>/scripts/qa_video.py" --verify videos/<slug>.mp4 --plan plan.json --timeline timeline.json
python3 "<mimesis-dir>/scripts/narrate.py" plan.json --env-file /path/to/.env --scan-leaks
```

- **Mode-aware `silencedetect`:** `qa_video.py --verify` skips silence checks cleanly in silent mode (`provider: "off"`). In narrated mode with `-36..-40 LUFS` room tone, pass `--dialogue-stem <wav_or_mp3>` to run `silencedetect` on the isolated voice stem (never on the room-tone-mixed master, where room tone masks missing clips or flags intended pauses).
- **Two-pass linear mastering:** If `ebur128` is off `-16` to `-14 LUFS` / `<= -1.0 dBTP`, run `qa_video.py --master-audio` (see [Narration and captions](narration-and-captions.md))—which enforces `normalization_type == "linear"` and never allows dynamic pumping.
- **Manifest pointer:** Update `.lesson/<slug>/manifest.json` under `modalities.video.{activeVersion,planPath,deliveredPath,captionsPath,parableDir}` on delivery.

### Clean frame visual audit (`HARD_FAULT` fail triggers in Gate 3)

Audit every frame in `qa/final/contact-sheet.png` and `qa/final/boundaries.png` against the clean-frame guardrail in [Visuals and motion](visuals-and-motion.md). Fail Gate 3 immediately on any of:
- Any HUD/player chrome, card-box clutter, or text wall duplicating narration.
- Typography `< 28–32 px`, thin `< 2 px` colored strokes, failing the Squint Test, or critical labels colliding with EBU Title Safe / bottom `140–160 px` caption zone.
- Caption mode mismatch: burned captions when `presentation.captionsMode` is `sidecar`, or opaque letterbox trays when `burned`.
- Swapped notation labels, clipped/overlapping text, broken transition carriers, or `< 35%` open negative space.

### Human listening & watch sign-off

Hand subjective verification directly to the user:
1. Voice warmth, vocal contrast, and domain pronunciation listening.
2. Full watch with sound (toggling **sidecar captions** on/off in the player when narrated).
3. Muted watch with captions on.

Record the user's verdict in `verification.md`. Without user sign-off, set status **`PROVISIONAL` (`HUMAN_GATE_PENDING`)** and list every unproven check.

### Lean `verification.md` template

```markdown
# Mimesis verification: {{Title}}

- **Run folder:** {{.lesson/<slug>/video/}} | **Spine:** {{../spine/spine.json or standalone}} | **Effort:** {{low/medium/high/ultra}} | **Timeline:** {{duration, frames, fps}}
- **Presentation:** chrome=`none`, captionsMode=`{{sidecar/burned}}` | **Narration:** {{off, or voice name/ID + model}}
- **Outputs:** `{{videos/<slug>.mp4}}`, `{{videos/<slug>.srt}}` | **Status:** {{Verified or PROVISIONAL (HUMAN_GATE_PENDING)}}

| Gate | Check | Result | Evidence (command, artifact, or reviewer) |
|---|---|---|---|
| 1 | Spine/coverage, promises, spoken lint & Stage 3.5 log (+ `ultra` Novice-Viewer Check) | {{Pass/Fail}} | {{command output + record.md log}} |
| 2 | `check_plan.py --stage deliver`, key-leak scan & caption/SRT sync | {{Pass/Fail}} | {{command output}} |
| 2 | `ffprobe` parity, `ebur128` loudness/LRA & `silencedetect` QA | {{Pass/Fail}} | {{LUFS, dBTP, LRA, stream/duration match}} |
| 3 | Contact sheet, boundary stills & Clean Frame / 4:2:0 audit | {{Pass/Fail}} | {{contact sheet path; zero HUD/text-wall/notation defects}} |
| 3 | Caption mode pixel & SRT check (`sidecar`/`burned`) + rights/attribution | {{Pass/Fail}} | {{frame verification + license note}} |
| 3 | Human listening, pronunciation & watch sign-off | {{Pass/HUMAN_GATE_PENDING}} | {{user response or PROVISIONAL gap}} |

## Skipped checks and limits
{{Any unrun check, reason, and remaining risk — or None}}
```

### Delivery note

Report runtime, resolution/fps, narration voice and `captionsMode`, output paths (`.mp4` and `.srt`), effort and coverage summary, Gate 1–3 evidence, and explicit `Verified` vs. `PROVISIONAL` (`HUMAN_GATE_PENDING`) status.
