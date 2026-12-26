# Critique gate and verification

Read Part 1 at Stage 3.5 before Stage 4 locks voice. Read Part 2 in Stage 6 before delivery. A failed gate blocks the next stage and delivery.

Mimesis aligns with Parable's **Core-7 (`C1–C7`) + Video-Plan Pack (`V1–V3`)** rubric, severities (`HARD_FAULT | MUST_FIX | POLISH`), and defect vocabulary (`FACT`, `SCOPE`, `ORDER`, `GROUND`, `LOAD`, `PRACTICE`, `VISUAL`, `ACCESS`, `PACING`, `AUDIO_SPEC`).

## Part 1: Critique gate (Stage 3.5)

Review the planning package while edits cost seconds instead of credits or render time.

### Blind-review packet

Send each reviewer only:

- Supplied sources, or the verified `spine.json` and `exports.json`.
- Agreed scope and deferrals, learner profile, depth, and review effort.
- Current `script.md`, `plan.json`, and `timeline.json`.
- Deterministic check results.

Do **not** send author reasoning, `record.md` critique history, rejected alternatives, earlier drafts, previous scores, or prior review reports. The narrative record stays coordinator-only.

### Reviewers

- **Technical reviewer (all efforts):** Fresh-context blind review, or Parable Core-7 + `V1–V3` council when Parable is invoked. Evaluate sources, script, plan, timeline, and check results.
- **Comprehension check (`entry_profile == "novice"`, every effort):** Dispatch one separate fresh-context reviewer with only the learner-facing screenplay (`Spoken line`, `Visual action`, `On-screen text`) and the one-line goal. Brief it to use general literacy and everyday arithmetic only. Every unexplained term, unintroduced symbol, skipped prerequisite, or analogy without a breaking point is a `MUST_FIX`. If Parable runs the review and its novice-reader seat receives these columns, that report satisfies this check; attach it to `record.md`. If no fresh context is available, log the limit and mark delivery `PROVISIONAL`.

Ask for evidence-first findings only: `[ID] [HARD_FAULT|MUST_FIX|POLISH] [CODE]`, dimension (`C1–C7`, `V1–V3`, or Series check), one target ID, concrete evidence, learner consequence, and one proposed fix. Separate mandatory accuracy and accessibility checks from creative pacing or composition defaults. A reviewer must explain how a departure from a default affects learning before calling it a defect.

### Stage 3.5 checklist (Core-7 + `V1–V3`)

| Area | Defect codes | Pass standard | Blocking triggers |
|---|---|---|---|
| **Verified spine and rigor (`C1–C4`, `C6`)** | `FACT`, `SCOPE`, `GROUND` | Every core concept coverage or user-approved deferral is linked to spine concept IDs; examples, numbers, notation, and limits match sources and spine; analogies stay truthful with boundaries | Wrong claim or calculation, omitted core concept, notation drift, unlabeled misleading simplification |
| **Story, hook, delivery (`C5`, `C7`, `V1`)** | `ORDER`, `LOAD`, `PACING`, `PRACTICE` | Clear opening reason, varied presenter delivery, natural voice, direct ending; pacing defaults serve the learner | Syllabus opening with no hook, monotone delivery that harms comprehension, broken promise, lingering summary ending |
| **Clean frame and motion (`V2`)** | `VISUAL`, `LOAD` | `chrome: "none"`, purposeful visual changes, no HUD or text wall, accessible type floor, readable composition | HUD chrome, text wall duplicating speech, inaccessible type, clipped or overlapping labels, broken transition |
| **Telemetry and sound (`V3`)** | `ACCESS`, `AUDIO_SPEC` | `check_plan.py --stage plan` passes; narrated plans specify room tone and restrained SFX; silent plans mark audio checks `N/A` | `check_plan.py` failure, SFX clutter, missing room tone when narrated |

### Round ownership and triage

1. Resolve every `HARD_FAULT` and `MUST_FIX` finding, or reject it with written source or deterministic evidence in `record.md`.
2. Edit narrative, coverage, and analogies in Stage 1. Revise wording and delivery in Stage 2. Fix scenes, cues, and continuity in Stage 3.
3. Rerun `python3 "<mimesis-dir>/scripts/check_plan.py" plan.json --stage plan --write-timeline timeline.json`.
4. When Parable runs the review, Parable's budget controls review rounds and Parable's single acceptance rule decides the result. Mimesis checks still run before narration.
5. For standalone reviews, repeat only if the first round changed claims, examples, chapters, or many lines. Stop after two rounds and escalate open disagreements to the user.
6. For factual or model corrections, send a request to Episteme. Do not edit the spine in Mimesis.

**Critique gate is ready when:** zero open `HARD_FAULT` or `MUST_FIX` remain, the comprehension check passes when `entry_profile == "novice"`, and `check_plan.py --stage plan` passes cleanly.

---

## Part 2: Verification and delivery (Stage 6)

Resolve delivery paths from the project root. Run verification against the real existence level.

### Completion levels

| Level | Required evidence | Manifest | Not required |
|---|---|---|---|
| **`plan`** | `check_plan.py --stage plan`, Stage 3.5 review closed, spine revision pinned | `completion: "plan"`, `deliveredPath: null`, `captionsPath: null` | Narration, Remotion build, preview, MP4 |
| **`preview`** | Plan complete, synced assets, Remotion Studio preview opens cleanly, contact sheets saved and audited | `completion: "preview"`, `deliveredPath: null`, preview evidence path | Final MP4, full render verification, human watch sign-off |
| **`final`** | Plan and preview complete, all applicable final gates below, delivered MP4, SRT, human sign-off or provisional status | `completion: "final"`, real `deliveredPath` and `captionsPath`, `spineRevision`, `spineSha256`, `stale: false` | Nothing on the final path |

Never report an MP4 or caption file at the `plan` or `preview` level. For explicit Tier C waivers, leave spine fields null and mark every output unverified.

### Modality honesty rule

Deterministic scripts and vision inspection verify structure, timing, loudness telemetry, caption sync, and still pixels. They do not verify acoustic warmth, prosody, pronunciation nuance, subtle artifacts, or full-motion watch feel. Stage 6 `V3` caps at `4` (`PROVISIONAL` / `HUMAN_GATE_PENDING`) until explicit human listening and watch sign-off is recorded.

### Final gates

| Gate | What must hold | Verification method |
|---|---|---|
| **1. Content, spine, presenter craft** | For linked plans, `spineRef` matches the current spine hash and revision. All required concepts in scope are covered or explicitly deferred. Promises pay off. Simplifications state limits. Stage 3.5 closes with all applicable checks passed. | `check_plan.py --script-prose`, coverage and promise audit, critique log, fresh-reader retell |
| **2. Plan, audio, caption telemetry** | `check_plan.py --stage deliver` passes; narration hashes and alignments current; `narrate.py --scan-leaks` clean when a provider is used; `qa_video.py --verify` confirms ffprobe streams, fps, resolution, BT.709 tags, and duration; narrated audio hits `-16` to `-14 LUFS`, true peak `<= -1.0 dBTP`, LRA target `4–8 LU` with hard maximum `10 LU`; isolated dialogue stem passes `silencedetect` when background sound is present; `captions.json` matches delivered `videos/<slug>.srt` | `check_plan.py --stage deliver`, asset sync, `qa_video.py --verify`, `narrate.py --scan-leaks` when applicable |
| **3. Clean frame, human sign-off** | Contact sheet and boundary strips confirm clean frame, truthful notation, type floor, strokes, contrast, title safe, and zero clipping/overlap; caption mode pixels match; rights recorded; human listening, pronunciation, and watch sign-off recorded or `PROVISIONAL` | `qa_video.py --contact-sheet`, player SRT check, user sign-off |

Silent projects (`narration.provider == "off"`) mark key-leak scan, loudness, true peak, LRA, and dialogue-stem checks `SKIP` or `N/A`. They do not need an `.env` file or provider key.

### Synchronization before preview or render

`qa_video.py --sync-assets plan.json --remotion-dir video` refreshes:

- `narration/` and `sfx/` under the Remotion `public/` directory.
- `src/data/timeline.json` and `src/data/captions.json`, which the starter imports.
- `videos/<slug>.srt` at the project root.

Run it before every preview, contact sheet, or render. Do not open Studio while its imported timeline or captions are older than `plan.json`.

### Deterministic commands (final render)

Follow the [starter](../assets/remotion-starter/README.md) to produce the final MP4 and any required `dialogue.wav`. Run these checks from the project root. If regeneration changes timing or media, render again before verification.

```bash
python3 "<mimesis-dir>/scripts/check_plan.py" .lesson/<slug>/video/plan.json --stage deliver --write-timeline timeline.json
python3 "<mimesis-dir>/scripts/qa_video.py" --sync-assets .lesson/<slug>/video/plan.json --remotion-dir .lesson/<slug>/video/video
python3 "<mimesis-dir>/scripts/qa_video.py" --contact-sheet .lesson/<slug>/video/plan.json --video videos/<slug>.mp4 --out-dir .lesson/<slug>/video/qa/final
```

For narrated video with background sound, verify the isolated dialogue stem. For silent or dialogue-only video, omit `--dialogue-stem` and its path.

```bash
python3 "<mimesis-dir>/scripts/qa_video.py" --verify videos/<slug>.mp4 --plan .lesson/<slug>/video/plan.json --dialogue-stem .lesson/<slug>/video/dialogue.wav
```

Only for projects that used ElevenLabs, run the provider scan:

```bash
python3 "<mimesis-dir>/scripts/narrate.py" .lesson/<slug>/video/plan.json --env-file /path/to/.env --scan-leaks
```

- **Dialogue stem:** Required whenever background sound is present (`soundDesign.mode == "minimal"` with room tone or SFX). The checker fails without it. Never run raw `-45 dB` `silencedetect` on a room-tone-mixed master as proof that no line is missing.
- **Two-pass linear mastering:** If loudness is off target, run `qa_video.py --master-audio`. It enforces `normalization_type == "linear"` and never allows dynamic pumping. Default targets are `-16 LUFS`, `-1.5 dBTP`, and `7 LU`, within the hard limits.
- **Manifest pointer:** Update `.lesson/<slug>/manifest.json` `modalities.video` with completion, real paths, spine revision and hash, and staleness.

### Clean frame audit (final renders)

Audit every frame in `qa/final/contact-sheet.png` and `qa/final/boundaries.png`. Fail Gate 3 on any mandatory defect:

- Any HUD or player chrome, card clutter, or text wall duplicating narration.
- Typography below the accessible 28–32 px floor, thin structural strokes, failing Squint Test, or critical labels colliding with title safe or the caption zone.
- Caption mode mismatch: burned captions when `captionsMode` is `sidecar`, or opaque trays when `burned`.
- Swapped notation labels, clipped or overlapping text, or broken transition carriers.

Pacing and composition targets such as visual changes every 4–7 s or `>= 35%` negative space are creative defaults. Record why a deliberate deviation helps learning instead of failing it.

### Lean `verification.md` template

```markdown
# Mimesis verification: {{Title}}

- **Run folder:** `.lesson/<slug>/video/` | **Spine revision:** `{{N}}` (`{{sha256}}`) | **Depth:** `{{low/medium/high}}` | **Entry profile:** `{{novice/practitioner/advanced}}` | **Review effort:** `{{low/medium/high/ultra}}`
- **Completion:** `{{plan | preview | final}}` | **Presentation:** chrome=`none`, captionsMode=`{{sidecar/burned}}` | **Narration:** {{off, or voice name/ID + model}}
- **Outputs that exist:** `{{paths or None}}` | **Status:** {{Verified | PROVISIONAL (HUMAN_GATE_PENDING)}}

| Gate | Check | Result | Evidence |
|---|---|---|---|
| 1 | Spine coverage, promises, spoken lint, Stage 3.5 log, comprehension check | {{Pass/Fail/N/A}} | {{command output + record log}} |
| 2 | `check_plan.py --stage deliver`, leak scan (if provider used), caption/SRT sync | {{Pass/Fail/N/A}} | {{command output}} |
| 2 | ffprobe parity, ebur128 loudness/LRA, dialogue-stem silencedetect | {{Pass/Fail/N/A}} | {{LUFS, dBTP, LRA, stream match}} |
| 3 | Contact sheet, boundary stills, clean-frame and caption audit | {{Pass/Fail/N/A}} | {{paths and defects}} |
| 3 | Human listening, pronunciation, watch sign-off | {{Pass/HUMAN_GATE_PENDING/N/A}} | {{response or gap}} |

## Skipped checks and limits
{{Unrun or inapplicable checks with reasons, or None}}
```

### Delivery note

Report completion level, runtime when rendered, resolution and fps, voice and caption mode, real output paths, spine revision, depth, `entry_profile`, review effort, coverage summary, Gate 1–3 evidence, and `Verified` or `PROVISIONAL` status.
