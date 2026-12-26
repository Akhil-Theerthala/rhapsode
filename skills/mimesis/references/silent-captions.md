# Silent captions (Stage 4, narration off)

Read this reference in Stage 4 when `narration.provider` is `off`. Skip ElevenLabs skills, `.env`, and [ElevenLabs narration](elevenlabs-narration.md).

## Silent defaults

Keep `timing.mode: "estimated"`, `soundDesign.mode: "off"`, and `presentation.captionsMode: "burned"`. Set `plan.json.captions` to match before the lock:

```json
"captions": { "mode": "burned", "json": "captions.json", "srt": "captions.srt" }
```

Burn clean floating subtitles (`timeline.captionMode: "burned_in"`) in the bottom safe area with zero letterbox tray and zero status badge. Silent videos still ship the matching SRT sidecar because burned captions carry all the audio information.

## Lock captions and timeline

From `.lesson/<slug>/video/`, run:

```bash
python3 "<mimesis-dir>/scripts/check_plan.py" plan.json --stage lock --write-captions --write-timeline timeline.json
```

`check_plan.py --stage lock --write-captions` derives caption chunk spans from word-count proportion in `estimated` mode. It writes `captions.json` and `captions.srt` inside `.lesson/<slug>/video/`. Caption display text matches `plan.json` lines verbatim.

- **Wording edit:** Update `script.md` and `plan.json`, then rerun `--stage plan` and `--stage lock --write-captions`.
- **Timing or hold edit:** Update `plan.json`, then rerun `--stage plan` and `--stage lock --write-captions`.

Stage 5 asset sync copies `captions.srt` to `videos/<slug>.srt` and refreshes the Remotion data files. Provider-only checks such as `--scan-leaks`, loudness, and dialogue-stem checks are not applicable.
