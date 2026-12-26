---
name: mimesis
description: >-
  Create, edit, or audit YouTube-grade technical lesson videos built in
  Remotion. Use for presenter-voice screenplays, clean-frame 16:9 motion plans,
  ElevenLabs narration and micro-SFX, or captioned silent explainers.
---

# Mimesis

Mimesis turns a **verified spine** into a captioned or narrated Remotion lesson video anchored on five commitments: **presenter voice**, **clean frame**, **sidecar captions**, **spoken beat**, and **verified spine**. Episteme owns the canonical spine and all factual changes. Parable owns iterative Core-7 + `V1–V3` review when invoked. `lexis` owns `spoken` prose lint. `remotion-best-practices` and installed design skills own Remotion mechanics and visuals. ElevenLabs `text-to-speech` and `sound-effects` own voice and SFX conventions, executed through `<mimesis-dir>/scripts/narrate.py` so the agent never reads `.env`.

Route playlist or multi-episode requests to `epos`. Use Mimesis for one standalone or assigned episode video.

Throughout this skill, `<mimesis-dir>` is this skill's installed directory. Resolve delivery paths from the project root: `videos/<slug>.mp4`, `videos/<slug>.srt`, and manifest paths such as `.lesson/<slug>/video/plan.json`.

There is **no video length limit**. Review effort (`low`, `medium`, `high`, `ultra`) sets review and production assurance only. Target content depth (`depth`: `low`, `medium`, `high`) is a separate control. Scriptcraft, motion, voice quality, and verification stay at full craft.

- **New video:** run through Stage 3.5 for plans, through Stage 5 for previews, and all stages for final renders. Record the requested completion level in Stage 6.
- **Edit:** inspect existing artifacts, restart from the earliest invalidated stage, and re-verify downstream gates.
- **Audit:** evaluate existing artifacts against the stages and gates without modifying files.

Load `episteme` to request or reuse a verified spine. If `episteme`, `remotion-best-practices`, or another required skill is missing, stop and ask the user to install it. Keep the verified workflow intact.

## Workspace

Keep working artifacts inside `.lesson/<slug>/video/`. Read `.lesson/<slug>/spine/{spine.json,exports.json,review.json}` from Episteme. Track delivery pointers in `.lesson/<slug>/manifest.json` under `modalities.video`:

- `record.md`: run options, presenter and retention plan, visual style brief, concept coverage matrix, chapter and promise map, notation limits, and critique log. Start from [narrative-record.md](assets/narrative-record.md).
- `script.md`: six-column presenter screenplay (`Line | Spoken line | Delivery | Visual action | On-screen text | Tags`). Start from [script.example.md](assets/script.example.md).
- `plan.json`: version 3 source of truth (`spinePath`, `spineRef`, `meta`, `presentation`, insights with `conceptIds`, promises, chapters, continuity, scenes, spoken beats, cues, narration, `soundDesign`). Start from [plan.example.json](assets/plan.example.json).
- `timeline.json`: derived by `check_plan.py`. Regenerate; never hand-edit.
- `captions.json` and `captions.srt`: cue data and SRT sidecar.
- `narration/` and `sfx/`: voice clips, alignment files, audition samples, room tone, and micro-SFX.
- `video/`: Remotion project bootstrapped from [remotion-starter](assets/remotion-starter/README.md), with `src/data/timeline.json` and `src/data/captions.json` refreshed by asset sync.
- `verification.md`: evidence for Gates 1–3, completion level, and human sign-off status.

Deliver final outputs from the project root: `videos/<slug>.mp4` and `videos/<slug>.srt` unless the user names another path.

Run Stages 1–5 commands from `.lesson/<slug>/video/` unless a command names another directory. Run Stage 6 from the project root.

For Epos episodes, set `seriesPath` to `../../<series-slug>/series.json` and `spinePath` to `../../<series-slug>/spine/spine.json`. Use the shared review and exports. The episode's required coverage is its `primaryConceptIds`. Use earlier concepts for recall without claiming them as primary insights.

## Run options

Resolve before Stage 1 and record in `record.md`:

- **Depth, `entry_profile`, and review effort:** Resolve three separate values.
  - `depth`: `low`, `medium`, or `high`. Inherit the verified spine's depth. Default to `medium` when neither the user nor the spine specifies it. Ask Episteme to resolve any conflict with user settings before planning.
  - `entry_profile`: `novice`, `practitioner`, or `advanced`; inherit from `spine.json` or the user. Accept `course_baseline` as a legacy alias for `practitioner`. If omitted, infer from the request and sources and state the choice.
  - `review_effort`: `low`, `medium` default, `high`, or `ultra`; it sets review budget only.
  - Every `novice` video needs one comprehension check, at every effort level.
- **Content tier:** Tier A uses `.lesson/<slug>/spine/spine.json` plus a Rhapsode lesson; set `plan.json.spinePath: "../spine/spine.json"` and sync `spineRef` with `--sync-hashes`. Tier B uses a verified spine plus exports. Tier C starts from raw notes: load Episteme and prepare a spine first. If the user explicitly waives Episteme, keep `spinePath: null` and mark deliverables unverified.
- **Coverage:** For linked plans, map each insight to `insights[].conceptIds`. Cover all core concepts in scope or record a deferred insight with `reason` and `userApproved: true`.
- **Format and clean frame:** default `1920x1080` at `30 fps`, `presentation.chrome: "none"`.
- **Narration and secrets:** default `off`. Enable ElevenLabs only when requested with a user-named `.env` path outside the run folder and Remotion public folder. Execute all TTS, SFX, and leak-scan calls through `narrate.py`. Never read `.env` directly or guess a voice ID.
- **Sound design (`soundDesign.mode`):** default `"minimal"` when narrated (calibrated looping room tone and 4–6 micro-SFX); `"off"` when silent. When background sound is present, plan an isolated dialogue stem for verification.
- **Captions mode (`presentation.captionsMode`):** generate verified `captions.json` and `captions.srt`. Default `"sidecar"` when narrated; default `"burned"` when silent.
- **Render intent and completion level:** choose `plan`, `preview`, or `final` up front. Preview in Remotion Studio before rendering. Render the final MP4 only when explicitly requested. Record only outputs that exist.

## 1. Story, coverage, and style brief

Load [Script and story](references/script-and-story.md) and the art-direction section of [Visuals and motion](references/visuals-and-motion.md).

- Copy [narrative-record.md](assets/narrative-record.md) to `record.md`.
- Reuse the verified spine from Episteme. If no verified spine exists, request one before planning. If the user waives it, hash supplied resources and stay on Tier C with unverified status.
- Map each required concept to an insight, chapter, and status. Defer only with user approval and a reason.
- Plan the **presenter voice** arc: 10-second Cold Open, central curiosity loop, re-hooks, vocal contrast, chapters, promises, and notation limits. For `entry_profile == "novice"`, complete the Zero-Background Analogy Ladder in `record.md`.
- Lock the **clean frame** `styleBrief` upfront, reusing `spine.json` `visualHandoff` when present.

**Ready when:** every required concept is covered or explicitly deferred, promises name payoffs, the Cold Open hooks without syllabus talk, and `styleBrief` is locked.

## 2. Write the presenter screenplay

Follow [Script and story](references/script-and-story.md) to write `script.md` in **presenter voice**. Tag every factual line with provenance (`claim:`, `ledger:`, `source:`) or kind (`narrative`, `analogy`, `boundary`).

Validate spoken prose. `check_plan.py` delegates to `lexis/scripts/lint_style.py` (falling back to legacy `clear-guide-writing` in trusted skill roots) and degrades to built-in spoken checks when neither is installed:

```bash
python3 "<mimesis-dir>/scripts/check_plan.py" --script-prose script.md --extract-prose script-prose.md
```

Ask a fresh context to retell the through-line and key takeaways from the Spoken column alone, and log the retell in `record.md`.

**Ready when:** `--script-prose` passes with zero errors, every factual value is evidence-tagged, `Delivery` varies, and the fresh-context retell is logged.

## 3. Plan scenes, motion, and continuity (`plan.json` v3)

Load [Visuals and motion](references/visuals-and-motion.md) and build version 3 `plan.json`.

- Set `meta.depth`, `meta.entry_profile`, `meta.effort`, `spinePath`, `spineRef`, `presentation`, `insights` with `conceptIds`, `promises`, `chapters`, and `continuity`.
- Sync the spine pin only after Episteme validation passes. `--sync-hashes` refuses stale exports or a failed spine contract:

```bash
python3 "<mimesis-dir>/scripts/check_plan.py" plan.json --stage plan --sync-hashes --write-timeline timeline.json
```

- Author spoken beats with `visualBeat`, guided `delivery`, multi-cue `cues[]`, `onScreen: ""` default, and valid transition overlap. Leave `captions: null` until Stage 4.

**Ready when:** plan checks pass, spine claims, concepts, sources, symbols, coverage, and exports validate, and warnings are resolved or justified.

## Critique gate (Stage 3.5)

Load [Critique and verification](references/critique-and-verification.md) before locking voice or building video. Send a **blind-review packet**: supplied sources or spine, agreed scope and coverage, learner profile and depth, current `script.md` and `plan.json`, `timeline.json`, and deterministic check results. Exclude author reasoning, rejected alternatives, earlier drafts, scores, and critique history.

For every `entry_profile == "novice"` video, run one comprehension check from the learner-facing screenplay at every effort. If Parable runs the review, Parable's novice-reader check satisfies this requirement when it receives the learner-facing columns and records blocking findings. If Parable runs the review, Parable controls the round budget; Mimesis's checks still run before narration. Standalone Mimesis stops after two rounds and escalates open disagreements to the user.

Resolve every `HARD_FAULT` and `MUST_FIX` in its owning stage, record resolutions in `record.md`, and rerun Stage 3 checks. Factual or model fixes go to Episteme; do not edit the spine directly.

**Ready when:** zero open `HARD_FAULT` or `MUST_FIX` remain, the novice check passes when applicable, and Stage 3 checks pass cleanly.

## 4. Lock voice, timeline, and captions

Load [Narration and captions](references/narration-and-captions.md).

- **Narration off:** keep `timing.mode: "estimated"` and `captionsMode: "burned"`, set `plan.json.captions`, and run:
  ```bash
  python3 "<mimesis-dir>/scripts/check_plan.py" plan.json --stage lock --write-captions --write-timeline timeline.json
  ```
- **ElevenLabs on:** load `text-to-speech` and `sound-effects` when sound design is minimal. Discover or design a voice via `narrate.py`, audition 2–3 script sentences, and lock the user's pick. Set `plan.json.captions` to match `presentation.captionsMode`, then synthesize and lock:

```bash
python3 "<mimesis-dir>/scripts/narrate.py" plan.json --env-file /path/to/.env
python3 "<mimesis-dir>/scripts/narrate.py" plan.json --env-file /path/to/.env --generate-sfx
python3 "<mimesis-dir>/scripts/check_plan.py" plan.json --stage lock --write-captions --write-timeline timeline.json
```

**Ready when:** lock checks pass, narration hashes are current, alignment captions match display text verbatim and agree with `captions.srt`, and the key-leak scan is clean when a provider is used.

## 5. Previsualize and build in Remotion

Follow [Visuals and motion](references/visuals-and-motion.md) to load `remotion-best-practices` and apply the 16:9 Cinema Adapter. Bootstrap `.lesson/<slug>/video/video/` from [remotion-starter](assets/remotion-starter/README.md), wired only to `timeline.json` and `captions.json`.

1. Synchronize before every preview or render. Asset sync refreshes audio, captions, SRT, and the imported `src/data/{timeline.json,captions.json}` copies:
   ```bash
   python3 "<mimesis-dir>/scripts/qa_video.py" --sync-assets plan.json --remotion-dir video
   ```
2. Build a greybox animatic, then inspect stills with `qa_video.py --contact-sheet` (plus sound-only listen and muted watch).
3. Build the full clean-frame composition and inspect final contact sheets. Open Remotion Studio. For requested renders, follow the starter's MP4 and dialogue export commands from `.lesson/<slug>/video/video/`.

**Ready when:** greybox and final contact sheets plus boundary strips are saved and audited, frame count and fps match `timeline.json`, cues land on beat, and Studio previews cleanly. Preview completion needs the Studio preview and stills; it does not require an MP4.

## 6. Verify and deliver

Load [Critique and verification](references/critique-and-verification.md). Run only gates that match the requested completion level.

- **`plan`:** `check_plan.py --stage plan` and Stage 3.5 review pass. Record `completion: "plan"`, no render paths.
- **`preview`:** plan checks pass plus synced assets, Studio preview, and contact sheets. Record `completion: "preview"`, no MP4 path.
- **`final`:** Follow the [final verification commands](references/critique-and-verification.md#deterministic-commands-final-render) from the project root. Verify the mastered or silent MP4. Pass `--dialogue-stem` for narration with background sound. Run `--scan-leaks` only for provider projects.

Update `.lesson/<slug>/manifest.json` `modalities.video` with completion and real delivered paths. For verified spines, record `spineRevision`, `spineSha256`, and `stale: false`. For waived runs, leave spine fields null and retain unverified status. Mark final renders `PROVISIONAL` (`HUMAN_GATE_PENDING`) until the user signs off.

**Done when:** the requested completion level passes its gates in `verification.md`, `manifest.json` points only to outputs that exist, and user sign-off or explicit `PROVISIONAL` status is recorded.
