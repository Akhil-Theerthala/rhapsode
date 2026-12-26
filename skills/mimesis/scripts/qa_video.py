#!/usr/bin/env python3
"""Stage 5/6 multimedia QA & mastering helper for Mimesis videos (stdlib-only).

Automates asset syncing, contact-sheet / transition boundary rendering,
verified two-pass linear loudness mastering, and Gate 2 ffprobe / ebur128 /
mode-aware silencedetect checks against plan.json and timeline.json.

Usage:
  python3 qa_video.py --sync-assets plan.json [--remotion-dir DIR] [--videos-dir DIR]
  python3 qa_video.py --contact-sheet plan.json --video out.mp4 --out-dir qa/
  python3 qa_video.py --contact-sheet plan.json --remotion-dir video/ --composition MyComp --out-dir qa/
  python3 qa_video.py --master-audio raw.mp4 mastered.mp4 [--target-lufs -16] [--target-tp -1.5] [--target-lra 7]
  python3 qa_video.py --verify mastered.mp4 --plan plan.json [--timeline timeline.json] --dialogue-stem dialogue.wav
  python3 qa_video.py --self-test

--sync-assets copies narration/ and sfx/ into the Remotion public/ directory, refreshes
the imported src/data/{timeline.json,captions.json} copies, and writes the SRT to the
project-root videos/ directory.

Default Remotion public/ discovery for --sync-assets (when --remotion-dir is omitted):
  1. <plan_dir>/remotion/public  (if <plan_dir>/remotion exists)
  2. <plan_dir>/video/public     (if <plan_dir>/video exists)
  3. <plan_dir>/public           (if <plan_dir>/public exists)
  4. <plan_dir>/video/public     (created when needed)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SLUG_RE = re.compile(r"^[A-Za-z0-9._-]+$")
SECRET_SUFFIXES = (".env", ".pem", ".key")
SKIP_FILENAMES = {".ds_store", ".sfx-manifest.json", "thumbs.db"}
LOUDNORM_P1_KEYS = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
BT709_FIELDS = ("color_space", "color_primaries", "color_transfer")
BT709_FIX_CMD = "npx remotion render --color-space=bt709 --image-format=png"

EBUR128_I_RE = re.compile(r"^\s*I:\s*(-?\d+(?:\.\d+)?)\s*LUFS\b", re.MULTILINE)
EBUR128_LRA_RE = re.compile(r"^\s*LRA:\s*(-?\d+(?:\.\d+)?)\s*LU\b", re.MULTILINE)
EBUR128_PEAK_RE = re.compile(r"^\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dB(?:FS|TP)\b", re.MULTILINE)

SILENCE_START_RE = re.compile(r"silence_start:\s*(-?\d+(?:\.\d+)?)")
SILENCE_END_RE = re.compile(
    r"silence_end:\s*(-?\d+(?:\.\d+)?)(?:\s*\|\s*silence_duration:\s*(-?\d+(?:\.\d+)?))?"
)


# ---------------------------------------------------------------------------
# Path Safety & Timeline Contract Helpers
# ---------------------------------------------------------------------------
def _is_secret_or_hidden_asset(name: str) -> bool:
    low = name.lower()
    if low in SKIP_FILENAMES:
        return True
    if low == ".env" or low.startswith(".env.") or low.endswith(SECRET_SUFFIXES):
        return True
    if low.startswith("."):
        return True
    return False


def _validate_slug(slug: Any) -> str:
    if (
        not isinstance(slug, str)
        or not slug
        or not SLUG_RE.fullmatch(slug)
        or ".." in slug
        or slug in (".", "..")
        or "/" in slug
        or "\\" in slug
    ):
        raise ValueError(f"meta.slug must match ^[A-Za-z0-9._-]+$ without '..'; got {slug!r}")
    return slug


def _safe_child_path(base_dir: Path, rel_path: Any, label: str = "path") -> Path:
    if not isinstance(rel_path, str) or not rel_path.strip() or "\x00" in rel_path:
        raise ValueError(f"{label} must be a non-empty relative path")
    rel = Path(rel_path)
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError(f"{label} must be relative without '..': {rel_path!r}")
    base_resolved = base_dir.resolve()
    cur = base_dir
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():
            raise ValueError(f"{label} must not traverse symlinks: {rel_path!r}")
    resolved = (base_dir / rel).resolve()
    if not resolved.is_relative_to(base_resolved):
        raise ValueError(f"{label} escapes base directory: {rel_path!r}")
    return resolved


def _finite_float(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        num = float(str(value).strip())
    except (TypeError, ValueError):
        return None
    return num if math.isfinite(num) else None


def _parse_fps(raw: Any) -> float | None:
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return float(raw) if raw > 0 and math.isfinite(float(raw)) else None
    if isinstance(raw, str):
        text = raw.strip()
        if "/" in text:
            num_s, _, den_s = text.partition("/")
            num = _finite_float(num_s)
            den = _finite_float(den_s)
            if num is not None and den is not None and den > 0 and num > 0:
                return num / den
            return None
        val = _finite_float(text)
        return val if val is not None and val > 0 else None
    return None


def _read_json(path: Path, label: str) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read {label} ({path}): {exc}") from None
    if not isinstance(data, dict):
        raise ValueError(f"{label} must be a JSON object")
    return data


def extract_timeline_specs(timeline: dict[str, Any], plan: dict[str, Any] | None = None) -> dict[str, Any]:
    """Normalize both Wave 1/2 top-level timeline.json fields and nested meta/scenes fields."""
    meta = timeline.get("meta") if isinstance(timeline.get("meta"), dict) else {}
    plan_meta = plan.get("meta") if isinstance(plan, dict) and isinstance(plan.get("meta"), dict) else {}

    fps = _parse_fps(timeline.get("fps")) or _parse_fps(meta.get("fps")) or _parse_fps(plan_meta.get("fps")) or 30.0
    width = timeline.get("width") or meta.get("width") or plan_meta.get("width")
    height = timeline.get("height") or meta.get("height") or plan_meta.get("height")

    total_frames = timeline.get("totalFrames")
    if total_frames is None:
        total_frames = timeline.get("durationFrames")
    if total_frames is None and isinstance(timeline.get("durationMs"), (int, float)):
        total_frames = round(float(timeline["durationMs"]) * fps / 1000.0)
    if total_frames is None and isinstance(timeline.get("scenes"), list):
        total_frames = sum(
            int(s.get("durationFrames", max(0, int(s.get("endFrame", 0)) - int(s.get("startFrame", 0)))))
            for s in timeline["scenes"]
            if isinstance(s, dict)
        )
    total_frames = int(total_frames) if isinstance(total_frames, (int, float)) and not isinstance(total_frames, bool) else 0

    lines: list[dict[str, Any]] = []
    if isinstance(timeline.get("lines"), list) and timeline["lines"]:
        lines = [item for item in timeline["lines"] if isinstance(item, dict)]
    elif isinstance(timeline.get("scenes"), list):
        for scene in timeline["scenes"]:
            if isinstance(scene, dict) and isinstance(scene.get("lines"), list):
                lines.extend(item for item in scene["lines"] if isinstance(item, dict))

    caption_mode = (
        timeline.get("captionMode")
        or (timeline.get("presentation") or {}).get("captionsMode")
        or ((plan or {}).get("presentation") or {}).get("captionsMode")
    )
    captions_file = (
        timeline.get("captionsFile")
        or ((plan or {}).get("captions") or {}).get("srt")
    )

    return {
        "fps": fps,
        "width": int(width) if isinstance(width, int) and not isinstance(width, bool) else None,
        "height": int(height) if isinstance(height, int) and not isinstance(height, bool) else None,
        "totalFrames": max(0, total_frames),
        "durationSec": (total_frames / fps) if (total_frames > 0 and fps > 0) else 0.0,
        "captionMode": caption_mode,
        "captionsFile": captions_file,
        "lines": lines,
        "scenes": timeline.get("scenes") if isinstance(timeline.get("scenes"), list) else [],
        "transitions": timeline.get("transitions") if isinstance(timeline.get("transitions"), list) else [],
    }


def _line_speech_window_sec(line: dict[str, Any], fps: float) -> tuple[float, float] | None:
    s_ms = _finite_float(line.get("speechStartMs"))
    e_ms = _finite_float(line.get("speechEndMs"))
    if s_ms is not None and e_ms is not None and e_ms > s_ms:
        return s_ms / 1000.0, e_ms / 1000.0
    s_fr = _finite_float(line.get("speechStartFrame"))
    e_fr = _finite_float(line.get("speechEndFrame"))
    if s_fr is not None and e_fr is not None and e_fr > s_fr and fps > 0:
        return s_fr / fps, e_fr / fps
    return None


# ---------------------------------------------------------------------------
# Mode 1: --sync-assets
# ---------------------------------------------------------------------------
def resolve_remotion_public_dir(plan_dir: Path, remotion_dir: Path | None = None) -> Path:
    if remotion_dir is not None:
        return remotion_dir.resolve() / "public"
    if (plan_dir / "remotion").is_dir():
        return (plan_dir / "remotion" / "public").resolve()
    if (plan_dir / "video").is_dir():
        return (plan_dir / "video" / "public").resolve()
    if (plan_dir / "public").is_dir():
        return (plan_dir / "public").resolve()
    return (plan_dir / "video" / "public").resolve()


def resolve_project_root(plan_dir: Path) -> Path:
    """Resolve the delivery project root (the directory containing .lesson/)."""
    resolved = plan_dir.resolve()
    if resolved.name == "video" and len(resolved.parents) >= 3 and resolved.parent.parent.name == ".lesson":
        return resolved.parent.parent.parent
    if resolved.parent.name == ".mimesis" and len(resolved.parents) >= 2:
        return resolved.parent.parent
    return resolved.parent


def resolve_videos_dir(plan_dir: Path, videos_dir: Path | None = None) -> Path:
    if videos_dir is not None:
        return videos_dir.resolve()
    return (resolve_project_root(plan_dir) / "videos").resolve()


def resolve_remotion_data_dir(public_dir: Path, remotion_dir: Path | None = None) -> Path:
    """Directory imported by the starter (Root.tsx imports ./data/timeline.json and captions.json)."""
    root = remotion_dir.resolve() if remotion_dir is not None else public_dir.resolve().parent
    return root / "src" / "data"


def sync_assets(
    plan_path: Path,
    *,
    remotion_dir: Path | None = None,
    videos_dir: Path | None = None,
) -> dict[str, Any]:
    plan_path = plan_path.resolve()
    plan_dir = plan_path.parent
    plan = _read_json(plan_path, "plan.json")
    meta = plan.get("meta") if isinstance(plan.get("meta"), dict) else {}
    slug = _validate_slug(meta.get("slug"))

    public_dir = resolve_remotion_public_dir(plan_dir, remotion_dir)
    out_videos_dir = resolve_videos_dir(plan_dir, videos_dir)
    data_dir = resolve_remotion_data_dir(public_dir, remotion_dir)

    copied_narration: list[str] = []
    copied_sfx: list[str] = []
    copied_data: list[str] = []
    skipped: list[str] = []

    def _copy_asset_subdir(sub: str, dest_list: list[str]) -> None:
        src_root = plan_dir / sub
        if not src_root.exists():
            return
        if src_root.is_symlink() or not src_root.is_dir():
            skipped.append(f"{sub} (skipped: symlink or non-directory)")
            return
        src_root_resolved = src_root.resolve()
        if not src_root_resolved.is_relative_to(plan_dir):
            raise ValueError(f"{sub}/ escapes plan_dir")
        dst_root = public_dir / sub
        for current, dirnames, filenames in os.walk(src_root, topdown=True, followlinks=False):
            cur_path = Path(current)
            safe_dirs: list[str] = []
            for dname in sorted(dirnames):
                dpath = cur_path / dname
                if dpath.is_symlink() or _is_secret_or_hidden_asset(dname):
                    skipped.append(str(dpath.relative_to(plan_dir)))
                    continue
                safe_dirs.append(dname)
            dirnames[:] = safe_dirs

            for fname in sorted(filenames):
                src_file = cur_path / fname
                rel_from_plan = src_file.relative_to(plan_dir)
                if src_file.is_symlink() or _is_secret_or_hidden_asset(fname):
                    skipped.append(str(rel_from_plan))
                    continue
                if not src_file.is_file():
                    continue
                src_resolved = src_file.resolve()
                if not src_resolved.is_relative_to(src_root_resolved):
                    skipped.append(f"{rel_from_plan} (escapes {sub}/)")
                    continue
                rel_sub = src_file.relative_to(src_root)
                dst_file = _safe_child_path(dst_root, str(rel_sub), f"public/{sub}/{rel_sub}")
                dst_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_resolved, dst_file)
                dest_list.append(str(rel_from_plan))

    captions_obj = plan.get("captions") if isinstance(plan.get("captions"), dict) else {}
    srt_src = _safe_child_path(plan_dir, captions_obj.get("srt") or "captions.srt", "captions.srt")
    if not srt_src.is_file() or _is_secret_or_hidden_asset(srt_src.name) or srt_src.suffix != ".srt":
        raise ValueError("missing or invalid SRT file; regenerate captions before syncing assets")
    srt_dst = _safe_child_path(out_videos_dir, f"{slug}.srt", "output srt")

    # Refresh the JSON copies the Remotion starter imports so preview/render use current timing.
    timeline_src = _safe_child_path(plan_dir, "timeline.json", "timeline.json")
    if not timeline_src.is_file():
        raise ValueError(
            f"timeline.json not found at {timeline_src}; run check_plan.py --write-timeline before syncing assets"
        )
    captions_json_rel = captions_obj.get("json") or "captions.json"
    if not isinstance(captions_json_rel, str) or not captions_json_rel.strip():
        raise ValueError("captions.json path is invalid in plan.json")
    captions_json_src = _safe_child_path(plan_dir, captions_json_rel, "captions.json")
    if not captions_json_src.is_file() or _is_secret_or_hidden_asset(captions_json_src.name) or captions_json_src.suffix != ".json":
        raise ValueError(
            f"{captions_json_rel} not found; run check_plan.py --stage lock --write-captions before syncing assets"
        )
    _copy_asset_subdir("narration", copied_narration)
    _copy_asset_subdir("sfx", copied_sfx)
    data_dir.mkdir(parents=True, exist_ok=True)
    for src_file, dst_name in ((timeline_src, "timeline.json"), (captions_json_src, "captions.json")):
        dst_file = _safe_child_path(data_dir, dst_name, f"Remotion data/{dst_name}")
        shutil.copy2(src_file.resolve(), dst_file)
        copied_data.append(str(dst_file))
    srt_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(srt_src, srt_dst)

    return {
        "slug": slug,
        "projectRoot": str(resolve_project_root(plan_dir)),
        "remotionPublicDir": str(public_dir),
        "remotionDataDir": str(data_dir),
        "videosDir": str(out_videos_dir),
        "copiedNarration": copied_narration,
        "copiedSfx": copied_sfx,
        "copiedData": copied_data,
        "copiedCaptions": str(srt_dst),
        "skipped": skipped,
    }


# ---------------------------------------------------------------------------
# Mode 2: --contact-sheet
# ---------------------------------------------------------------------------
def _normalize_boundary_strips(
    raw_boundary: Any,
    transitions: list[dict[str, Any]],
    last_frame: int,
) -> list[list[int]]:
    def clamp(val: int) -> int:
        return max(0, min(last_frame, val))

    strips: list[list[int]] = []
    if isinstance(raw_boundary, list) and raw_boundary:
        if all(isinstance(item, (list, tuple)) for item in raw_boundary):
            for item in raw_boundary:
                ints = [clamp(int(x)) for x in item if isinstance(x, int) and not isinstance(x, bool)]
                if len(ints) == 3:
                    strips.append(ints)
                elif len(ints) == 1:
                    m = ints[0]
                    strips.append([clamp(m - 1), m, clamp(m + 1)])
                elif len(ints) > 1:
                    strips.append((ints + [ints[-1]] * 3)[:3])
        else:
            flat = [clamp(int(x)) for x in raw_boundary if isinstance(x, int) and not isinstance(x, bool)]
            # Group triplets: prefer chunks of 3 when len is a multiple of 3 and triples are tight,
            # otherwise group consecutive runs (gap <= 2 frames) and normalize each run to [mid-1, mid, mid+1].
            if flat and len(flat) % 3 == 0 and all(
                abs(flat[i + 2] - flat[i]) <= 4 for i in range(0, len(flat), 3)
            ):
                for i in range(0, len(flat), 3):
                    strips.append([flat[i], flat[i + 1], flat[i + 2]])
            else:
                runs: list[list[int]] = []
                for frame_idx in sorted(dict.fromkeys(flat)):
                    if not runs or frame_idx - runs[-1][-1] > 2:
                        runs.append([frame_idx])
                    else:
                        runs[-1].append(frame_idx)
                for run in runs:
                    if len(run) == 3:
                        strips.append(run)
                    else:
                        mid = run[len(run) // 2]
                        strips.append([clamp(mid - 1), mid, clamp(mid + 1)])
    elif transitions:
        for tr in transitions:
            if not isinstance(tr, dict):
                continue
            mid = tr.get("midpointFrame")
            if isinstance(mid, int) and not isinstance(mid, bool):
                m = clamp(mid)
                strips.append([clamp(m - 1), m, clamp(m + 1)])
    return strips


def plan_contact_sheet_frames(
    timeline: dict[str, Any],
    plan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build deterministic sample-frame and transition-boundary extraction plan from timeline.json."""
    specs = extract_timeline_specs(timeline, plan)
    total_frames = specs["totalFrames"]
    last_frame = max(0, total_frames - 1)
    fps = specs["fps"]

    def clamp(val: int) -> int:
        return max(0, min(last_frame, val))

    raw_samples = timeline.get("sampleFrames")
    sample_frames: list[int] = []
    if isinstance(raw_samples, list):
        for item in raw_samples:
            if isinstance(item, int) and not isinstance(item, bool):
                sample_frames.append(clamp(item))
            elif isinstance(item, dict) and isinstance(item.get("frame"), int):
                sample_frames.append(clamp(item["frame"]))
    if not sample_frames:
        # Synthesize settled frames from lines + start/end if sampleFrames was absent
        synthesized = {0, last_frame}
        for line in specs["lines"]:
            settled = line.get("settledFrame")
            if isinstance(settled, int) and not isinstance(settled, bool):
                synthesized.add(clamp(settled))
            elif isinstance(line.get("speechEndFrame"), int):
                synthesized.add(clamp(line["speechEndFrame"]))
        sample_frames = sorted(synthesized)
    else:
        sample_frames = sorted(dict.fromkeys(sample_frames))

    boundary_strips = _normalize_boundary_strips(
        timeline.get("boundaryFrames"),
        specs["transitions"],
        last_frame,
    )

    # Map frames to nearest line ID for clear contact-sheet annotations
    sample_labels: dict[int, str] = {}
    for f in sample_frames:
        label = f"F{f:05d}"
        for line in specs["lines"]:
            lid = line.get("id")
            sf = line.get("startFrame")
            ef = line.get("endFrame")
            if isinstance(lid, str) and isinstance(sf, int) and isinstance(ef, int) and sf <= f <= ef:
                label = f"F{f:05d} {lid}"
                break
        sample_labels[f] = label

    all_frames = sorted(
        set(sample_frames) | {f for strip in boundary_strips for f in strip}
    )

    return {
        "fps": fps,
        "totalFrames": total_frames,
        "sampleFrames": sample_frames,
        "sampleLabels": {str(k): v for k, v in sample_labels.items()},
        "boundaryStrips": boundary_strips,
        "allFrames": all_frames,
    }


def _extract_stills_from_video(
    video_path: Path,
    frames: list[int],
    fps: float,
    stills_dir: Path,
) -> dict[int, Path]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required on PATH to extract frames from --video")
    stills_dir.mkdir(parents=True, exist_ok=True)
    if not frames:
        return {}

    result: dict[int, Path] = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        select_expr = "+".join(f"eq(n\\,{f})" for f in frames)
        pattern = str(tmp_dir / "raw_%06d.png")
        proc = subprocess.run(
            [
                ffmpeg, "-hide_banner", "-v", "error", "-y",
                "-i", str(video_path),
                "-vf", f"select='{select_expr}'",
                "-vsync", "0",
                pattern,
            ],
            capture_output=True, text=True, timeout=300,
        )
        extracted = sorted(tmp_dir.glob("raw_*.png"))
        if proc.returncode == 0 and len(extracted) == len(frames):
            for frame_num, src in zip(frames, extracted):
                dst = stills_dir / f"frame_{frame_num:06d}.png"
                shutil.move(str(src), str(dst))
                result[frame_num] = dst
            return result

    # Fallback: per-frame accurate seek extraction
    for frame_num in frames:
        dst = stills_dir / f"frame_{frame_num:06d}.png"
        ts = frame_num / fps if fps > 0 else 0.0
        proc = subprocess.run(
            [
                ffmpeg, "-hide_banner", "-v", "error", "-y",
                "-ss", f"{ts:.6f}",
                "-i", str(video_path),
                "-frames:v", "1",
                str(dst),
            ],
            capture_output=True, text=True, timeout=60,
        )
        if proc.returncode == 0 and dst.is_file() and dst.stat().st_size > 0:
            result[frame_num] = dst
    return result


def _extract_stills_from_remotion(
    remotion_dir: Path,
    composition: str,
    frames: list[int],
    stills_dir: Path,
) -> dict[int, Path]:
    npx = shutil.which("npx")
    if not npx:
        raise RuntimeError("npx is required on PATH to render stills from --remotion-dir")
    if not remotion_dir.is_dir():
        raise ValueError(f"--remotion-dir does not exist: {remotion_dir}")
    stills_dir.mkdir(parents=True, exist_ok=True)
    if not frames:
        return {}

    result: dict[int, Path] = {}
    with tempfile.TemporaryDirectory() as tmp:
        seq_dir = Path(tmp) / "seq"
        seq_dir.mkdir(parents=True, exist_ok=True)
        frames_csv = ",".join(str(f) for f in frames)
        proc = subprocess.run(
            [
                npx, "remotion", "render", composition, str(seq_dir),
                "--sequence", "--image-format=png", f"--frames={frames_csv}",
            ],
            cwd=str(remotion_dir),
            capture_output=True, text=True, timeout=600,
        )
        if proc.returncode == 0:
            pngs = sorted(seq_dir.glob("*.png"))
            # Match by embedded frame number if possible, else sequential correspondence
            by_num: dict[int, Path] = {}
            for p in pngs:
                m = re.search(r"(\d+)(?=\.png$)", p.name)
                if m:
                    by_num[int(m.group(1))] = p
            for idx, frame_num in enumerate(frames):
                src = by_num.get(frame_num)
                if src is None and len(pngs) == len(frames):
                    src = pngs[idx]
                if src is not None and src.is_file():
                    dst = stills_dir / f"frame_{frame_num:06d}.png"
                    shutil.copy2(src, dst)
                    result[frame_num] = dst

    # Fallback for any missing frames via `npx remotion still`
    for frame_num in frames:
        if frame_num in result:
            continue
        dst = stills_dir / f"frame_{frame_num:06d}.png"
        proc = subprocess.run(
            [
                npx, "remotion", "still", composition, str(dst),
                f"--frame={frame_num}", "--image-format=png",
            ],
            cwd=str(remotion_dir),
            capture_output=True, text=True, timeout=120,
        )
        if proc.returncode == 0 and dst.is_file() and dst.stat().st_size > 0:
            result[frame_num] = dst
    return result


def _escape_drawtext(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
    )


def _tile_stills(
    items: list[tuple[Path, str]],
    out_path: Path,
    *,
    cols: int,
    tile_width: int,
    fallback_dir: Path,
    fallback_prefix: str,
) -> tuple[Path | None, list[str], str]:
    """Tile PNGs into a grid via ffmpeg; gracefully fall back to unannotated tile or individual PNGs."""
    if not items:
        return None, [], "empty"
    ffmpeg = shutil.which("ffmpeg")
    rows = math.ceil(len(items) / max(1, cols))
    cols = max(1, min(cols, len(items)))

    def _run_tile(annotated: bool) -> bool:
        if not ffmpeg:
            return False
        cmd = [ffmpeg, "-hide_banner", "-v", "error", "-y"]
        for img_path, _ in items:
            cmd.extend(["-i", str(img_path)])
        filter_parts: list[str] = []
        stream_refs: list[str] = []
        for idx, (_, label) in enumerate(items):
            if annotated:
                esc = _escape_drawtext(label)
                filter_parts.append(
                    f"[{idx}:v]scale={tile_width}:-2,"
                    f"drawtext=text='{esc}':x=10:y=10:fontsize=18:fontcolor=white:"
                    f"box=1:boxcolor=black@0.7:boxborderw=4[v{idx}]"
                )
            else:
                filter_parts.append(f"[{idx}:v]scale={tile_width}:-2[v{idx}]")
            stream_refs.append(f"[v{idx}]")
        n = len(items)
        if n == 1:
            filter_parts.append(f"[v0]pad=iw+16:ih+16:8:8:0x111111[out]")
        else:
            concat_in = "".join(stream_refs)
            filter_parts.append(
                f"{concat_in}concat=n={n}:v=1:a=0,tile={cols}x{rows}:padding=8:margin=8:color=0x111111[out]"
            )
        cmd.extend(["-filter_complex", ";".join(filter_parts), "-map", "[out]", "-frames:v", "1", str(out_path)])
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        return proc.returncode == 0 and out_path.is_file() and out_path.stat().st_size > 0

    if _run_tile(annotated=True):
        return out_path, [], "annotated-tile"
    if _run_tile(annotated=False):
        return out_path, [], "plain-tile"

    # Graceful fallback: copy individual labeled PNGs
    fallback_dir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    for idx, (src, label) in enumerate(items, 1):
        safe_lbl = re.sub(r"[^A-Za-z0-9._-]+", "_", label).strip("_") or f"img_{idx:02d}"
        dst = fallback_dir / f"{fallback_prefix}-{idx:02d}-{safe_lbl}.png"
        shutil.copy2(src, dst)
        saved.append(str(dst))
    return None, saved, "individual-fallback"


def build_contact_sheet(
    plan_path: Path,
    *,
    out_dir: Path,
    timeline_path: Path | None = None,
    video_path: Path | None = None,
    remotion_dir: Path | None = None,
    composition: str | None = None,
    cols: int = 4,
    tile_width: int = 480,
) -> dict[str, Any]:
    plan_path = plan_path.resolve()
    plan_dir = plan_path.parent
    plan = _read_json(plan_path, "plan.json")
    tl_path = timeline_path.resolve() if timeline_path else (plan_dir / "timeline.json")
    timeline = _read_json(tl_path, "timeline.json")

    if bool(video_path) == bool(remotion_dir):
        raise ValueError("specify exactly one of --video or --remotion-dir for --contact-sheet")

    frame_plan = plan_contact_sheet_frames(timeline, plan)
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stills_dir = out_dir / "stills"

    if video_path is not None:
        vpath = video_path.resolve()
        if not vpath.is_file():
            raise ValueError(f"--video does not exist: {vpath}")
        extracted = _extract_stills_from_video(vpath, frame_plan["allFrames"], frame_plan["fps"], stills_dir)
    else:
        assert remotion_dir is not None
        comp_id = composition or ((plan.get("meta") or {}).get("compositionId"))
        if not isinstance(comp_id, str) or not comp_id.strip():
            raise ValueError("--composition is required (or set meta.compositionId in plan.json)")
        extracted = _extract_stills_from_remotion(
            remotion_dir.resolve(), comp_id.strip(), frame_plan["allFrames"], stills_dir
        )

    sample_items: list[tuple[Path, str]] = []
    for f in frame_plan["sampleFrames"]:
        if f in extracted:
            lbl = frame_plan["sampleLabels"].get(str(f), f"F{f:05d}")
            sample_items.append((extracted[f], lbl))

    contact_path, contact_fallback, contact_mode = _tile_stills(
        sample_items,
        out_dir / "contact-sheet.png",
        cols=cols,
        tile_width=tile_width,
        fallback_dir=out_dir / "contact-stills",
        fallback_prefix="sample",
    )

    boundary_items: list[tuple[Path, str]] = []
    for t_idx, strip in enumerate(frame_plan["boundaryStrips"], 1):
        tags = ("pre", "mid", "post")
        for tag, f in zip(tags, strip):
            if f in extracted:
                boundary_items.append((extracted[f], f"T{t_idx:02d}-{tag} F{f:05d}"))

    boundaries_path, boundaries_fallback, boundaries_mode = _tile_stills(
        boundary_items,
        out_dir / "boundaries.png",
        cols=3,
        tile_width=tile_width,
        fallback_dir=out_dir / "boundary-stills",
        fallback_prefix="boundary",
    )

    report = {
        "outDir": str(out_dir),
        "extractedFrames": len(extracted),
        "requestedFrames": len(frame_plan["allFrames"]),
        "contactSheet": str(contact_path) if contact_path else None,
        "contactSheetMode": contact_mode,
        "contactSheetFallbackFiles": contact_fallback,
        "boundaries": str(boundaries_path) if boundaries_path else None,
        "boundariesMode": boundaries_mode,
        "boundariesFallbackFiles": boundaries_fallback,
        "sampleFrames": frame_plan["sampleFrames"],
        "boundaryStrips": frame_plan["boundaryStrips"],
    }
    (out_dir / "contact-sheet-manifest.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    return report


# ---------------------------------------------------------------------------
# Mode 3: --master-audio (Two-Pass Linear loudnorm + BT.709 Check)
# ---------------------------------------------------------------------------
def parse_loudnorm_json(stderr_text: str) -> dict[str, Any]:
    """Extract and validate FFmpeg loudnorm JSON output block from stderr."""
    decoder = json.JSONDecoder()
    candidates: list[dict[str, Any]] = []
    idx = 0
    while True:
        pos = stderr_text.find("{", idx)
        if pos == -1:
            break
        try:
            obj, end = decoder.raw_decode(stderr_text, pos)
        except json.JSONDecodeError:
            idx = pos + 1
            continue
        if isinstance(obj, dict) and ("input_i" in obj or "normalization_type" in obj):
            candidates.append(obj)
        idx = end
    if not candidates:
        raise ValueError("could not find loudnorm JSON block in ffmpeg output")
    return candidates[-1]


def validate_loudnorm_pass1(stats: dict[str, Any]) -> dict[str, float]:
    parsed: dict[str, float] = {}
    for key in LOUDNORM_P1_KEYS:
        val = _finite_float(stats.get(key))
        if val is None:
            raise ValueError(
                f"loudnorm Pass 1 returned non-finite/missing {key}={stats.get(key)!r} "
                "(input audio may be completely silent or unreadable)"
            )
        parsed[key] = val
    return parsed


def assert_linear_loudnorm(pass2_stats: dict[str, Any]) -> None:
    norm_type = str(pass2_stats.get("normalization_type") or "").strip().lower()
    if norm_type != "linear":
        raise RuntimeError(
            f"loudnorm Pass 2 fell back to normalization_type={norm_type!r} instead of 'linear' "
            "(dynamic pumping rejected!). Source peaks likely exceeded target true-peak headroom; "
            "lower loud SFX/voice peaks or adjust --target-lufs / --target-tp before re-mastering."
        )


def run_ffprobe(media_path: Path) -> dict[str, Any]:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe is required on PATH")
    proc = subprocess.run(
        [
            ffprobe, "-v", "error",
            "-show_streams", "-show_format",
            "-of", "json",
            str(media_path),
        ],
        capture_output=True, text=True, timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {media_path}: {proc.stderr.strip()}")
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"ffprobe returned invalid JSON: {exc}") from None
    if not isinstance(data, dict):
        raise RuntimeError("ffprobe output is not a JSON object")
    return data


def check_bt709_metadata(probe_data: dict[str, Any]) -> tuple[bool, list[str]]:
    streams = probe_data.get("streams") if isinstance(probe_data.get("streams"), list) else []
    video_stream = next((s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"), None)
    if video_stream is None:
        return False, ["no video stream found"]
    issues: list[str] = []
    for field in BT709_FIELDS:
        val = str(video_stream.get(field) or "").strip().lower()
        if val != "bt709":
            issues.append(f"{field}={val or 'missing'} (expected 'bt709')")
    return (len(issues) == 0), issues


def master_audio(
    in_mp4: Path,
    out_mp4: Path,
    *,
    target_lufs: float = -16.0,
    target_tp: float = -1.5,
    target_lra: float = 7.0,
) -> dict[str, Any]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required on PATH for --master-audio")
    in_path = in_mp4.resolve()
    out_path = out_mp4.resolve()
    if not in_path.is_file():
        raise ValueError(f"input video does not exist: {in_path}")
    if in_path == out_path:
        raise ValueError("input and output MP4 paths must be different")

    probe = run_ffprobe(in_path)
    streams = probe.get("streams") if isinstance(probe.get("streams"), list) else []
    has_audio = any(isinstance(s, dict) and s.get("codec_type") == "audio" for s in streams)
    if not has_audio:
        raise ValueError(
            "input video has no audio stream; silent (provider='off') renders do not need --master-audio"
        )

    bt709_ok, bt709_issues = check_bt709_metadata(probe)
    warnings: list[str] = []
    if not bt709_ok:
        warnings.append(
            f"BT.709 color metadata incomplete ({', '.join(bt709_issues)}). "
            f"-c:v copy preserves input color tags; render with: {BT709_FIX_CMD}"
        )

    # Pass 1: measure loudness
    p1_af = f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:print_format=json"
    p1 = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(in_path), "-vn", "-af", p1_af, "-f", "null", "-"],
        capture_output=True, text=True, timeout=600,
    )
    if p1.returncode != 0:
        raise RuntimeError(f"loudnorm Pass 1 failed: {p1.stderr.strip()[-400:]}")
    p1_raw = parse_loudnorm_json(p1.stderr)
    p1_vals = validate_loudnorm_pass1(p1_raw)

    # Pass 2: linear loudnorm with -c:v copy, atomic output replacement
    p2_af = (
        f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}"
        f":measured_I={p1_vals['input_i']}:measured_TP={p1_vals['input_tp']}"
        f":measured_LRA={p1_vals['input_lra']}:measured_thresh={p1_vals['input_thresh']}"
        f":offset={p1_vals['target_offset']}:linear=true:print_format=json"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = out_path.with_name(f".{out_path.stem}.mastering.tmp{out_path.suffix or '.mp4'}")
    try:
        p2 = subprocess.run(
            [
                ffmpeg, "-hide_banner", "-y",
                "-i", str(in_path),
                "-c:v", "copy",
                "-af", p2_af,
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart",
                str(tmp_out),
            ],
            capture_output=True, text=True, timeout=600,
        )
        if p2.returncode != 0:
            raise RuntimeError(f"loudnorm Pass 2 failed: {p2.stderr.strip()[-400:]}")
        p2_raw = parse_loudnorm_json(p2.stderr)
        assert_linear_loudnorm(p2_raw)
        if not tmp_out.is_file() or tmp_out.stat().st_size <= 0:
            raise RuntimeError("loudnorm Pass 2 produced an empty output file")
        os.replace(tmp_out, out_path)
    finally:
        if tmp_out.exists():
            try:
                tmp_out.unlink()
            except OSError:
                pass

    return {
        "input": str(in_path),
        "output": str(out_path),
        "target": {"lufs": target_lufs, "tp": target_tp, "lra": target_lra},
        "pass1": p1_vals,
        "pass2": {
            "normalization_type": p2_raw.get("normalization_type"),
            "output_i": _finite_float(p2_raw.get("output_i")),
            "output_tp": _finite_float(p2_raw.get("output_tp")),
            "output_lra": _finite_float(p2_raw.get("output_lra")),
        },
        "bt709Ok": bt709_ok,
        "warnings": warnings,
    }


# ---------------------------------------------------------------------------
# Mode 4: --verify (ffprobe + ebur128 + Mode-Aware silencedetect)
# ---------------------------------------------------------------------------
def evaluate_probe(
    probe_data: dict[str, Any],
    timeline: dict[str, Any],
    plan: dict[str, Any],
) -> dict[str, Any]:
    specs = extract_timeline_specs(timeline, plan)
    provider = ((plan.get("narration") or {}).get("provider")) or "off"
    is_narrated = provider != "off"

    streams = probe_data.get("streams") if isinstance(probe_data.get("streams"), list) else []
    fmt = probe_data.get("format") if isinstance(probe_data.get("format"), dict) else {}
    video_stream = next((s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"), None)
    audio_stream = next((s for s in streams if isinstance(s, dict) and s.get("codec_type") == "audio"), None)

    checks: list[dict[str, Any]] = []

    def add(name: str, status: str, detail: str) -> None:
        checks.append({"name": name, "status": status, "detail": detail})

    if video_stream is None:
        add("video_stream", "FAIL", "no video stream found in MP4")
        return {"ok": False, "checks": checks}

    # Resolution
    actual_w = video_stream.get("width")
    actual_h = video_stream.get("height")
    exp_w, exp_h = specs["width"], specs["height"]
    if exp_w and exp_h:
        if actual_w == exp_w and actual_h == exp_h:
            add("resolution", "PASS", f"{actual_w}x{actual_h}")
        else:
            add("resolution", "FAIL", f"got {actual_w}x{actual_h}, expected {exp_w}x{exp_h}")
    else:
        add("resolution", "PASS", f"{actual_w}x{actual_h} (no expected dimensions in timeline)")

    # FPS
    actual_fps = _parse_fps(video_stream.get("avg_frame_rate")) or _parse_fps(video_stream.get("r_frame_rate"))
    exp_fps = specs["fps"]
    if actual_fps is None:
        add("fps", "FAIL", "could not determine video fps from ffprobe")
    elif abs(actual_fps - exp_fps) <= 0.05:
        add("fps", "PASS", f"{actual_fps:.3f} fps (expected {exp_fps:.3f})")
    else:
        add("fps", "FAIL", f"got {actual_fps:.3f} fps, expected {exp_fps:.3f}")

    # Duration vs timeline totalFrames / fps
    actual_dur = _finite_float(fmt.get("duration")) or _finite_float(video_stream.get("duration"))
    exp_dur = specs["durationSec"]
    tol = max(0.25, 2.0 / max(1.0, exp_fps))
    if actual_dur is None:
        add("duration", "FAIL", "could not determine video duration from ffprobe")
    elif exp_dur <= 0:
        add("duration", "PASS", f"{actual_dur:.3f}s (no timeline totalFrames)")
    elif abs(actual_dur - exp_dur) <= tol:
        add("duration", "PASS", f"{actual_dur:.3f}s vs expected {exp_dur:.3f}s (tol +/-{tol:.2f}s)")
    else:
        add("duration", "FAIL", f"got {actual_dur:.3f}s, expected {exp_dur:.3f}s (tol +/-{tol:.2f}s)")

    # BT.709 color tags
    bt709_ok, bt709_issues = check_bt709_metadata(probe_data)
    if bt709_ok:
        add("bt709", "PASS", "color_space=bt709, color_primaries=bt709, color_transfer=bt709")
    else:
        add("bt709", "FAIL", f"{'; '.join(bt709_issues)} — render with: {BT709_FIX_CMD}")

    # Audio stream presence
    if is_narrated:
        if audio_stream is not None:
            codec = audio_stream.get("codec_name", "audio")
            sr = audio_stream.get("sample_rate", "?")
            add("audio_stream", "PASS", f"present ({codec}, {sr} Hz)")
        else:
            add("audio_stream", "FAIL", "narration.provider is active but MP4 has no audio stream")
    else:
        if audio_stream is None:
            add("audio_stream", "PASS", "silent mode (provider='off'): no audio stream")
        else:
            add("audio_stream", "PASS", f"silent mode (provider='off'): optional audio track present ({audio_stream.get('codec_name')})")

    ok = all(item["status"] != "FAIL" for item in checks)
    return {"ok": ok, "checks": checks, "hasAudio": audio_stream is not None, "durationSec": actual_dur}


def parse_ebur128_summary(stderr_text: str) -> dict[str, float | None]:
    """Parse integrated LUFS, LRA, and true peak (dBTP/dBFS) from ffmpeg ebur128=peak=true stderr."""
    summary_pos = stderr_text.rfind("Summary:")
    block = stderr_text[summary_pos:] if summary_pos != -1 else stderr_text
    i_matches = EBUR128_I_RE.findall(block)
    lra_matches = EBUR128_LRA_RE.findall(block)
    peak_matches = EBUR128_PEAK_RE.findall(block)
    return {
        "integratedLufs": _finite_float(i_matches[-1]) if i_matches else None,
        "lraLu": _finite_float(lra_matches[-1]) if lra_matches else None,
        "truePeakDbtp": _finite_float(peak_matches[-1]) if peak_matches else None,
    }


def evaluate_ebur128(
    metrics: dict[str, float | None],
    *,
    is_narrated: bool,
    min_lufs: float = -16.0,
    max_lufs: float = -14.0,
    max_tp: float = -1.0,
    max_lra: float = 10.0,
) -> dict[str, Any]:
    if not is_narrated:
        return {
            "ok": True,
            "checks": [{"name": "ebur128", "status": "SKIP", "detail": "provider is 'off' (silent mode)"}],
            "metrics": metrics,
        }
    checks: list[dict[str, Any]] = []
    lufs = metrics.get("integratedLufs")
    tp = metrics.get("truePeakDbtp")
    lra = metrics.get("lraLu")

    if lufs is None:
        checks.append({"name": "loudness_lufs", "status": "FAIL", "detail": "could not parse integrated LUFS from ebur128"})
    elif min_lufs <= lufs <= max_lufs:
        checks.append({"name": "loudness_lufs", "status": "PASS", "detail": f"{lufs:.2f} LUFS (target [{min_lufs}, {max_lufs}])"})
    else:
        checks.append({"name": "loudness_lufs", "status": "FAIL", "detail": f"{lufs:.2f} LUFS outside [{min_lufs}, {max_lufs}]"})

    if tp is None:
        checks.append({"name": "true_peak", "status": "FAIL", "detail": "could not parse true peak from ebur128"})
    elif tp <= max_tp:
        checks.append({"name": "true_peak", "status": "PASS", "detail": f"{tp:.2f} dBTP (limit <= {max_tp})"})
    else:
        checks.append({"name": "true_peak", "status": "FAIL", "detail": f"{tp:.2f} dBTP exceeds {max_tp} dBTP limit"})

    if lra is None:
        checks.append({"name": "loudness_range_lra", "status": "FAIL", "detail": "could not parse LRA from ebur128"})
    elif lra <= max_lra:
        target_note = "target 4-8 LU" if 4.0 <= lra <= 8.0 else "outside preferred 4-8 LU target"
        checks.append({
            "name": "loudness_range_lra",
            "status": "PASS",
            "detail": f"{lra:.2f} LU (limit <= {max_lra} LU; {target_note})",
        })
    else:
        checks.append({
            "name": "loudness_range_lra",
            "status": "FAIL",
            "detail": f"{lra:.2f} LU exceeds {max_lra} LU limit",
        })

    return {"ok": all(c["status"] != "FAIL" for c in checks), "checks": checks, "metrics": metrics}


def parse_silencedetect(stderr_text: str, total_duration_sec: float | None = None) -> list[dict[str, float]]:
    """Parse ffmpeg silencedetect intervals into [{'start': s, 'end': e, 'duration': d}, ...]."""
    intervals: list[dict[str, float]] = []
    pending_start: float | None = None
    for line in stderr_text.splitlines():
        m_start = SILENCE_START_RE.search(line)
        if m_start:
            pending_start = _finite_float(m_start.group(1))
            continue
        m_end = SILENCE_END_RE.search(line)
        if m_end:
            end_val = _finite_float(m_end.group(1))
            dur_val = _finite_float(m_end.group(2)) if m_end.group(2) is not None else None
            if end_val is not None:
                start_val = pending_start if pending_start is not None else (
                    max(0.0, end_val - dur_val) if dur_val is not None else end_val
                )
                duration = dur_val if dur_val is not None else max(0.0, end_val - start_val)
                intervals.append({"start": start_val, "end": end_val, "duration": duration})
            pending_start = None
    if pending_start is not None and total_duration_sec is not None and total_duration_sec > pending_start:
        intervals.append({
            "start": pending_start,
            "end": total_duration_sec,
            "duration": max(0.0, total_duration_sec - pending_start),
        })
    return intervals


def evaluate_silencedetect(
    intervals: list[dict[str, float]],
    timeline: dict[str, Any],
    plan: dict[str, Any],
    *,
    using_dialogue_stem: bool = False,
) -> dict[str, Any]:
    provider = ((plan.get("narration") or {}).get("provider")) or "off"
    if provider == "off":
        return {
            "ok": True,
            "checks": [{"name": "silencedetect", "status": "SKIP", "detail": "provider is 'off' (silent mode)"}],
            "intervals": [],
        }

    specs = extract_timeline_specs(timeline, plan)
    fps = specs["fps"]
    total_dur = specs["durationSec"]
    sound_design = plan.get("soundDesign") if isinstance(plan.get("soundDesign"), dict) else {}
    has_room_tone = (
        sound_design.get("mode") == "minimal"
        and isinstance(sound_design.get("roomTone"), dict)
        and bool(sound_design["roomTone"].get("prompt") or sound_design["roomTone"].get("file"))
    )

    speech_windows: list[tuple[str, float, float]] = []
    for line in specs["lines"]:
        win = _line_speech_window_sec(line, fps)
        if win is not None:
            speech_windows.append((str(line.get("id") or "?"), win[0], win[1]))
    speech_windows.sort(key=lambda item: item[1])

    issues: list[str] = []

    # 1. Check if any scheduled spoken line is muted/missing (silence overlaps >= 85% of speech or >= 0.8s interior)
    for line_id, s_start, s_end in speech_windows:
        span = s_end - s_start
        if span < 0.6:
            continue
        silent_overlap = 0.0
        for iv in intervals:
            ov = min(s_end, iv["end"]) - max(s_start, iv["start"])
            if ov > 0:
                silent_overlap += ov
        if silent_overlap >= max(0.8, 0.85 * span):
            issues.append(
                f"{line_id} ({s_start:.2f}s..{s_end:.2f}s) is silent for {silent_overlap:.2f}s/{span:.2f}s "
                "(missing or muted voice clip)"
            )

    # 2. Check for unexpected dead-air stretches exceeding planned gaps (relevant for dialogue stem or no room tone)
    if speech_windows:
        planned_gaps: list[float] = [speech_windows[0][1]]
        for (_, _prev_s, prev_e), (_, next_s, _next_e) in zip(speech_windows, speech_windows[1:]):
            planned_gaps.append(max(0.0, next_s - prev_e))
        if total_dur > 0:
            planned_gaps.append(max(0.0, total_dur - speech_windows[-1][2]))
        max_planned_gap = max(planned_gaps) if planned_gaps else 0.5
    else:
        max_planned_gap = 0.5

    if using_dialogue_stem or not has_room_tone:
        gap_limit = max(1.0, max_planned_gap + 0.75)
        for iv in intervals:
            if iv["duration"] > gap_limit:
                issues.append(
                    f"unexpected {iv['duration']:.2f}s silence ({iv['start']:.2f}s..{iv['end']:.2f}s) "
                    f"exceeds max planned pause {max_planned_gap:.2f}s + 0.75s"
                )

    source_note = "dialogue stem" if using_dialogue_stem else (
        "full mix (room tone active; pass --dialogue-stem for strict pause audit)"
        if has_room_tone
        else "full mix vs timeline speech windows"
    )
    if issues:
        return {
            "ok": False,
            "checks": [{"name": "silencedetect", "status": "FAIL", "detail": f"{source_note}: {'; '.join(issues)}"}],
            "intervals": intervals,
        }
    return {
        "ok": True,
        "checks": [{
            "name": "silencedetect",
            "status": "PASS",
            "detail": f"{source_note}: {len(intervals)} silence interval(s), all {len(speech_windows)} spoken line(s) active",
        }],
        "intervals": intervals,
    }


def requires_dialogue_stem(plan: dict[str, Any]) -> bool:
    """Background sound can hide missing speech, so narrated beds require an isolated dialogue stem."""
    provider = ((plan.get("narration") or {}).get("provider")) or "off"
    if provider == "off":
        return False
    sound_design = plan.get("soundDesign") if isinstance(plan.get("soundDesign"), dict) else {}
    if sound_design.get("mode") != "minimal":
        return False
    room_tone = sound_design.get("roomTone")
    kit = sound_design.get("kit")
    return bool(room_tone) or bool(kit)


def verify_video(
    mp4_path: Path,
    plan_path: Path,
    *,
    timeline_path: Path | None = None,
    dialogue_stem: Path | None = None,
) -> dict[str, Any]:
    mp4 = mp4_path.resolve()
    if not mp4.is_file():
        raise ValueError(f"video file does not exist: {mp4}")
    plan_p = plan_path.resolve()
    plan = _read_json(plan_p, "plan.json")
    tl_p = timeline_path.resolve() if timeline_path else (plan_p.parent / "timeline.json")
    timeline = _read_json(tl_p, "timeline.json")

    provider = ((plan.get("narration") or {}).get("provider")) or "off"
    is_narrated = provider != "off"

    probe_data = run_ffprobe(mp4)
    probe_res = evaluate_probe(probe_data, timeline, plan)
    checks: list[dict[str, Any]] = list(probe_res["checks"])

    ffmpeg = shutil.which("ffmpeg")

    # EBU R128 loudness check
    ebur_metrics: dict[str, float | None] = {"integratedLufs": None, "lraLu": None, "truePeakDbtp": None}
    if not is_narrated:
        ebur_res = evaluate_ebur128(ebur_metrics, is_narrated=False)
        checks.extend(ebur_res["checks"])
    elif not probe_res.get("hasAudio"):
        checks.append({"name": "ebur128", "status": "FAIL", "detail": "cannot measure loudness: MP4 has no audio stream"})
    else:
        if not ffmpeg:
            raise RuntimeError("ffmpeg is required on PATH for ebur128 loudness verification")
        proc = subprocess.run(
            [ffmpeg, "-hide_banner", "-nostats", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"],
            capture_output=True, text=True, timeout=600,
        )
        ebur_metrics = parse_ebur128_summary(proc.stderr)
        ebur_res = evaluate_ebur128(ebur_metrics, is_narrated=True)
        checks.extend(ebur_res["checks"])

    # Mode-aware silencedetect
    silence_intervals: list[dict[str, float]] = []
    if not is_narrated:
        sil_res = evaluate_silencedetect([], timeline, plan, using_dialogue_stem=False)
        checks.extend(sil_res["checks"])
    else:
        target_audio: Path | None = None
        using_stem = False
        if requires_dialogue_stem(plan) and dialogue_stem is None:
            checks.append({
                "name": "dialogue_stem",
                "status": "FAIL",
                "detail": (
                    "isolated dialogue stem is required when background sound is present; "
                    "pass --dialogue-stem <dialogue.wav> so missing or muted speech cannot hide under room tone or SFX"
                ),
            })
        if dialogue_stem is not None:
            stem_p = dialogue_stem.resolve()
            if not stem_p.is_file():
                raise ValueError(f"--dialogue-stem does not exist: {stem_p}")
            target_audio = stem_p
            using_stem = True
        elif probe_res.get("hasAudio"):
            target_audio = mp4

        if target_audio is None:
            checks.append({"name": "silencedetect", "status": "FAIL", "detail": "no audio stream available for silencedetect"})
        else:
            if not ffmpeg:
                raise RuntimeError("ffmpeg is required on PATH for silencedetect verification")
            min_d = "0.4" if using_stem else "0.5"
            proc = subprocess.run(
                [
                    ffmpeg, "-hide_banner", "-nostats",
                    "-i", str(target_audio),
                    "-af", f"silencedetect=noise=-45dB:d={min_d}",
                    "-f", "null", "-",
                ],
                capture_output=True, text=True, timeout=600,
            )
            silence_intervals = parse_silencedetect(proc.stderr, probe_res.get("durationSec"))
            sil_res = evaluate_silencedetect(silence_intervals, timeline, plan, using_dialogue_stem=using_stem)
            checks.extend(sil_res["checks"])

    ok = all(item["status"] != "FAIL" for item in checks)
    return {
        "ok": ok,
        "video": str(mp4),
        "plan": str(plan_p),
        "timeline": str(tl_p),
        "provider": provider,
        "checks": checks,
        "ebur128": ebur_metrics,
        "silenceIntervals": silence_intervals,
    }


# ---------------------------------------------------------------------------
# Mode 5: --self-test (100% stdlib-only, networkless sandbox safe)
# ---------------------------------------------------------------------------
def self_test() -> None:
    # 1. loudnorm Pass 1 JSON parsing + Pass 2 linear vs dynamic rejection
    p1_stderr = (
        "Input #0, mov,mp4...\n"
        "[Parsed_loudnorm_0 @ 0x1234]\n"
        "{\n"
        '  "input_i" : "-19.42",\n'
        '  "input_tp" : "-4.10",\n'
        '  "input_lra" : "6.20",\n'
        '  "input_thresh" : "-30.01",\n'
        '  "output_i" : "-16.00",\n'
        '  "output_tp" : "-1.50",\n'
        '  "output_lra" : "5.90",\n'
        '  "output_thresh" : "-26.50",\n'
        '  "normalization_type" : "dynamic",\n'
        '  "target_offset" : "0.18"\n'
        "}\n"
    )
    p1 = parse_loudnorm_json(p1_stderr)
    p1_vals = validate_loudnorm_pass1(p1)
    assert p1_vals["input_i"] == -19.42 and p1_vals["target_offset"] == 0.18, p1_vals

    # Non-finite Pass 1 (-inf silent input) rejected cleanly
    try:
        validate_loudnorm_pass1({
            "input_i": "-inf", "input_tp": "-inf", "input_lra": "0.0",
            "input_thresh": "-inf", "target_offset": "inf",
        })
    except ValueError as exc:
        assert "silent" in str(exc) or "non-finite" in str(exc)
    else:
        raise AssertionError("expected ValueError for -inf loudnorm Pass 1")

    # Pass 2 linear passes; Pass 2 dynamic fails loudly!
    assert_linear_loudnorm({"normalization_type": "linear", "output_i": "-16.01"})
    try:
        assert_linear_loudnorm({"normalization_type": "dynamic", "output_i": "-16.00"})
    except RuntimeError as exc:
        assert "dynamic" in str(exc) and "linear" in str(exc)
    else:
        raise AssertionError("expected RuntimeError on loudnorm dynamic fallback")

    # 2. ffprobe evaluation (resolution, fps, duration, BT.709, narrated vs silent)
    sample_plan = {
        "meta": {"slug": "demo-lesson", "compositionId": "DemoLesson", "fps": 30, "width": 1920, "height": 1080},
        "narration": {"provider": "elevenlabs"},
        "soundDesign": {"mode": "minimal", "roomTone": {"prompt": "soft air", "file": "sfx/room-tone.mp3"}},
        "captions": {"mode": "sidecar", "json": "plan.captions.json", "srt": "plan.captions.srt"},
    }
    sample_timeline = {
        "fps": 30,
        "width": 1920,
        "height": 1080,
        "totalFrames": 300,
        "captionMode": "sidecar",
        "captionsFile": "plan.captions.srt",
        "sampleFrames": [0, 75, 165, 299],
        "boundaryFrames": [[149, 150, 151]],
        "scenes": [{"id": "S01", "durationFrames": 150}, {"id": "S02", "durationFrames": 150}],
        "lines": [
            {"id": "S01-L01", "audioFile": "narration/S01-L01.mp3", "startFrame": 0, "endFrame": 120,
             "speechStartFrame": 6, "speechEndFrame": 96, "settledFrame": 75},
            {"id": "S02-L01", "audioFile": "narration/S02-L01.mp3", "startFrame": 150, "endFrame": 300,
             "speechStartFrame": 165, "speechEndFrame": 270, "settledFrame": 240},
        ],
    }
    good_probe = {
        "format": {"duration": "10.033"},
        "streams": [
            {
                "codec_type": "video", "width": 1920, "height": 1080, "avg_frame_rate": "30/1",
                "color_space": "bt709", "color_primaries": "bt709", "color_transfer": "bt709",
            },
            {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000"},
        ],
    }
    ok_res = evaluate_probe(good_probe, sample_timeline, sample_plan)
    assert ok_res["ok"], ok_res

    bad_bt709_probe = json.loads(json.dumps(good_probe))
    bad_bt709_probe["streams"][0].pop("color_space")
    bad_bt709_probe["streams"][0]["width"] = 1280
    bad_res = evaluate_probe(bad_bt709_probe, sample_timeline, sample_plan)
    assert not bad_res["ok"]
    failed_names = {c["name"] for c in bad_res["checks"] if c["status"] == "FAIL"}
    assert "resolution" in failed_names and "bt709" in failed_names, failed_names

    # Silent mode (provider='off') passes without audio stream
    silent_plan = json.loads(json.dumps(sample_plan))
    silent_plan["narration"]["provider"] = "off"
    no_audio_probe = {
        "format": {"duration": "10.000"},
        "streams": [good_probe["streams"][0]],
    }
    silent_probe_res = evaluate_probe(no_audio_probe, sample_timeline, silent_plan)
    assert silent_probe_res["ok"], silent_probe_res
    narr_no_audio = evaluate_probe(no_audio_probe, sample_timeline, sample_plan)
    assert not narr_no_audio["ok"] and any(c["name"] == "audio_stream" and c["status"] == "FAIL" for c in narr_no_audio["checks"])

    # 3. ebur128 parser & assertions
    ebur_stderr = (
        "  Summary:\n"
        "    Integrated loudness:\n"
        "      I:         -15.9 LUFS\n"
        "      Threshold: -26.5 LUFS\n"
        "    Loudness range:\n"
        "      LRA:         6.4 LU\n"
        "    True peak:\n"
        "      Peak:       -1.6 dBFS\n"
    )
    metrics = parse_ebur128_summary(ebur_stderr)
    assert metrics["integratedLufs"] == -15.9 and metrics["truePeakDbtp"] == -1.6, metrics
    assert metrics["lraLu"] == 6.4, metrics
    assert evaluate_ebur128(metrics, is_narrated=True)["ok"]
    assert evaluate_ebur128({"integratedLufs": -21.0, "truePeakDbtp": -0.4, "lraLu": 6.0}, is_narrated=True)["ok"] is False
    assert evaluate_ebur128({"integratedLufs": -17.0, "truePeakDbtp": -1.5, "lraLu": 6.0}, is_narrated=True)["ok"] is False
    assert evaluate_ebur128({"integratedLufs": -15.0, "truePeakDbtp": -1.5, "lraLu": 11.0}, is_narrated=True)["ok"] is False
    assert evaluate_ebur128({"integratedLufs": None, "truePeakDbtp": None, "lraLu": None}, is_narrated=False)["checks"][0]["status"] == "SKIP"
    assert requires_dialogue_stem(sample_plan) is True
    assert requires_dialogue_stem(silent_plan) is False
    no_bed = json.loads(json.dumps(sample_plan))
    no_bed["soundDesign"] = {"mode": "off"}
    assert requires_dialogue_stem(no_bed) is False

    # 4. silencedetect: silent-mode skip, room-tone pass, planned pause pass, missing clip fail, dialogue stem fail
    sil_stderr_ok = (
        "[silencedetect @ 0x1] silence_start: 3.25\n"
        "[silencedetect @ 0x1] silence_end: 5.45 | silence_duration: 2.20\n"
    )
    ivs_ok = parse_silencedetect(sil_stderr_ok, 10.0)
    assert len(ivs_ok) == 1 and abs(ivs_ok[0]["duration"] - 2.20) < 1e-6, ivs_ok
    # Planned gap between S01-L01 (ends 3.2s) and S02-L01 (starts 5.5s) is 2.3s -> passes on dialogue stem!
    assert evaluate_silencedetect(ivs_ok, sample_timeline, sample_plan, using_dialogue_stem=True)["ok"]
    # Room-tone full mix with 0 silence intervals -> passes cleanly!
    assert evaluate_silencedetect([], sample_timeline, sample_plan, using_dialogue_stem=False)["ok"]
    # Silent mode skips completely!
    assert evaluate_silencedetect(ivs_ok, sample_timeline, silent_plan)["checks"][0]["status"] == "SKIP"
    # Muted S01-L01 (silent across 0.0..3.5s) -> FAILS on both full mix and dialogue stem!
    ivs_missing = parse_silencedetect("[silencedetect] silence_start: 0.0\n[silencedetect] silence_end: 3.5 | silence_duration: 3.5\n", 10.0)
    miss_res = evaluate_silencedetect(ivs_missing, sample_timeline, sample_plan, using_dialogue_stem=True)
    assert not miss_res["ok"] and "S01-L01" in miss_res["checks"][0]["detail"], miss_res

    # 5. --sync-assets copy + .env / symlink exclusion
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        plan_dir = ws / ".lesson" / "demo-lesson" / "video"
        (plan_dir / "narration").mkdir(parents=True)
        (plan_dir / "sfx").mkdir(parents=True)
        (plan_dir / "remotion").mkdir(parents=True)
        (plan_dir / "plan.json").write_text(json.dumps(sample_plan), encoding="utf-8")
        (plan_dir / "narration" / "S01-L01.mp3").write_bytes(b"ID3voice")
        (plan_dir / "narration" / ".env").write_text("ELEVENLABS_API_KEY=secret\n", encoding="utf-8")
        (plan_dir / "sfx" / "tap.mp3").write_bytes(b"ID3tap")
        (plan_dir / "sfx" / ".sfx-manifest.json").write_text("{}", encoding="utf-8")
        outside_secret = ws / "outside.env"
        outside_secret.write_text("ELEVENLABS_API_KEY=escape\n", encoding="utf-8")
        (plan_dir / "sfx" / "escape.mp3").symlink_to(outside_secret)
        (plan_dir / "plan.captions.srt").write_text("1\n00:00:00,200 --> 00:00:03,200\nHello.\n", encoding="utf-8")
        (plan_dir / "plan.captions.json").write_text(json.dumps([{"text": "Hello.", "startMs": 200, "endMs": 3200}]))
        (plan_dir / "timeline.json").write_text(json.dumps(sample_timeline))

        sync_res = sync_assets(plan_dir / "plan.json")
        pub = plan_dir / "remotion" / "public"
        data_dir = plan_dir / "remotion" / "src" / "data"
        assert (pub / "narration" / "S01-L01.mp3").is_file()
        assert not (pub / "narration" / ".env").exists()
        assert (pub / "sfx" / "tap.mp3").is_file()
        assert not (pub / "sfx" / ".sfx-manifest.json").exists()
        assert not (pub / "sfx" / "escape.mp3").exists()
        assert (data_dir / "timeline.json").is_file()
        assert (data_dir / "captions.json").is_file()
        assert json.loads((data_dir / "timeline.json").read_text())["totalFrames"] == 300
        assert len(sync_res["copiedData"]) == 2
        assert sync_res["projectRoot"] == str(ws.resolve())
        assert (ws / "videos" / "demo-lesson.srt").is_file()
        assert sync_res["copiedCaptions"] == str((ws / "videos" / "demo-lesson.srt").resolve())
        assert len(sync_res["skipped"]) >= 3, sync_res["skipped"]
        (plan_dir / "plan.captions.srt").unlink()
        try:
            sync_assets(plan_dir / "plan.json")
        except ValueError as exc:
            assert "SRT" in str(exc)
        else:
            raise AssertionError("missing SRT left a stale copy marked current")

    # 6. Contact-sheet frame planning (triplet boundaryFrames, flat boundaryFrames, and transition fallback)
    plan_triplets = plan_contact_sheet_frames(sample_timeline, sample_plan)
    assert plan_triplets["boundaryStrips"] == [[149, 150, 151]], plan_triplets
    assert plan_triplets["sampleLabels"]["75"] == "F00075 S01-L01", plan_triplets

    flat_tl = json.loads(json.dumps(sample_timeline))
    flat_tl["boundaryFrames"] = [149, 150, 151, 298, 299, 305]
    plan_flat = plan_contact_sheet_frames(flat_tl, sample_plan)
    assert plan_flat["boundaryStrips"] == [[149, 150, 151], [298, 299, 299]], plan_flat

    legacy_tl = {
        "meta": {"fps": 30, "width": 1920, "height": 1080},
        "durationFrames": 200,
        "sampleFrames": [0, 100, 199],
        "transitions": [{"sceneId": "S02", "midpointFrame": 100}],
        "scenes": [{"id": "S01", "lines": []}],
    }
    plan_legacy = plan_contact_sheet_frames(legacy_tl)
    assert plan_legacy["boundaryStrips"] == [[99, 100, 101]], plan_legacy


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------
def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sync-assets", metavar="PLAN_JSON", help="Sync narration/, sfx/, and captions SRT")
    mode.add_argument("--contact-sheet", metavar="PLAN_JSON", help="Build contact-sheet.png and boundaries.png")
    mode.add_argument("--master-audio", nargs=2, metavar=("IN_MP4", "OUT_MP4"), help="Run verified two-pass linear loudnorm")
    mode.add_argument("--verify", metavar="MP4", help="Run Gate 2 ffprobe + ebur128 + silencedetect verification")
    mode.add_argument("--self-test", action="store_true", help="Run stdlib-only self-tests")

    parser.add_argument("--plan", metavar="PLAN_JSON", help="Path to plan.json (required for --verify)")
    parser.add_argument("--timeline", metavar="TIMELINE_JSON", help="Optional path to timeline.json (default: sibling of plan.json)")
    parser.add_argument("--remotion-dir", metavar="DIR", help="Remotion project directory (for --sync-assets or --contact-sheet)")
    parser.add_argument("--videos-dir", metavar="DIR", help="Output videos/ directory for SRT export (for --sync-assets)")
    parser.add_argument("--video", metavar="MP4", help="Rendered MP4 source (for --contact-sheet)")
    parser.add_argument("--composition", metavar="ID", help="Remotion composition ID (for --contact-sheet with --remotion-dir)")
    parser.add_argument("--out-dir", metavar="DIR", help="Output directory for --contact-sheet PNGs")
    parser.add_argument("--cols", type=int, default=4, help="Contact-sheet grid columns (default: 4)")
    parser.add_argument("--tile-width", type=int, default=480, help="Tile width in pixels (default: 480)")
    parser.add_argument("--target-lufs", type=float, default=-16.0, help="Target integrated loudness for --master-audio (default: -16)")
    parser.add_argument("--target-tp", type=float, default=-1.5, help="Target true peak dBTP for --master-audio (default: -1.5)")
    parser.add_argument("--target-lra", type=float, default=7.0, help="Target loudness range LU for --master-audio (default: 7; hard max 10)")
    parser.add_argument("--dialogue-stem", metavar="AUDIO", help="Optional isolated dialogue WAV/MP3 for strict silencedetect in --verify")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON output")
    return parser.parse_args(argv)


def _print_verify_human(report: dict[str, Any]) -> None:
    print(f"Verify: {report['video']} (provider={report['provider']})")
    for item in report["checks"]:
        print(f"  [{item['status']:4s}] {item['name']}: {item['detail']}")
    print("RESULT: PASS" if report["ok"] else "RESULT: FAIL")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.self_test:
            self_test()
            print("self-test passed")
            return 0

        if args.sync_assets:
            res = sync_assets(
                Path(args.sync_assets),
                remotion_dir=Path(args.remotion_dir) if args.remotion_dir else None,
                videos_dir=Path(args.videos_dir) if args.videos_dir else None,
            )
            if args.as_json:
                print(json.dumps(res, indent=2))
            else:
                print(f"Synced narration ({len(res['copiedNarration'])}) and sfx ({len(res['copiedSfx'])}) -> {res['remotionPublicDir']}")
                if res["copiedCaptions"]:
                    print(f"Synced captions -> {res['copiedCaptions']}")
                if res["skipped"]:
                    print(f"Skipped {len(res['skipped'])} hidden/secret/symlink item(s)")
            return 0

        if args.contact_sheet:
            if not args.out_dir:
                print("FAIL: --out-dir is required with --contact-sheet", file=sys.stderr)
                return 2
            res = build_contact_sheet(
                Path(args.contact_sheet),
                out_dir=Path(args.out_dir),
                timeline_path=Path(args.timeline) if args.timeline else None,
                video_path=Path(args.video) if args.video else None,
                remotion_dir=Path(args.remotion_dir) if args.remotion_dir else None,
                composition=args.composition,
                cols=args.cols,
                tile_width=args.tile_width,
            )
            if args.as_json:
                print(json.dumps(res, indent=2))
            else:
                print(f"Extracted {res['extractedFrames']}/{res['requestedFrames']} frame(s) -> {res['outDir']}")
                print(f"  contact-sheet: {res['contactSheet'] or 'fallback stills'} ({res['contactSheetMode']})")
                print(f"  boundaries:    {res['boundaries'] or 'none/fallback'} ({res['boundariesMode']})")
            return 0

        if args.master_audio:
            res = master_audio(
                Path(args.master_audio[0]),
                Path(args.master_audio[1]),
                target_lufs=args.target_lufs,
                target_tp=args.target_tp,
                target_lra=args.target_lra,
            )
            if args.as_json:
                print(json.dumps(res, indent=2))
            else:
                p2 = res["pass2"]
                print(
                    f"Mastered {res['output']}: normalization_type={p2['normalization_type']}, "
                    f"I={p2['output_i']} LUFS, TP={p2['output_tp']} dBTP, LRA={p2['output_lra']} LU"
                )
                for w in res["warnings"]:
                    print(f"WARN: {w}", file=sys.stderr)
            return 0

        if args.verify:
            if not args.plan:
                print("FAIL: --plan is required with --verify", file=sys.stderr)
                return 2
            res = verify_video(
                Path(args.verify),
                Path(args.plan),
                timeline_path=Path(args.timeline) if args.timeline else None,
                dialogue_stem=Path(args.dialogue_stem) if args.dialogue_stem else None,
            )
            if args.as_json:
                print(json.dumps(res, indent=2))
            else:
                _print_verify_human(res)
            return 0 if res["ok"] else 1
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    except (RuntimeError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
