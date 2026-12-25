# Narration, timing, and captions

Read this reference in Stage 4. Narration is off by default. Use it only when the user asks for ElevenLabs and names an `.env` file. Treat provider facts in this document as a December 2026 baseline and check current official documentation before changing settings.

## Invocation and states

Resolve narration from the user's request before Stage 1.

- `--narrate elevenlabs --env-file /path/to/.env` is the canonical option form.
- A natural-language request that names ElevenLabs and a file path resolves to the same options.
- If ElevenLabs is requested without a path, ask for the path and wait.
- Search only the user-named `.env` path.
- If narration is not requested, record `provider: "off"`, use estimated line timing, and label the delivery silent.

Store the provider, the user-named env path, voice id, model id, output format, and settings in `plan.json`. Keep the API key out of the plan and all artifacts. When narration is on, `timing.mode` is `locked` and `timing.lock` is a positive integer that increments whenever timing changes.

## Load the API key safely

Read only the exact file the user names. Do not source, evaluate, or shell-expand it. Parse it as text with a dotenv parser and extract `ELEVENLABS_API_KEY`.

Before use, confirm the file is a readable regular file and not a directory, binary file, or symlink that leaves the intended location. Confirm the path is outside the Remotion `public` directory, the run folder, and the output folder. If it sits inside a Git repository, confirm it is ignored and untracked before reading. Warn on group or world-readable permissions and recommend `chmod 600`, without rewriting the file.

Keep the key in memory and send it only in the `xi-api-key` header. Keep it out of command-line arguments, URLs, renderer props, browser variables, logs, and workspace files. Redact provider error bodies before printing because some errors echo request data. After generation, scan the run folder, logs, and output folder for the literal key value without printing it. Any match blocks delivery.

Stop without retry on 400, 401, 402, 403, 404, and 422. Back off on 429 and cap retries on 500, 503, and timeouts. Text-to-speech has no documented idempotency key, so a retry can bill twice.

## Choose the voice

Voice choice is a rights decision before a taste decision.

| Route | Use |
|---|---|
| Licensed Voice Library voice | Default. Prefer Studio Quality and Infinity voices on a paid plan. |
| Voice Design v4 | Original narrator for a series when Library voices fail. Treat it as experimental and audition carefully. |
| Professional Voice Cloning | Creator's own verified voice or a fully consented voice for long-term series. |
| Instant Voice Cloning | Scratch tracks only. |
| Legacy Default voices | Avoid. ElevenLabs announced expiry for 31 December 2026. |

Do not clone, imitate, or prompt a named real person's voice without explicit rights. A normal API key does not grant access to licensed iconic voices. An ElevenLabs marketplace listing for a real person needs a separate rights-holder license and approval. Free-plan output is non-commercial. Paid output still requires cleared rights and compliance with provider policy. Disclose synthetic narration in the credits or description.

Audition for a knowledgeable colleague at a whiteboard, not an announcer. Build a shortlist of six to eight candidates. Generate two takes per candidate with identical model, settings, text, and normalization. Store the raw audio and metadata.

Reject a take before scoring if it has a wrong technical term, number, unit, negation, clipped ending, audible artifact, or theatrical sales delivery. Score independently, then compare.

| Criterion | Weight | Pass signal |
|---|---:|---|
| Clarity and articulation | 20% | Clear on headphones and phone speaker. |
| Pronunciation and technical accuracy | 20% | Every critical term, number, unit, and negation is right. |
| Pace and pausing | 15% | 130 to 150 words per minute, slower for dense notation. |
| Warmth and approachability | 10% | Friendly without chirpiness or condescension. |
| Authority and credibility | 10% | Grounded confidence without trailer gravitas. |
| Stamina and consistency | 15% | Timbre, pace, loudness, and energy hold for 3 to 5 minutes and across seams. |
| Topic and audience fit | 10% | Register, accent, and age impression fit the learner. |

Advance the top two voices to one direction note and a 3-to-5-minute stitched stamina pass. Record the winning voice id, source type, license snapshot date, model id, settings, normalization, dictionary version, fallback voice, audition files, and a 20-to-30-term pronunciation set.

## Model settings and chunking

As a December 2026 baseline, default to `eleven_v4` with `stability` near 0.55 and `similarity_boost` near 0.75. Set `model_id` explicitly because the create-speech API defaults to `eleven_multilingual_v2` when it is omitted. If pacing or consistency disappoints, compare `eleven_multilingual_v2` on the chosen voice for three minutes.

Eleven v4 uses only Stability and Similarity, plus clone strength for professional clones. The model has no speed slider, style slider, or SSML break control. Control pace through voice choice, sentence length, punctuation, and post-production silence. Avoid audio tags unless you have listened to their effect. Generation is non-deterministic even with the same inputs, and `seed` is best effort.

Use one screenplay line of one to three sentences as the default chunk and regeneration unit. Aim for about 600 to 1,200 characters per chunk and stay under 800 characters for dense text. Generate chunks in order and send up to three `previous_request_ids` for prosody continuity. Regenerate only the failing chunk with its neighbors' request ids.

Estimate cost before generating. Check current pricing and quota. Multiply the character cost by expected takes. Warn the user when a voice or setting change will stale every line.

## Prepare spoken text

Keep two representations for every line.

- `display_text` is the exact screenplay line and caption text.
- `tts_text` expands symbols, equations, units, code identifiers, dates, and risky numbers into spoken words. Strip Markdown, LaTeX, and code fences before sending it.

Map `tts_text` back to `display_text` so captions and timings stay aligned. Set text normalization deliberately. Use `auto` or `on` for prose, and `off` only when the text is fully verbalized. Avoid slash-delimited tokens in v4 text because v4 treats slash pairs as pronunciation input.

Keep recurring terms in a versioned pronunciation dictionary. Use alias rules first and phoneme rules only when needed. Pin the dictionary `version_id` on every request. Choose one pronunciation per term. Add pauses in post-production, not with ellipses or tags.

Listen for every number, unit, acronym, identifier, equation, negation, qualifier, and chunk seam.

## Get word timestamps and build timing

Use `POST /v1/text-to-speech/{voice_id}/with-timestamps` for each chunk. The response returns base64 audio plus character-level `alignment` and `normalized_alignment` arrays. Validate that both arrays exist, have the same length, and advance monotonically. Compare the joined characters with the sent `tts_text`. Decode the audio and measure its real duration.

Use the later of measured audio duration and final alignment end as the line's `measuredMs`. Group contiguous characters into words for cues. Use a fixed gap between lines or scenes and start a visual change just before its cue word.

Use `POST /v1/forced-alignment` when audio already exists or comes from another source. Check any reported alignment offset near audio tags by listening and by sampling frames.

## Lock timing and detect stale narration

Timing has two modes.

- `estimated`: used with silent delivery or before voice generation. Store planned line windows in milliseconds.
- `locked`: used after measured audio replaces the estimates. Every spoken line has `narration`.

Each line's narration record in `plan.json` has this shape:

```json
{
  "audioFile": "narration/S03-L02.mp3",
  "measuredMs": 2840,
  "textSha256": "<sha256 of exact spoken text>",
  "voiceConfigHash": "<sha256 of canonical voice config>"
}
```

Compute `textSha256` over the exact UTF-8 bytes of the line's `text`. Compute `voiceConfigHash` over this object, serialized with sorted keys, no whitespace, and UTF-8:

```json
{
  "provider": "elevenlabs",
  "voiceId": "voice-id",
  "modelId": "eleven_v4",
  "outputFormat": "mp3_44100_128",
  "settings": {"stability": 0.55, "similarity_boost": 0.75}
}
```

Exclude `envFile` from the voice hash. Changing a key path does not change the voice. Changing provider, voice, model, output format, or settings does.

Derive state from these hashes and the audio file rather than typing a status.

| State | Condition | Action |
|---|---|---|
| `pending` | Line exists, audio has not been generated | Generate it. |
| `current` | Text hash, config hash, audio file, and measured duration all match | Eligible for lock and render. |
| `stale` | Text or voice config changed after lock | Regenerate, relock, rebuild, and reverify. |
| `failed` | Generation failed after allowed retries | Fix the cause and regenerate that line only. |
| `mismatch` | Measured duration does not fit the line window | Adjust holds or scene timing and relock. |
| `retired` | Line no longer exists in the script | Remove its audio reference after relock. |

A narrated run is deliverable only when every spoken line is `current`. A change to `timing.lock` invalidates the render. Any later edit to text, timing, captions, or audio reopens Stage 4.

## Captions

Write `captions.json` as a JSON list. Each cue includes `lineId`, `text`, `startMs`, and `endMs`. Extra Remotion Caption fields such as `timestampMs` and `confidence` are allowed. The checker requires cues in each line to join back to the exact spoken text.

```json
[
  {
    "lineId": "S01-L01",
    "text": "Suppose sixteen sorted numbers sit in one row.",
    "startMs": 800,
    "endMs": 4200
  }
]
```

Caption rules enforced by `check_plan.py`:

- Every spoken line has at least one cue.
- Cues are ordered, do not overlap, and stay inside the line window.
- In locked mode, cues end by speech end, not after the following hold.
- Each cue lasts at least 700 ms.
- Cues with three or more words stay at or below 180 words per minute.

Write the matching `captions.srt` sidecar. In locked mode, the plan must name both files. Burned-in captions and the sidecar must use the same cues. Keep captions readable, off the anchor, and clear of every transition midpoint and landing frame.

## Audio QA

Run automatic checks before listening: alignment shape, audio decodability, measured duration, loudness, presence of expected technical terms, hashes, and secret leakage.

Then listen on headphones, a phone speaker, and the final encoded file. Check content and pronunciation, delivery, technical audio, timing, sync, and tone. Confirm loudness with a meter. Keep true peak at or below -1 dBTP. Pick the target loudness for the destination, such as -23 LUFS for EBU R 128 broadcast or a web-appropriate target. Use a measured destination target and cite its source.

## Invalidation

| Change | What becomes stale |
|---|---|
| Rhapsode claim, model, or ledger | Affected lines, timing, captions, visuals, and render |
| Spoken text | That line's audio, timing, captions, and render |
| Voice id, model, format, or settings | Every narration line, timing, captions, and render |
| Line window or scene timing | `timing.lock`, captions bounds, and render |
| Narration turned off | All measured timings, captions, and render |
| Remotion version or render settings | Rendered-output verification |

## Official sources

- [ElevenLabs voices](https://elevenlabs.io/docs/overview/capabilities/voices)
- [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4)
- [Models](https://elevenlabs.io/docs/overview/models)
- [Speech with timestamps](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps)
- [Forced alignment](https://elevenlabs.io/docs/api-reference/forced-alignment/create)
- [Pronunciation dictionaries](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries)
- [Request stitching](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/request-stitching)
- [Pricing](https://elevenlabs.io/pricing/api)
