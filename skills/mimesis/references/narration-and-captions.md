# Narration, sound design, and captions

Load this reference in Stage 4 when locking **presenter voice**, **spoken beat** audio, subtle **sound design**, and **sidecar captions** (or burned subtitles in silent mode).

## Installed ElevenLabs skills and secret boundary

Consult the installed ElevenLabs skills when you need deep provider details, then execute every lesson API call through `scripts/narrate.py` (`$MIMESIS` names the installed Mimesis skill folder):

- **`text-to-speech` skill**: `eleven_v4` model reference, `voice_settings`, `language_code`, zero-cost `audio_effects` (`EffectsSpecInput`), CLI onboarding (`npx -y @elevenlabs/cli@latest onboard init`), and free-plan pre-made voice fallback (`George`, `Sarah`, `Daniel`).
- **`sound-effects` skill**: `eleven_text_to_sound_v3` prompt craft, `duration_seconds` (`0.5–30 s`), `prompt_influence` (`0–1`), and looping textures (`POST /v1/sound-generation`).
- **Secret boundary**: Narration defaults to `off` (silent explainer with **burned** floating subtitles and SRT). Enable ElevenLabs only when the user asks and names an `.env` file outside the run folder and `video/public/`. Execute all TTS, catalog, and SFX calls via `scripts/narrate.py` (never read `.env` directly or run manual `curl`); `narrate.py` redacts key literals from errors and scans run + `videos/` text files for leaks.

## Voice first, never guess

Every **presenter voice** choice starts with live discovery and user audition. Discover, design, or audition every voice via `narrate.py` (avoid Legacy Default voices; check commercial rights first; disclose synthetic narration in credits or description).

1. **User-supplied voice ID or saved series profile:** Jump straight to auditioning on script lines.
2. **List saved account voices** (filters out `is_legacy` automatically):
   ```bash
   python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env --list-voices
   ```
   On a **free plan**, Voice Library voices return HTTP `402` (`paid_plan_required`); pick a pre-made voice from `--list-voices` (e.g., George `JBFqnCBsd6RMkjVDRZzb`, Sarah `EXAVITQu4vr4xnSDxMaL`, Daniel `onwK4e9ZLuTAKqWW03F9`).
3. **Search curated Voice Library voices** with free `preview_url` MP3s (zero TTS credits):
   ```bash
   python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env --search-voices \
     --use-case conversational --category professional --featured \
     --download-previews voice-previews/
   ```
   Best filters for warm, empathetic educators: `--use-case` (`conversational`, `informative_educational`, `narrative_story`), `--category` (`professional`, `high_quality`), `--descriptive` (`warm`, `friendly`, `engaging`, `expressive`, `calm`), sorted by `usage_character_count_1y`. Save a pick with `--add-voice PUBLIC_OWNER_ID VOICE_ID --name "Series Host"`.
4. **Design an original presenter voice (`eleven_ttv_v4`)** when library voices fall short (`guidance_scale` in `[2.5, 7.5]`; omit `loudness` and describe projection inside the prompt):
   ```bash
   python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env \
     --design-voice "A warm, charismatic, articulate educator in their early 30s with natural conversational rhythm, crisp vocal clarity, a subtle smile in the voice, expressive pitch range, and intimate close-mic podcast studio warmth — enthusiastic without sounding like an ad announcer." \
     --design-out design-previews/
   ```
   Save the chosen preview with `--save-designed-voice GENERATED_VOICE_ID --name "Series Host"`.
5. **Audition before full generation:** Test 2–3 candidates on **two to three expressive script sentences** (technical terms + tonal pivot) using standalone `--sample-text`:
   ```bash
   python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env --voice-id VOICE_ID \
     --sample-text "[warmly] Imagine sixteen sorted cards face down — one flip in the middle throws away half the table. [curious] How many flips to reach one?" \
     --sample-out audition-1.mp3
   ```
   Reject both flat monotony and ad-announcer overacting, plus any mispronounced term or clipped ending. Lock `voiceId`, `voiceName`, and `voiceNotes` before full generation.

## Expressive `eleven_v4` delivery playbook

| Model ID | Role | Settings & limits |
|---|---|---|
| `eleven_v4` *(default)* | Primary **presenter voice** (90+ languages, native Audio Tags, inline IPA, `language_code`, request stitching). | `stability: 0.35–0.45`, `similarity_boost: 0.70–0.80`, optional `clone_strength: 0.0–1.0` (v4 PVCs only). **Omit `style`, `speed`, `use_speaker_boost`, and SSML `<break>`** (`narrate.py` strips unsupported keys). |
| `eleven_multilingual_v2` | Fallback if explicit `speed` control is needed. | `stability: 0.45–0.55`, `similarity_boost: 0.75`, `style: 0`, `speed: 0.9–1.15`. Supports stitching and `<break>`; omit `languageCode`. |
| `eleven_v3` | Alternate expressive model if requested. | `stability` in `{0.0, 0.5, 1.0}` (Creative/Natural/Robust). Uses `previous_text`/`next_text` (no `previous_request_ids`). |

- **Inline Audio Tags & phrasing (`ttsText` only):** Keep display `text` pristine. Use at most one tag per tonal shift (`[warmly]`, `[curious]`, `[thoughtful]`, `[whispers]`, `[excited]`, `[chuckles]`, `[pause]`); emotion carries forward in `eleven_v4` until reset (`[grounded]`/`[warmly]`). Use `—` for pivots and `...` for suspension; expand symbols, powers, and units into words in `ttsText`, avoid slash tokens (`a/b`), set `narration.languageCode` (ISO 639-1, e.g., `"en"`, `"es"`) when enforcing pronunciation/normalization, and pin recurring terms in a Pronunciation Dictionary.
- **Zero-cost `narration.audioEffects`:** Discover valid catalog IDs first via `python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env --list-audio-effects` (`GET /v1/audio-effects/catalog`; unknown IDs return HTTP 404). Stereo reverb (`environment_id`) and non-zero `pan` require `mp3_*`, `wav_*`, or `opus_*` (rejected on `pcm_*`/`ulaw_*`/`alaw_*`).
- **Stitching & 25-minute `requestId` freshness:** `narrate.py` (`stitching: "auto"`) stores `requestId` and UTC `generatedAt` on every line, passes up to 3 fresh IDs (`<= 25 min` old, inside ElevenLabs' ~30-min TTL) via `previous_request_ids`/`next_request_ids`, falls back cleanly to `previous_text`/`next_text` when saved IDs expire, and resets at chapter boundaries or `scene.reset: true`. Keep linked-beat gaps tight (`leadInMs: 80–250 ms`, `holdAfterMs: 120–350 ms`); reserve `1200–3500 ms` holds for visual reveals or prediction beats.

```bash
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env
python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage lock --write-captions
```

## Sound design and micro-SFX (`POST /v1/sound-generation`)

Subtle physical audio cues make motion feel tactile and eliminate digital dead-air pumping between clips without competing with comprehension (Mayer Coherence: **no melodic music over dense derivations**).

### 4-tier audio mix hierarchy & exact Remotion gain math

In Remotion (`@remotion/media` `<Audio>`), `volume` is a linear amplitude multiplier converted from relative attenuation `volumeDb` by **`volume = Math.pow(10, volumeDb / 20)`** (`plan.json`'s `volumeDb` is always **relative attenuation**, not absolute `dBFS`):

| Mix layer | Target program level | Relative `volumeDb` *(on `-16..-20 LUFS` asset)* | Exact Remotion `volume = 10^(dB/20)` |
|---|---|---|---|
| **1. Dialogue (anchor)** | `-16` to `-14 LUFS`, `<= -1.0 dBTP`, `LRA 4–8 LU` | `0 dB` | `1.000` |
| **2. Micro-SFX (`<= 2`/scene)** | `-30` to `-38 LUFS` (`-14` to `-22 dB` under voice) | `-14` to `-22 dB` (default `-18 dB`) | **`0.200` to `0.079`** (`-18 dB` = `0.126`) |
| **3. Continuous Room Tone (`loop`)** | `-36` to `-40 LUFS` (`-20` to `-24 dB` under voice) | **`-20` to `-24 dB`** (default **`-22 dB`**) | **`0.100` to `0.063`** (`-22 dB` = `0.079`) |
| **4. Optional Music (intro/outro)** | `-40` to `-48 LUFS` (`-24` to `-32 dB` under voice) | `-24` to `-32 dB` | **`0.063` to `0.025`** |

| Asset ID | `durationSeconds` | `promptInfluence` | `loop` | Timing | Prompt recipe (`eleven_text_to_sound_v3`) |
|---|---|---|---|---|---|
| `roomTone` | `10.0` | `0.60` | `true` | bed | `"Subtle warm quiet podcast studio room tone, steady soft air, no hum, no clicks"` |
| `tap` | `0.5` | `0.80` | `false` | `cue` | `"Soft muted wooden tap, tactile minimalist UI click, dry close mic"` |
| `swish` | `0.6` | `0.75` | `false` | `anticipation` | `"Soft airy paper swish transition, gentle brushed felt movement, subtle"` |
| `chime` | `1.2` | `0.75` | `false` | `settle` | `"Warm soft wooden marimba harmonic chime, gentle confirmation, clean decay"` |
| `breath` | `1.5` | `0.65` | `false` | `cue` | `"Subtle warm low felt swell, soft chapter transition breath, cinematic minimal"` |

> **Seamless loop note:** `narrate.py` posts to `POST /v1/sound-generation` with `eleven_text_to_sound_v3` by default and supports per-asset `modelId` override on `roomTone`/`kit[]`. If a v3 `loop: true` asset has an audible seam (and since `eleven_text_to_sound_v2` retires 2027-03-01), crossfade a 12 s clip cleanly in FFmpeg (`acrossfade=d=1.0:c1=tri:c2=tri`).

```bash
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env --generate-sfx
python3 "$MIMESIS/scripts/narrate.py" --env-file /path/to/.env \
  --sfx-prompt "Soft muted wooden tap, dry close mic" --sfx-out tap.mp3 --sfx-duration 0.5
```

## Captions policy (`sidecar` vs `burned`)

`check_plan.py --stage lock --write-captions` writes `@remotion/captions`-compatible `captions.json` (`lineId`, `text`, `startMs`, `endMs`, `timestampMs`, `confidence`) and `videos/<slug>.srt`.

- **Narrated default (`presentation.captionsMode: "sidecar"`):** Keep rendered pixels a **clean frame**—ship verified `videos/<slug>.srt` and `captions.json` as sidecar tracks unless the user explicitly opts into burned captions.
- **Silent default (`presentation.captionsMode: "burned"`):** Burn clean floating subtitles in the bottom safe area (zero letterbox tray, zero status badge) plus the matching SRT sidecar.

## Edits, Remotion copy, and two-pass linear loudness QA

- **Wording edit:** Update `plan.json`, regenerate changed lines with `--line S02-L03`, then rerun `--stage lock --write-captions`.
- **Timing/hold edit:** Leave audio untouched; rerun `--stage plan` and `--stage lock --write-captions`.
- **Cue-word edit:** Run `narrate.py plan.json --sync-cues` (zero API calls), then `--stage lock --write-captions`.
- **Voice/model/settings/language change:** Warn the user with line and character counts before `--force`.
- **Remotion copy:** Copy `narration/` to `video/public/narration/` and `sfx/` to `video/public/sfx/` before preview or render, and re-copy after any regeneration.
- **Audio QA (ITU-R BS.1770-4 / EBU R 128 / AES TD1008 / YouTube):** Measure with `ffmpeg -hide_banner -i videos/<slug>.mp4 -af ebur128=peak=true -f null -` and scan gaps with `silencedetect=noise=-45dB:d=0.4`. Target **`-16` to `-14 LUFS`**, **`<= -1.0 dBTP`**, **`LRA 4–8 LU` (max `<= 10 LU`)**. When normalization is needed, always use **two-pass linear `loudnorm`** (never one-pass dynamic mode, which pumps room tone and crushes soft/loud contrast; add `dual_mono=true` for mono stems):

```bash
# Pass 1: measure full program stats
ffmpeg -hide_banner -i raw.mp4 \
  -af "loudnorm=I=-16:TP=-1.0:LRA=7:print_format=json" -f null -

# Pass 2: apply constant linear gain using Pass 1 JSON values
ffmpeg -hide_banner -i raw.mp4 -c:v copy \
  -af "loudnorm=I=-16:TP=-1.0:LRA=7:measured_I=<I>:measured_TP=<TP>:measured_LRA=<LRA>:measured_thresh=<THRESH>:offset=<OFFSET>:linear=true" \
  -ar 48000 -c:a aac -b:a 192k videos/<slug>.mp4
```

Hand voice taste, pronunciation listening, and full watch to the user (`PROVISIONAL` until signed off).

## Official sources

- [ElevenLabs voices & catalog](https://elevenlabs.io/docs/overview/capabilities/voices) | [Eleven v4 & Audio Tags](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4)
- [TTS with timestamps](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) | [Audio Effects catalog](https://elevenlabs.io/docs/api-reference/audio-effects/get-catalog)
- [Voice Library (`/v1/shared-voices`)](https://elevenlabs.io/docs/api-reference/voices/voice-library/get-shared) | [Voice Design v4 (`/v1/text-to-voice/design`)](https://elevenlabs.io/docs/api-reference/text-to-voice)
- [Sound Generation API (`/v1/sound-generation`)](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert) | [FFmpeg `loudnorm`](https://ffmpeg.org/ffmpeg-filters.html#loudnorm)
