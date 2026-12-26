# Narration, sound design, and captions

Load this reference in Stage 4 when locking **presenter voice**, **spoken beat** audio, subtle **sound design**, and **sidecar captions** (or burned subtitles in silent mode).

## Installed ElevenLabs skills and secret boundary

Consult the installed ElevenLabs skills when you need deep provider details, then execute every lesson API call through `<mimesis-dir>/scripts/narrate.py`:

- **`text-to-speech` skill**: `eleven_v4` model reference, `voice_settings`, `language_code`, zero-cost `audio_effects` (`EffectsSpecInput`), CLI onboarding (`npx -y @elevenlabs/cli@latest onboard init`), and free-plan pre-made voice fallback (`George`, `Sarah`, `Daniel`).
- **`sound-effects` skill**: `eleven_text_to_sound_v3` prompt craft, `duration_seconds` (`0.5–30 s`), `prompt_influence` (`0–1`), and looping textures (`POST /v1/sound-generation`).
- **Secret boundary**: Narration defaults to `off` (silent explainer with **burned** floating subtitles and SRT). Enable ElevenLabs only when the user asks and names an `.env` file outside the run folder and `video/public/`. Execute all TTS, catalog, SFX, and leak-scan calls via `<mimesis-dir>/scripts/narrate.py` (never read `.env` directly or run manual `curl`); `narrate.py` redacts key literals from errors/stdout and scans `.lesson/<slug>/`, `lessons/`, and `videos/` via `--scan-leaks`.

## Voice first, never guess

Every **presenter voice** choice starts with live discovery and user audition. Discover, design, or audition every voice via `narrate.py` (avoid Legacy Default voices; check commercial rights first; disclose synthetic narration in credits or description).

1. **User-supplied voice ID or saved series profile:** Jump straight to auditioning on script lines.
2. **List saved account voices** (filters out `is_legacy` and paginates automatically):
   ```bash
   python3 "<mimesis-dir>/scripts/narrate.py" --env-file /path/to/.env --list-voices
   ```
   On a **free plan**, Voice Library voices return HTTP `402` (`paid_plan_required`); pick a pre-made voice from `--list-voices` (e.g., George `JBFqnCBsd6RMkjVDRZzb`, Sarah `EXAVITQu4vr4xnSDxMaL`, Daniel `onwK4e9ZLuTAKqWW03F9`).
3. **Search curated Voice Library voices** with free `preview_url` MP3s (zero TTS credits):
   ```bash
   python3 "<mimesis-dir>/scripts/narrate.py" --env-file /path/to/.env --search-voices \
     --use-case conversational --category professional --featured \
     --download-previews voice-previews/
   ```
   Best filters for warm, empathetic educators: `--use-case` (`conversational`, `informative_educational`, `narrative_story`), `--category` (`professional`, `high_quality`), `--descriptive` (`warm`, `friendly`, `engaging`, `expressive`, `calm`), sorted by `usage_character_count_1y`. Save a pick with `--add-voice PUBLIC_OWNER_ID VOICE_ID --name "Series Host"`.
4. If library voices fall short, **design an original presenter voice** with `eleven_ttv_v4`. Set `guidance_scale` between 2.5 and 7.5. Omit `loudness` and describe projection in the 20–1000 character prompt:
   ```bash
   python3 "<mimesis-dir>/scripts/narrate.py" --env-file /path/to/.env \
     --design-voice "A warm, charismatic, articulate educator in their early 30s with natural conversational rhythm, crisp vocal clarity, a subtle smile in the voice, expressive pitch range, and intimate close-mic podcast studio warmth — enthusiastic without sounding like an ad announcer." \
     --design-out design-previews/
   ```
   Save the chosen preview with `--save-designed-voice GENERATED_VOICE_ID --name "Series Host"`.
5. **Audition before full generation:** Use `--sample-text` to test two or three candidates on two or three expressive sentences. Include technical terms and a tonal shift:
   ```bash
   python3 "<mimesis-dir>/scripts/narrate.py" --env-file /path/to/.env --voice-id VOICE_ID \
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
- **Zero-cost `narration.audioEffects` (strict snake_case keys):** Discover valid catalog IDs first via `python3 "<mimesis-dir>/scripts/narrate.py" --env-file /path/to/.env --list-audio-effects` (`GET /v1/audio-effects/catalog`). Allowed keys validated by `check_plan.py`: `filter_preset_id`, `environment_id`, `background_noise_id`, `distance` (`0–1`), `send_level` (`0–1`), `pan` (`-1..1`). Stereo reverb (`environment_id`, `send_level > 0`, non-zero `pan`) requires `mp3_*`, `wav_*`, or `opus_*`.
- **Stitching & 25-minute `requestId` freshness:** `narrate.py` (`stitching: "auto"`) stores `requestId` and UTC `generatedAt` on every line, passes up to 3 fresh IDs (`<= 25 min` old, inside ElevenLabs' ~30-min TTL) via `previous_request_ids`/`next_request_ids`, falls back cleanly to `previous_text`/`next_text` when saved IDs expire, and resets at chapter boundaries or `scene.reset: true`. Keep linked-beat gaps tight (`leadInMs: 80–250 ms`, `holdAfterMs: 120–350 ms`, respecting the transition overlap invariant); reserve `1200–3500 ms` holds for visual reveals or prediction beats.

Set `plan.json.captions` before Stage 4 lock (matching `presentation.captionsMode`), then run:

```bash
python3 "<mimesis-dir>/scripts/narrate.py" plan.json --env-file /path/to/.env
python3 "<mimesis-dir>/scripts/check_plan.py" plan.json --stage lock --write-captions --write-timeline timeline.json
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

> **Calibration & seamless loops:** `narrate.py --generate-sfx` hashes each asset's config in `sfx/.sfx-manifest.json` (regenerating when prompts/durations change) and calibrates generated SFX/room-tone files to `-18 LUFS` / `-2 dBTP` via FFmpeg when available so relative `volumeDb` math stays accurate. If a v3 `loop: true` clip has an audible seam, crossfade a 12 s clip in FFmpeg (`acrossfade=d=1.0:c1=tri:c2=tri`).

```json
"soundDesign": {
  "mode": "minimal",
  "roomTone": { "prompt": "Subtle warm quiet studio room tone", "file": "sfx/room-tone.mp3", "volumeDb": -22, "loop": true, "durationSeconds": 10.0, "promptInfluence": 0.6 },
  "kit": [
    { "id": "swish", "prompt": "Soft airy paper swish transition", "file": "sfx/swish.mp3", "volumeDb": -18, "timing": "anticipation", "durationSeconds": 0.6, "promptInfluence": 0.75, "loop": false },
    { "id": "tap", "prompt": "Soft muted wooden tap, dry close mic", "file": "sfx/tap.mp3", "volumeDb": -16, "timing": "cue", "durationSeconds": 0.5, "promptInfluence": 0.8, "loop": false }
  ]
},
"captions": { "mode": "sidecar", "json": "captions.json", "srt": "captions.srt" }
```

```bash
python3 "<mimesis-dir>/scripts/narrate.py" plan.json --env-file /path/to/.env --generate-sfx
python3 "<mimesis-dir>/scripts/narrate.py" --env-file /path/to/.env \
  --sfx-prompt "Soft muted wooden tap, dry close mic" --sfx-out tap.mp3 --sfx-duration 0.5
```

## Captions policy (`sidecar` vs `burned`)

`check_plan.py --stage lock --write-captions` derives exact chunk spans from ElevenLabs `alignment.json` when locked (falling back to word-count proportion only in `estimated` mode) and writes `@remotion/captions`-compatible `captions.json` and `captions.srt` inside `.lesson/<slug>/video/`. `qa_video.py --sync-assets` copies `captions.srt` to the project-root `videos/<slug>.srt` and refreshes `src/data/timeline.json` and `src/data/captions.json` in the Remotion project.

- **Narrated default (`presentation.captionsMode: "sidecar"`):** Keep rendered pixels a **clean frame** (`timeline.captionMode: "sidecar"`)—ship verified `videos/<slug>.srt` and `captions.json` as sidecar tracks unless the user explicitly opts into burned captions. Fast energetic hooks (`> 240 WPM`) that match locked spoken pace warn rather than deadlocking Stage 4.
- **Silent default (`presentation.captionsMode: "burned"`):** Burn clean floating subtitles (`timeline.captionMode: "burned_in"`) in the bottom safe area (zero letterbox tray, zero status badge) plus the matching SRT sidecar.

## Edits, asset sync, and two-pass linear loudness QA

- **Wording edit:** Update `plan.json`, regenerate changed lines with `--line S02-L03`, then rerun `--stage lock --write-captions`.
- **Timing/hold edit:** Leave audio untouched; rerun `--stage plan` and `--stage lock --write-captions`.
- **Cue-word edit:** Run `narrate.py plan.json --sync-cues` (zero API calls), then `--stage lock --write-captions`.
- **Voice/model/settings/language change:** Warn the user with line and character counts before `--force`.
- **Remotion, timeline, caption, and SRT sync:** Run `python3 "<mimesis-dir>/scripts/qa_video.py" --sync-assets plan.json --remotion-dir video` before every preview or render and after any regeneration. It copies `narration/` and `sfx/` into Remotion `public/`, refreshes the imported `src/data/timeline.json` and `src/data/captions.json`, and writes the SRT to the project-root `videos/<slug>.srt`. Asset sync fails if `timeline.json` or `captions.json` is missing so Studio cannot read stale copies.
- **Two-pass linear audio mastering (`qa_video.py --master-audio`):** Accept **`-16` to `-14 LUFS`**, **`<= -1.0 dBTP`**, and **LRA target `4–8 LU` with hard maximum `10 LU`**. These limits match Mimesis, Parable, and `qa_video.py`. Always run two-pass linear `loudnorm` and verify `normalization_type == "linear"` (never one-pass dynamic mode, which pumps room tone). The checker default `--target-lra` is `7`:

```bash
python3 "<mimesis-dir>/scripts/qa_video.py" --master-audio videos/<slug>.raw.mp4 videos/<slug>.mp4 \
  --target-lufs -16 --target-tp -1.5 --target-lra 7
```

Hand voice taste, pronunciation listening, and full watch to the user (`PROVISIONAL` until signed off). When narration is off, skip the provider key-leak scan and mark provider-only checks `N/A`; no `.env` file is needed.

## Official sources

- [ElevenLabs voices & catalog](https://elevenlabs.io/docs/overview/capabilities/voices) | [Eleven v4 & Audio Tags](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4)
- [TTS with timestamps](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) | [Audio Effects catalog](https://elevenlabs.io/docs/api-reference/audio-effects/get-catalog)
- [Voice Library (`/v1/shared-voices`)](https://elevenlabs.io/docs/api-reference/voices/voice-library/get-shared) | [Voice Design v4 (`/v1/text-to-voice/design`)](https://elevenlabs.io/docs/api-reference/text-to-voice)
- [Sound Generation API (`/v1/sound-generation`)](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert) | [FFmpeg `loudnorm`](https://ffmpeg.org/ffmpeg-filters.html#loudnorm)
