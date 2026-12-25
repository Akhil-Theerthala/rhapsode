#!/usr/bin/env python3
"""Check a Mimesis plan, script, timeline, narration, and captions.

Usage:
  python3 check_plan.py plan.json --stage plan|lock|deliver
  python3 check_plan.py plan.json --stage plan --write-timeline timeline.json
  python3 check_plan.py plan.json --stage deliver --extract-prose script-prose.md
  python3 check_plan.py --self-test

Uses only the standard library. Judges structure, timing, continuity,
provenance tags, prose limits, hashes, and caption agreement. It does not judge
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
ROLES = {"hook", "claim", "definition", "example", "contrast", "step", "check", "recap"}
TRANSITIONS = {"cut", "camera", "match", "morph", "push", "dissolve", "wipe"}
EVIDENCE_PREFIXES = {"claim": "claims", "ledger": "ledger", "source": "sources"}
NARRATION_KEYS = {
    "provider", "envFile", "voiceId", "modelId", "outputFormat",
    "settings", "normalization", "pronunciationDictionary",
}
TOP_LEVEL_KEYS = {
    "version", "meta", "narration", "timing", "claims", "ledger", "sources",
    "insights", "promises", "continuity", "chapters", "captions", "scenes",
}
META_KEYS = {"slug", "title", "compositionId", "effort", "fps", "width", "height", "planningWpm"}
INSIGHT_KEYS = {"id", "text", "status", "reason"}
PROMISE_KEYS = {"id", "text", "spokenBy", "deliveredBy"}
CONTINUITY_KEYS = {"id", "label", "symbols", "visualToken"}
CHAPTER_KEYS = {"id", "title", "question", "mainIdea", "insightIds", "checkLineIds"}
CAPTIONS_KEYS = {"json", "srt"}
SCENE_KEYS = {"id", "title", "purpose", "chapter", "enter", "exit", "reset", "tailMs", "transitionIn", "lines"}
TRANSITION_KEYS = {"kind", "meaning", "carrier", "ms", "audioOverlapMs"}
LINE_KEYS = {
    "id", "text", "ttsText", "kind", "evidence", "onScreen", "onScreenEvidence",
    "cue", "cueOccurrence", "visual", "anchors", "stateChange", "invariant",
    "role", "leadInMs", "holdAfterMs", "framing", "narration",
}
NARRATION_RECORD_KEYS = {
    "audioFile", "alignmentFile", "measuredMs", "cueMs",
    "textSha256", "voiceConfigHash", "audioSha256",
}
CHECK_MIN_HOLD_MS = 3000
CAPTION_MIN_MS = 700
CAPTION_MAX_TAIL_MS = 500
CAPTION_MAX_WPM = 180
CAPTION_MAX_LINE_CHARS = 42
CAPTION_MAX_LINES = 2
MAX_SPOKEN_SENTENCE_WORDS = 25
HEX64 = re.compile(r"^[0-9a-f]{64}$")
SCENE_HEADING = re.compile(r"^##\s+([A-Za-z0-9_-]+)\s*:\s*(.+?)\s*$")
SRT_TIME = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})")
def is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def word_tokens(text: str) -> list[str]:
    return re.findall(r"\w+(?:['’-]\w+)*", text, re.UNICODE)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def voice_config_hash(narration: dict) -> str:
    payload = {
        key: narration.get(key)
        for key in (
            "provider", "voiceId", "modelId", "outputFormat", "settings",
            "normalization", "pronunciationDictionary",
        )
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256_text(raw)


def cue_occurrences(text: str, cue: str) -> list[int]:
    """Return 1-based indexes of each cue occurrence in the spoken words."""
    words = [token.casefold() for token in word_tokens(text)]
    cue_words = [token.casefold() for token in word_tokens(cue)]
    if not words or not cue_words or len(cue_words) > len(words):
        return []
    found = []
    width = len(cue_words)
    for index in range(len(words) - width + 1):
        if words[index:index + width] == cue_words:
            found.append(index + width)
    return found


def estimate_cue_ms(text: str, cue: str, occurrence: int, speech_ms: int) -> int:
    occurrences = cue_occurrences(text, cue)
    total = len(word_tokens(text))
    if not occurrences or not total:
        return 0
    chosen = occurrences[min(max(occurrence, 1), len(occurrences)) - 1]
    return round(speech_ms * chosen / total)


def cue_ms_from_alignment(alignment: dict, cue: str, occurrence: int) -> int:
    if not isinstance(alignment, dict):
        raise ValueError("alignment must be an object")
    characters = alignment.get("characters")
    starts = alignment.get("character_start_times_seconds")
    ends = alignment.get("character_end_times_seconds")
    if not all(isinstance(item, list) for item in (characters, starts, ends)):
        raise ValueError("alignment arrays are missing")
    if not characters or not (len(characters) == len(starts) == len(ends)):
        raise ValueError("alignment arrays have unequal or empty lengths")
    aligned = "".join(str(item) for item in characters)
    spans = [
        (match.group(0), match.start(), match.end())
        for match in re.finditer(r"\w+(?:['’-]\w+)*", aligned, re.UNICODE)
    ]
    words = [item[0].casefold() for item in spans]
    cue_words = [token.casefold() for token in word_tokens(cue)]
    if not cue_words or len(cue_words) > len(words):
        raise ValueError(f"cue {cue!r} is missing from the alignment")
    endings = []
    width = len(cue_words)
    for index in range(len(words) - width + 1):
        if words[index:index + width] == cue_words:
            endings.append(spans[index + width - 1][2])
    if not endings:
        raise ValueError(f"cue {cue!r} is missing from the alignment")
    if occurrence < 1 or occurrence > len(endings):
        raise ValueError(f"cueOccurrence {occurrence} exceeds {len(endings)} occurrences of {cue!r}")
    char_end = endings[occurrence - 1]
    if char_end > len(ends):
        raise ValueError("cue alignment index exceeds the timestamp array")
    value = ends[char_end - 1]
    if not isinstance(value, (int, float)) or value < 0:
        raise ValueError("cue alignment time is invalid")
    return round(value * 1000)


def split_table_row(line: str) -> list[str]:
    raw = line.strip()
    if not raw.startswith("|"):
        return []
    body = raw[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    cells: list[str] = []
    buffer: list[str] = []
    index = 0
    while index < len(body):
        if body[index] == "\\" and index + 1 < len(body) and body[index + 1] == "|":
            buffer.append("|")
            index += 2
        elif body[index] == "|":
            cells.append("".join(buffer).strip())
            buffer = []
            index += 1
        else:
            buffer.append(body[index])
            index += 1
    cells.append("".join(buffer).strip())
    return cells


def cell(value: str) -> str:
    value = value.strip()
    return "" if value == "-" else value


def safe_relative(base: Path, raw) -> Path | None:
    if not isinstance(raw, str) or not raw or Path(raw).is_absolute():
        return None
    candidate = (base / raw).resolve()
    try:
        candidate.relative_to(base.resolve())
    except ValueError:
        return None
    return candidate


def path_is_inside(path: Path, directory: Path) -> bool:
    try:
        path.resolve().relative_to(directory.resolve())
        return True
    except ValueError:
        return False


def parse_script(path: Path) -> tuple[list[str], dict[str, dict], list[str]]:
    errors: list[str] = []
    order: list[str] = []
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
            order.append(current)
            scenes[current] = {"title": heading.group(2), "lines": []}
            continue
        if not line.lstrip().startswith("|"):
            continue
        cells = split_table_row(line)
        if cells == ["Line", "Spoken line", "Visual action", "On-screen text", "Tags"]:
            continue
        if cells and all(re.fullmatch(r":?-+:?", item) for item in cells):
            continue
        if len(cells) != 5:
            errors.append(f"script:{number}: screenplay row needs 5 columns")
            continue
        if current is None:
            errors.append(f"script:{number}: screenplay row appears before a scene heading")
            continue
        line_id, spoken, visual, on_screen, tag_text = cells
        evidence: list[str] = []
        kinds: list[str] = []
        tags = [] if tag_text in ("", "-") else [tag.strip() for tag in tag_text.split(",")]
        for tag in tags:
            prefix, separator, value = tag.partition(":")
            if separator and prefix in EVIDENCE_PREFIXES and value.strip():
                evidence.append(f"{prefix}:{value.strip()}")
            elif tag in KINDS - {"claim"}:
                kinds.append(tag)
            else:
                errors.append(f"script:{number}: unknown tag {tag!r}")
        scenes[current]["lines"].append({
            "id": line_id,
            "text": cell(spoken),
            "visual": cell(visual),
            "onScreen": cell(on_screen),
            "evidence": evidence,
            "kinds": kinds,
            "line": number,
        })
    if in_fence:
        errors.append("script: unclosed code fence")
    if not scenes:
        errors.append("script: no scene headings found")
    return order, scenes, errors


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


def spoken_prose_errors(text: str, where: str) -> list[str]:
    errors: list[str] = []
    plain = re.sub(r"`([^`]*)`", r"\1", text)
    if "<break" in plain.lower() or "<speak" in plain.lower():
        errors.append(f"{where}: raw SSML belongs in neither text nor ttsText")
    if ";" in plain:
        errors.append(f"{where}: replace the semicolon with a period or comma")
    if "\u2014" in plain or " \u2013 " in plain:
        errors.append(f"{where}: replace the em or en dash with a period or comma")
    for sentence in re.split(r"(?<=[.!?])\s+", plain.strip()):
        count = len(word_tokens(sentence))
        if count > MAX_SPOKEN_SENTENCE_WORDS:
            preview = sentence[:70]
            errors.append(
                f"{where}: sentence has {count} words, max {MAX_SPOKEN_SENTENCE_WORDS}: {preview}"
            )
    return errors


def extract_prose(plan: dict) -> str:
    lines = ["# Spoken prose check", ""]
    scenes = plan.get("scenes") if isinstance(plan, dict) else []
    if not isinstance(scenes, list):
        return "\n".join(lines)
    for scene in scenes:
        if not isinstance(scene, dict) or not isinstance(scene.get("lines"), list):
            continue
        for line in scene["lines"]:
            if not isinstance(line, dict) or not isinstance(line.get("text"), str):
                continue
            kind = line.get("kind")
            text = line["text"].strip()
            if kind in ("claim", "boundary"):
                lines.extend([":::script", text, ":::", ""])
            else:
                lines.extend([text, ""])
    return "\n".join(lines)


def extract_script_prose(script_path: Path) -> tuple[str, list[str]]:
    order, scenes, errors = parse_script(script_path)
    lines = ["# Spoken prose check", ""]
    for scene_id in order:
        for row in scenes.get(scene_id, {}).get("lines", []):
            kind = row["kinds"][0] if row["kinds"] else "claim"
            where = f"script:{row['line']} {row['id']}"
            errors.extend(spoken_prose_errors(row["text"], where))
            if kind in ("claim", "boundary"):
                lines.extend([":::script", row["text"].strip(), ":::", ""])
            else:
                lines.extend([row["text"].strip(), ""])
    return "\n".join(lines), errors


def wrap_caption(text: str) -> list[str] | None:
    lines: list[str] = []
    current = ""
    for word in text.split():
        if len(word) > CAPTION_MAX_LINE_CHARS:
            return None
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= CAPTION_MAX_LINE_CHARS:
            current += " " + word
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines if len(lines) <= CAPTION_MAX_LINES else None


def split_caption_chunks(text: str) -> list[list[str]]:
    words = text.split()
    if not words:
        return []
    count_words = len(words)
    valid = [[False] * (count_words + 1) for _ in range(count_words + 1)]
    for start in range(count_words):
        if wrap_caption(words[start]) is None:
            raise ValueError(f"caption word exceeds {CAPTION_MAX_LINE_CHARS} characters: {words[start]}")
        for end in range(start + 1, count_words + 1):
            if wrap_caption(" ".join(words[start:end])) is not None:
                valid[start][end] = True
            else:
                break
    infinity = 10 ** 9
    min_chunks = [infinity] * (count_words + 1)
    min_chunks[0] = 0
    for start in range(count_words):
        if min_chunks[start] >= infinity:
            continue
        for end in range(start + 1, count_words + 1):
            if valid[start][end] and min_chunks[start] + 1 < min_chunks[end]:
                min_chunks[end] = min_chunks[start] + 1
    chunk_count = min_chunks[count_words]
    target = count_words / chunk_count
    cost = [[float("inf")] * (count_words + 1) for _ in range(chunk_count + 1)]
    back = [[None] * (count_words + 1) for _ in range(chunk_count + 1)]
    cost[0][0] = 0.0
    for bucket in range(1, chunk_count + 1):
        for end in range(1, count_words + 1):
            for start in range(bucket - 1, end):
                if cost[bucket - 1][start] < float("inf") and valid[start][end]:
                    candidate = cost[bucket - 1][start] + (end - start - target) ** 2
                    if candidate < cost[bucket][end]:
                        cost[bucket][end] = candidate
                        back[bucket][end] = start
    chunks: list[list[str]] = []
    end = count_words
    for bucket in range(chunk_count, 0, -1):
        start = back[bucket][end]
        chunks.append(words[start:end])
        end = start
    return list(reversed(chunks))


def caption_durations(chunks: list[list[str]], speech_ms: int, available_ms: int) -> list[int]:
    if not chunks:
        return []
    words = [max(1, len(chunk)) for chunk in chunks]
    total_words = sum(words) or 1
    raw = [speech_ms * count / total_words for count in words]
    minimums = [max(CAPTION_MIN_MS, math.ceil(count * 60000 / CAPTION_MAX_WPM)) for count in words]
    desired = [max(minimums[i], round(raw[i])) for i in range(len(chunks))]
    available = max(1, available_ms)
    if sum(desired) > available:
        if sum(minimums) <= available:
            extras = [max(0, desired[i] - minimums[i]) for i in range(len(chunks))]
            extra_total = sum(extras)
            budget = available - sum(minimums)
            if extra_total > 0:
                durations = [minimums[i] + math.floor(budget * extras[i] / extra_total) for i in range(len(chunks))]
                leftover = available - sum(durations)
                order = sorted(range(len(chunks)), key=lambda i: extras[i], reverse=True)
                for index in range(leftover):
                    durations[order[index % len(order)]] += 1
            else:
                durations = minimums.copy()
        else:
            minimum_total = sum(minimums) or 1
            durations = [max(1, math.floor(available * minimums[i] / minimum_total)) for i in range(len(chunks))]
    else:
        durations = desired
    total = sum(durations)
    if total < speech_ms and total < available:
        durations[-1] += min(speech_ms - total, available - total)
    overflow = sum(durations) - available
    for index in range(len(durations) - 1, -1, -1):
        if overflow <= 0:
            break
        take = min(overflow, max(0, durations[index] - 1))
        durations[index] -= take
        overflow -= take
    return durations


def make_captions(plan: dict, timeline: dict) -> list[dict]:
    flat_lines = [line for scene in timeline["scenes"] for line in scene["lines"]]
    midpoints = sorted(
        item["midpointMs"] for item in timeline["transitions"] if item["kind"] != "cut"
    )
    cues: list[dict] = []
    for index, line in enumerate(flat_lines):
        speech_start = line["speechStartMs"]
        speech_end = line["speechEndMs"]
        speech_ms = speech_end - speech_start
        window_end = min(speech_end + CAPTION_MAX_TAIL_MS, timeline["durationMs"])
        if index + 1 < len(flat_lines):
            window_end = min(window_end, flat_lines[index + 1]["speechStartMs"])
        for midpoint in midpoints:
            if midpoint > speech_start:
                window_end = min(window_end, midpoint)
        available_ms = max(speech_ms, window_end - speech_start)
        chunks = split_caption_chunks(line["text"])
        durations = caption_durations(chunks, speech_ms, available_ms)
        cursor = speech_start
        for chunk, duration in zip(chunks, durations):
            wrapped = wrap_caption(" ".join(chunk)) or [" ".join(chunk)]
            cues.append({
                "lineId": line["id"],
                "text": "\n".join(wrapped),
                "startMs": cursor,
                "endMs": cursor + duration,
            })
            cursor += duration
    return cues


def format_srt_time(ms: int) -> str:
    hours, remainder = divmod(max(0, ms), 3600000)
    minutes, remainder = divmod(remainder, 60000)
    seconds, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def render_srt(cues: list[dict]) -> str:
    blocks = []
    for index, cue in enumerate(cues, 1):
        blocks.append(
            f"{index}\n{format_srt_time(cue['startMs'])} --> {format_srt_time(cue['endMs'])}\n{cue['text']}\n"
        )
    return "\n".join(blocks)


def build_timeline(plan, meta, scene_records, transitions):
    fps = meta.get("fps") if isinstance(meta, dict) and is_int(meta.get("fps")) and meta.get("fps") > 0 else 30

    def frame(ms: int) -> int:
        return round(ms * fps / 1000)

    total_ms = scene_records[-1]["endMs"] if scene_records else 0
    duration_frames = frame(total_ms)
    last_frame = max(0, duration_frames - 1)
    samples = {0, last_frame}
    scenes_out = []
    for scene in scene_records:
        scene_copy = {key: scene[key] for key in ("id", "title", "chapter", "purpose", "startMs", "endMs")}
        scene_copy["startFrame"] = frame(scene["startMs"])
        scene_copy["endFrame"] = frame(scene["endMs"])
        scene_copy["lines"] = []
        for line in scene["lines"]:
            line_copy = {
                key: line[key]
                for key in (
                    "id", "text", "ttsText", "kind", "role", "anchors", "startMs", "endMs",
                    "speechStartMs", "speechEndMs", "cueLandMs", "leadInMs", "holdAfterMs",
                )
            }
            line_copy.update({
                "startFrame": frame(line["startMs"]),
                "endFrame": frame(line["endMs"]),
                "speechStartFrame": frame(line["speechStartMs"]),
                "speechEndFrame": frame(line["speechEndMs"]),
                "cueFrame": frame(line["cueLandMs"]),
            })
            scene_copy["lines"].append(line_copy)
        scenes_out.append(scene_copy)
        samples.add(frame(scene["startMs"]))
    transitions_out = []
    for transition in transitions:
        midpoint_ms = transition["previousEndMs"] - transition["ms"] // 2
        bridge_ms = transition["audioOverlapMs"]
        bridge_start_ms = midpoint_ms - bridge_ms // 2
        bridge_end_ms = bridge_start_ms + bridge_ms
        transitions_out.append({
            "sceneId": transition["sceneId"],
            "kind": transition["kind"],
            "carrier": transition["carrier"],
            "ms": transition["ms"],
            "audioOverlapMs": bridge_ms,
            "startMs": transition["previousEndMs"] - transition["ms"],
            "endMs": transition["previousEndMs"],
            "midpointMs": midpoint_ms,
            "midpointFrame": frame(midpoint_ms),
            "audioBridgeStartMs": bridge_start_ms,
            "audioBridgeEndMs": bridge_end_ms,
        })
        samples.add(frame(midpoint_ms))
    samples = {min(max(0, value), last_frame) for value in samples}
    meta_out = {
        key: meta.get(key)
        for key in ("slug", "title", "compositionId", "effort", "fps", "width", "height", "planningWpm")
    }
    return {
        "version": 2,
        "meta": meta_out,
        "durationMs": total_ms,
        "durationFrames": duration_frames,
        "scenes": scenes_out,
        "transitions": transitions_out,
        "sampleFrames": sorted(samples),
    }


def validate(plan_path: Path, script_path: Path | None = None, stage: str = "deliver"):
    errors: list[str] = []

    def err(message: str) -> None:
        errors.append(message)

    def check_keys(obj, allowed: set[str], where: str) -> None:
        if isinstance(obj, dict):
            for key in obj:
                if key not in allowed:
                    err(f"{where}.{key} is not an allowed field")

    plan_path = plan_path.resolve()
    base = plan_path.parent
    if script_path is None:
        script_path = base / "script.md"
    try:
        raw_plan = plan_path.read_text(encoding="utf-8")
        plan = json.loads(raw_plan)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"plan: cannot read JSON: {exc}"], None
    if not isinstance(plan, dict):
        return ["plan: top level must be an object"], None
    for key in plan:
        if key not in TOP_LEVEL_KEYS:
            err(f"plan.{key} is not an allowed top-level field")
    if script_path is None or not script_path.is_file():
        err(f"script: file not found: {script_path}")

    if plan.get("version") != 2:
        err("plan.version must be 2")
    meta = plan.get("meta")
    if not isinstance(meta, dict):
        err("plan.meta must be an object")
        meta = {}
    check_keys(meta, META_KEYS, "meta")
    for key in ("slug", "title", "compositionId"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            err(f"meta.{key} must be a non-empty string")
    if not isinstance(meta.get("effort"), str) or meta["effort"] not in EFFORTS:
        err("meta.effort must be 'low', 'medium', or 'high'")
    for key in ("fps", "width", "height", "planningWpm"):
        if not is_int(meta.get(key)) or meta[key] <= 0:
            err(f"meta.{key} must be a positive integer")
    planning_wpm = meta["planningWpm"] if is_int(meta.get("planningWpm")) and meta["planningWpm"] > 0 else 140

    if re.search(r"ELEVENLABS_API_KEY\s*=", raw_plan) or '"apiKey"' in raw_plan:
        err("plan: secret-like API key content is not allowed")

    narration = plan.get("narration")
    if not isinstance(narration, dict):
        err("narration must be an object")
        narration = {}
    for key in narration:
        if key not in NARRATION_KEYS:
            err(f"narration.{key} is not an allowed field")
    provider = narration.get("provider")
    if provider not in ("off", "elevenlabs"):
        err("narration.provider must be 'off' or 'elevenlabs'")
    if provider == "off":
        for key in ("envFile", "voiceId", "modelId", "outputFormat", "normalization", "pronunciationDictionary"):
            if narration.get(key) is not None:
                err(f"narration.{key} must be null when provider is 'off'")
        if not isinstance(narration.get("settings"), dict) or narration["settings"]:
            err("narration.settings must be an empty object when provider is 'off'")
    elif provider == "elevenlabs":
        env_raw = narration.get("envFile")
        if not isinstance(env_raw, str) or not Path(env_raw).is_absolute():
            err("narration.envFile must be an absolute path to the user-named .env file")
        else:
            env_path = Path(env_raw).resolve()
            if path_is_inside(env_path, base) or path_is_inside(env_path, base / "video" / "public"):
                err("narration.envFile must stay outside the run folder and Remotion public folder")
        for key in ("modelId", "outputFormat"):
            if not isinstance(narration.get(key), str) or not narration[key].strip():
                err(f"narration.{key} must be a non-empty string")
        if narration.get("normalization") not in ("auto", "on", "off"):
            err("narration.normalization must be 'auto', 'on', or 'off'")
        dictionary = narration.get("pronunciationDictionary")
        if dictionary is not None:
            if (
                not isinstance(dictionary, dict)
                or not isinstance(dictionary.get("id"), str)
                or not dictionary["id"].strip()
                or not isinstance(dictionary.get("versionId"), str)
                or not dictionary["versionId"].strip()
            ):
                err("narration.pronunciationDictionary needs id and versionId strings, or null")
        if not isinstance(narration.get("settings"), dict):
            err("narration.settings must be an object")
        voice_id = narration.get("voiceId")
        if voice_id is not None and (not isinstance(voice_id, str) or not voice_id.strip()):
            err("narration.voiceId must be null or a non-empty string")
        if stage in ("lock", "deliver") and (not isinstance(voice_id, str) or not voice_id.strip()):
            err("narration.voiceId is required in lock and deliver stages")
        config_hash = voice_config_hash(narration)
    else:
        config_hash = None

    timing = plan.get("timing")
    if not isinstance(timing, dict):
        err("timing must be an object")
        timing = {}
    for key in timing:
        if key != "mode":
            err(f"timing.{key} is not an allowed field")
    mode = timing.get("mode")
    if mode not in ("estimated", "locked"):
        err("timing.mode must be 'estimated' or 'locked'")
    if provider == "off" and mode != "estimated":
        err("silent plans need timing.mode 'estimated'")
    if provider == "elevenlabs" and stage in ("lock", "deliver") and mode != "locked":
        err("lock and deliver stages need timing.mode 'locked'")

    registries: dict[str, set[str]] = {}
    for name in ("claims", "ledger", "sources"):
        values = plan.get(name, [] if name != "claims" else None)
        if not isinstance(values, list) or any(not isinstance(item, str) or not item.strip() for item in values):
            err(f"{name} must be a list of non-empty strings")
            values = []
        if len(set(values)) != len(values):
            err(f"{name} contains duplicate IDs")
        registries[name] = set(values)

    def check_evidence_list(values, where: str) -> list[str]:
        if not isinstance(values, list):
            err(f"{where} must be a list of evidence tags")
            return []
        cleaned = []
        for token in values:
            if not isinstance(token, str) or ":" not in token:
                err(f"{where}: evidence tag {token!r} needs a prefix and ID")
                continue
            prefix, value = token.split(":", 1)
            if prefix not in EVIDENCE_PREFIXES or not value.strip():
                err(f"{where}: evidence tag {token!r} must use claim:, ledger:, or source:")
                continue
            if value not in registries[EVIDENCE_PREFIXES[prefix]]:
                err(f"{where}: {token!r} is not listed in {EVIDENCE_PREFIXES[prefix]}")
            cleaned.append(token)
        if len(set(cleaned)) != len(cleaned):
            err(f"{where}: duplicate evidence tags")
        return cleaned

    insights = plan.get("insights")
    insight_status: dict[str, str] = {}
    if not isinstance(insights, list) or not insights:
        err("insights must contain at least one core insight")
        insights = []
    for index, insight in enumerate(insights):
        if not isinstance(insight, dict):
            err(f"insights[{index}] must be an object")
            continue
        check_keys(insight, INSIGHT_KEYS, f"insights[{index}]")
        insight_id = insight.get("id")
        if not isinstance(insight_id, str) or not insight_id.strip():
            err(f"insights[{index}].id must be a non-empty string")
            continue
        if insight_id in insight_status:
            err(f"duplicate insight id {insight_id}")
            continue
        if not isinstance(insight.get("text"), str) or not insight["text"].strip():
            err(f"insight {insight_id}.text must be a non-empty string")
        status = insight.get("status")
        if status not in ("core", "deferred"):
            err(f"insight {insight_id}.status must be 'core' or 'deferred'")
            status = None
        if status == "deferred":
            reason = insight.get("reason")
            if not isinstance(reason, str) or not reason.strip():
                err(f"deferred insight {insight_id} needs a non-empty reason")
        insight_status[insight_id] = status
    if "core" not in insight_status.values():
        err("insights needs at least one insight with status 'core'")

    promises = plan.get("promises", [])
    if not isinstance(promises, list):
        err("promises must be a list")
        promises = []

    continuity = plan.get("continuity")
    continuity_ids: set[str] = set()
    if not isinstance(continuity, list) or not continuity:
        err("continuity must contain at least one entity")
        continuity = []
    for index, entity in enumerate(continuity):
        if not isinstance(entity, dict):
            err(f"continuity[{index}] must be an object")
            continue
        check_keys(entity, CONTINUITY_KEYS, f"continuity[{index}]")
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

    chapters = plan.get("chapters")
    chapter_ids: set[str] = set()
    chapter_checks: dict[str, list[str]] = {}
    mapped_insights: set[str] = set()
    if not isinstance(chapters, list) or not chapters:
        err("chapters must contain at least one chapter")
        chapters = []
    for index, chapter in enumerate(chapters):
        if not isinstance(chapter, dict):
            err(f"chapters[{index}] must be an object")
            continue
        check_keys(chapter, CHAPTER_KEYS, f"chapters[{index}]")
        chapter_id = chapter.get("id")
        if not isinstance(chapter_id, str) or not chapter_id.strip():
            err(f"chapters[{index}].id must be a non-empty string")
            continue
        if chapter_id in chapter_ids:
            err(f"duplicate chapter id {chapter_id}")
        chapter_ids.add(chapter_id)
        for key in ("title", "question", "mainIdea"):
            if not isinstance(chapter.get(key), str) or not chapter[key].strip():
                err(f"chapter {chapter_id}.{key} must be a non-empty string")
        checks = chapter.get("checkLineIds")
        if not isinstance(checks, list) or not checks or any(not isinstance(item, str) for item in checks):
            err(f"chapter {chapter_id}.checkLineIds must be a non-empty list of line IDs")
            checks = []
        chapter_checks[chapter_id] = checks
        insight_ids = chapter.get("insightIds")
        if not isinstance(insight_ids, list) or not insight_ids or any(not isinstance(item, str) for item in insight_ids):
            err(f"chapter {chapter_id}.insightIds must be a non-empty list of insight IDs")
            insight_ids = []
        if len(set(insight_ids)) != len(insight_ids):
            err(f"chapter {chapter_id}.insightIds contains duplicates")
        for insight_id in insight_ids:
            if insight_id not in insight_status:
                err(f"chapter {chapter_id}: insight {insight_id!r} is not listed in plan.insights")
            elif insight_status[insight_id] != "core":
                err(f"chapter {chapter_id}: insight {insight_id!r} is deferred and cannot be mapped to a chapter")
            else:
                mapped_insights.add(insight_id)
    for insight_id, status in insight_status.items():
        if status == "core" and insight_id not in mapped_insights:
            err(f"core insight {insight_id} is not mapped to any chapter")

    captions_cfg = plan.get("captions")
    caption_json_path: Path | None = None
    srt_path: Path | None = None
    if captions_cfg is not None:
        if not isinstance(captions_cfg, dict):
            err("captions must be null or an object")
            captions_cfg = {}
        check_keys(captions_cfg, CAPTIONS_KEYS, "captions")
        caption_json_path = safe_relative(base, captions_cfg.get("json"))
        if caption_json_path is None:
            err("captions.json must be a relative path inside the run folder")
        elif not caption_json_path.is_file():
            err(f"captions.json not found: {captions_cfg.get('json')}")
        srt_path = safe_relative(base, captions_cfg.get("srt"))
        if srt_path is None:
            err("captions.srt must be a relative path inside the run folder")
        elif not srt_path.is_file():
            err(f"captions.srt not found: {captions_cfg.get('srt')}")
    if stage == "deliver" and captions_cfg is None:
        err("delivery needs captions.json and captions.srt")
    if stage == "lock" and captions_cfg is None:
        err("lock stage needs captions.json and captions.srt")

    scenes = plan.get("scenes")
    line_map: dict[str, dict] = {}
    scene_line_ids: dict[str, list[str]] = {}
    scene_records: list[dict] = []
    transitions: list[dict] = []
    speech_records: list[tuple[int, int, str]] = []
    audio_paths: set[Path] = set()
    if not isinstance(scenes, list) or not scenes:
        err("scenes must contain at least one scene")
        scenes = []

    prev_end = None
    prev_duration = None
    prev_exit = None
    prev_id = None
    scene_ids: set[str] = set()
    for index, scene in enumerate(scenes):
        where = f"scenes[{index}]"
        if not isinstance(scene, dict):
            err(f"{where} must be an object")
            continue
        check_keys(scene, SCENE_KEYS, where)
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
        chapter_id = scene.get("chapter")
        if not isinstance(chapter_id, str) or chapter_id not in chapter_ids:
            err(f"{scene_id}.chapter must name a registered chapter")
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
        if not isinstance(enter, dict):
            enter = None
        if not isinstance(exit_state, dict):
            exit_state = None
        reset = scene.get("reset", False)
        if not isinstance(reset, bool):
            err(f"{scene_id}.reset must be true or false")
            reset = False
        tail_ms = scene.get("tailMs", 0)
        if not is_int(tail_ms) or tail_ms < 0:
            err(f"{scene_id}.tailMs must be a non-negative integer")
            tail_ms = 0

        transition = scene.get("transitionIn")
        transition_kind = carrier = None
        overlap = 0
        audio_overlap = 0
        if index == 0:
            if transition is not None:
                err(f"{scene_id}: first scene needs transitionIn null")
        elif not isinstance(transition, dict):
            err(f"{scene_id}: later scenes need a transitionIn object")
        else:
            check_keys(transition, TRANSITION_KEYS, f"{scene_id}.transitionIn")
            transition_kind = transition.get("kind")
            if not isinstance(transition_kind, str) or transition_kind not in TRANSITIONS:
                err(f"{scene_id}: unknown transition kind {transition_kind!r}")
                transition_kind = None
            meaning = transition.get("meaning")
            if not isinstance(meaning, str) or not meaning.strip():
                err(f"{scene_id}: transitionIn.meaning must state the relation")
            carrier = transition.get("carrier")
            if carrier is None and reset and transition_kind == "cut":
                pass
            elif not isinstance(carrier, str) or carrier not in continuity_ids:
                err(f"{scene_id}: transitionIn.carrier must name a continuity id")
            overlap = transition.get("ms")
            if not is_int(overlap) or overlap < 0:
                err(f"{scene_id}: transitionIn.ms must be a non-negative integer")
                overlap = 0
            if transition_kind == "cut" and overlap != 0:
                err(f"{scene_id}: a cut must use ms 0")
            if transition_kind in TRANSITIONS - {"cut"} and overlap == 0:
                err(f"{scene_id}: a {transition_kind} transition needs positive ms")
            audio_overlap = transition.get("audioOverlapMs", 0)
            if not is_int(audio_overlap) or audio_overlap < 0:
                err(f"{scene_id}: transitionIn.audioOverlapMs must be a non-negative integer")
                audio_overlap = 0

        if index == 0:
            scene_start = 0
        elif prev_end is not None:
            scene_start = prev_end - overlap
        else:
            scene_start = 0

        if index > 0 and not reset and prev_exit is not None and enter is not None:
            if transition_kind == "cut":
                if prev_exit != enter:
                    err(f"{scene_id}: a cut boundary must preserve state or set reset true")
            else:
                union = set(prev_exit) | set(enter)
                for entity_id in union:
                    if entity_id == carrier:
                        if entity_id not in prev_exit or entity_id not in enter:
                            err(f"{scene_id}: carrier {entity_id!r} must exist on both sides")
                    elif prev_exit.get(entity_id) != enter.get(entity_id):
                        err(f"{scene_id}: non-carrier state {entity_id!r} changed across the boundary")

        lines = scene.get("lines")
        if not isinstance(lines, list) or not lines:
            err(f"{scene_id}: lines must contain at least one line")
            lines = []
        cursor = scene_start
        scene_lines: list[dict] = []
        scene_ids_list: list[str] = []
        for line_index, line in enumerate(lines):
            line_where = f"{scene_id}.lines[{line_index}]"
            if not isinstance(line, dict):
                err(f"{line_where} must be an object")
                continue
            check_keys(line, LINE_KEYS, line_where)
            line_id = line.get("id")
            if not isinstance(line_id, str) or not line_id.strip():
                err(f"{line_where}.id must be a non-empty string")
                line_id = line_where
            elif line_id in line_map:
                err(f"duplicate line id {line_id}")
            scene_ids_list.append(line_id)
            text = line.get("text")
            if not isinstance(text, str) or not text.strip():
                err(f"{line_id}.text must be a non-empty string")
                text = ""
            tts_text = line.get("ttsText", text)
            if not isinstance(tts_text, str) or not tts_text.strip():
                err(f"{line_id}.ttsText must be a non-empty string when present")
                tts_text = text
            line_kind = line.get("kind")
            if not isinstance(line_kind, str) or line_kind not in KINDS:
                err(f"{line_id}.kind must be one of {sorted(KINDS)}")
            role = line.get("role")
            if not isinstance(role, str) or role not in ROLES:
                err(f"{line_id}.role must be one of {sorted(ROLES)}")
            if tts_text != text:
                text_numbers = re.findall(r"\d+(?:\.\d+)?", text)
                tts_numbers = re.findall(r"\d+(?:\.\d+)?", tts_text)
                if text_numbers and tts_numbers and not set(tts_numbers).issubset(set(text_numbers)):
                    err(f"{line_id}: ttsText contains a number absent from text")
            evidence = check_evidence_list(line.get("evidence", []), f"{line_id}.evidence")
            if line_kind == "claim" and not evidence:
                err(f"{line_id}: a claim line needs at least one evidence tag")
            on_screen = line.get("onScreen")
            if not isinstance(on_screen, str):
                err(f"{line_id}.onScreen must be a string, possibly empty")
                on_screen = ""
            check_evidence_list(line.get("onScreenEvidence", []), f"{line_id}.onScreenEvidence")
            for key in ("cue", "visual", "stateChange", "invariant"):
                if not isinstance(line.get(key), str) or not line[key].strip():
                    err(f"{line_id}.{key} must be a non-empty string")
            cue = line.get("cue") if isinstance(line.get("cue"), str) else ""
            occurrences = cue_occurrences(tts_text, cue) if cue.strip() else []
            if cue.strip() and not occurrences:
                err(f"{line_id}: cue {cue!r} does not occur as whole words in ttsText")
            occurrence = line.get("cueOccurrence", 1)
            if not is_int(occurrence) or occurrence < 1:
                err(f"{line_id}.cueOccurrence must be a positive integer")
                occurrence = 1
            elif occurrences and occurrence > len(occurrences):
                err(f"{line_id}.cueOccurrence {occurrence} exceeds {len(occurrences)} occurrences of {cue!r}")
            anchors = line.get("anchors")
            if not isinstance(anchors, list) or not anchors or any(not isinstance(item, str) for item in anchors):
                err(f"{line_id}.anchors must be a non-empty list of continuity ids")
                anchors = []
            elif len(set(anchors)) != len(anchors):
                err(f"{line_id}.anchors contains duplicates")
            for anchor in anchors:
                if anchor not in continuity_ids:
                    err(f"{line_id}: anchor {anchor!r} is not a continuity id")
                elif not ((enter and anchor in enter) or (exit_state and anchor in exit_state)):
                    err(f"{line_id}: anchor {anchor!r} must appear in the scene enter or exit state")
            lead_in = line.get("leadInMs", 0)
            if not is_int(lead_in) or lead_in < 0:
                err(f"{line_id}.leadInMs must be a non-negative integer")
                lead_in = 0
            hold_after = line.get("holdAfterMs")
            if not is_int(hold_after) or hold_after < 0:
                err(f"{line_id}.holdAfterMs must be a non-negative integer")
                hold_after = 0
            if role == "check" and hold_after < CHECK_MIN_HOLD_MS:
                err(f"{line_id}: check lines need holdAfterMs >= {CHECK_MIN_HOLD_MS}")
            framing = line.get("framing")
            if framing is not None and (not isinstance(framing, str) or not framing.strip()):
                err(f"{line_id}.framing must be a non-empty string when present")

            for where_text, prose in ((f"{line_id}.text", text), (f"{line_id}.ttsText", tts_text)):
                errors.extend(spoken_prose_errors(prose, where_text))

            line_narration = line.get("narration")
            measured_ms = None
            cue_ms = None
            if provider == "off":
                if line_narration is not None:
                    err(f"{line_id}: narration must be null when provider is 'off'")
            elif provider == "elevenlabs":
                require_narration = stage in ("lock", "deliver") or mode == "locked"
                if line_narration is None:
                    if require_narration:
                        err(f"{line_id}: narration object is missing")
                elif not isinstance(line_narration, dict):
                    err(f"{line_id}: narration must be an object or null")
                else:
                    check_keys(line_narration, NARRATION_RECORD_KEYS, f"{line_id}.narration")
                    audio_rel = line_narration.get("audioFile")
                    audio_path = safe_relative(base, audio_rel)
                    if audio_path is None:
                        err(f"{line_id}: narration.audioFile must be a relative path inside the run folder")
                    elif not audio_path.is_file():
                        err(f"{line_id}: narration audio not found: {audio_rel}")
                    elif audio_path.stat().st_size == 0:
                        err(f"{line_id}: narration audio file is empty")
                    elif audio_path in audio_paths:
                        err(f"{line_id}: narration.audioFile is reused by another line")
                    else:
                        audio_paths.add(audio_path)
                    alignment_value = None
                    align_path = safe_relative(base, line_narration.get("alignmentFile"))
                    if align_path is None:
                        err(f"{line_id}: narration.alignmentFile must be a relative path inside the run folder")
                    elif not align_path.is_file():
                        err(f"{line_id}: alignment file not found: {line_narration.get('alignmentFile')}")
                    else:
                        try:
                            alignment_doc = json.loads(align_path.read_text(encoding="utf-8"))
                            alignment_value = alignment_doc.get("alignment") if isinstance(alignment_doc, dict) else None
                            if not isinstance(alignment_value, dict):
                                raise ValueError("alignment object is missing")
                        except (OSError, json.JSONDecodeError, ValueError) as exc:
                            err(f"{line_id}: alignment file is invalid: {exc}")
                            alignment_value = None
                    measured_ms = line_narration.get("measuredMs")
                    if not is_int(measured_ms) or measured_ms <= 0:
                        err(f"{line_id}: narration.measuredMs must be a positive integer")
                        measured_ms = None
                    cue_ms = line_narration.get("cueMs")
                    if not is_int(cue_ms) or cue_ms < 0:
                        err(f"{line_id}: narration.cueMs must be a non-negative integer")
                        cue_ms = None
                    elif measured_ms is not None and cue_ms > measured_ms:
                        err(f"{line_id}: narration.cueMs cannot exceed measuredMs")
                    if alignment_value is not None and cue_ms is not None and cue.strip():
                        try:
                            expected_cue = cue_ms_from_alignment(alignment_value, cue, occurrence)
                        except ValueError as exc:
                            err(f"{line_id}: alignment cannot resolve cue {cue!r}: {exc}")
                        else:
                            if cue_ms != expected_cue:
                                err(
                                    f"{line_id}: narration.cueMs {cue_ms} does not match alignment "
                                    f"{expected_cue} for cue {cue!r}; run narrate.py --sync-cues"
                                )
                    text_hash = line_narration.get("textSha256")
                    if not isinstance(text_hash, str) or not HEX64.fullmatch(text_hash):
                        err(f"{line_id}: narration.textSha256 must be a lowercase SHA-256 digest")
                    elif text_hash != sha256_text(tts_text):
                        err(f"{line_id}: ttsText changed; narration is stale")
                    config_value = line_narration.get("voiceConfigHash")
                    if not isinstance(config_value, str) or not HEX64.fullmatch(config_value):
                        err(f"{line_id}: narration.voiceConfigHash must be a lowercase SHA-256 digest")
                    elif config_value != config_hash:
                        err(f"{line_id}: voice configuration changed; narration is stale")
                    audio_hash = line_narration.get("audioSha256")
                    if not isinstance(audio_hash, str) or not HEX64.fullmatch(audio_hash):
                        err(f"{line_id}: narration.audioSha256 must be a lowercase SHA-256 digest")
                    elif audio_path is not None and audio_path.is_file():
                        if hashlib.sha256(audio_path.read_bytes()).hexdigest() != audio_hash:
                            err(f"{line_id}: audio file hash does not match narration.audioSha256")

            if measured_ms is not None:
                speech_ms = measured_ms
                cue_rel = cue_ms if cue_ms is not None else estimate_cue_ms(tts_text, cue, occurrence, speech_ms)
            else:
                speech_ms = max(500, round(len(word_tokens(tts_text)) * 60000 / planning_wpm))
                cue_rel = estimate_cue_ms(tts_text, cue, occurrence, speech_ms)
            speech_start = cursor + lead_in
            speech_end = speech_start + speech_ms
            line_end = speech_end + hold_after
            record = {
                "id": line_id,
                "text": text,
                "ttsText": tts_text,
                "kind": line_kind,
                "role": role,
                "anchors": anchors,
                "chapter": chapter_id,
                "sceneId": scene_id,
                "startMs": cursor,
                "endMs": line_end,
                "speechStartMs": speech_start,
                "speechEndMs": speech_end,
                "cueLandMs": speech_start + cue_rel,
                "leadInMs": lead_in,
                "holdAfterMs": hold_after,
            }
            if line_id not in line_map:
                line_map[line_id] = {
                    "text": text,
                    "ttsText": tts_text,
                    "kind": line_kind,
                    "role": role,
                    "anchors": anchors,
                    "chapter": chapter_id,
                    "sceneId": scene_id,
                    "onScreen": on_screen,
                    "evidence": evidence,
                }
            speech_records.append((speech_start, speech_end, line_id))
            scene_lines.append(record)
            cursor = line_end

        scene_end = cursor + tail_ms
        scene_duration = scene_end - scene_start
        if index > 0:
            if overlap >= scene_duration:
                err(f"{scene_id}: transition overlap must be shorter than this scene")
            if prev_duration is not None and overlap >= prev_duration:
                err(f"{scene_id}: transition overlap must be shorter than the previous scene")
            if prev_end is not None:
                transitions.append({
                    "sceneId": scene_id,
                    "kind": transition_kind,
                    "carrier": carrier,
                    "ms": overlap,
                    "audioOverlapMs": audio_overlap,
                    "previousEndMs": prev_end,
                    "previousDurationMs": prev_duration,
                    "sceneDurationMs": scene_duration,
                })
        scene_records.append({
            "id": scene_id,
            "title": scene.get("title") if isinstance(scene.get("title"), str) else "",
            "chapter": chapter_id,
            "purpose": scene.get("purpose") if isinstance(scene.get("purpose"), str) else "",
            "startMs": scene_start,
            "endMs": scene_end,
            "lines": scene_lines,
        })
        scene_line_ids[scene_id] = scene_ids_list
        prev_end = scene_end
        prev_duration = scene_duration
        prev_exit = exit_state
        prev_id = scene_id

    for chapter in chapters:
        if not isinstance(chapter, dict) or not isinstance(chapter.get("id"), str):
            continue
        chapter_id = chapter["id"]
        if not any(isinstance(scene, dict) and scene.get("chapter") == chapter_id for scene in scenes):
            err(f"chapter {chapter_id}: needs at least one scene")
        for check_id in chapter_checks.get(chapter_id, []):
            line = line_map.get(check_id)
            if line is None:
                err(f"chapter {chapter_id}: check line {check_id!r} is missing")
            elif line["role"] != "check":
                err(f"chapter {chapter_id}: line {check_id} must have role 'check'")
            elif line["chapter"] != chapter_id:
                err(f"chapter {chapter_id}: check line {check_id} belongs to another chapter")

    line_order = {line_id: index for index, line_id in enumerate(line_map)}
    promise_ids: set[str] = set()
    for index, promise in enumerate(promises):
        where = f"promises[{index}]"
        if not isinstance(promise, dict):
            err(f"{where} must be an object")
            continue
        check_keys(promise, PROMISE_KEYS, where)
        promise_id = promise.get("id")
        if not isinstance(promise_id, str) or not promise_id.strip():
            err(f"{where}.id must be a non-empty string")
        elif promise_id in promise_ids:
            err(f"duplicate promise id {promise_id}")
        else:
            promise_ids.add(promise_id)
        if not isinstance(promise.get("text"), str) or not promise["text"].strip():
            err(f"{where}.text must be a non-empty string")
        spoken_by = promise.get("spokenBy")
        if not isinstance(spoken_by, str) or spoken_by not in line_map:
            err(f"{where}.spokenBy must name a plan line")
            spoken_index = None
        else:
            spoken_index = line_order[spoken_by]
        delivered = promise.get("deliveredBy")
        if not isinstance(delivered, list) or not delivered or any(not isinstance(item, str) for item in delivered):
            err(f"{where}.deliveredBy must be a non-empty list of plan line IDs")
            delivered = []
        for delivered_id in delivered:
            if delivered_id not in line_map:
                err(f"{where}: deliveredBy line {delivered_id!r} is missing")
            elif spoken_index is not None and line_order[delivered_id] <= spoken_index:
                err(f"{where}: deliveredBy line {delivered_id} must come after {spoken_by}")

    ordered_speech = sorted(speech_records)
    for previous, current in zip(ordered_speech, ordered_speech[1:]):
        if current[0] < previous[1]:
            err(f"{current[2]} speech overlaps {previous[2]}; add more holdAfterMs or leadInMs")
    total_ms = scene_records[-1]["endMs"] if scene_records else 0
    for transition in transitions:
        midpoint = transition["previousEndMs"] - transition["ms"] // 2
        if transition["kind"] == "cut":
            continue
        for start, end, line_id in speech_records:
            if start < midpoint < end:
                err(f"{line_id} speech straddles transition midpoint {midpoint} ms")
        bridge_ms = transition["audioOverlapMs"]
        bridge_start = midpoint - bridge_ms // 2
        bridge_end = bridge_start + bridge_ms
        if bridge_ms > min(transition["previousDurationMs"], transition["sceneDurationMs"]):
            err(f"{transition['sceneId']}: audioOverlapMs must not exceed either adjacent scene duration")
        if bridge_start < 0 or bridge_end > total_ms:
            err(f"{transition['sceneId']}: audio bridge must stay inside the video timeline")

    timeline = build_timeline(plan, meta, scene_records, transitions) if scene_records else None

    if script_path is not None and script_path.is_file():
        script_order, script_scenes, script_errors = parse_script(script_path)
        errors.extend(script_errors)
        plan_order = [scene_records_item["id"] for scene_records_item in scene_records]
        if script_order != plan_order:
            err(f"script: scene order {script_order} differs from plan order {plan_order}")
        for scene_id in scene_ids - set(script_scenes):
            err(f"script: missing scene heading {scene_id}")
        for scene_id in set(script_scenes) - scene_ids:
            err(f"script: extra scene {scene_id} is not in plan")
        for scene_id, script_scene in script_scenes.items():
            planned_ids = scene_line_ids.get(scene_id, [])
            rows = script_scene["lines"]
            row_ids = [row["id"] for row in rows]
            if row_ids != planned_ids:
                err(f"script: line order for {scene_id} is {row_ids}, expected {planned_ids}")
            seen_rows: set[str] = set()
            for row in rows:
                row_id = row["id"]
                if row_id in seen_rows:
                    err(f"script:{row['line']}: duplicate line id {row_id}")
                seen_rows.add(row_id)
                plan_line = line_map.get(row_id)
                if plan_line is None:
                    err(f"script:{row['line']}: line {row_id} is not in plan")
                    continue
                if plan_line["sceneId"] != scene_id:
                    err(f"script:{row['line']}: line {row_id} belongs to another scene")
                if row["text"] != plan_line["text"]:
                    err(f"script:{row['line']}: spoken text differs from plan for {row_id}")
                if row["onScreen"] != plan_line["onScreen"]:
                    err(f"script:{row['line']}: on-screen text differs from plan for {row_id}")
                if sorted(row["evidence"]) != sorted(plan_line["evidence"]):
                    err(f"script:{row['line']}: evidence tags differ from plan for {row_id}")
                if plan_line["kind"] == "claim":
                    if row["kinds"]:
                        err(f"script:{row['line']}: claim line {row_id} has a second kind tag")
                elif row["kinds"] != [plan_line["kind"]]:
                    err(f"script:{row['line']}: tags must include exactly {plan_line['kind']} for {row_id}")

    def timeline_line_map():
        result = {}
        for scene in scene_records:
            for line in scene["lines"]:
                result[line["id"]] = line
        return result

    if caption_json_path is not None and caption_json_path.is_file():
        try:
            cues = json.loads(caption_json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            err(f"captions.json: cannot read JSON: {exc}")
            cues = None
        if isinstance(cues, list):
            if not cues:
                err("captions.json: no cues")
            lines_timeline = timeline_line_map()
            transition_mids = [
                item["previousEndMs"] - item["ms"] // 2
                for item in transitions
                if item["kind"] != "cut"
            ]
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
                if not isinstance(line_id, str) or line_id not in lines_timeline:
                    err(f"{where}.lineId does not match a plan line")
                    continue
                if not isinstance(cue_text, str) or not cue_text.strip():
                    err(f"{where}.text must be non-empty")
                    continue
                if not is_int(cue_start) or not is_int(cue_end) or cue_end <= cue_start or cue_start < 0:
                    err(f"{where}: startMs and endMs must be integers with endMs > startMs >= 0")
                    continue
                line = lines_timeline[line_id]
                if cue_start < line["speechStartMs"] or cue_end > line["speechEndMs"] + CAPTION_MAX_TAIL_MS:
                    err(f"{where}: cue lies outside the speech window plus {CAPTION_MAX_TAIL_MS} ms for {line_id}")
                if timeline is not None and cue_end > timeline["durationMs"]:
                    err(f"{where}: cue ends after video duration {timeline['durationMs']} ms")
                if previous_end is not None and cue_start < previous_end:
                    err(f"{where}: cues overlap or are out of order")
                previous_end = cue_end
                for midpoint in transition_mids:
                    if cue_start < midpoint < cue_end:
                        err(f"{where}: cue straddles transition midpoint {midpoint} ms")
                duration = cue_end - cue_start
                if duration < CAPTION_MIN_MS:
                    err(f"{where}: cue is shorter than {CAPTION_MIN_MS} ms")
                cue_lines = cue_text.splitlines()
                if len(cue_lines) > CAPTION_MAX_LINES or any(len(item) > CAPTION_MAX_LINE_CHARS for item in cue_lines):
                    err(f"{where}: cue exceeds {CAPTION_MAX_LINES} lines of {CAPTION_MAX_LINE_CHARS} characters")
                word_count = len(re.findall(r"\S+", cue_text))
                if word_count >= 3 and word_count * 60000 / duration > CAPTION_MAX_WPM:
                    err(f"{where}: reading rate exceeds {CAPTION_MAX_WPM} words per minute")
                by_line.setdefault(line_id, []).append(cue)
            for line_id, line in lines_timeline.items():
                line_cues = by_line.get(line_id, [])
                if not line_cues:
                    err(f"captions.json: no cue for line {line_id}")
                    continue
                joined = normalize(" ".join(cue["text"] for cue in line_cues))
                if joined != normalize(line["text"]):
                    err(f"captions.json: cue text does not match line {line_id} verbatim")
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
                            same = (
                                normalize(str(left.get("text", ""))) == right["text"]
                                and left.get("startMs") == right["startMs"]
                                and left.get("endMs") == right["endMs"]
                            )
                            if not same:
                                err(f"captions.srt: cue {index + 1} differs from captions.json")
        elif cues is not None:
            err("captions.json: top level must be a list")

    return errors, timeline


def self_test() -> None:
    root = Path(__file__).resolve().parents[1]
    example_plan_path = root / "assets" / "plan.example.json"
    example_script_path = root / "assets" / "script.example.md"
    example_plan = json.loads(example_plan_path.read_text(encoding="utf-8"))
    example_script = example_script_path.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)

        def check_plan(plan: dict, plan_name: str = "plan.json", script_text: str | None = None, stage: str = "plan"):
            folder = work / plan_name.replace(".json", "")
            folder.mkdir(exist_ok=True)
            plan_path = folder / "plan.json"
            plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
            (folder / "script.md").write_text(script_text if script_text is not None else example_script, encoding="utf-8")
            return validate(plan_path, stage=stage)[0]

        errors, example_timeline = validate(example_plan_path, example_script_path, stage="plan")
        assert errors == [], errors
        assert example_timeline["sampleFrames"][-1] == example_timeline["durationFrames"] - 1
        generated = make_captions(example_plan, example_timeline)
        mids = [item["midpointMs"] for item in example_timeline["transitions"] if item["kind"] != "cut"]
        assert all(not (cue["startMs"] < mid < cue["endMs"]) for cue in generated for mid in mids)
        assert ":::script" in extract_prose(example_plan)

        bad = copy.deepcopy(example_plan)
        bad["chapters"][0]["insightIds"] = ["I02"]
        assert any("core insight I01 is not mapped" in item for item in check_plan(bad, "unmapped_insight.json"))

        bad = copy.deepcopy(example_plan)
        bad["promises"][0]["deliveredBy"] = ["S01-L01"]
        assert any("must come after" in item for item in check_plan(bad, "early_promise.json"))

        bad = copy.deepcopy(example_plan)
        bad["surprise"] = True
        assert any("allowed top-level field" in item for item in check_plan(bad, "extra_field.json"))

        bad = copy.deepcopy(example_plan)
        bad["scenes"][0]["lines"][1]["text"] = "A linear scan turns over 32 cards one at a time."
        bad["scenes"][0]["lines"][1]["ttsText"] = "A linear scan turns over 16 cards, one at a time."
        assert any("number absent from text" in item for item in check_plan(bad, "number_mismatch.json"))

        bad = copy.deepcopy(example_plan)
        bad["scenes"][1]["transitionIn"]["kind"] = ["match"]
        assert any("unknown transition kind" in item for item in check_plan(bad, "list_transition.json"))

        bad = copy.deepcopy(example_plan)
        bad["meta"]["planningWpm"] = "140"
        assert any("meta.planningWpm" in item for item in check_plan(bad, "bad_wpm.json"))

        bad = copy.deepcopy(example_plan)
        bad["scenes"][1]["transitionIn"]["audioOverlapMs"] = 999999
        assert any("audio bridge" in item or "audioOverlapMs" in item for item in check_plan(bad, "huge_bridge.json"))

        bad = copy.deepcopy(example_plan)
        bad["scenes"][0]["lines"][0]["tts_text"] = "typo"
        assert any("not an allowed field" in item for item in check_plan(bad, "nested_typo.json"))

        bad = copy.deepcopy(example_plan)
        bad["insights"].append({"id": "I03", "text": "Optional extension.", "status": "deferred", "reason": "Non-core."})
        bad["chapters"][0]["insightIds"].append("I03")
        assert any("is deferred and cannot be mapped" in item for item in check_plan(bad, "deferred_mapped.json"))

        bad = copy.deepcopy(example_plan)
        bad["scenes"][1]["lines"][2]["role"] = "recap"
        assert any("role 'check'" in item for item in check_plan(bad, "missing_check.json")), check_plan(bad, "missing_check.json")

        bad = copy.deepcopy(example_plan)
        bad["scenes"][1]["lines"][1]["cue"] = "in"
        assert any("does not occur as whole words" in item for item in check_plan(bad, "cue_word.json"))

        bad = copy.deepcopy(example_plan)
        bad["continuity"].append({"id": "notes", "label": "Rule panel", "symbols": [], "visualToken": "notes"})
        bad["scenes"][0]["exit"]["notes"] = "hidden"
        bad["scenes"][1]["enter"]["notes"] = "visible"
        assert any("non-carrier state 'notes'" in item for item in check_plan(bad, "carrier_state.json"))

        # Reorder two rows directly.
        lines = example_script.splitlines()
        index_a = next(i for i, value in enumerate(lines) if value.startswith("| S01-L01 |"))
        index_b = next(i for i, value in enumerate(lines) if value.startswith("| S01-L02 |"))
        lines[index_a], lines[index_b] = lines[index_b], lines[index_a]
        assert any("line order" in item for item in check_plan(example_plan, "line_order.json", "\n".join(lines)))

        bad = copy.deepcopy(example_plan)
        long_line = "Imagine sixteen ordinary cards arranged in one long row while every possible listener slowly loses the thread and forgets what the lesson was trying to explain."
        bad["scenes"][0]["lines"][0]["text"] = long_line
        errors = check_plan(bad, "long_sentence.json")
        assert any("sentence has" in item for item in errors), errors

        # Empty tag should not hide a text mismatch.
        bad = copy.deepcopy(example_plan)
        bad["scenes"][0]["lines"][1]["text"] = "Changed spoken line."
        broken_script = example_script.replace("claim:C01", "claim:C01, mystery", 1)
        errors = check_plan(bad, "bad_tag.json", broken_script)
        assert any("unknown tag" in item for item in errors)
        assert any("spoken text differs" in item for item in errors)

        # A locked, narrated one-scene plan with matching captions and SRT.
        folder = work / "locked"
        (folder / "narration").mkdir(parents=True)
        audio = b"ID3fake-audio-bytes"
        (folder / "narration" / "S01-L01.mp3").write_bytes(audio)
        text = "What is two plus two?"
        starts = [round(index * 0.1, 3) for index in range(len(text))]
        ends = [round((index + 1) * 0.1, 3) for index in range(len(text))]
        alignment = {
            "characters": list(text),
            "character_start_times_seconds": starts,
            "character_end_times_seconds": ends,
        }
        (folder / "narration" / "S01-L01.alignment.json").write_text(
            json.dumps({"alignment": alignment}), encoding="utf-8"
        )
        narration = {
            "provider": "elevenlabs",
            "envFile": "/tmp/mimesis-test.env",
            "voiceId": "voice-1",
            "modelId": "eleven_v4",
            "outputFormat": "mp3_44100_128",
            "settings": {"stability": 0.55, "similarity_boost": 0.75},
            "normalization": "auto",
            "pronunciationDictionary": {"id": "dict-1", "versionId": "1"},
        }
        plan = {
            "version": 2,
            "meta": {
                "slug": "locked", "title": "Locked test", "compositionId": "LockedTest",
                "effort": "low", "fps": 30, "width": 1280, "height": 720, "planningWpm": 140,
            },
            "narration": narration,
            "timing": {"mode": "locked"},
            "claims": [],
            "ledger": [],
            "sources": [],
            "insights": [{"id": "I01", "text": "Two plus two equals four.", "status": "core"}],
            "promises": [],
            "continuity": [{"id": "cards", "label": "Cards", "symbols": [], "visualToken": "cards"}],
            "chapters": [{
                "id": "CH01", "title": "Warm check", "question": "What is two plus two?",
                "mainIdea": "Addition combines two pairs.", "insightIds": ["I01"], "checkLineIds": ["S01-L01"],
            }],
            "captions": {"json": "captions.json", "srt": "captions.srt"},
            "scenes": [{
                "id": "S01", "title": "Two pairs", "purpose": "Check addition.", "chapter": "CH01",
                "enter": {"cards": "covered"}, "exit": {"cards": "shown"}, "reset": False,
                "tailMs": 1000, "transitionIn": None,
                "lines": [{
                    "id": "S01-L01", "text": text, "kind": "narrative", "evidence": [],
                    "onScreen": "2 + 2", "onScreenEvidence": [], "cue": "two", "cueOccurrence": 1,
                    "visual": "Show two pairs of cards.", "anchors": ["cards"],
                    "stateChange": "covered cards become visible pairs", "invariant": "The count stays four.",
                    "role": "check", "leadInMs": 200, "holdAfterMs": 3500, "framing": "anchor",
                    "narration": {
                        "audioFile": "narration/S01-L01.mp3",
                        "alignmentFile": "narration/S01-L01.alignment.json",
                        "measuredMs": 2000, "cueMs": 1100,
                        "textSha256": sha256_text(text), "voiceConfigHash": voice_config_hash(narration),
                        "audioSha256": hashlib.sha256(audio).hexdigest(),
                    },
                }],
            }],
        }
        script = """# Locked test

## S01: Two pairs

| Line | Spoken line | Visual action | On-screen text | Tags |
|---|---|---|---|---|
| S01-L01 | What is two plus two? | Show two pairs of cards. | 2 + 2 | narrative |
"""
        (folder / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
        (folder / "script.md").write_text(script, encoding="utf-8")
        cues = [{"lineId": "S01-L01", "text": text, "startMs": 200, "endMs": 2600}]
        (folder / "captions.json").write_text(json.dumps(cues, indent=2), encoding="utf-8")
        srt = "1\n00:00:00,200 --> 00:00:02,600\nWhat is two plus two?\n"
        (folder / "captions.srt").write_text(srt, encoding="utf-8")
        errors, timeline = validate(folder / "plan.json", stage="deliver")
        assert errors == [], errors
        assert timeline and timeline["durationMs"] == 6700 and timeline["scenes"][0]["lines"][0]["cueLandMs"] == 1300

        stale_cue = copy.deepcopy(plan)
        stale_cue["scenes"][0]["lines"][0]["cue"] = "What"
        (folder / "plan.json").write_text(json.dumps(stale_cue, indent=2), encoding="utf-8")
        assert any("does not match alignment" in item for item in validate(folder / "plan.json", stage="deliver")[0])
        (folder / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")

        bad_cues = [{"lineId": "S01-L01", "text": "What is two plus three?", "startMs": 200, "endMs": 2600}]
        (folder / "captions.json").write_text(json.dumps(bad_cues), encoding="utf-8")
        (folder / "captions.srt").write_text("1\n00:00:00,200 --> 00:00:02,600\nWhat is two plus three?\n", encoding="utf-8")
        assert any("verbatim" in item for item in validate(folder / "plan.json", stage="deliver")[0])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", nargs="?", help="Path to plan.json")
    parser.add_argument("--script", help="Path to script.md (default: script.md beside plan.json)")
    parser.add_argument("--stage", choices=("plan", "lock", "deliver"), default="deliver")
    parser.add_argument("--write-timeline", help="Write derived timeline JSON when validation passes")
    parser.add_argument("--write-captions", action="store_true", help="Generate captions.json and captions.srt from the plan")
    parser.add_argument("--extract-prose", help="Write spoken lines as Markdown for the prose linter")
    parser.add_argument("--script-prose", help="Lint a screenplay's Spoken column before plan.json exists")
    parser.add_argument("--self-test", action="store_true", help="Run built-in fixture checks")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if args.script_prose:
        prose_md, prose_errors = extract_script_prose(Path(args.script_prose))
        if args.extract_prose:
            target = Path(args.extract_prose)
            if not target.is_absolute():
                target = Path(args.script_prose).resolve().parent / target
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(prose_md, encoding="utf-8")
        if prose_errors:
            for item in prose_errors:
                print(f"FAIL: {item}", file=sys.stderr)
            print(f"{len(prose_errors)} failure(s)", file=sys.stderr)
            return 1
        print("PASS: screenplay spoken prose checks passed")
        return 0
    if not args.plan:
        parser.error("plan is required unless --self-test or --script-prose is used")
    plan_path = Path(args.plan)
    script_path = Path(args.script) if args.script else None

    def output_path(raw: str) -> Path:
        candidate = Path(raw)
        if candidate.is_absolute():
            return candidate
        return plan_path.resolve().parent / candidate

    def write_output(raw: str, content: str) -> None:
        target = output_path(raw)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    plan_obj = None
    if args.extract_prose or args.write_captions:
        try:
            plan_obj = json.loads(plan_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"FAIL: cannot read plan: {exc}", file=sys.stderr)
            return 1

    if args.extract_prose:
        try:
            write_output(args.extract_prose, extract_prose(plan_obj))
        except OSError as exc:
            print(f"FAIL: cannot write prose: {exc}", file=sys.stderr)
            return 1

    errors, timeline = validate(plan_path, script_path, stage=args.stage)
    if timeline is not None and args.write_captions:
        captions_cfg = plan_obj.get("captions") if isinstance(plan_obj, dict) else None
        base = plan_path.resolve().parent
        if not isinstance(captions_cfg, dict):
            errors.append("write-captions needs captions.json and captions.srt paths in plan.json")
        else:
            json_path = safe_relative(base, captions_cfg.get("json"))
            srt_path = safe_relative(base, captions_cfg.get("srt"))
            if json_path is None or srt_path is None:
                errors.append("captions paths must be relative paths inside the run folder")
            else:
                try:
                    cues = make_captions(plan_obj, timeline)
                    json_path.parent.mkdir(parents=True, exist_ok=True)
                    srt_path.parent.mkdir(parents=True, exist_ok=True)
                    json_path.write_text(json.dumps(cues, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    srt_path.write_text(render_srt(cues), encoding="utf-8")
                except (OSError, ValueError) as exc:
                    errors.append(f"write-captions: {exc}")
                else:
                    errors, timeline = validate(plan_path, script_path, stage=args.stage)
    if timeline is not None and args.write_timeline and not errors:
        try:
            write_output(args.write_timeline, json.dumps(timeline, indent=2) + "\n")
        except OSError as exc:
            print(f"FAIL: cannot write timeline: {exc}", file=sys.stderr)
            return 1
    if errors:
        for item in errors:
            print(f"FAIL: {item}", file=sys.stderr)
        print(f"{len(errors)} failure(s)", file=sys.stderr)
        return 1
    print(f"PASS: {args.stage} checks passed; derived runtime {timeline['durationMs']} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
