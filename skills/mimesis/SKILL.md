---
name: mimesis
description: >-
  Create, edit, or audit engaging YouTube-grade lesson videos in computer
  science, math, and technical fields built in Remotion. Use for presenter-style
  video screenplays, clean-frame motion plans, ElevenLabs voice discovery and
  narration, or captioned silent explainers from a verified lesson or brief.
---

# Mimesis

Mimesis turns a verified technical scope into a captivating, Remotion-built lesson video anchored on five commitments: **presenter voice**, **clean frame**, **sidecar captions**, **spoken beat**, and **verified spine**. Rhapsode owns verified claims; `remotion-best-practices` and installed design skills own Remotion mechanics and editorial visuals; ElevenLabs `text-to-speech` and `sound-effects` own voice and SFX model conventions (executed via `scripts/narrate.py` so the agent never opens `.env`).

There is **no video length limit**. Effort changes content scope and depth only—scriptcraft, motion choreography, voice quality, and verification stay at full craft.

- **New video:** run Stages 1–6 in order, including the Stage 3.5 Critique Gate.
- **Edit:** inspect existing artifacts, restart from the earliest invalidated stage, and re-verify downstream gates.
- **Audit:** evaluate existing artifacts against the stages and gates without modifying files.

If `remotion-best-practices` is missing, ask the user to install it: `npx skills add remotion-dev/skills --skill remotion-best-practices`.

## Workspace

Store working files in `.mimesis/<slug>/` (add a suffix if it exists):

- `record.md`: run options, presenter & retention plan, visual style brief, source coverage matrix, chapter/promise map, notation limits, and critique log. Start from [narrative-record.md](assets/narrative-record.md).
- `script.md`: six-column presenter screenplay (`Line | Spoken line | Delivery | Visual action | On-screen text | Tags`). Start from [script.example.md](assets/script.example.md).
- `plan.json`: v3 authored source of truth for `presentation`, insights, promises, chapters, continuity, scenes, **spoken beats**, cues, and narration metadata. Start from [plan.example.json](assets/plan.example.json).
- `timeline.json`: derived by `check_plan.py` (never hand-edited).
- `captions.json` & `captions.srt`: `@remotion/captions`-compatible cues and SRT sidecar.
- `narration/`: generated audio, alignment JSON, and audition samples when ElevenLabs is enabled.
- `sfx/`: generated looping room tone and restrained micro-SFX assets when sound design is enabled.
- `video/`: Remotion project (`narration/` and `sfx/` copied into `video/public/` before preview/render).
- `verification.md`: evidence for all three delivery gates.

Deliver final outputs to `videos/<slug>.mp4` and `videos/<slug>.srt` unless the user names another path. Run commands from `.mimesis/<slug>/`; `$MIMESIS` names this skill's installed folder.

## Run options

Resolve before Stage 1 and record in `record.md`:

- **Effort:** default `medium` (`low`, `medium`, `high`). Low still covers every core insight across supplied resources without dropping core ideas.
- **Content tier:** Tier A (verified Rhapsode lesson), Tier B (ledger + claims), Tier C (raw topic/notes — run Rhapsode stages 1–4 first, keep Rhapsode files read-only; if user waives Rhapsode, label deliverables unverified).
- **Format & clean frame:** default `1920x1080` at `30 fps`, `presentation.chrome: "none"`.
- **Narration & secrets:** default `off`. Enable ElevenLabs only when requested with a user-named `.env` path (`--narrate elevenlabs --env-file /path/to/.env`); if no path is given, ask and wait. **Never open `.env`**—`scripts/narrate.py` executes both TTS (`text-to-speech`) and SFX (`sound-effects`) in an isolated process and scans outputs for key leaks. Always discover, design, or audition voices via `narrate.py`—never guess a voice ID from memory.
- **Sound design (`soundDesign.mode`):** default `"minimal"` when narrated (looping room tone + 4–6 restrained micro-SFX via `sound-effects` / `narrate.py --generate-sfx`); `"off"` when silent.
- **Captions mode (`presentation.captionsMode`):** always generate verified `captions.json` and `videos/<slug>.srt`. Default `"sidecar"` when narration is on (keep video pixels clean unless the user explicitly asks for burned-in subtitles); default `"burned"` when narration is off (clean floating subtitles, zero chrome).
- **Render intent:** build and preview in Remotion Studio first; render the final MP4 only when explicitly requested.

## 1. Story, coverage, and style brief

Load [Script and story](references/script-and-story.md) and the art-direction section of [Visuals and motion](references/visuals-and-motion.md).

- Copy [narrative-record.md](assets/narrative-record.md) to `record.md`.
- Audit and hash every supplied resource; map every core insight into the source coverage matrix (**verified spine**).
- Plan the **presenter voice** arc: 10-second Cold Open ("What, then Why"), central curiosity loop, re-hooks, vocal contrast shifts, chapters, promises, and notation/simplification limits.
- Lock the **clean frame** `styleBrief` upfront (4-token subject-grounded palette, display + body/mono fonts, `chrome: "none"`, `captionsMode`).

**Ready when:** every core insight maps to a chapter or has a documented deferral reason; promises name future payoffs; Cold Open hooks without syllabus meta-talk; `styleBrief` is set.

## 2. Write the presenter screenplay

Follow [Script and story](references/script-and-story.md) to write `script.md` in natural, magnetic **presenter voice** (Vinh Giang's 5 vocal foundations, conversational rhythm, `Delivery` intent, coach aloud with minimal on-screen text). Tag every line with provenance (`claim:`, `ledger:`, `source:`) or kind (`narrative`, `analogy`, `boundary`).

Validate spoken lines with the built-in spoken checker (do not run `clear-guide-writing` strict manual mode on spoken narration):

```bash
python3 "$MIMESIS/scripts/check_plan.py" --script-prose script.md --extract-prose script-prose.md
```

Ask a fresh context to retell the through-line and key takeaways from the Spoken column alone.

**Ready when:** `--script-prose` passes with zero hard errors; every factual value is evidence-tagged; reading aloud sounds like a captivating human presenter rather than a manual.

## 3. Plan scenes, motion, and continuity (`plan.json` v3)

Load [Visuals and motion](references/visuals-and-motion.md) and build v3 `plan.json` (you may also sync `script.md` via `--stage plan --write-script script.md`).

- Set `presentation` (`chrome: "none"`, `captionsMode`, `styleBrief`), `insights`, `promises`, `chapters`, and `continuity` anchors.
- Author connected **spoken beats** using `visualBeat`, `delivery`, multi-cue `cues[]` inside fluid lines, `onScreen: ""` by default, crisp holds (no excessive dead air), and speech-bridged transitions (`allowSpeechBridge`) where flow continues.
- Leave `captions: null` until Stage 4.

Run the plan check and derive the timeline:

```bash
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage plan --write-timeline timeline.json
```

**Ready when:** plan checks pass, every core insight and promise is mapped, visual beats vary cleanly, and dead-air warnings are resolved.

## Critique gate (Stage 3.5)

Load [Critique and verification](references/critique-and-verification.md) before locking voice or building video. Give a fresh-context critic (or user-named critic/model/Parable, withholding author rationale) the sources, `record.md`, `script.md`, `plan.json`, and `timeline.json`.

Resolve every `must-fix` finding—including 10-second Cold Open failures, textbook/robotic cadence, bloated dead air, or HUD/card clutter—in its owning stage, record resolutions in `record.md`, and rerun Stage 3 checks.

**Ready when:** zero open `must-fix` findings remain and Stage 3 checks pass cleanly.

## 4. Lock voice, timeline, and captions

Load [Narration and captions](references/narration-and-captions.md).

- **Narration off:** keep `timing.mode: "estimated"` and `captionsMode: "burned"`, add `captions` paths to `plan.json`, and run `check_plan.py plan.json --stage lock --write-captions`.
- **ElevenLabs on:** load `text-to-speech` (and `sound-effects` when `soundDesign.mode` is `"minimal"`). Discover or design a warm, expressive voice via `narrate.py` (`--list-voices`, `--search-voices`, or `--design-voice`), audition 2–3 real expressive script sentences via `--sample-text`, and get the user's pick before full synthesis. Generate stitched `eleven_v4` audio, optional restrained micro-SFX/room tone, and lock captions:

```bash
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env --generate-sfx
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage lock --write-captions
```

**Ready when:** lock checks pass, all narration hashes are current, captions match display text verbatim and agree with `captions.srt`, and the key-leak scan is clean.

## 5. Previsualize and build in Remotion

Follow [Visuals and motion](references/visuals-and-motion.md) to load `remotion-best-practices` and apply `frontend-design` (adapted for full-bleed 16:9 cinema), plus `diagram-design` or `anatomy` with web-card chrome stripped when figures fit. Build under `.mimesis/<slug>/video/`.

1. Build a greybox animatic from `timeline.json` and audio; inspect boundary strips and the `sampleFrames` contact sheet (plus sound-only listen and muted greybox watch).
2. Build the full **clean frame** composition with editorial motion choreography, copy `narration/*` to `video/public/narration/` and `sfx/*` to `video/public/sfx/`, mix room tone and micro-SFX under dialogue per [Visuals and motion](references/visuals-and-motion.md), render `<CaptionsLayer>` only when `captionsMode === "burned"`, and open Remotion Studio. Render the MP4 only when run options allow it.

**Ready when:** every scene is implemented with zero HUD chrome, frame count and fps match `timeline.json`, cues land on beat, and Studio previews cleanly.

## 6. Verify and deliver

Load [Critique and verification](references/critique-and-verification.md) and run all three gates:

```bash
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage deliver --write-timeline timeline.json
```

Run every deterministic check (`ffprobe`, `-16 LUFS` / `-1 dBTP` `ebur128`, `silencedetect`, key-leak scan, and the **clean frame** contact-sheet visual audit). Hand off voice taste, pronunciation listening, and final watch (with **sidecar captions** tested when narrated) to the user; mark delivery provisional if user review is skipped. Record all evidence in `verification.md`.

**Done when:** all three gates pass in `verification.md`, the encoded MP4 and delivered `videos/<slug>.srt` match `timeline.json`, and user sign-off or explicit provisional status is recorded.
