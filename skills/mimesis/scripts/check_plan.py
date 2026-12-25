#!/usr/bin/env python3
"""Check a Mimesis plan against its screenplay, captions, and narration metadata.

Usage:
  python3 check_plan.py plan.json [--script script.md]
  python3 check_plan.py --self-test

The script uses only the standard library. It checks structure, timing,
continuity references, hashes, and caption agreement. It does not judge
meaning, pronunciation, visual quality, or the encoded video.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import re
import sys
import tempfile
from pathlib import Path

EFFORTS = {"low", "medium", "high"}
KINDS = {"claim", "narrative", "analogy", "boundary"}
TRANSITIONS = {"cut", "camera", "match", "morph", "push", "dissolve", "wipe", "type", "sound"}
CUE_MIN_MS = 700
CUE_MAX_WPM = 180
HEX64 = re.compile(r"^[0-9a-f]{64}$")
SCENE_HEADING = re.compile(r"^##\s+([A-Za-z0-9_-]+)\s*:\s*(.+?)\s*$")
SRT_TIME = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})")


def is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def voice_config_hash(narration: dict) -> str:
    payload = {
        key: narration.get(key)
        for key in ("provider", "voiceId", "modelId", "outputFormat", "settings")
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256_text(raw)


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def cell(value: str) -> str:
    value = value.strip()
    return "" if value == "-" else value


def safe_path(base: Path, raw: str) -> Path | None:
    if not isinstance(raw, str) or not raw or Path(raw).is_absolute():
        return None
    candidate = (base / raw).resolve()
    try:
        candidate.relative_to(base.resolve())
    except ValueError:
        return None
    return candidate


def parse_script(path: Path) -> tuple[dict, list[str]]:
    errors: list[str] = []
    scenes: dict[str, dict] = {}
    current = None
    in_fence = False

    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.rstrip()
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        heading = SCENE_HEADING.match(line)
        if heading:
            current = heading.group(1)
            if current in scenes:
                errors.append(f"script:{number}: duplicate scene heading {current}")
            scenes[current] = {"title": heading.group(2), "lines": []}
            continue
        if not line.lstrip().startswith("|"):
            continue
        cells = [item.strip() for item in line.strip().strip("|").split("|")]
        if cells == ["Line", "Spoken line", "Visual action", "On-screen text", "Tags"]:
            continue
        if all(re.fullmatch(r":?-+:?", item) for item in cells):
            continue
        if len(cells) != 5:
            errors.append(f"script:{number}: screenplay row needs 5 columns")
            continue
        if current is None:
            errors.append(f"script:{number}: screenplay row appears before a scene heading")
            continue
        line_id, spoken, visual, on_screen, tag_text = cells
        claims: list[str] = []
        kinds: list[str] = []
        tags = [] if tag_text in ("", "-") else [tag.strip() for tag in tag_text.split(",")]
        for tag in tags:
            if tag.startswith("claim:") and tag[6:].strip():
                claims.append(tag[6:].strip())
            elif tag in KINDS - {"claim"}:
                kinds.append(tag)
            else:
                errors.append(f"script:{number}: unknown tag {tag!r}")
        scenes[current]["lines"].append({
            "id": line_id,
            "text": cell(spoken),
            "visual": cell(visual),
            "onScreen": cell(on_screen),
            "claims": claims,
            "kinds": kinds,
            "line": number,
        })
    if in_fence:
        errors.append("script: unclosed code fence")
    if not scenes:
        errors.append("script: no scene headings found")
    return scenes, errors


def parse_srt(path: Path) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    cues: list[dict] = []
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()
    if not text:
        return cues, ["srt: file is empty"]
    for block_number, block in enumerate(re.split(r"\n\s*\n", text), 1):
        lines = [line for line in block.splitlines() if line.strip()]
        timing_index = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing_index is None:
            errors.append(f"srt:{block_number}: missing timing line")
            continue
        left, _, right = lines[timing_index].partition("-->")
        left_match = SRT_TIME.fullmatch(left.strip())
        right_match = SRT_TIME.fullmatch(right.strip().split()[0] if right.strip() else "")
        if not left_match or not right_match:
            errors.append(f"srt:{block_number}: invalid timestamp")
            continue

        def to_ms(match: re.Match) -> int:
            hours, minutes, seconds, millis = (int(part) for part in match.groups())
            return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis

        cue_text = normalize(" ".join(lines[timing_index + 1:]))
        if not cue_text:
            errors.append(f"srt:{block_number}: missing cue text")
            continue
        cues.append({"text": cue_text, "startMs": to_ms(left_match), "endMs": to_ms(right_match)})
    return cues, errors


def validate(plan_path: Path, script_path: Path | None = None) -> list[str]:
    errors: list[str] = []

    def err(message: str) -> None:
        errors.append(message)

    plan_path = plan_path.resolve()
    base = plan_path.parent
    if script_path is None:
        script_path = base / "script.md"
    if not script_path.is_file():
        return [f"script: file not found: {script_path}"]
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"plan: cannot read JSON: {exc}"]
    if not isinstance(plan, dict):
        return ["plan: top level must be an object"]

    if plan.get("version") != 1:
        err("plan.version must be 1")
    meta = plan.get("meta")
    if not isinstance(meta, dict):
        err("plan.meta must be an object")
        meta = {}
    for key in ("slug", "title", "compositionId"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            err(f"meta.{key} must be a non-empty string")
    if meta.get("effort") not in EFFORTS:
        err("meta.effort must be 'low', 'medium', or 'high'")
    for key in ("fps", "width", "height"):
        if not is_int(meta.get(key)) or meta[key] <= 0:
            err(f"meta.{key} must be a positive integer")
    for key in ("targetSeconds", "toleranceSeconds", "planningWpm"):
        if not is_number(meta.get(key)):
            err(f"meta.{key} must be a number")
    if is_number(meta.get("targetSeconds")) and meta["targetSeconds"] <= 0:
        err("meta.targetSeconds must be positive")
    if is_number(meta.get("toleranceSeconds")) and meta["toleranceSeconds"] < 0:
        err("meta.toleranceSeconds cannot be negative")
    if is_number(meta.get("planningWpm")) and meta["planningWpm"] <= 0:
        err("meta.planningWpm must be positive")

    claims = plan.get("claims")
    if not isinstance(claims, list) or any(not isinstance(item, str) or not item.strip() for item in claims):
        err("claims must be a list of non-empty strings")
        claims = []
    if len(set(claims)) != len(claims):
        err("claims contains duplicate IDs")
    claim_ids = set(claims)

    narration = plan.get("narration")
    provider = None
    if not isinstance(narration, dict):
        err("narration must be an object")
        narration = {}
    provider = narration.get("provider")
    if provider not in ("off", "elevenlabs"):
        err("narration.provider must be 'off' or 'elevenlabs'")
    if provider == "elevenlabs":
        if not isinstance(narration.get("envFile"), str) or not narration["envFile"].strip():
            err("narration.envFile must name the user-supplied .env path")
        for key in ("voiceId", "modelId", "outputFormat"):
            if not isinstance(narration.get(key), str) or not narration[key].strip():
                err(f"narration.{key} must be a non-empty string")
        if not isinstance(narration.get("settings"), dict):
            err("narration.settings must be an object")
    else:
        for key in ("envFile", "voiceId", "modelId", "outputFormat"):
            if narration.get(key) is not None:
                err(f"narration.{key} must be null when provider is 'off'")
        if not isinstance(narration.get("settings"), dict) or narration["settings"]:
            err("narration.settings must be an empty object when provider is 'off'")
    config_hash = voice_config_hash(narration) if provider == "elevenlabs" else None

    timing = plan.get("timing")
    if not isinstance(timing, dict):
        err("timing must be an object")
        timing = {}
    mode = timing.get("mode")
    lock = timing.get("lock")
    if mode not in ("estimated", "locked"):
        err("timing.mode must be 'estimated' or 'locked'")
    if not is_int(lock) or lock < 0:
        err("timing.lock must be a non-negative integer")
    if provider == "off":
        if mode != "estimated" or lock != 0:
            err("silent plans need timing.mode 'estimated' and timing.lock 0")
    elif provider == "elevenlabs" and mode == "locked" and (not is_int(lock) or lock < 1):
        err("locked narration needs timing.lock >= 1")
    elif provider == "elevenlabs" and mode == "estimated":
        err("ElevenLabs narration must be locked before delivery")

    continuity = plan.get("continuity")
    continuity_ids: set[str] = set()
    if not isinstance(continuity, list) or not continuity:
        err("continuity must contain at least one entity")
        continuity = []
    for index, entity in enumerate(continuity):
        if not isinstance(entity, dict):
            err(f"continuity[{index}] must be an object")
            continue
        entity_id = entity.get("id")
        if not isinstance(entity_id, str) or not entity_id.strip():
            err(f"continuity[{index}].id must be a non-empty string")
            continue
        if entity_id in continuity_ids:
            err(f"duplicate continuity id {entity_id}")
        continuity_ids.add(entity_id)
        for key in ("label", "visualToken"):
            if not isinstance(entity.get(key), str) or not entity[key].strip():
                err(f"continuity {entity_id}.{key} must be a non-empty string")
        symbols = entity.get("symbols")
        if not isinstance(symbols, list) or any(not isinstance(item, str) for item in symbols):
            err(f"continuity {entity_id}.symbols must be a list of strings")
        elif len(set(symbols)) != len(symbols):
            err(f"continuity {entity_id}.symbols contains duplicates")

    captions_cfg = plan.get("captions")
    caption_json_path: Path | None = None
    srt_path: Path | None = None
    if captions_cfg is not None:
        if not isinstance(captions_cfg, dict):
            err("captions must be null or an object")
            captions_cfg = {}
        caption_json_path = safe_path(base, captions_cfg.get("json"))
        if caption_json_path is None:
            err("captions.json must be a relative path inside the run folder")
        elif not caption_json_path.is_file():
            err(f"captions.json not found: {captions_cfg.get('json')}")
        raw_srt = captions_cfg.get("srt")
        if raw_srt is not None:
            srt_path = safe_path(base, raw_srt)
            if srt_path is None:
                err("captions.srt must be a relative path inside the run folder or null")
            elif not srt_path.is_file():
                err(f"captions.srt not found: {raw_srt}")
    if mode == "locked":
        if captions_cfg is None:
            err("locked plans need captions.json and an SRT sidecar")
        elif not isinstance(captions_cfg, dict) or not captions_cfg.get("json") or not captions_cfg.get("srt"):
            err("locked plans need non-null captions.json and captions.srt paths")

    scenes = plan.get("scenes")
    line_map: dict[str, dict] = {}
    scene_ids: set[str] = set()
    scene_titles: dict[str, str] = {}
    scene_lines: dict[str, list[dict]] = {}
    all_lines: list[dict] = []
    if not isinstance(scenes, list) or not scenes:
        err("scenes must contain at least one scene")
        scenes = []

    for scene_index, scene in enumerate(scenes):
        where = f"scenes[{scene_index}]"
        if not isinstance(scene, dict):
            err(f"{where} must be an object")
            continue
        scene_id = scene.get("id")
        if not isinstance(scene_id, str) or not scene_id.strip():
            err(f"{where}.id must be a non-empty string")
            scene_id = where
        elif scene_id in scene_ids:
            err(f"duplicate scene id {scene_id}")
        scene_ids.add(scene_id)
        for key in ("title", "purpose"):
            if not isinstance(scene.get(key), str) or not scene[key].strip():
                err(f"{scene_id}.{key} must be a non-empty string")
        scene_titles[scene_id] = scene.get("title") if isinstance(scene.get("title"), str) else ""
        start_ms, end_ms = scene.get("startMs"), scene.get("endMs")
        if not is_int(start_ms) or not is_int(end_ms) or end_ms <= start_ms or start_ms < 0:
            err(f"{scene_id}: startMs and endMs must be integers with endMs > startMs >= 0")
            start_ms = end_ms = None

        prev_scene = scenes[scene_index - 1] if scene_index > 0 and isinstance(scenes[scene_index - 1], dict) else None
        transition = scene.get("transitionIn")
        if scene_index == 0:
            if transition is not None:
                err(f"{scene_id}: first scene needs transitionIn null")
            if start_ms not in (None, 0):
                err(f"{scene_id}: first scene must start at 0")
        elif not isinstance(transition, dict):
            err(f"{scene_id}: later scenes need a transitionIn object")
        else:
            kind = transition.get("kind")
            if kind not in TRANSITIONS:
                err(f"{scene_id}: unknown transition kind {kind!r}")
            meaning = transition.get("meaning")
            if not isinstance(meaning, str) or not meaning.strip():
                err(f"{scene_id}: transitionIn.meaning must state the relation")
            carrier = transition.get("carrier")
            if carrier not in continuity_ids:
                err(f"{scene_id}: transitionIn.carrier {carrier!r} is not a continuity id")
            overlap = transition.get("ms")
            if not is_int(overlap) or overlap < 0:
                err(f"{scene_id}: transitionIn.ms must be a non-negative integer")
            else:
                if kind == "cut" and overlap != 0:
                    err(f"{scene_id}: a cut must use ms 0")
                if kind != "cut" and overlap == 0:
                    err(f"{scene_id}: a {kind} transition needs positive ms")
                if prev_scene and is_int(prev_scene.get("endMs")) and is_int(prev_scene.get("startMs")):
                    if start_ms is not None and start_ms != prev_scene["endMs"] - overlap:
                        err(f"{scene_id}: startMs must equal previous endMs minus transitionIn.ms")
                    if overlap >= prev_scene["endMs"] - prev_scene["startMs"]:
                        err(f"{scene_id}: transition overlap must be shorter than the previous scene")
                if start_ms is not None and end_ms is not None and overlap >= end_ms - start_ms:
                    err(f"{scene_id}: transition overlap must be shorter than this scene")

        enter = scene.get("enter")
        exit_state = scene.get("exit")
        for label, value in (("enter", enter), ("exit", exit_state)):
            if not isinstance(value, dict):
                err(f"{scene_id}.{label} must be an object of continuity states")
                continue
            for entity_id, state in value.items():
                if entity_id not in continuity_ids:
                    err(f"{scene_id}.{label} references unknown continuity id {entity_id!r}")
                if not isinstance(state, str) or not state.strip():
                    err(f"{scene_id}.{label}.{entity_id} must be a non-empty state string")
        reset = scene.get("reset", False)
        if not isinstance(reset, bool):
            err(f"{scene_id}.reset must be true or false")
            reset = False
        if prev_scene and isinstance(enter, dict) and isinstance(prev_scene.get("exit"), dict):
            kind = transition.get("kind") if isinstance(transition, dict) else None
            if prev_scene["exit"] != enter and not reset and kind != "cut":
                err(f"{scene_id}: enter state differs from previous exit without a cut or reset")

        lines = scene.get("lines")
        scene_list: list[dict] = []
        if not isinstance(lines, list) or not lines:
            err(f"{scene_id}: lines must contain at least one line")
            lines = []
        prior_end = None
        for line_index, line in enumerate(lines):
            line_where = f"{scene_id}.lines[{line_index}]"
            if not isinstance(line, dict):
                err(f"{line_where} must be an object")
                continue
            line_id = line.get("id")
            if not isinstance(line_id, str) or not line_id.strip():
                err(f"{line_where}.id must be a non-empty string")
                line_id = line_where
            elif line_id in line_map:
                err(f"duplicate line id {line_id}")
            text = line.get("text")
            if not isinstance(text, str) or not text.strip():
                err(f"{line_id}.text must be a non-empty string")
                text = ""
            kind = line.get("kind")
            if kind not in KINDS:
                err(f"{line_id}.kind must be one of {sorted(KINDS)}")
            line_claims = line.get("claims")
            if not isinstance(line_claims, list) or any(not isinstance(item, str) for item in line_claims):
                err(f"{line_id}.claims must be a list of claim IDs")
                line_claims = []
            for claim_id in line_claims:
                if claim_id not in claim_ids:
                    err(f"{line_id}: claim {claim_id!r} is not listed in plan.claims")
            if len(set(line_claims)) != len(line_claims):
                err(f"{line_id}.claims contains duplicates")
            if kind == "claim" and not line_claims:
                err(f"{line_id}: a claim line needs at least one claim ID")
            on_screen = line.get("onScreen")
            if not isinstance(on_screen, str):
                err(f"{line_id}.onScreen must be a string, possibly empty")
                on_screen = ""
            screen_claims = line.get("onScreenClaims", [])
            if not isinstance(screen_claims, list) or any(not isinstance(item, str) for item in screen_claims):
                err(f"{line_id}.onScreenClaims must be a list")
                screen_claims = []
            for claim_id in screen_claims:
                if claim_id not in claim_ids:
                    err(f"{line_id}: on-screen claim {claim_id!r} is not listed in plan.claims")
            for key in ("cue", "visual", "stateChange", "invariant"):
                if not isinstance(line.get(key), str) or not line[key].strip():
                    err(f"{line_id}.{key} must be a non-empty string")
            cue = line.get("cue")
            if isinstance(cue, str) and cue.strip() and normalize(cue).casefold() not in normalize(text).casefold():
                err(f"{line_id}: cue {cue!r} does not occur in the spoken line")
            anchor = line.get("anchor")
            if anchor not in continuity_ids:
                err(f"{line_id}: anchor {anchor!r} is not a continuity id")
            if (isinstance(enter, dict) and anchor in enter) or (isinstance(exit_state, dict) and anchor in exit_state):
                pass
            elif anchor in continuity_ids:
                err(f"{line_id}: anchor {anchor!r} must appear in the scene enter or exit state")
            line_start, line_end = line.get("startMs"), line.get("endMs")
            if not is_int(line_start) or not is_int(line_end) or line_end <= line_start or line_start < 0:
                err(f"{line_id}: startMs and endMs must be integers with endMs > startMs >= 0")
                line_start = line_end = None
            elif start_ms is not None and end_ms is not None:
                if line_start < start_ms or line_end > end_ms:
                    err(f"{line_id}: line window must stay inside scene {scene_id}")
                if prior_end is not None and line_start < prior_end:
                    err(f"{line_id}: lines overlap or are out of order in {scene_id}")
                prior_end = line_end
            line_narration = line.get("narration")
            if provider == "off":
                if line_narration is not None:
                    err(f"{line_id}: narration must be null when provider is 'off'")
            elif provider == "elevenlabs":
                if not isinstance(line_narration, dict):
                    err(f"{line_id}: narration object is missing")
                else:
                    audio_file = line_narration.get("audioFile")
                    audio_path = safe_path(base, audio_file)
                    if audio_path is None:
                        err(f"{line_id}: narration.audioFile must be a relative path inside the run folder")
                    elif not audio_path.is_file():
                        err(f"{line_id}: narration audio not found: {audio_file}")
                    measured = line_narration.get("measuredMs")
                    if not is_int(measured) or measured <= 0:
                        err(f"{line_id}: narration.measuredMs must be a positive integer")
                    elif line_start is not None and line_end is not None and line_start + measured > line_end:
                        err(f"{line_id}: measured speech does not fit inside its line window")
                    text_hash = line_narration.get("textSha256")
                    if not isinstance(text_hash, str) or not HEX64.fullmatch(text_hash):
                        err(f"{line_id}: narration.textSha256 must be a lowercase SHA-256 hex digest")
                    elif text_hash != sha256_text(text):
                        err(f"{line_id}: spoken text changed; narration is stale")
                    config = line_narration.get("voiceConfigHash")
                    if not isinstance(config, str) or not HEX64.fullmatch(config):
                        err(f"{line_id}: narration.voiceConfigHash must be a lowercase SHA-256 hex digest")
                    elif config != config_hash:
                        err(f"{line_id}: voice settings changed; narration is stale")
            entry = {
                "id": line_id,
                "text": text,
                "visual": line.get("visual") if isinstance(line.get("visual"), str) else "",
                "onScreen": on_screen,
                "claims": line_claims,
                "kind": kind,
                "startMs": line_start,
                "endMs": line_end,
                "anchor": anchor,
                "measuredMs": line_narration.get("measuredMs") if isinstance(line_narration, dict) else None,
            }
            if line_id not in line_map:
                line_map[line_id] = entry
            scene_list.append(entry)
            all_lines.append(entry)
        scene_lines[scene_id] = scene_list

    if scenes and isinstance(scenes[-1], dict) and is_int(scenes[-1].get("endMs")):
        total_ms = scenes[-1]["endMs"]
        if is_number(meta.get("targetSeconds")) and is_number(meta.get("toleranceSeconds")):
            target_ms = float(meta["targetSeconds"]) * 1000
            tolerance_ms = float(meta["toleranceSeconds"]) * 1000
            if abs(total_ms - target_ms) > tolerance_ms:
                err(f"runtime {total_ms} ms is outside target {target_ms:.0f} ms plus or minus {tolerance_ms:.0f} ms")
    else:
        total_ms = None

    ordered_lines = sorted(
        (line for line in all_lines if is_int(line.get("startMs")) and is_int(line.get("endMs"))),
        key=lambda line: (line["startMs"], line["endMs"]),
    )
    for previous, current_line in zip(ordered_lines, ordered_lines[1:]):
        if current_line["startMs"] < previous["endMs"]:
            err(f"{current_line['id']} overlaps {previous['id']} across scenes or lines")

    script_scenes, script_errors = parse_script(script_path)
    errors.extend(script_errors)
    if not script_errors:
        for scene_id in scene_ids:
            if scene_id not in script_scenes:
                err(f"script: missing scene heading {scene_id}")
        for scene_id in script_scenes:
            if scene_id not in scene_ids:
                err(f"script: extra scene {scene_id} is not in plan")
        for scene_id, script_scene in script_scenes.items():
            if scene_id in scene_titles and script_scene["title"] != scene_titles[scene_id]:
                err(f"script: title for scene {scene_id} differs from plan")
            plan_scene_ids = {line["id"] for line in scene_lines.get(scene_id, [])}
            seen_script_ids: set[str] = set()
            for row in script_scene["lines"]:
                row_id = row["id"]
                if row_id in seen_script_ids:
                    err(f"script:{row['line']}: duplicate line id {row_id}")
                seen_script_ids.add(row_id)
                plan_line = line_map.get(row_id)
                if plan_line is None:
                    err(f"script:{row['line']}: line {row_id} is not in plan")
                    continue
                if row_id not in plan_scene_ids:
                    err(f"script:{row['line']}: line {row_id} belongs to another scene")
                if row["text"] != plan_line["text"]:
                    err(f"script:{row['line']}: spoken text differs from plan for {row_id}")
                if row["visual"] != plan_line["visual"]:
                    err(f"script:{row['line']}: visual action differs from plan for {row_id}")
                if row["onScreen"] != plan_line["onScreen"]:
                    err(f"script:{row['line']}: on-screen text differs from plan for {row_id}")
                if sorted(row["claims"]) != sorted(plan_line["claims"]):
                    err(f"script:{row['line']}: claim tags differ from plan for {row_id}")
                if plan_line["kind"] == "claim":
                    if row["kinds"]:
                        err(f"script:{row['line']}: claim line {row_id} has a second kind tag")
                elif row["kinds"] != [plan_line["kind"]]:
                    err(f"script:{row['line']}: tags must include exactly {plan_line['kind']} for {row_id}")
            for row_id in plan_scene_ids - seen_script_ids:
                err(f"script: plan line {row_id} is missing from scene {scene_id}")

    if caption_json_path is not None and caption_json_path.is_file():
        try:
            cues = json.loads(caption_json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            err(f"captions.json: cannot read JSON: {exc}")
            cues = None
        if isinstance(cues, list):
            if not cues:
                err("captions.json: no cues")
            previous_end = None
            by_line: dict[str, list[dict]] = {}
            for index, cue in enumerate(cues):
                where = f"captions[{index}]"
                if not isinstance(cue, dict):
                    err(f"{where} must be an object")
                    continue
                line_id = cue.get("lineId")
                cue_text = cue.get("text")
                cue_start, cue_end = cue.get("startMs"), cue.get("endMs")
                if not isinstance(line_id, str) or line_id not in line_map:
                    err(f"{where}.lineId does not match a plan line")
                    continue
                if not isinstance(cue_text, str) or not cue_text.strip():
                    err(f"{where}.text must be non-empty")
                    continue
                if not is_int(cue_start) or not is_int(cue_end) or cue_end <= cue_start or cue_start < 0:
                    err(f"{where}: startMs and endMs must be integers with endMs > startMs >= 0")
                    continue
                line = line_map[line_id]
                if line["startMs"] is None or cue_start < line["startMs"] or cue_end > line["endMs"]:
                    err(f"{where}: cue lies outside line window {line_id}")
                if line["measuredMs"] is not None and is_int(line["measuredMs"]) and cue_end > line["startMs"] + line["measuredMs"]:
                    err(f"{where}: cue extends past measured speech for {line_id}")
                if previous_end is not None and cue_start < previous_end:
                    err(f"{where}: cues overlap or are out of order")
                previous_end = cue_end
                duration = cue_end - cue_start
                if duration < CUE_MIN_MS:
                    err(f"{where}: cue is shorter than {CUE_MIN_MS} ms")
                word_count = len(re.findall(r"\S+", cue_text))
                if word_count >= 3 and word_count * 60000 / duration > CUE_MAX_WPM:
                    err(f"{where}: reading rate exceeds {CUE_MAX_WPM} words per minute")
                by_line.setdefault(line_id, []).append(cue)
            for line_id, line in line_map.items():
                if line["startMs"] is None:
                    continue
                line_cues = by_line.get(line_id, [])
                if not line_cues:
                    err(f"captions.json: no cue for line {line_id}")
                    continue
                joined = normalize(" ".join(cue["text"] for cue in line_cues))
                if joined != normalize(line["text"]):
                    err(f"captions.json: cue text does not match line {line_id}")
            if srt_path is not None and srt_path.is_file():
                srt_cues, srt_errors = parse_srt(srt_path)
                errors.extend(srt_errors)
                if not srt_errors:
                    if len(srt_cues) != len(cues):
                        err(f"captions.srt: cue count {len(srt_cues)} differs from captions.json {len(cues)}")
                    else:
                        for index, (left, right) in enumerate(zip(cues, srt_cues)):
                            if not isinstance(left, dict):
                                continue
                            try:
                                same = (
                                    normalize(left.get("text", "")) == right["text"]
                                    and left.get("startMs") == right["startMs"]
                                    and left.get("endMs") == right["endMs"]
                                )
                            except AttributeError:
                                same = False
                            if not same:
                                err(f"captions.srt: cue {index + 1} differs from captions.json")
        elif cues is not None:
            err("captions.json: top level must be a list")

    return errors


def self_test() -> None:
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "narration").mkdir()
        (root / "narration" / "S01-L01.mp3").write_bytes(b"placeholder")
        script = """# Test lesson

## S01: One scene

| Line | Spoken line | Visual action | On-screen text | Tags |
|---|---|---|---|---|
| S01-L01 | Sixteen numbers sit in order. | Reveal the row. | 16 numbers | claim:C01 |
"""
        plan = {
            "version": 1,
            "meta": {
                "slug": "test",
                "title": "Test",
                "compositionId": "TestLesson",
                "effort": "medium",
                "fps": 30,
                "width": 1280,
                "height": 720,
                "targetSeconds": 10,
                "toleranceSeconds": 1,
                "planningWpm": 140,
            },
            "narration": {
                "provider": "elevenlabs",
                "envFile": "/tmp/example.env",
                "voiceId": "voice-id",
                "modelId": "eleven_v4",
                "outputFormat": "mp3_44100_128",
                "settings": {"stability": 0.55, "similarity_boost": 0.75},
            },
            "timing": {"mode": "locked", "lock": 1},
            "claims": ["C01"],
            "continuity": [
                {"id": "array", "label": "Sorted array", "symbols": ["n"], "visualToken": "anchor-array"}
            ],
            "captions": {"json": "captions.json", "srt": "captions.srt"},
            "scenes": [
                {
                    "id": "S01",
                    "title": "One scene",
                    "purpose": "The viewer sees a sorted row.",
                    "startMs": 0,
                    "endMs": 10000,
                    "enter": {"array": "closed"},
                    "exit": {"array": "revealed"},
                    "reset": False,
                    "transitionIn": None,
                    "lines": [
                        {
                            "id": "S01-L01",
                            "text": "Sixteen numbers sit in order.",
                            "kind": "claim",
                            "claims": ["C01"],
                            "onScreenClaims": ["C01"],
                            "onScreen": "16 numbers",
                            "cue": "Sixteen",
                            "visual": "Reveal the row.",
                            "anchor": "array",
                            "stateChange": "closed row becomes visible",
                            "invariant": "The numbers keep their order.",
                            "startMs": 500,
                            "endMs": 4000,
                            "narration": {
                                "audioFile": "narration/S01-L01.mp3",
                                "measuredMs": 2500,
                                "textSha256": "",
                                "voiceConfigHash": "",
                            },
                        }
                    ],
                }
            ],
        }
        plan["scenes"][0]["lines"][0]["narration"]["textSha256"] = sha256_text("Sixteen numbers sit in order.")
        plan["scenes"][0]["lines"][0]["narration"]["voiceConfigHash"] = voice_config_hash(plan["narration"])
        cues = [{"lineId": "S01-L01", "text": "Sixteen numbers sit in order.", "startMs": 500, "endMs": 3000}]
        srt = "1\n00:00:00,500 --> 00:00:03,000\nSixteen numbers sit in order.\n"

        def write(candidate: dict, candidate_script: str = script, candidate_cues=cues) -> Path:
            (root / "plan.json").write_text(json.dumps(candidate, indent=2), encoding="utf-8")
            (root / "script.md").write_text(candidate_script, encoding="utf-8")
            (root / "captions.json").write_text(json.dumps(candidate_cues, indent=2), encoding="utf-8")
            (root / "captions.srt").write_text(srt, encoding="utf-8")
            return root / "plan.json"

        assert validate(write(plan)) == [], validate(write(plan))

        bad = copy.deepcopy(plan)
        bad["meta"]["effort"] = "ultra"
        assert any("meta.effort" in item for item in validate(write(bad)))

        bad = copy.deepcopy(plan)
        bad["scenes"][0]["lines"][0]["narration"]["textSha256"] = "0" * 64
        assert any("stale" in item for item in validate(write(bad)))

        bad = copy.deepcopy(plan)
        bad["scenes"][0]["lines"][0]["narration"]["measuredMs"] = 5000
        assert any("does not fit" in item for item in validate(write(bad)))

        bad = copy.deepcopy(plan)
        bad["captions"] = {"json": "captions.json", "srt": "captions.srt"}
        bad_cues = [{"lineId": "S01-L01", "text": "Sixteen numbers sit in order.", "startMs": 500, "endMs": 1000}]
        assert any("shorter" in item for item in validate(write(bad, candidate_cues=bad_cues)))

        bad = copy.deepcopy(plan)
        bad["scenes"][0]["lines"][0]["endMs"] = 10001
        assert any("inside scene" in item for item in validate(write(bad)))

        bad_script = script.replace("Sixteen numbers sit in order.", "Sixteen numbers sit out of order.")
        bad = copy.deepcopy(plan)
        bad["scenes"][0]["lines"][0]["narration"]["textSha256"] = sha256_text("Sixteen numbers sit out of order.")
        assert any("spoken text differs" in item for item in validate(write(bad, candidate_script=bad_script)))

        off = copy.deepcopy(plan)
        off["narration"] = {
            "provider": "off", "envFile": None, "voiceId": None, "modelId": None,
            "outputFormat": None, "settings": {},
        }
        off["timing"] = {"mode": "estimated", "lock": 0}
        off["captions"] = None
        off["scenes"][0]["lines"][0]["narration"] = None
        assert validate(write(off)) == [], validate(write(off))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", nargs="?", help="Path to plan.json")
    parser.add_argument("--script", help="Path to script.md (default: script.md beside plan.json)")
    parser.add_argument("--self-test", action="store_true", help="Run built-in fixture checks")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if not args.plan:
        parser.error("plan is required unless --self-test is used")
    plan_path = Path(args.plan)
    script_path = Path(args.script) if args.script else None
    errors = validate(plan_path, script_path)
    if errors:
        for item in errors:
            print(f"FAIL: {item}", file=sys.stderr)
        print(f"{len(errors)} failure(s)", file=sys.stderr)
        return 1
    print("PASS: plan, script, timing, continuity, narration metadata, and captions agree")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
