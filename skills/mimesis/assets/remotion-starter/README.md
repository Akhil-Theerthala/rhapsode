# Mimesis Clean-Frame Remotion Starter Kit

Minimal, zero-HUD Remotion starter wired directly to the derived `timeline.json` and `captions.json` produced by `check_plan.py`. Never import `plan.json` into Remotion code (keeps local `.env` paths out of bundles).

## Files

- `types.ts` — TypeScript interfaces for enriched `timeline.json` and `@remotion/captions`-compatible `captions.json`.
- `Root.tsx` — Dynamically registers the `<Composition>` from `timeline.width`, `timeline.height`, `timeline.fps`, and `timeline.totalFrames`.
- `LessonComposition.tsx` — Full-bleed clean-frame stage (`Zero-HUD`) rendering the active scene visual, `AudioTrack`, and conditional `CaptionsLayer` (burned-in mode only).
- `AudioTrack.tsx` — Absolute-timeline mixer for dialogue (`timeline.lines`), looping `timeline.roomTone`, and `timeline.sfxEvents` using exact `Math.pow(10, volumeDb / 20)` gain.
- `CaptionsLayer.tsx` — Floating 2-line burned-in subtitle overlay rendered **only** when `timeline.captionMode === "burned_in"`.
- `SceneVisual.tsx` — Example beat-synced stage demonstrating pre-cue motion (4–8 frames ahead of `cueStartFrame`) and clean-frame typography.

## Setup & Asset Sync

1. Copy these files into `.lesson/<slug>/video/video/src/` (alongside your Remotion project `package.json` and `index.ts` calling `registerRoot(RemotionRoot)`).
2. Copy `timeline.json` and `captions.json` into `video/src/data/` (or import from your Remotion data folder) and sync audio/captions via `qa_video.py`:

```bash
python3 "<mimesis-dir>/scripts/qa_video.py" --sync-assets plan.json --remotion-dir video
```

`--sync-assets` copies `narration/` and `sfx/` into `video/public/` and copies `captions.srt` to `videos/<slug>.srt` without ever touching `.env` files.

## Preview & Broadcast-Safe Render

Preview first in Remotion Studio:

```bash
cd video && npx remotion studio
```

When rendering the final MP4, always pass `--color-space=bt709 --image-format=png` so BT.709 color tags are baked in before audio mastering:

```bash
cd video && npx remotion render <compositionId> ../../../videos/<slug>.raw.mp4 \
  --color-space=bt709 --image-format=png
```

Then master loudness (two-pass linear `loudnorm`) and run Gate 2/3 verification via `qa_video.py --master-audio`, `--contact-sheet`, and `--verify`.
