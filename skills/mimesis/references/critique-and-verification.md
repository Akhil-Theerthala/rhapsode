# Critique gate and verification

Read Part 1 at the Critique Gate (after Stage 3, before Stage 4 locks voice). Read Part 2 in Stage 6 before delivery. A failed gate blocks the next stage and delivery.

## Part 1: Critique gate (Stage 3.5)

Review the planning package while edits cost seconds instead of TTS credits or render time.

### Critic and inputs

Use one critic per round unless the user names more, and record the choice in `record.md`:
- **Fresh-context critic** (default when available): new session given only the supplied sources plus `record.md`, `script.md`, `plan.json`, and `timeline.json`. Withhold earlier drafts and author rationale so the critic judges what the learner receives.
- **Other-model critic, Parable, user reviewer, or self-critique**: use the critic the user names; fall back to self-critique when no separate reviewer is available.

Ask for **findings only, not rewrites**. Each finding states: `severity` (`must-fix`, `should-fix`, `optional`), one `target` ID (`S01-L02`, `CH01`, `I01`, `S02`), concrete `evidence`, and one proposed fix.

### Review checklist

`check_plan.py` validates structure, IDs, provenance, and timing. The critic judges **presenter voice**, **clean frame**, and teaching truth:

| Area | Pass standard | `must-fix` failure triggers |
|---|---|---|
| **Cold Open & Ending** | 0–5s hard hook -> 5–15s pattern interrupt -> 15–30s curiosity promise; ends at peak insight with a 1-sentence callback or bridge (`<= 1.2s` settle). | Opens with syllabus announcements (`"In this video we will..."`) or telegraphs a flat *"In conclusion"* / *"Today we learned..."* summary ending. |
| **Read-Aloud / Presenter Voice** | Sounds like a charismatic human presenter coaching a smart friend; contractions, Authority Finish cadence, and natural flow. | Imperative manual recitation (`"Third ask... Fix one..."`), stiff textbook prose, or AI-slop clichés. |
| **Rhythm, Contrast & Sound** | Varied sentence lengths and rate contrast, intentional `Delivery` shifts, mid-video re-hooks, connected pacing, and restrained audio polish (room tone + `<=2` micro-SFX/scene when narrated). | Flat uniform cadence, monotone `Delivery`, unmotivated pop-quiz pauses, >35% dead-air ratio, SFX clutter (`>2`/scene, cartoon sounds, melodic music over dense derivations), or missing studio room tone when narrated. |
| **Clean Frame & Motion Plan** | Progressive on-canvas reveals every 4–7s, `>=35%` clean negative space, `onScreen: ""` default when visuals speak. | Static visual droughts (`>7 s` with no visual state change/cue), persistent reference panels, multi-sentence procedure walls, HUD chrome (`chrome` not `none`), or text duplicating narration. |
| **Verified Spine & Rigor** | Every core insight maps to a chapter; examples, numbers, units, notation, and limits match sources; promises pay off later. | Wrong example/claim, unmapped core insight, broken promise, notation drift, or display typo. |

### Triage and rerun

1. Resolve every `must-fix` finding, or reject it in `record.md` with written evidence.
2. Edit the owning stage (Stage 1 narrative/coverage, Stage 2 wording/delivery, Stage 3 scenes/cues/continuity).
3. Rerun `python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage plan --write-timeline timeline.json`.
4. Run a second round only if round one changed claims, examples, chapters, or many lines. Stop after two rounds and escalate open disagreements to the user.

*(A finding discovered after Stage 4 is handled as an edit starting from the earliest invalidated stage.)*

**Critique gate is ready when:** every `must-fix` is resolved or evidenced-rejected in `record.md`, owning stages are updated, and `check_plan.py --stage plan` passes clean.

---

## Part 2: Verification and delivery (Stage 6)

Run all three gates from the run folder and record evidence in `verification.md`.

| Gate | What must hold | Verification method |
|---|---|---|
| **1. Content, coverage & presenter craft** | Source hashes match; coverage matrix and `plan.insights` account for every core insight; promises pay off; simplifications state limits; critique log closed; spoken script passes without manual stiffness. | `check_plan.py --script-prose script.md`, coverage & promise audit, critique log check, fresh-reader retell. |
| **2. Plan, audio & caption agreement** | `check_plan.py --stage deliver` passes; narration hashes/alignments current (when ElevenLabs on); `narrate.py` key-leak scan reports zero hits; `ffprobe` streams, fps, resolution, and duration match `timeline.json`; mix hits `-14` to `-16 LUFS`, `<= -1.0 dBTP`, `LRA 4–8 LU` (max `<= 10 LU`), SFX subordinate (`-14` to `-22 dB` under voice), zero digital-silence pumping; `captions.json` matches delivered `videos/<slug>.srt`. | `check_plan.py --stage deliver --write-timeline timeline.json`, `narrate.py` scan, `ffprobe`, `ffmpeg` audio QA. |
| **3. Clean frame visual audit & accessibility** | Contact sheet and boundary stills show editorial **clean frame** visuals, truthful notation, mobile-readable type (`>= 28–32 px` floor, Squint Test), Mayer Redundancy discipline, zero clipping/overlap, and `>=35%` breathing room; `captionsMode` verified (`sidecar` clean pixels + SRT check, or `burned` clean floating subtitles); rights/attribution recorded; user listening & watch sign-off recorded or marked provisional. | Contact sheet + boundary strips, notation & typography audit on frames, player check, user sign-off. |

### Deterministic commands

```bash
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage deliver --write-timeline timeline.json
ffprobe -v error -show_entries format=duration:stream=codec_name,codec_type,width,height,r_frame_rate -of json videos/<slug>.mp4
ffmpeg -hide_banner -i videos/<slug>.mp4 -af ebur128=peak=true -f null -
ffmpeg -hide_banner -i videos/<slug>.mp4 -af silencedetect=noise=-45dB:d=0.4 -f null -
```

Target `-14` to `-16 LUFS` web speech loudness, true peak `<= -1.0 dBTP`, and `LRA 4–8 LU` (max `<= 10 LU`); keep SFX `-14` to `-22 dB` under voice with continuous room tone preventing digital-silence pumping between lines. Normalize with `loudnorm` before final encode if off target.

### Clean frame visual audit (Gate 3)

Inspect a contact sheet built from `sampleFrames` (every scene start, transition midpoint, settled mid-beat frames, and final frame) plus 3-frame boundary strips (`last frame A / midpoint / first frame B`) for non-cut transitions. See [Visuals and motion](visuals-and-motion.md) for the full visual contract.

**Fail Gate 3 immediately if any final rendered frame contains:**
- HUD or player chrome: progress bars/scrubbers, clocks/timestamps, `CAPTIONS ON`/`CC` badges, `SCENE X/Y` or `CHAPTER X/Y` counters, chapter steppers, or persistent header/footer trays.
- Dashboard clutter or Mayer Redundancy violations: boxes-inside-boxes cards, persistent reference panels, multi-sentence procedure walls, or text walls duplicating narration.
- Typography or hierarchy failures: smallest diagram annotation below the 1080p/mobile floor (`< 28–32 px`), or failing the Squint Test (no single clear typographic boss per frame).
- Caption mode violations: burned-in captions when `presentation.captionsMode` is `sidecar`, or opaque letterbox trays/badges when `burned`.
- Technical visual defects: swapped notation labels (check against `record.md`), clipped or overlapping text, broken transition carriers, or `<35%` clean negative space.

### Agent checks vs. user sign-off

The agent runs every deterministic check and pixel inspection above, and hands subjective verification to the user:
- Voice taste, expressiveness, and pronunciation listening.
- Full watch with sound (and **sidecar captions** toggled on/off in the player when narrated).
- Muted watch with captions on.

Record the user's response in `verification.md`. Without user sign-off, label the delivery **provisional** and list every unproven check.

### Lean `verification.md` template

```markdown
# Mimesis verification: {{Title}}

- **Run folder:** {{.mimesis/<slug>/}} | **Effort:** {{low/medium/high}} | **Timeline:** {{duration, frames, fps}}
- **Presentation:** chrome=`{{none}}`, captionsMode=`{{sidecar/burned}}` | **Narration:** {{off, or voice name/ID + model}}
- **Outputs:** `{{videos/<slug>.mp4}}`, `{{videos/<slug>.srt}}` | **Status:** {{Verified or Provisional}}

| Gate | Check | Result | Evidence (command, artifact, or reviewer) |
|---|---|---|---|
| 1 | Coverage, promises, spoken check & critique log | {{Pass/Fail}} | {{command output + record.md log}} |
| 2 | `check_plan.py --stage deliver` & caption/SRT sync | {{Pass/Fail}} | {{command output}} |
| 2 | Key-leak scan, `ffprobe`, loudness & silence QA | {{Pass/Fail}} | {{LUFS, dBTP, stream/duration match}} |
| 3 | Contact sheet, boundary stills & Clean Frame audit | {{Pass/Fail}} | {{contact sheet path; zero HUD/text-wall/notation defects}} |
| 3 | Caption mode pixel & SRT check (`sidecar`/`burned`) | {{Pass/Fail}} | {{frame verification + SRT check}} |
| 3 | Rights & attribution | {{Pass/Fail}} | {{voice/asset license note}} |
| 3 | User listening, pronunciation & watch sign-off | {{Pass/Provisional}} | {{user response or provisional gap}} |

## Skipped checks and limits
{{Any unrun check, reason, and remaining risk — or None}}
```

### Delivery note

Report runtime, resolution/fps, narration voice and `captionsMode`, output paths (`.mp4` and `.srt`), effort and coverage summary, Gate 1–3 evidence, and any provisional status or skipped checks.
