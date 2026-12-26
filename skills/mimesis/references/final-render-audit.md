# Final render audit (Stage 6, `final` only)

Read this reference only for `final` renders. Completion levels and the `verification.md` template are in [Delivery and evidence](delivery-and-evidence.md). Run every applicable gate against the real delivered files.

## Final gates

| Gate | What must hold | Verification method |
|---|---|---|
| **1. Content, spine, presenter craft** | For linked plans, `spineRef` matches the current spine hash and revision. All required concepts in scope are covered or explicitly deferred. Promises pay off. Simplifications state limits. Stage 3.5 closes with all applicable checks passed. | `check_plan.py --script-prose` (with `--spine` when linked), coverage and promise audit, critique log, fresh-reader retell |
| **2. Plan, audio, caption telemetry** | `check_plan.py --stage deliver` passes; narration hashes and alignments current; `narrate.py --scan-leaks` clean when a provider is used; `qa_video.py --verify` confirms ffprobe streams, fps, resolution, BT.709 tags, and duration; narrated audio hits `-16` to `-14 LUFS`, true peak `<= -1.0 dBTP`, LRA target `4–8 LU` with hard maximum `10 LU`; isolated dialogue stem passes `silencedetect` when background sound is present; `captions.json` matches delivered `videos/<slug>.srt` | `check_plan.py --stage deliver`, asset sync, `qa_video.py --verify`, `narrate.py --scan-leaks` when applicable |
| **3. Clean frame, human sign-off** | Contact sheet and boundary strips confirm clean frame, truthful notation, type floor, strokes, contrast, title safe, and zero clipping/overlap; caption mode pixels match; rights recorded; human listening, pronunciation, and watch sign-off recorded or `PROVISIONAL` | `qa_video.py --contact-sheet`, player SRT check, user sign-off |

Silent projects (`narration.provider == "off"`) mark key-leak scan, loudness, true peak, LRA, and dialogue-stem checks `SKIP` or `N/A`. They do not need an `.env` file or provider key.

## Synchronization before preview or render

`qa_video.py --sync-assets plan.json --remotion-dir video` refreshes:

- `narration/` and `sfx/` under the Remotion `public/` directory.
- `src/data/timeline.json` and `src/data/captions.json`, which the starter imports.
- `videos/<slug>.srt` at the project root.

Run it before every preview, contact sheet, or render. Do not open Studio while its imported timeline or captions are older than `plan.json`.

## Deterministic commands (final render)

Follow the [starter](../assets/remotion-starter/README.md) to produce the final MP4 and any required `dialogue.wav`. Run these checks from the project root. If regeneration changes timing or media, render again before verification.

```bash
python3 "<mimesis-dir>/scripts/check_plan.py" .lesson/<slug>/video/plan.json --stage deliver --write-timeline timeline.json
python3 "<mimesis-dir>/scripts/qa_video.py" --sync-assets .lesson/<slug>/video/plan.json --remotion-dir .lesson/<slug>/video/video
python3 "<mimesis-dir>/scripts/qa_video.py" --contact-sheet .lesson/<slug>/video/plan.json --video videos/<slug>.mp4 --out-dir .lesson/<slug>/video/qa/final
```

For narrated video with background sound, verify the isolated dialogue stem. For silent or dialogue-only video, omit `--dialogue-stem` and its path.

```bash
python3 "<mimesis-dir>/scripts/qa_video.py" --verify videos/<slug>.mp4 --plan .lesson/<slug>/video/plan.json --dialogue-stem .lesson/<slug>/video/dialogue.wav
```

Only for projects that used ElevenLabs, run the provider scan:

```bash
python3 "<mimesis-dir>/scripts/narrate.py" .lesson/<slug>/video/plan.json --env-file /path/to/.env --scan-leaks
```

- **Dialogue stem:** Required whenever background sound is present (`soundDesign.mode == "minimal"` with room tone or SFX). The checker fails without it. Never run raw `-45 dB` `silencedetect` on a room-tone-mixed master as proof that no line is missing.
- **Two-pass linear mastering:** If loudness is off target, run `qa_video.py --master-audio`. It enforces `normalization_type == "linear"` and never allows dynamic pumping. Default targets are `-16 LUFS`, `-1.5 dBTP`, and `7 LU`, within the hard limits.

## Clean frame audit (final renders)

Audit every frame in `qa/final/contact-sheet.png` and `qa/final/boundaries.png`. Fail Gate 3 on any mandatory defect:

- Any HUD or player chrome, card clutter, or text wall duplicating narration.
- Typography below the accessible 28–32 px floor, thin structural strokes, failing Squint Test, or critical labels colliding with title safe or the caption zone.
- Caption mode mismatch: burned captions when `captionsMode` is `sidecar`, or opaque trays when `burned`.
- Swapped notation labels, clipped or overlapping text, or broken transition carriers.

Pacing and composition targets such as visual changes every 4–7 s or `>= 35%` negative space are creative defaults. Record why a deliberate deviation helps learning instead of failing it.
