---
name: mimesis
description: >-
  Create, edit, or audit YouTube-grade technical lesson videos built in
  Remotion. Use for presenter-voice screenplays, clean-frame 16:9 motion plans,
  ElevenLabs narration and micro-SFX, or captioned silent explainers.
---

# Mimesis

Mimesis turns a **verified spine** into a captivating, Remotion-built lesson video anchored on five commitments: **presenter voice**, **clean frame**, **sidecar captions**, **spoken beat**, and **verified spine**. Rhapsode owns the canonical spine and verified claims; Parable owns iterative Core-7 + `V1–V3` critique; `clear-guide-writing` owns `spoken` prose lint; `remotion-best-practices` and installed design skills own Remotion mechanics and editorial visuals; ElevenLabs `text-to-speech` and `sound-effects` own voice and SFX model conventions (executed via `scripts/narrate.py` so the agent never reads `.env`).

There is **no video length limit**. Effort (`low`, `medium`, `high`, `ultra`) sets content scope, depth, and entry floor only—scriptcraft, motion choreography, voice quality, and verification stay at full craft.

- **New video:** run Stages 1–6 in order, including the Stage 3.5 Critique Gate.
- **Edit:** inspect existing artifacts, restart from the earliest invalidated stage, and re-verify downstream gates.
- **Audit:** evaluate existing artifacts against the stages and gates without modifying files.

If `remotion-best-practices` is missing, ask the user to install it: `npx skills add remotion-dev/skills --skill remotion-best-practices`.

## Workspace

Keep every working artifact inside `.lesson/<slug>/video/` (reading `.lesson/<slug>/spine/{spine.json,exports.json}` read-only for Tier A/B runs; standalone Tier C runs use `.lesson/<slug>/video/` with `"spinePath": null`):

- `record.md`: run options, presenter & retention plan, visual style brief, source coverage matrix, chapter/promise map, notation limits (plus Zero-Background Analogy Ladder at `ultra`), and critique log. Start from [narrative-record.md](assets/narrative-record.md).
- `script.md`: six-column presenter screenplay (`Line | Spoken line | Delivery | Visual action | On-screen text | Tags`). Start from [script.example.md](assets/script.example.md).
- `plan.json`: v3 authored source of truth (`spinePath`, `presentation`, insights, promises, chapters, continuity, scenes, **spoken beats**, cues, narration, and `soundDesign`). Start from [plan.example.json](assets/plan.example.json).
- `timeline.json`: derived by `check_plan.py` (regenerate, never hand-edit).
- `captions.json` & `captions.srt`: `@remotion/captions`-compatible cues and SRT sidecar.
- `narration/` & `sfx/`: generated voice clips, alignment JSON, audition samples, looping room tone, and micro-SFX.
- `video/`: Remotion project (`narration/` and `sfx/` copied into `video/public/` before preview or render).
- `verification.md`: evidence for Gates 1–3 and human sign-off status.

Deliver final outputs to `videos/<slug>.mp4` and `videos/<slug>.srt` unless the user names another path. Run commands from `.lesson/<slug>/video/`; `$MIMESIS` names this skill's installed folder.

## Run options

Resolve before Stage 1 and record in `record.md`:

- **Effort:** default `medium` (`low`, `medium`, `high`, `ultra`). Every effort covers all core insights with zero silent Pareto cuts; `ultra` climbs to full `high` mastery from a zero-background floor (literacy + arithmetic only) with a mandatory Novice-Viewer Script Check in Stage 3.5.
- **Content tier:** Tier A (`.lesson/<slug>/spine/spine.json` + Rhapsode lesson — set `plan.json.spinePath: "../spine/spine.json"` and reuse `visualHandoff` when present), Tier B (`spine.json` + `exports.json`), Tier C (raw topic/notes — run Rhapsode stages 1–3 first; if user waives Rhapsode, keep `spinePath: null` and mark deliverables unverified).
- **Format & clean frame:** default `1920x1080` at `30 fps`, `presentation.chrome: "none"` (enforced strictly).
- **Narration & secrets:** default `off`. Enable ElevenLabs only when requested with a user-named `.env` path (`--narrate elevenlabs --env-file /path/to/.env`); ask and wait if unnamed. Execute all TTS and SFX calls through `scripts/narrate.py`—never read `.env` directly, and always discover, design, or audition voices via `narrate.py` rather than guessing a voice ID.
- **Sound design (`soundDesign.mode`):** default `"minimal"` when narrated (looping room tone + 4–6 micro-SFX via `narrate.py --generate-sfx`); `"off"` when silent.
- **Captions mode (`presentation.captionsMode`):** always generate verified `captions.json` and `videos/<slug>.srt`. Default `"sidecar"` when narrated (clean pixels unless user opts into burned captions); default `"burned"` when silent.
- **Render intent:** preview in Remotion Studio first; render the final MP4 only when explicitly requested.

## 1. Story, coverage, and style brief

Load [Script and story](references/script-and-story.md) and the art-direction section of [Visuals and motion](references/visuals-and-motion.md).

- Copy [narrative-record.md](assets/narrative-record.md) to `record.md`.
- Link `.lesson/<slug>/spine/spine.json` (`spinePath`) or audit and SHA-256 hash supplied resources; map every core insight into the source coverage matrix (**verified spine**).
- Plan the **presenter voice** arc: 10-second Cold Open ("What, then Why"), central curiosity loop, re-hooks, vocal contrast shifts, chapters, promises, and notation/simplification limits (plus the Zero-Background Analogy Ladder when `effort == "ultra"`).
- Lock the **clean frame** `styleBrief` upfront (reusing and 7:1-recalibrating `spine.json::visualHandoff` when present; 4-token palette, fonts, `chrome: "none"`, `captionsMode`).

**Ready when:** every core insight maps to a chapter or has a documented deferral reason; promises name future payoffs; Cold Open hooks without syllabus meta-talk; `styleBrief` is locked.

## 2. Write the presenter screenplay

Follow [Script and story](references/script-and-story.md) to write `script.md` in magnetic **presenter voice** (Vinh Giang's 5 vocal foundations, guided `Delivery` cues, coach aloud with minimal on-screen text). Tag every line with provenance (`claim:`, `ledger:`, `source:`) or kind (`narrative`, `analogy`, `boundary`).

Validate spoken prose (`check_plan.py` automatically delegates to `clear-guide-writing/scripts/lint_style.py --register spoken` when installed and degrades cleanly to built-in zero-FP spoken checks standalone):

```bash
python3 "$MIMESIS/scripts/check_plan.py" --script-prose script.md --extract-prose script-prose.md
```

Ask a fresh context to retell the through-line and key takeaways from the Spoken column alone.

**Ready when:** `--script-prose` passes with zero errors; every factual value is evidence-tagged; reading aloud sounds like an engaging presenter.

## 3. Plan scenes, motion, and continuity (`plan.json` v3)

Load [Visuals and motion](references/visuals-and-motion.md) and build v3 `plan.json` (sync `script.md` via `--stage plan --write-script script.md` if needed).

- Set `spinePath`, `presentation` (`chrome: "none"`, `captionsMode`, `styleBrief`), `insights`, `promises`, `chapters`, and `continuity` anchors.
- Author connected **spoken beats** using `visualBeat`, guided `delivery`, multi-cue `cues[]`, `onScreen: ""` default, crisp holds, and `allowSpeechBridge` transitions. Leave `captions: null` until Stage 4.

```bash
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage plan --write-timeline timeline.json
```

**Ready when:** plan checks pass, spine claim/concept/source refs validate, visual beats vary cleanly, and dead-air/monotony warnings are resolved.

## Critique gate (Stage 3.5)

Load [Critique and verification](references/critique-and-verification.md) before locking voice or building video. Dispatch a **blind review** (fresh context or Parable Core-7 + `V1–V3` council, withholding author rationale) over the sources, `record.md`, `script.md`, `plan.json`, and `timeline.json`. At `effort == "ultra"`, also run a mandatory fresh-context **Novice-Viewer Script Check** (literacy + arithmetic only).

Resolve every `HARD_FAULT` and `MUST_FIX` finding in its owning stage, record resolutions in `record.md`, and rerun Stage 3 checks.

**Ready when:** zero open `HARD_FAULT` or `MUST_FIX` findings remain (including novice comprehension at `ultra`) and Stage 3 checks pass clean.

## 4. Lock voice, timeline, and captions

Load [Narration and captions](references/narration-and-captions.md).

- **Narration off:** keep `timing.mode: "estimated"` and `captionsMode: "burned"`, set `captions` paths in `plan.json`, and run `check_plan.py plan.json --stage lock --write-captions`.
- **ElevenLabs on:** load `text-to-speech` (and `sound-effects` when `soundDesign.mode` is `"minimal"`). Discover or design a voice via `narrate.py` (`--list-voices`, `--search-voices`, `--design-voice`), audition 2–3 real script sentences via `--sample-text`, and lock the user's pick before full synthesis:

```bash
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env --generate-sfx
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage lock --write-captions
```

**Ready when:** lock checks pass, all narration hashes are current, captions match display text verbatim and agree with `captions.srt`, and the key-leak scan is clean.

## 5. Previsualize and build in Remotion

Follow [Visuals and motion](references/visuals-and-motion.md) to load `remotion-best-practices` and apply the **16:9 Cinema Adapter** for `frontend-design`, `diagram-design`, and `anatomy` (web-card chrome stripped). Build under `.lesson/<slug>/video/video/`.

1. Build a greybox animatic from `timeline.json` and audio; inspect boundary strips and the `sampleFrames` contact sheet (plus sound-only listen and muted watch).
2. Build the full **clean frame** composition, copy `narration/*` to `video/public/narration/` and `sfx/*` to `video/public/sfx/`, mix audio with exact `Math.pow(10, volumeDb / 20)` gain, render `<CaptionsLayer>` only when `captionsMode === "burned"`, and open Remotion Studio. Render the MP4 only when run options allow it.

**Ready when:** every scene renders with zero HUD chrome, frame count and fps match `timeline.json`, cues land on beat, and Studio previews cleanly.

## 6. Verify and deliver

Load [Critique and verification](references/critique-and-verification.md) and run all three gates:

```bash
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage deliver --write-timeline timeline.json
```

Run every deterministic check (`ffprobe`, two-pass `loudnorm` if off `-14` to `-16 LUFS` / `-1.0 dBTP` / `LRA 4–8 LU`, `ebur128`, `silencedetect`, key-leak scan, and the **clean frame** contact-sheet audit). Hand voice taste, pronunciation listening, and full watch (toggling **sidecar captions** when narrated) to the user; mark delivery **`PROVISIONAL`** (`HUMAN_GATE_PENDING`) whenever user listening/watch sign-off is pending.

**Done when:** Gates 1–3 pass in `verification.md`, the encoded MP4 and delivered `videos/<slug>.srt` match `timeline.json`, and user sign-off or explicit `PROVISIONAL` status is recorded.
