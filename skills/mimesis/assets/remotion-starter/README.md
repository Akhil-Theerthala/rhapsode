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

1. Copy the starter files into `.lesson/<slug>/video/video/src/`. Keep `package.json` in the parent directory. In `src/index.ts`, import `RemotionRoot` from `./Root` and call `registerRoot(RemotionRoot)`.
2. From `.lesson/<slug>/video/`, run asset sync before every preview or render:

```bash
python3 "<mimesis-dir>/scripts/qa_video.py" --sync-assets plan.json --remotion-dir video
```

`--sync-assets` copies `narration/` and `sfx/` into `video/public/`. It refreshes the imported timeline and captions in `video/src/data/` and copies the SRT to `videos/<slug>.srt` at the project root. If the timeline, caption JSON, or SRT is missing, regenerate it before opening Studio.

## Preview & Broadcast-Safe Render

From `.lesson/<slug>/video/video/`, preview first in Remotion Studio:

```bash
npx remotion studio
```

When rendering the final MP4, always pass `--color-space=bt709 --image-format=png` so BT.709 color tags are baked in before audio mastering. From `.lesson/<slug>/video/video/`, the project root is four levels up:

```bash
npx remotion render <compositionId> ../../../../videos/<slug>.raw.mp4 \
  --color-space=bt709 --image-format=png
```

For narrated renders with background sound, export the same composition again with only dialogue. The starter preserves clip timing and mutes room tone and effects.

```bash
npx remotion render <compositionId> ../dialogue.wav --codec=wav --props='{"dialogueOnly":true}'
```

From the project root, master narrated audio with `qa_video.py --master-audio videos/<slug>.raw.mp4 videos/<slug>.mp4`. For silent video, copy the raw MP4 directly to `videos/<slug>.mp4`. Verify the final file with `--contact-sheet` and `--verify`.
