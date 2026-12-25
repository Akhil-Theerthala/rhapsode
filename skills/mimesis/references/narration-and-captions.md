# Narration, sound design, and captions

Load this reference in Stage 4 when locking **presenter voice**, **spoken beat** audio, subtle **sound design**, and **sidecar captions** (or burned subtitles in silent mode).

## Installed ElevenLabs skills and secret boundary

Consult the installed ElevenLabs skills when you need deep provider details, then execute every lesson API call through `scripts/narrate.py` (`$MIMESIS` names the installed Mimesis skill folder):

- **`text-to-speech` skill**: `eleven_v4` model reference, `voice_settings`, zero-cost `audio_effects` (`EffectsSpecInput`, e.g. subtle `small_room` warmth or intentional `old_radio` for historical quotes), CLI onboarding (`npx -y @elevenlabs/cli@latest onboard init`), and free-plan pre-made voice fallback (`George`, `Sarah`, `Daniel`).
- **`sound-effects` skill**: `eleven_text_to_sound_v3` prompt craft, `duration_seconds` (`0.5–30 s`), `prompt_influence` (`0–1`), and `loop: true` seamless room-tone textures.
- **Secret boundary**: Narration defaults to `off` (silent explainer with **burned** floating subtitles and SRT). Enable ElevenLabs only when the user asks and names an `.env` file outside the run folder and `video/public/`. The agent never opens `.env` or runs manual `curl`; `scripts/narrate.py` runs both TTS and `--generate-sfx`/`--sfx-prompt` in-process, redacts key literals from errors, and scans run + `videos/` text files for leaks.

## Voice first, never guess

Every **presenter voice** choice starts with live discovery and user audition. Never invent or hardcode a voice ID from memory, and avoid Legacy Default voices (phased out in favor of licensed **Infinity (∞)**, Professional, and Voice Design v4 voices). Check commercial rights first, never clone or prompt a named real person without consent, and disclose synthetic narration in credits or description.

1. **User-supplied voice ID or saved series profile:** Jump straight to auditioning on script lines.
2. **List saved account voices** (filters out `is_legacy` automatically):
   ```bash
   python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env --list-voices
   ```
   On a **free plan**, Voice Library voices return HTTP `402` (`paid_plan_required`); select a pre-made voice from `--list-voices` (e.g., George `JBFqnCBsd6RMkjVDRZzb`, Sarah `EXAVITQu4vr4xnSDxMaL`, Daniel `onwK4e9ZLuTAKqWW03F9`).
3. **Search curated Voice Library voices** with free `preview_url` MP3s (zero TTS credits):
   ```bash
   python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env --search-voices \
     --use-case conversational --category professional --featured \
     --download-previews voice-previews/
   ```
   Best filters for warm, creative, empathetic educators: `--use-case` (`conversational`, `informative_educational`, `narrative_story`), `--category` (`professional` or `high_quality`), `--descriptive` (`warm`, `friendly`, `engaging`, `expressive`, `calm`), sorted by `usage_character_count_1y`. Save a pick with `--add-voice PUBLIC_OWNER_ID VOICE_ID --name "Series Host"`.
4. **Design an original presenter voice (`eleven_ttv_v4`)** when library voices fall short:
   ```bash
   python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env \
     --design-voice "A warm, charismatic, articulate educator in their early 30s with natural conversational rhythm, crisp vocal clarity, a subtle smile in the voice, expressive pitch range, and intimate close-mic podcast studio warmth — enthusiastic without sounding like an ad announcer." \
     --design-out design-previews/
   ```
   Save the chosen preview with `--save-designed-voice GENERATED_VOICE_ID --name "Series Host"`.
5. **Audition before full generation:** Test 2–3 candidates on **two to three expressive script sentences** (technical terms + tonal pivot) using standalone `--sample-text` (works before `plan.json` exists):
   ```bash
   python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env --voice-id VOICE_ID \
     --sample-text "[warmly] Imagine sixteen sorted cards face down — one flip in the middle throws away half the table. [curious] How many flips to reach one?" \
     --sample-out audition-1.mp3
   ```
   Reject both flat robotic monotony *and* cheesy ad-announcer overacting, plus any wrong term, number, or clipped ending. Favor warm, human-paced vocal variety and lock the user's pick (`voiceId`, `voiceName`, `voiceNotes`) before generating all lines.

## Expressive `eleven_v4` delivery playbook

| Model ID | Role | Settings & limits |
|---|---|---|
| `eleven_v4` *(default)* | Primary **presenter voice** (90+ languages, 10k chars/req, native Audio Tags, inline IPA, request stitching). | `stability: 0.35–0.45`, `similarity_boost: 0.70–0.80`. **Omit `style`, `speed`, and SSML `<break>`** (`narrate.py` strips unsupported keys). |
| `eleven_multilingual_v2` | Fallback if v4 drifts on very long narration or explicit `speed` control is needed. | `stability: 0.45–0.55`, `similarity_boost: 0.75`, `style: 0`, `speed: 0.9–1.15`. Supports stitching and `<break>`. |
| `eleven_v3` | Alternate expressive model if requested. | `stability` in `{0.0, 0.5, 1.0}` (Creative/Natural/Robust). Uses `previous_text`/`next_text` (no `previous_request_ids`). |

- **Inline Audio Tags & phrasing (`ttsText` only):** Keep display `text` pristine. Use at most one tag per tonal shift (`[warmly]`, `[curious]`, `[thoughtful]`, `[whispers]`, `[excited]`, `[chuckles]`, `[pause]`); emotion carries forward in `eleven_v4` until reset. Use `—` for presenter pivots and `...` for suspension; expand symbols/units in `ttsText`, avoid slash tokens (`a/b`), and pin recurring terms in a Pronunciation Dictionary.
- **Optional `narration.audioEffects`:** Forward zero-cost spatial/filter processing (`environment_id`, `distance`, `send_level`, `filter_preset_id`, `background_noise_id`, `pan`) when intentional (requires `mp3_*`, `wav_*`, or `opus_*`; stereo reverb/pan is rejected on `pcm_*`/`ulaw_*`/`alaw_*`).
- **Stitching & connected pacing:** `narrate.py` (`stitching: "auto"`) saves `requestId` on every line, retains it across skipped lines, passes `previous_request_ids` + `next_text` (or `next_request_ids` on `--line` edits), and resets at chapter boundaries and `scene.reset: true`. Keep linked-beat gaps tight (`leadInMs: 80–250 ms`, `holdAfterMs: 120–350 ms`); reserve `1200–3500 ms` holds for visual reveals or prediction beats.

```bash
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage lock --write-captions
```

## Sound design and micro-SFX (`eleven_text_to_sound_v3`)

Subtle physical audio cues make motion feel tactile and eliminate digital dead-air pumping between clips—without ever competing with comprehension (Mayer Coherence principle: **no melodic music over dense math/code derivations**).

- **4-tier audio mix hierarchy:**
  1. **Dialogue (anchor):** `-14` to `-16 LUFS`, true peak `<= -1.0 dBTP`, **`LRA 4–8 LU`**.
  2. **Micro-SFX (punctuation):** `-14` to `-22 dB` below voice (`0.10–0.24` Remotion `<Audio volume>`). **Cap at 1–2 micro-SFX per scene** (quiet beats stay quiet).
  3. **Continuous Room Tone (glue):** `loop: true` at `-36` to `-40 dBFS` (`0.03–0.06` Remotion gain) running uninterrupted beneath stitched TTS clips so silences never drop to jarring digital black.
  4. **Music (optional, intros/outros only):** `-24` to `-32 dB` below voice, muted during core derivations.

| Asset ID | `durationSeconds` | `promptInfluence` | `loop` | Timing | Prompt recipe (`eleven_text_to_sound_v3`) |
|---|---|---|---|---|---|
| `roomTone` | `10.0` | `0.60` | `true` | bed | `"Subtle warm quiet podcast studio room tone, steady soft air, no hum, no clicks"` |
| `tap` | `0.5` | `0.80` | `false` | `cue` | `"Soft muted wooden tap, tactile minimalist UI click, dry close mic"` |
| `swish` | `0.6` | `0.75` | `false` | `anticipation` | `"Soft airy paper swish transition, gentle brushed felt movement, subtle"` |
| `chime` | `1.2` | `0.75` | `false` | `settle` | `"Warm soft wooden marimba harmonic chime, gentle confirmation, clean decay"` |
| `breath` | `1.5` | `0.65` | `false` | `cue` | `"Subtle warm low felt swell, soft chapter transition breath, cinematic minimal"` |

Generate all declared `soundDesign` assets from `plan.json` (or a one-off cue with `--sfx-prompt`), then copy `sfx/` to `video/public/sfx/`:

```bash
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env --generate-sfx
python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env \
  --sfx-prompt "Soft muted wooden tap, dry close mic" --sfx-out tap.mp3 --sfx-duration 0.5
```

## Captions policy (`sidecar` vs `burned`)

`check_plan.py --stage lock --write-captions` writes `@remotion/captions`-compatible `captions.json` (`lineId`, `text`, `startMs`, `endMs`, `timestampMs`, `confidence`) and `videos/<slug>.srt`.

- **Narrated default (`presentation.captionsMode: "sidecar"`):** Keep rendered video pixels a **clean frame**—ship verified `videos/<slug>.srt` and `captions.json` as sidecar tracks unless the user explicitly opts into burned captions.
- **Silent default (`presentation.captionsMode: "burned"`):** Burn clean floating subtitles in the bottom safe area (no letterbox tray, no `CAPTIONS ON` badge) plus the matching SRT sidecar.

## Edits after narration, Remotion copy, and audio QA

- **Wording edit:** Update `plan.json` (sync `script.md` via `--stage plan --write-script script.md`), regenerate changed lines with `--line S02-L03`, then rerun `--stage lock --write-captions`.
- **Timing/hold edit:** Leave audio untouched; rerun `--stage plan` and `--stage lock --write-captions`.
- **Cue-word edit:** Run `narrate.py plan.json --sync-cues` (zero API calls), then `--stage lock --write-captions`.
- **Voice/model/settings change:** Warn the user with line and character counts before `--force`.
- **Remotion copy:** Copy `.mimesis/<slug>/narration/` into `video/public/narration/` and `.mimesis/<slug>/sfx/` into `video/public/sfx/` before preview or render, and re-copy after any regeneration.
- **Audio QA:** Confirm stream/duration with `ffprobe`; verify loudness (`-14` to `-16 LUFS`, `<= -1.0 dBTP`, `LRA <= 10 LU`, target `4–8 LU`) via `ffmpeg -hide_banner -i videos/<slug>.mp4 -af ebur128=peak=true -f null -` (normalize with `loudnorm=I=-16:TP=-1.0:LRA=7 -ar 48000` if needed); scan gaps with `silencedetect=noise=-45dB:d=0.4`; hand pronunciation listening, voice taste, and final watch to the user (provisional until signed off).

## Official sources

- [ElevenLabs voices & Infinity catalog](https://elevenlabs.io/docs/overview/capabilities/voices)
- [Eleven v4 & Audio Tags](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4)
- [Text-to-speech with timestamps](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps)
- [Voice Library search (`/v1/shared-voices`)](https://elevenlabs.io/docs/api-reference/voices/voice-library/get-shared)
- [Voice Design API (`/v1/text-to-voice/design`)](https://elevenlabs.io/docs/api-reference/text-to-voice)
- [Sound Effects API (`/v1/sound-effects`)](https://elevenlabs.io/docs/api-reference/sound-generation/convert)
- [Pronunciation dictionaries](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries)
