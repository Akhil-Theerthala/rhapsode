# Narration, timing, and captions

Read this reference in Stage 4 when ElevenLabs narration is enabled. Captions are always delivered, even when narration is off. Provider facts are a December 2026 baseline. Check current official documentation before changing settings.

## Modes and invocation

Narration is off by default. When off, the video is a captioned explainer: burned-in captions and the SRT carry the spoken script.

Enable ElevenLabs only when the user asks for it and names an `.env` file.

- `--narrate elevenlabs --env-file /path/to/.env` is the canonical option form.
- A natural-language request naming ElevenLabs and a file path resolves to the same choice.
- If ElevenLabs is requested without a path, ask for the path and wait.
- Search only the user-named `.env` path.

The agent never opens the env file. Use `scripts/narrate.py` for every API call. The script reads the key in its own process and calls ElevenLabs. The script writes audio and alignment files, updates `plan.json`, and scans the run folder for the literal key.

From the run folder, `$MIMESIS` names the installed Mimesis skill folder.

```bash
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env --line S02-L03
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env --voice-id VOICE_ID
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env --force
```

By default the helper skips lines whose audio is already current. `--line ID` regenerates specific lines, and `--force` regenerates every selected line. The helper saves `plan.json` after each successful line, so a failed run resumes without rebilling finished lines. The helper sets `timing.mode: "locked"` only when every line is current and valid.

## Secret handling

`narrate.py` enforces these rules. Do not bypass the script with a manual curl call.

- Accept only the user-named file and confirm it is a readable regular file under 64 KB.
- Reject paths inside the run folder or the Remotion `video/public` folder.
- Parse `KEY=VALUE` as text. Never source, evaluate, or shell-expand the file.
- Keep `ELEVENLABS_API_KEY` in the script process and send it only in the `xi-api-key` header.
- Print only safe metadata: line IDs, audio paths, durations, and cue times.
- Redact provider error bodies. Report only the HTTP status.
- Scan text-like files under the run folder and the workspace `videos/` output folder for the literal key. Skip `node_modules`, `.git`, media, and files over 2 MB. Any hit blocks delivery.

Stop without retry on 400, 401, 402, 403, 404, and 422. The script retries 429, 500, and 503 up to three attempts. Text-to-speech has no documented idempotency key, so a retry can bill twice.

## Choose the voice

Voice choice is a rights decision before a taste decision.

| Route | Use |
|---|---|
| User-supplied voice ID | Fast path. Verify rights and catalog status, run a short pronunciation test on terms from this script, and lock. |
| Reusable voice profile | Fast path for a series. Reuse the approved voice unless the user asks to change it. |
| Licensed Voice Library voice | Default for a new series narrator. Prefer current Studio Quality and Infinity voices on a paid plan. |
| Voice Design v4 | Original narrator when Library voices fail. Audition carefully. |
| Professional Voice Cloning | Creator's own verified voice or a fully consented voice for a long-term series. |
| Instant Voice Cloning | Scratch tracks only. |

Avoid Legacy Default voices. Check current catalog status before use. Do not clone, imitate, or prompt a named real person's voice without explicit rights. A normal API key does not grant access to licensed iconic voices.

Free-plan output is non-commercial. Paid output still requires cleared rights and provider policy compliance. Disclose synthetic narration in the credits or description.

### Voice fast path

If the user supplies a voice ID, skip the full audition. Verify rights and availability. Generate one short test with ten to twenty terms from the script. Lock the voice if the user accepts the sample.

Use sample mode so the test never edits plan lines:

```bash
python3 "$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env --voice-id VOICE_ID \
  --sample-text "The active window shrinks by half each step." --sample-out voice-sample.mp3
```

### New narrator shortlist

When the user asks Mimesis to choose a narrator, shortlist three candidates: two Voice Library options and one Voice Design option, or three Library options. Generate one identical short test per candidate. Reject any take with a wrong technical term, number, unit, negation, clipped ending, or theatrical delivery. Present the three samples to the user and record the selected voice profile.

Store the voice profile with voice ID, source type, license snapshot date, model ID, settings, normalization, dictionary version, fallback voice, and a golden pronunciation set. Do not run a new multi-candidate audition on every lesson.

## Model settings and request shape

As a December 2026 baseline, default to `eleven_v4` with `stability` near 0.55 and `similarity_boost` near 0.75. Set `model_id` explicitly. If pacing or consistency disappoints, compare `eleven_multilingual_v2` on the chosen voice for three minutes.

Eleven v4 uses Stability and Similarity, plus clone strength for professional clones. Control pace through voice choice, sentence length, punctuation, and holds in the timeline. Treat generation as non-deterministic.

Use one screenplay line as one request and one regeneration unit. Do not merge lines to reach a character target. Request stitching is used when multiple lines are generated in one run through `previous_request_ids`. Request IDs expire, so a later single-line regeneration may omit them. If a line exceeds the provider limit, split it into chunks and stitch them. The response duration becomes the line's `measuredMs`.

Keep two text forms per line:

- `text` is the exact display and caption text.
- `ttsText` is the optional voice text. The voice text expands symbols, equations, units, code identifiers, dates, and risky numbers into spoken words.

When `ttsText` is omitted, the voice receives `text`. Strip Markdown, LaTeX, and code fences before speaking. Avoid slash-delimited tokens in v4 text because v4 treats slash pairs as pronunciation input. Keep recurring terms in a versioned pronunciation dictionary. Pin its ID and version. Use alias rules first and phoneme rules only when needed.

`narrate.py` sends `ttsText`, `model_id`, `voice_settings`, `apply_text_normalization`, and the pinned pronunciation dictionary locator when present.

## Timed response and plan fields

Use `POST /v1/text-to-speech/{voice_id}/with-timestamps` through `narrate.py`. The helper validates `alignment` and `normalized_alignment`, saves audio, measures duration, computes the cue time, and updates the line.

Each narrated line stores:

```json
{
  "audioFile": "narration/S03-L02.mp3",
  "alignmentFile": "narration/S03-L02.alignment.json",
  "measuredMs": 2840,
  "cueMs": 1210,
  "textSha256": "<sha256 of ttsText>",
  "voiceConfigHash": "<sha256 of the voice configuration>",
  "audioSha256": "<sha256 of the audio bytes>"
}
```

- `cueMs` is the offset from speech start to the end of the cue word or phrase.
- `textSha256` covers the exact UTF-8 bytes of `ttsText`, or `text` when `ttsText` is absent.
- `audioSha256` covers the exact audio file bytes.
- `voiceConfigHash` covers provider, voice ID, model ID, output format, settings, normalization, and pronunciation dictionary ID and version.

The canonical voice payload is serialized with sorted keys, no whitespace, and UTF-8:

```json
{
  "provider": "elevenlabs",
  "voiceId": "voice-id",
  "modelId": "eleven_v4",
  "outputFormat": "mp3_44100_128",
  "settings": {"stability": 0.55, "similarity_boost": 0.75},
  "normalization": "auto",
  "pronunciationDictionary": {"id": "dict-id", "versionId": "3"}
}
```

Do not compute these hashes in another language or by hand. `check_plan.py` and `narrate.py` share one implementation.

## Timing and freshness

Stage 3 uses `timing.mode: "estimated"` and estimated speech duration from `planningWpm`. Partial narration is allowed while the mode is estimated: existing lines are validated, missing lines use estimates, and `check_plan.py --stage plan` still passes. `narrate.py` switches the plan to `timing.mode: "locked"` only after every spoken line has current measured audio. Silent captioned plans remain `"estimated"`.

The timeline is derived from the plan on every check. There is no manual start time, end time, or lock counter. Any change to text, holds, cues, voice configuration, or audio either updates the derived timeline or fails a hash check.

Derived state:

| State | Condition | Action |
|---|---|---|
| `pending` | Line exists, narration is null while timing is estimated | Generate it in Stage 4. |
| `current` | Audio exists, hashes match, and cue fits | Eligible for delivery. |
| `stale` | `ttsText`, voice config, or dictionary version changed | Regenerate that line, then rerun lock checks. |
| `failed` | Generation failed after allowed retries | Fix the cause and regenerate that line only. |
| `mismatch` | Cue time or measured duration does not fit | Inspect alignment or cue text and regenerate. |

Changing a voice setting, normalization, or dictionary version stales every line. Warn with line and character counts before spending credits.

## Edit after narration

Edit mode works once narration exists.

- For a wording change, update `text` and `ttsText` in the plan and matching `script.md`. Run `"$MIMESIS/scripts/narrate.py" plan.json --env-file /path/to/.env --line S02-L03`. The helper regenerates only that line, keeps timing estimated until every line is current, and locks automatically when the set is complete. Then run `check_plan.py plan.json --stage lock --write-captions`.
- For a hold, lead-in, or transition change, leave audio alone. Rerun `check_plan.py plan.json --stage plan`, then `--stage lock --write-captions`. The derived timeline updates from the new plan.
- For a cue word or cue occurrence change, leave audio alone and run `"$MIMESIS/scripts/narrate.py" plan.json --sync-cues`. The helper reads the existing alignment files, updates `cueMs` with no API calls, and saves the plan. Then rerun `--stage lock --write-captions`.
- For a voice, normalization, or dictionary change, regenerate all lines with `--force` after warning about credit cost.

## Audio files in Remotion

Narration lives in `.mimesis/<slug>/narration/`. Remotion `staticFile()` reads from `video/public/`. Copy narration audio and alignment files into `video/public/narration/` before render, or configure an equivalent public path. Keep the plan paths relative to the run folder. Re-copy files after any regeneration.

## Captions

Captions are always delivered. `captions.json` is a JSON list of cues in the Remotion Caption shape plus `lineId`.

```json
[
  {
    "lineId": "S01-L01",
    "text": "Suppose sixteen sorted numbers\nsit in one row.",
    "startMs": 800,
    "endMs": 4229
  }
]
```

Generate captions with `check_plan.py --write-captions`. The writer balances cue chunks, uses up to two lines of 42 characters, and uses the 500 ms display tail when speech is fast. Cue ends stop before the next speech start, any transition midpoint, and the video end. The writer then enforces these rules:

- Every spoken line has at least one cue.
- Cues are ordered, do not overlap, and stay inside the speech window plus at most 500 ms.
- Each cue lasts at least 700 ms.
- Cues with three or more words stay at or below 180 words per minute.
- A cue never straddles a transition midpoint.
- Cue text joins back to the spoken display text verbatim.
- `captions.srt` matches `captions.json`.

In silent mode, captions carry the full explanation and should be burned in. In narrated mode, burn in the same cues and ship the SRT sidecar. Do not use lightly edited captions.

## Audio QA and normalization

Run automatic checks, then hand listening checks to the user:

1. `narrate.py` validates alignment, hashes, and key leakage.
2. Run `ffprobe` on audio files and the final video to confirm duration and an audio stream.
3. Measure loudness and true peak with `ffmpeg`. Use a web speech target near -16 LUFS and keep true peak at or below -1 dBTP. Example:

```bash
ffmpeg -hide_banner -i video.mp4 -af ebur128=peak=true -f null -
```

4. Apply `loudnorm` before final encode when the mix misses the target:

```bash
ffmpeg -i input.wav -af loudnorm=I=-16:TP=-1.0:LRA=11 -ar 48000 output.wav
```

5. Run `ffmpeg -af silencedetect=noise=-45dB:d=0.4 -f null -` on the mix to locate unintended silence or clipped gaps.
6. Compare an automatic transcript, when available, with `ttsText` to catch missing words or wrong numbers.
7. Hand pronunciation listening, voice taste, and the final watch to the user. Without sign-off, mark delivery provisional.

## Official sources

- [ElevenLabs voices](https://elevenlabs.io/docs/overview/capabilities/voices)
- [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4)
- [Models](https://elevenlabs.io/docs/overview/models)
- [Speech with timestamps](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps)
- [Forced alignment](https://elevenlabs.io/docs/api-reference/forced-alignment/create)
- [Pronunciation dictionaries](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries)
- [Pricing](https://elevenlabs.io/pricing/api)
