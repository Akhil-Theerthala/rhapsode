#!/usr/bin/env python3
"""Check a Mimesis v3 plan, script, timeline, narration, and captions.

Usage:
  python3 check_plan.py plan.json --stage plan|lock|deliver
  python3 check_plan.py plan.json --stage plan --write-timeline timeline.json
  python3 check_plan.py plan.json --stage plan --write-script script.md
  python3 check_plan.py plan.json --stage lock --write-captions
  python3 check_plan.py plan.json --stage deliver --extract-prose script-prose.md
  python3 check_plan.py --script-prose script.md --extract-prose script-prose.md
  python3 check_plan.py --self-test

Uses only the standard library. Judges structure, timing, continuity,
provenance tags, spoken-craft limits, hashes, and caption agreement. It does
not judge meaning, pronunciation, visual craft, or the encoded video.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SPINE_VERSION = 1
EFFORTS = {"low", "medium", "high", "ultra"}
KINDS = {"claim", "narrative", "analogy", "boundary"}
ROLES = {"hook", "claim", "definition", "example", "contrast", "step", "check", "recap"}
TRANSITIONS = {"cut", "camera", "match", "morph", "push", "dissolve", "wipe"}
SPEECH_BRIDGE_DEFAULT_KINDS = {"camera", "match", "morph", "dissolve"}
CHROME_MODES = {"none"}
CAPTIONS_MODES = {"sidecar", "burned"}
STITCHING_MODES = {"auto", "text", "off"}
SOUND_DESIGN_MODES = {"minimal", "off"}
SFX_TIMINGS = {"cue", "anticipation", "settle"}
VISUAL_BEATS = {
    "kinetic-type",
    "diagram-build",
    "spotlight-push",
    "contrast-split",
    "metaphor-motion",
    "pause-prompt",
    "title-card",
    "reveal",
}
EVIDENCE_PREFIXES = {"claim": "claims", "ledger": "ledger", "source": "sources"}

TOP_LEVEL_KEYS = {
    "version", "spinePath", "meta", "presentation", "narration", "soundDesign", "timing",
    "claims", "ledger", "sources", "insights", "promises", "continuity",
    "chapters", "captions", "scenes",
}
META_KEYS = {"slug", "title", "compositionId", "effort", "fps", "width", "height", "planningWpm"}
PRESENTATION_KEYS = {"chrome", "captionsMode", "styleBrief"}
NARRATION_KEYS = {
    "provider", "envFile", "voiceId", "voiceName", "voiceNotes", "modelId",
    "languageCode", "outputFormat", "settings", "normalization", "pronunciationDictionary",
    "stitching", "audioEffects",
}
SOUND_DESIGN_KEYS = {"mode", "roomTone", "kit"}
ROOM_TONE_KEYS = {"prompt", "modelId", "file", "volumeDb", "loop", "durationSeconds", "promptInfluence"}
SFX_KIT_KEYS = {"id", "prompt", "modelId", "durationSeconds", "promptInfluence", "file", "volumeDb", "timing", "loop"}
INSIGHT_KEYS = {"id", "text", "status", "reason"}
PROMISE_KEYS = {"id", "text", "spokenBy", "deliveredBy"}
CONTINUITY_KEYS = {"id", "label", "symbols", "visualToken"}
CHAPTER_KEYS = {"id", "title", "question", "mainIdea", "insightIds", "checkLineIds"}
CAPTIONS_KEYS = {"mode", "json", "srt"}
SCENE_KEYS = {"id", "title", "purpose", "chapter", "enter", "exit", "reset", "tailMs", "transitionIn", "lines"}
TRANSITION_KEYS = {"kind", "meaning", "carrier", "ms", "audioOverlapMs", "allowSpeechBridge", "sfx"}
LINE_KEYS = {
    "id", "text", "ttsText", "kind", "evidence", "delivery", "visualBeat",
    "onScreen", "onScreenEvidence", "cue", "cueOccurrence", "cues", "sfx",
    "visual", "anchors", "stateChange", "invariant", "role",
    "leadInMs", "holdAfterMs", "framing", "narration",
}
CUE_ITEM_KEYS = {"word", "occurrence", "visual", "sfx"}
NARRATION_RECORD_KEYS = {
    "audioFile", "alignmentFile", "measuredMs", "generatedAt", "cueMs", "cueMsList",
    "requestId", "textSha256", "voiceConfigHash", "audioSha256",
}

CHECK_MIN_HOLD_MS = 1200
CAPTION_MIN_MS = 700
CAPTION_MAX_TAIL_MS = 500
CAPTION_WARN_WPM = 195
CAPTION_MAX_WPM = 240
CAPTION_MAX_LINE_CHARS = 42
CAPTION_MAX_LINES = 2
MAX_SPOKEN_SENTENCE_WARN = 30
DEAD_AIR_WARN_RATIO = 0.35
VISUAL_DROUGHT_WARN_MS = 7000
MAX_SCENE_SFX_WARN = 2
SFX_ANTICIPATION_FRAMES = 6
DELIVERY_MONOTONY_RUN_WARN = 6

HEX64 = re.compile(r"^[0-9a-f]{64}$")
SCENE_HEADING = re.compile(r"^##\s+([A-Za-z0-9_-]+)\s*:\s*(.+?)\s*$")
SRT_TIME = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})")
TTS_TAG_RE = re.compile(r"\[[^\[\]]*\]")
DISPLAY_AUDIO_TAG_RE = re.compile(r"(?:^|(?<=\s))\[[A-Za-z][A-Za-z\s-]{1,30}\]")
SSML_BREAK_RE = re.compile(r"<break\b[^>]*>", re.IGNORECASE)

# Zero-FP Tier-1 slop patterns aligned with clear-guide-writing (dossier 03):
# exempts noun utilization/utilisation and removes domain collisions (underscore, landscape, pivotal, leverage).
TIER1_SLOP_PATTERNS: tuple[str, ...] = (
    r"\bdelv(?:e|es|ed|ing)\b",
    r"\btapestr(?:y|ies)\b",
    r"\btestament\b",
    r"\butili[sz](?:e|es|ed|ing)\b",
    r"\bvibrant\b",
    r"\bboast(?:s|ing)?\b",
    r"\bseamlessly\b",
    r"\bever-evolving\b",
    r"\bgame-chang(?:er|ing)\b",
    r"\bit is important to note(?: that)?\b",
    r"\bit is worth noting(?: that)?\b",
    r"\bit should be noted(?: that)?\b",
    r"\bneedless to say\b",
    r"\bat the end of the day\b",
    r"\bin today'?s (?:fast-paced|modern|digital) (?:world|era|landscape)\b",
    r"\bembark on a journey\b",
    r"\bserves as a (?:testament|reminder|beacon)\b",
    r"\bstands as a (?:testament|reminder|beacon)\b",
)
TIER1_SPOKEN_PATTERNS: tuple[str, ...] = (
    r"\bfurthermore\b",
    r"\bmoreover\b",
    r"\badditionally\b",
    r"\bin conclusion\b",
    r"\bto summarize\b",
)
AI_SLOP_RE = re.compile(
    "(?:" + "|".join(TIER1_SLOP_PATTERNS + TIER1_SPOKEN_PATTERNS) + ")",
    re.IGNORECASE,
)

SKILL_SEARCH_SUBDIRS = (
    ".agents/skills",
    ".claude/skills",
    ".codex/skills",
    ".cursor/skills",
    ".gemini/skills",
    ".opencode/skills",
)
GLOBAL_SKILL_ROOTS = (
    Path.home() / ".agents" / "skills",
    Path.home() / ".claude" / "skills",
    Path.home() / ".codex" / "skills",
    Path.home() / ".gemini" / "antigravity" / "skills",
    Path.home() / ".config" / "opencode" / "skills",
    Path.home() / ".cursor" / "skills",
    Path.home() / ".minimax" / "skills",
)


def find_peer_script(
    peer_skill: str,
    rel_script: str,
    *,
    explicit: str | Path | None = None,
    env_var: str | None = None,
    anchor_file: Path | None = None,
) -> Path | None:
    """Locate a peer skill's executable script without assuming sibling install layout."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    if env_var and os.environ.get(env_var):
        candidates.append(Path(os.environ[env_var]).expanduser())
    if anchor_file is not None:
        for base in (anchor_file.parent.parent.parent, anchor_file.resolve().parents[2]):
            candidates.append(base / peer_skill / rel_script)
    cur = Path.cwd().resolve()
    for parent in (cur, *cur.parents):
        for sub in SKILL_SEARCH_SUBDIRS:
            candidates.append(parent / sub / peer_skill / rel_script)
        if (parent / ".git").exists():
            break
    for root in GLOBAL_SKILL_ROOTS:
        candidates.append(root / peer_skill / rel_script)
    seen: set[Path] = set()
    for path in candidates:
        try:
            resolved = path.resolve()
        except OSError:
            continue
        if resolved in seen:
            continue
        seen.add(resolved)
        if resolved.is_file():
            return resolved
    return None


def is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def strip_tts_tags(text: str) -> str:
    """Strip bracketed [...] ElevenLabs audio tags and collapse extra spaces cleanly."""
    cleaned = TTS_TAG_RE.sub(" ", text)
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _strip_non_spoken(text: str) -> str:
    return strip_tts_tags(SSML_BREAK_RE.sub(" ", text))


def word_tokens(text: str) -> list[str]:
    return re.findall(r"\w+(?:['’-]\w+)*", text, re.UNICODE)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def voice_config_hash(narration: dict) -> str:
    payload = {
        "provider": narration.get("provider"),
        "voiceId": narration.get("voiceId"),
        "modelId": narration.get("modelId"),
        "outputFormat": narration.get("outputFormat"),
        "settings": narration.get("settings"),
        "normalization": narration.get("normalization"),
        "pronunciationDictionary": narration.get("pronunciationDictionary"),
        "stitching": narration.get("stitching") or "auto",
    }
    audio_effects = narration.get("audioEffects")
    if isinstance(audio_effects, dict) and audio_effects:
        payload["audioEffects"] = audio_effects
    language_code = narration.get("languageCode")
    if isinstance(language_code, str) and language_code.strip():
        payload["languageCode"] = language_code.strip()
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256_text(raw)


def _cue_word_end_indices(text: str, cue: str) -> list[int]:
    """Return 1-based word end indexes of each cue occurrence in tag-stripped spoken words."""
    words = [token.casefold() for token in word_tokens(_strip_non_spoken(text))]
    cue_words = [token.casefold() for token in word_tokens(_strip_non_spoken(cue))]
    if not words or not cue_words or len(cue_words) > len(words):
        return []
    found: list[int] = []
    width = len(cue_words)
    for index in range(len(words) - width + 1):
        if words[index:index + width] == cue_words:
            found.append(index + width)
    return found


def cue_occurrences(text: str, cue: str) -> int:
    """Count whole-word occurrences of cue in text after stripping [...] audio tags."""
    if not isinstance(text, str) or not isinstance(cue, str):
        return 0
    return len(_cue_word_end_indices(text, cue))


def estimate_cue_ms(text: str, cue: str, occurrence: int, speech_ms: int) -> int:
    occurrences = _cue_word_end_indices(text, cue)
    total = len(word_tokens(_strip_non_spoken(text)))
    if not occurrences or not total:
        return 0
    chosen = occurrences[min(max(occurrence, 1), len(occurrences)) - 1]
    return round(speech_ms * chosen / total)


def _resolve_single_alignment(alignment: dict, cue: str, occurrence: int) -> int | None:
    if not isinstance(alignment, dict):
        return None
    characters = alignment.get("characters")
    starts = alignment.get("character_start_times_seconds")
    ends = alignment.get("character_end_times_seconds")
    if not all(isinstance(item, list) for item in (characters, starts, ends)):
        return None
    if not characters or not (len(characters) == len(starts) == len(ends)):
        return None

    aligned_parts: list[str] = []
    char_ends: list = []
    for ch, end_val in zip(characters, ends):
        piece = str(ch)
        if not piece:
            continue
        aligned_parts.append(piece)
        char_ends.extend([end_val] * len(piece))
    aligned = "".join(aligned_parts)
    if not aligned:
        return None

    # Mask bracketed [...] audio tags with equal-length spaces so character indices stay aligned.
    masked = TTS_TAG_RE.sub(lambda match: " " * len(match.group(0)), aligned)
    masked = SSML_BREAK_RE.sub(lambda match: " " * len(match.group(0)), masked)

    spans = [
        (match.group(0), match.start(), match.end())
        for match in re.finditer(r"\w+(?:['’-]\w+)*", masked, re.UNICODE)
    ]
    words = [item[0].casefold() for item in spans]
    cue_words = [token.casefold() for token in word_tokens(_strip_non_spoken(cue))]
    if not cue_words or len(cue_words) > len(words):
        return None

    endings: list[int] = []
    width = len(cue_words)
    for index in range(len(words) - width + 1):
        if words[index:index + width] == cue_words:
            endings.append(spans[index + width - 1][2])
    if not endings or occurrence < 1 or occurrence > len(endings):
        return None

    char_end = endings[occurrence - 1]
    if char_end <= 0 or char_end > len(char_ends):
        return None
    value = char_ends[char_end - 1]
    if not is_number(value) or value < 0:
        return None
    return round(value * 1000)


def cue_ms_from_alignment(alignment_data: dict, cue: str, occurrence: int = 1) -> int | None:
    """Resolve cue end timestamp (ms) from raw alignment or {alignment, normalized_alignment}."""
    if not isinstance(alignment_data, dict) or not isinstance(cue, str) or not cue.strip():
        return None
    if not is_int(occurrence) or occurrence < 1:
        return None
    if "alignment" in alignment_data or "normalized_alignment" in alignment_data:
        primary = _resolve_single_alignment(alignment_data.get("alignment"), cue, occurrence)
        if primary is not None:
            return primary
        return _resolve_single_alignment(alignment_data.get("normalized_alignment"), cue, occurrence)
    return _resolve_single_alignment(alignment_data, cue, occurrence)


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


def escape_table_cell(value: str) -> str:
    cleaned = value.replace("\n", " ").strip()
    if not cleaned:
        return "-"
    return cleaned.replace("|", "\\|")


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


def path_is_inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def parse_script(path: Path) -> tuple[list[str], dict[str, dict], list[str]]:
    errors: list[str] = []
    order: list[str] = []
    scenes: dict[str, dict] = {}
    current = None
    in_fence = False
    scene_cols: int | None = None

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
            scene_cols = None
            if current in scenes:
                errors.append(f"script:{number}: duplicate scene heading {current}")
            order.append(current)
            scenes[current] = {"title": heading.group(2), "lines": []}
            continue
        if not line.lstrip().startswith("|"):
            continue
        cells = split_table_row(line)
        if cells == ["Line", "Spoken line", "Visual action", "On-screen text", "Tags"]:
            scene_cols = 5
            continue
        if cells == ["Line", "Spoken line", "Delivery", "Visual action", "On-screen text", "Tags"]:
            scene_cols = 6
            continue
        if cells and all(re.fullmatch(r":?-+:?", item) for item in cells):
            continue
        if len(cells) not in (5, 6):
            errors.append(f"script:{number}: screenplay row needs 5 or 6 columns")
            continue
        if scene_cols is not None and len(cells) != scene_cols:
            errors.append(f"script:{number}: screenplay row has {len(cells)} columns, expected {scene_cols}")
            continue
        if current is None:
            errors.append(f"script:{number}: screenplay row appears before a scene heading")
            continue
        if len(cells) == 6:
            line_id, spoken, delivery, visual, on_screen, tag_text = cells
        else:
            line_id, spoken, visual, on_screen, tag_text = cells
            delivery = ""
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
            "delivery": cell(delivery),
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


def render_script(plan: dict) -> str:
    meta = plan.get("meta") if isinstance(plan, dict) else {}
    title = meta.get("title") if isinstance(meta, dict) and isinstance(meta.get("title"), str) else "Untitled lesson"
    out = [f"# {title.strip()}", ""]
    scenes = plan.get("scenes") if isinstance(plan, dict) else []
    if not isinstance(scenes, list):
        return "\n".join(out)
    for scene in scenes:
        if not isinstance(scene, dict):
            continue
        scene_id = str(scene.get("id", "")).strip()
        scene_title = str(scene.get("title", "")).strip()
        out.append(f"## {scene_id}: {scene_title}")
        out.append("")
        out.append("| Line | Spoken line | Delivery | Visual action | On-screen text | Tags |")
        out.append("|---|---|---|---|---|---|")
        lines = scene.get("lines") if isinstance(scene.get("lines"), list) else []
        for line in lines:
            if not isinstance(line, dict):
                continue
            line_id = escape_table_cell(str(line.get("id", "")))
            spoken = escape_table_cell(str(line.get("text", "")))
            delivery = escape_table_cell(str(line.get("delivery") or ""))
            visual = escape_table_cell(str(line.get("visual", "")))
            on_screen = escape_table_cell(str(line.get("onScreen") or ""))
            tag_parts: list[str] = []
            evidence = line.get("evidence")
            if isinstance(evidence, list):
                tag_parts.extend(str(item).strip() for item in evidence if isinstance(item, str) and item.strip())
            kind = line.get("kind")
            if isinstance(kind, str) and kind in KINDS - {"claim"}:
                tag_parts.append(kind)
            tags = escape_table_cell(", ".join(tag_parts))
            out.append(f"| {line_id} | {spoken} | {delivery} | {visual} | {on_screen} | {tags} |")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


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


def spoken_prose_errors(
    text: str,
    where: str,
    *,
    is_tts: bool = False,
    model_id: str | None = None,
) -> tuple[list[str], list[str]]:
    """Validate spoken presenter prose. Returns (hard_errors, soft_warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    plain = re.sub(r"`([^`]*)`", r"\1", text)
    lower = plain.lower()

    if "<speak" in lower:
        errors.append(f"{where}: raw <speak> SSML is not allowed")
    if "<break" in lower:
        if not is_tts:
            errors.append(f"{where}: raw <break> SSML is not allowed in display text")
        elif isinstance(model_id, str) and (
            model_id.startswith("eleven_v4") or model_id.startswith("eleven_v3")
        ):
            errors.append(f"{where}: <break> SSML is unsupported on {model_id}; use [pause] or punctuation")

    if not is_tts and DISPLAY_AUDIO_TAG_RE.search(plain):
        errors.append(f"{where}: bracketed audio tags belong in ttsText, not display text")

    check_body = _strip_non_spoken(plain) if is_tts else plain

    if ";" in check_body:
        errors.append(f"{where}: replace the semicolon with a period, comma, or em dash")

    for match in re.finditer(r"\S+/\S+", check_body):
        token = match.group(0).strip(".,:;!?()\"'")
        if "/" in token:
            errors.append(f"{where}: replace slash token {token!r} with spoken words")

    for hit in AI_SLOP_RE.finditer(check_body):
        errors.append(f"{where}: replace AI-slop phrase {hit.group(0)!r} with plain spoken language")

    if not is_tts:
        for sentence in re.split(r"(?<=[.!?])\s+", check_body.strip()):
            count = len(word_tokens(sentence))
            if count > MAX_SPOKEN_SENTENCE_WARN:
                preview = sentence[:70]
                warnings.append(
                    f"{where}: sentence has {count} words (soft target <= {MAX_SPOKEN_SENTENCE_WARN}): {preview}"
                )
    return errors, warnings


def extract_prose(plan: dict) -> str:
    """Extract plain spoken display lines without strict-manual :::script wrappers."""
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
            lines.extend([line["text"].strip(), ""])
    return "\n".join(lines)


def extract_script_prose(script_path: Path) -> tuple[str, list[str], list[str]]:
    order, scenes, errors = parse_script(script_path)
    warnings: list[str] = []
    lines = ["# Spoken prose check", ""]
    for scene_id in order:
        for row in scenes.get(scene_id, {}).get("lines", []):
            where = f"script:{row['line']} {row['id']}"
            row_errors, row_warnings = spoken_prose_errors(row["text"], where, is_tts=False)
            errors.extend(row_errors)
            warnings.extend(row_warnings)
            lines.extend([row["text"].strip(), ""])
    return "\n".join(lines), errors, warnings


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
    min_cue_floor = min(CAPTION_MIN_MS, max(1, speech_ms))
    preferred_mins = [
        max(min_cue_floor, math.ceil(count * 60000 / CAPTION_WARN_WPM) if count >= 3 else min_cue_floor)
        for count in words
    ]
    hard_mins = [
        max(min_cue_floor, math.ceil(count * 60000 / CAPTION_MAX_WPM) if count >= 3 else min_cue_floor)
        for count in words
    ]
    available = max(1, available_ms)
    minimums = preferred_mins if sum(preferred_mins) <= available else hard_mins
    desired = [max(minimums[i], round(raw[i])) for i in range(len(chunks))]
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
    blocking_midpoints = sorted(
        item["midpointMs"]
        for item in timeline["transitions"]
        if item["kind"] != "cut" and not item.get("allowSpeechBridge", False)
    )
    cues: list[dict] = []
    for index, line in enumerate(flat_lines):
        speech_start = line["speechStartMs"]
        speech_end = line["speechEndMs"]
        speech_ms = speech_end - speech_start
        window_end = min(speech_end + CAPTION_MAX_TAIL_MS, timeline["durationMs"])
        if index + 1 < len(flat_lines):
            window_end = min(window_end, flat_lines[index + 1]["speechStartMs"])
        for midpoint in blocking_midpoints:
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
                "timestampMs": cursor,
                "confidence": None,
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


def build_timeline(plan, meta, presentation_out, sound_design_out, sfx_kit_map, scene_records, transitions):
    fps = meta.get("fps") if isinstance(meta, dict) and is_int(meta.get("fps")) and meta.get("fps") > 0 else 30

    def frame(ms: int) -> int:
        return round(ms * fps / 1000)

    total_ms = scene_records[-1]["endMs"] if scene_records else 0
    duration_frames = frame(total_ms)
    last_frame = max(0, duration_frames - 1)
    samples = {0, last_frame}
    sfx_events: list[dict] = []

    def add_sfx_event(sfx_id: str | None, base_frame: int, settle_frame: int, source: str) -> None:
        if not sfx_id or sfx_id not in sfx_kit_map:
            return
        kit_item = sfx_kit_map[sfx_id]
        timing = kit_item.get("timing", "cue")
        if timing == "anticipation":
            event_frame = max(0, base_frame - SFX_ANTICIPATION_FRAMES)
        elif timing == "settle":
            event_frame = max(0, settle_frame)
        else:
            event_frame = max(0, base_frame)
        sfx_events.append({
            "id": sfx_id,
            "file": kit_item.get("file"),
            "volumeDb": kit_item.get("volumeDb", -18),
            "frame": event_frame,
            "timing": timing,
            "source": source,
        })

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
                    "id", "text", "ttsText", "kind", "role", "delivery", "visualBeat",
                    "anchors", "startMs", "endMs", "speechStartMs", "speechEndMs",
                    "cueLandMs", "leadInMs", "holdAfterMs",
                )
            }
            if line.get("sfx"):
                line_copy["sfx"] = line["sfx"]
            cues_out = []
            for cue_idx, cue_item in enumerate(line["cues"]):
                cue_frame_val = frame(cue_item["cueLandMs"])
                cue_entry = {
                    "word": cue_item["word"],
                    "occurrence": cue_item["occurrence"],
                    "visual": cue_item["visual"],
                    "cueMs": cue_item["cueMs"],
                    "cueLandMs": cue_item["cueLandMs"],
                    "cueFrame": cue_frame_val,
                }
                if cue_item.get("sfx"):
                    cue_entry["sfx"] = cue_item["sfx"]
                    add_sfx_event(cue_item["sfx"], cue_frame_val, cue_frame_val, f"{line['id']}.cues[{cue_idx}]")
                cues_out.append(cue_entry)
            line_copy["cues"] = cues_out
            line_cue_frame = frame(line["cueLandMs"]) if line["cueLandMs"] is not None else None
            line_copy.update({
                "startFrame": frame(line["startMs"]),
                "endFrame": frame(line["endMs"]),
                "speechStartFrame": frame(line["speechStartMs"]),
                "speechEndFrame": frame(line["speechEndMs"]),
                "cueFrame": line_cue_frame,
            })
            if line.get("sfx"):
                base_f = line_cue_frame if line_cue_frame is not None else frame(line["speechStartMs"])
                add_sfx_event(line["sfx"], base_f, frame(line["speechEndMs"]), line["id"])
            scene_copy["lines"].append(line_copy)
        scenes_out.append(scene_copy)
        samples.add(frame(scene["startMs"]))
    transitions_out = []
    for transition in transitions:
        midpoint_ms = transition["previousEndMs"] - transition["ms"] // 2
        bridge_ms = transition["audioOverlapMs"]
        bridge_start_ms = midpoint_ms - bridge_ms // 2
        bridge_end_ms = bridge_start_ms + bridge_ms
        t_out = {
            "sceneId": transition["sceneId"],
            "kind": transition["kind"],
            "carrier": transition["carrier"],
            "ms": transition["ms"],
            "audioOverlapMs": bridge_ms,
            "allowSpeechBridge": transition["allowSpeechBridge"],
            "startMs": transition["previousEndMs"] - transition["ms"],
            "endMs": transition["previousEndMs"],
            "midpointMs": midpoint_ms,
            "midpointFrame": frame(midpoint_ms),
            "audioBridgeStartMs": bridge_start_ms,
            "audioBridgeEndMs": bridge_end_ms,
        }
        if transition.get("sfx"):
            t_out["sfx"] = transition["sfx"]
            add_sfx_event(
                transition["sfx"],
                frame(midpoint_ms),
                frame(transition["previousEndMs"]),
                f"{transition['sceneId']}.transitionIn",
            )
        transitions_out.append(t_out)
        samples.add(frame(midpoint_ms))
    samples = {min(max(0, value), last_frame) for value in samples}
    sfx_events.sort(key=lambda item: (item["frame"], item["source"]))
    meta_out = {
        key: meta.get(key)
        for key in ("slug", "title", "compositionId", "effort", "fps", "width", "height", "planningWpm")
    }
    return {
        "version": 3,
        "meta": meta_out,
        "presentation": presentation_out,
        "soundDesign": sound_design_out,
        "sfxEvents": sfx_events,
        "durationMs": total_ms,
        "durationFrames": duration_frames,
        "scenes": scenes_out,
        "transitions": transitions_out,
        "sampleFrames": sorted(samples),
    }


def validate(plan_path: Path, script_path: Path | None = None, stage: str = "deliver"):
    errors: list[str] = []
    warnings: list[str] = []

    def err(message: str) -> None:
        errors.append(message)

    def warn(message: str) -> None:
        warnings.append(message)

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
        return [f"plan: cannot read JSON: {exc}"], [], None
    if not isinstance(plan, dict):
        return ["plan: top level must be an object"], [], None
    for key in plan:
        if key not in TOP_LEVEL_KEYS:
            err(f"plan.{key} is not an allowed top-level field")
    if script_path is None or not script_path.is_file():
        err(f"script: file not found: {script_path}")

    version = plan.get("version")
    if version == 2:
        err(
            "plan.version is 2; upgrade to version 3 (add top-level 'presentation' with "
            "'chrome' and 'captionsMode', and 'captions.mode' when locked)"
        )
    elif version != 3:
        err("plan.version must be 3")

    meta = plan.get("meta")
    if not isinstance(meta, dict):
        err("plan.meta must be an object")
        meta = {}
    check_keys(meta, META_KEYS, "meta")
    for key in ("slug", "title", "compositionId"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            err(f"meta.{key} must be a non-empty string")
    if not isinstance(meta.get("effort"), str) or meta["effort"] not in EFFORTS:
        err("meta.effort must be 'low', 'medium', 'high', or 'ultra'")
    effort_value = meta.get("effort") if isinstance(meta.get("effort"), str) else ""
    for key in ("fps", "width", "height", "planningWpm"):
        if not is_int(meta.get(key)) or meta[key] <= 0:
            err(f"meta.{key} must be a positive integer")
    planning_wpm = meta["planningWpm"] if is_int(meta.get("planningWpm")) and meta["planningWpm"] > 0 else 150

    if re.search(r"ELEVENLABS_API_KEY\s*=", raw_plan) or '"apiKey"' in raw_plan:
        err("plan: secret-like API key content is not allowed")

    narration = plan.get("narration")
    if not isinstance(narration, dict):
        err("narration must be an object")
        narration = {}
    check_keys(narration, NARRATION_KEYS, "narration")
    provider = narration.get("provider")
    model_id: str | None = None
    if provider not in ("off", "elevenlabs"):
        err("narration.provider must be 'off' or 'elevenlabs'")
    if provider == "off":
        for key in (
            "envFile", "voiceId", "voiceName", "voiceNotes", "modelId",
            "languageCode", "outputFormat", "normalization", "pronunciationDictionary",
            "stitching", "audioEffects",
        ):
            if narration.get(key) is not None:
                err(f"narration.{key} must be null when provider is 'off'")
        settings = narration.get("settings", {})
        if not isinstance(settings, dict) or settings:
            err("narration.settings must be an empty object when provider is 'off'")
        config_hash = None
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
        model_id = narration.get("modelId") if isinstance(narration.get("modelId"), str) else None
        if narration.get("normalization") not in ("auto", "on", "off"):
            err("narration.normalization must be 'auto', 'on', or 'off'")
        for opt_key in ("voiceName", "voiceNotes", "languageCode"):
            val = narration.get(opt_key)
            if val is not None and (not isinstance(val, str) or not val.strip()):
                err(f"narration.{opt_key} must be null or a non-empty string")
        stitching = narration.get("stitching")
        if stitching is not None and (not isinstance(stitching, str) or stitching not in STITCHING_MODES):
            err("narration.stitching must be 'auto', 'text', 'off', or null")
        audio_effects = narration.get("audioEffects")
        if audio_effects is not None and not isinstance(audio_effects, dict):
            err("narration.audioEffects must be an object or null")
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

    presentation = plan.get("presentation")
    if not isinstance(presentation, dict):
        err("plan.presentation must be an object with 'chrome' and 'captionsMode'")
        presentation = {}
    check_keys(presentation, PRESENTATION_KEYS, "presentation")
    chrome = presentation.get("chrome")
    if not isinstance(chrome, str) or chrome not in CHROME_MODES:
        err("presentation.chrome must be 'none' (clean-frame zero-HUD contract)")
        chrome = "none"
    captions_mode = presentation.get("captionsMode")
    if not isinstance(captions_mode, str) or captions_mode not in CAPTIONS_MODES:
        err("presentation.captionsMode must be 'sidecar' or 'burned'")
        captions_mode = None
    elif provider == "off" and captions_mode != "burned":
        err("presentation.captionsMode must be 'burned' when narration.provider is 'off'")
    style_brief = presentation.get("styleBrief")
    if style_brief is not None and (not isinstance(style_brief, str) or not style_brief.strip()):
        err("presentation.styleBrief must be a non-empty string when present")
    presentation_out = {"chrome": chrome, "captionsMode": captions_mode}
    if isinstance(style_brief, str) and style_brief.strip():
        presentation_out["styleBrief"] = style_brief.strip()

    sound_design_raw = plan.get("soundDesign")
    sound_design_mode = "off"
    sfx_kit_map: dict[str, dict] = {}
    sound_design_out: dict = {"mode": "off"}
    if sound_design_raw is not None:
        if not isinstance(sound_design_raw, dict):
            err("plan.soundDesign must be an object or null")
        else:
            check_keys(sound_design_raw, SOUND_DESIGN_KEYS, "soundDesign")
            sd_mode = sound_design_raw.get("mode")
            if not isinstance(sd_mode, str) or sd_mode not in SOUND_DESIGN_MODES:
                err("soundDesign.mode must be 'minimal' or 'off'")
            else:
                sound_design_mode = sd_mode
                sound_design_out = {"mode": sd_mode}
            room_tone = sound_design_raw.get("roomTone")
            if room_tone is not None:
                if not isinstance(room_tone, dict):
                    err("soundDesign.roomTone must be an object or null")
                else:
                    check_keys(room_tone, ROOM_TONE_KEYS, "soundDesign.roomTone")
                    rt_prompt = room_tone.get("prompt")
                    if sound_design_mode == "minimal" and (not isinstance(rt_prompt, str) or not rt_prompt.strip()):
                        err("soundDesign.roomTone.prompt must be a non-empty string")
                    elif rt_prompt is not None and (not isinstance(rt_prompt, str) or not rt_prompt.strip()):
                        err("soundDesign.roomTone.prompt must be a non-empty string when present")
                    rt_model = room_tone.get("modelId")
                    if rt_model is not None and (not isinstance(rt_model, str) or not rt_model.strip()):
                        err("soundDesign.roomTone.modelId must be a non-empty string or null")
                    rt_vol = room_tone.get("volumeDb", -22)
                    if not is_number(rt_vol):
                        err("soundDesign.roomTone.volumeDb must be a finite number")
                        rt_vol = -22
                    rt_loop = room_tone.get("loop", True)
                    if not isinstance(rt_loop, bool):
                        err("soundDesign.roomTone.loop must be true or false")
                        rt_loop = True
                    rt_dur = room_tone.get("durationSeconds")
                    if rt_dur is not None and (not is_number(rt_dur) or rt_dur < 0.5 or rt_dur > 30.0):
                        err("soundDesign.roomTone.durationSeconds must be between 0.5 and 30.0")
                    rt_inf = room_tone.get("promptInfluence")
                    if rt_inf is not None and (not is_number(rt_inf) or rt_inf < 0 or rt_inf > 1):
                        err("soundDesign.roomTone.promptInfluence must be between 0 and 1")
                    rt_file = room_tone.get("file")
                    if rt_file is not None:
                        rt_path = safe_relative(base, rt_file)
                        if rt_path is None:
                            err("soundDesign.roomTone.file must be a relative path inside the run folder")
                        elif sound_design_mode == "minimal" and stage == "deliver":
                            if not rt_path.is_file():
                                err(f"soundDesign.roomTone.file not found: {rt_file}")
                            elif rt_path.stat().st_size == 0:
                                err(f"soundDesign.roomTone.file is empty: {rt_file}")
                    elif sound_design_mode == "minimal" and stage == "deliver":
                        err("soundDesign.roomTone.file is required at deliver stage when roomTone is configured")
                    if sound_design_mode == "minimal":
                        sound_design_out["roomTone"] = {
                            "file": rt_file,
                            "volumeDb": rt_vol,
                            "loop": rt_loop,
                        }
            kit = sound_design_raw.get("kit")
            if kit is not None:
                if not isinstance(kit, list):
                    err("soundDesign.kit must be a list of SFX definitions")
                else:
                    kit_out: list[dict] = []
                    for k_idx, item in enumerate(kit):
                        k_where = f"soundDesign.kit[{k_idx}]"
                        if not isinstance(item, dict):
                            err(f"{k_where} must be an object")
                            continue
                        check_keys(item, SFX_KIT_KEYS, k_where)
                        k_id = item.get("id")
                        if not isinstance(k_id, str) or not k_id.strip():
                            err(f"{k_where}.id must be a non-empty string")
                            continue
                        if k_id in sfx_kit_map:
                            err(f"soundDesign.kit: duplicate SFX id {k_id!r}")
                            continue
                        k_prompt = item.get("prompt")
                        if not isinstance(k_prompt, str) or not k_prompt.strip():
                            err(f"{k_where}.prompt must be a non-empty string")
                        k_model = item.get("modelId")
                        if k_model is not None and (not isinstance(k_model, str) or not k_model.strip()):
                            err(f"{k_where}.modelId must be a non-empty string or null")
                        k_dur = item.get("durationSeconds")
                        if k_dur is not None and (not is_number(k_dur) or k_dur < 0.5 or k_dur > 30.0):
                            err(f"{k_where}.durationSeconds must be between 0.5 and 30.0")
                        k_loop = item.get("loop")
                        if k_loop is not None and not isinstance(k_loop, bool):
                            err(f"{k_where}.loop must be true or false")
                        k_inf = item.get("promptInfluence")
                        if k_inf is not None and (not is_number(k_inf) or k_inf < 0 or k_inf > 1):
                            err(f"{k_where}.promptInfluence must be between 0 and 1")
                        k_vol = item.get("volumeDb", -18)
                        if not is_number(k_vol):
                            err(f"{k_where}.volumeDb must be a finite number")
                            k_vol = -18
                        k_timing = item.get("timing", "cue")
                        if not isinstance(k_timing, str) or k_timing not in SFX_TIMINGS:
                            err(f"{k_where}.timing must be 'cue', 'anticipation', or 'settle'")
                            k_timing = "cue"
                        k_file = item.get("file")
                        if k_file is not None:
                            k_path = safe_relative(base, k_file)
                            if k_path is None:
                                err(f"{k_where}.file must be a relative path inside the run folder")
                            elif sound_design_mode == "minimal" and stage == "deliver":
                                if not k_path.is_file():
                                    err(f"{k_where}.file not found: {k_file}")
                                elif k_path.stat().st_size == 0:
                                    err(f"{k_where}.file is empty: {k_file}")
                        elif sound_design_mode == "minimal" and stage == "deliver":
                            err(f"{k_where}.file is required at deliver stage when soundDesign.mode is 'minimal'")
                        entry = {
                            "id": k_id,
                            "file": k_file,
                            "volumeDb": k_vol,
                            "timing": k_timing,
                        }
                        sfx_kit_map[k_id] = entry
                        kit_out.append(entry)
                    if sound_design_mode == "minimal":
                        sound_design_out["kit"] = kit_out

    def check_sfx_ref(raw_sfx, where: str) -> str | None:
        if raw_sfx is None:
            return None
        if not isinstance(raw_sfx, str) or not raw_sfx.strip():
            err(f"{where}.sfx must be a non-empty string or null")
            return None
        if sound_design_mode != "minimal":
            err(f"{where}.sfx requires soundDesign.mode 'minimal'")
            return None
        if raw_sfx not in sfx_kit_map:
            err(f"{where}.sfx {raw_sfx!r} is not listed in soundDesign.kit")
            return None
        return raw_sfx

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

    # Optional canonical Knowledge Spine linkage (spinePath -> spine.json + linked exports.json)
    spine_claims: dict[str, dict] | None = None
    spine_concepts: set[str] | None = None
    spine_sources: set[str] | None = None
    exports_claims: dict[str, dict] | None = None
    spine_path_raw = plan.get("spinePath")
    if spine_path_raw is not None:
        if not isinstance(spine_path_raw, str) or not spine_path_raw.strip():
            err("plan.spinePath must be a non-empty string or null")
        else:
            sp_candidate = Path(spine_path_raw.strip())
            spine_file = sp_candidate.resolve() if sp_candidate.is_absolute() else (base / sp_candidate).resolve()
            if not spine_file.is_file():
                err(f"spinePath: spine.json not found: {spine_path_raw}")
            else:
                try:
                    spine_doc = json.loads(spine_file.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError) as exc:
                    err(f"spinePath: cannot read spine.json: {exc}")
                else:
                    if not isinstance(spine_doc, dict) or spine_doc.get("version") != SPINE_VERSION:
                        err(f"spinePath: spine.json must be an object with version {SPINE_VERSION}")
                    else:
                        spine_claims = {
                            c["id"]: c
                            for c in spine_doc.get("claims", [])
                            if isinstance(c, dict) and isinstance(c.get("id"), str) and c["id"].strip()
                        }
                        spine_concepts = {
                            c["id"]
                            for c in spine_doc.get("concepts", [])
                            if isinstance(c, dict) and isinstance(c.get("id"), str) and c["id"].strip()
                        } | {
                            sym["id"]
                            for sym in spine_doc.get("symbols", [])
                            if isinstance(sym, dict) and isinstance(sym.get("id"), str) and sym["id"].strip()
                        }
                        spine_sources = {
                            s["id"]
                            for s in spine_doc.get("sources", [])
                            if isinstance(s, dict) and isinstance(s.get("id"), str) and s["id"].strip()
                        }
                        model_cfg = spine_doc.get("model")
                        if isinstance(model_cfg, dict) and isinstance(model_cfg.get("exportsPath"), str) and model_cfg["exportsPath"].strip():
                            exp_raw = Path(model_cfg["exportsPath"].strip())
                            exp_file = exp_raw.resolve() if exp_raw.is_absolute() else (spine_file.parent / exp_raw).resolve()
                            if exp_file.is_file():
                                try:
                                    exp_doc = json.loads(exp_file.read_text(encoding="utf-8"))
                                except (OSError, json.JSONDecodeError) as exc:
                                    err(f"spinePath: cannot read exports.json: {exc}")
                                else:
                                    raw_exp_claims = exp_doc.get("claims") if isinstance(exp_doc, dict) else None
                                    if isinstance(raw_exp_claims, dict):
                                        exports_claims = {
                                            k: v if isinstance(v, dict) else {}
                                            for k, v in raw_exp_claims.items()
                                            if isinstance(k, str)
                                        }
                                    elif isinstance(raw_exp_claims, list):
                                        exports_claims = {
                                            item["id"]: item
                                            for item in raw_exp_claims
                                            if isinstance(item, dict) and isinstance(item.get("id"), str)
                                        }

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
            if spine_claims is not None:
                if prefix == "claim":
                    if value not in spine_claims:
                        err(f"{where}: {token!r} is not listed in spine.json claims")
                    elif exports_claims is not None:
                        c_obj = spine_claims[value]
                        exp_key = c_obj.get("exportKey") or value
                        needs_export = bool(c_obj.get("exportKey")) or c_obj.get("kind") == "computed"
                        if needs_export and exp_key not in exports_claims:
                            err(f"{where}: {token!r} (exportKey {exp_key!r}) is missing from exports.json claims")
                        elif exp_key in exports_claims and exports_claims[exp_key].get("passed") is False:
                            err(f"{where}: {token!r} failed verification in exports.json")
                elif prefix == "ledger" and spine_concepts is not None and value not in spine_concepts:
                    err(f"{where}: {token!r} is not listed in spine.json concepts or symbols")
                elif prefix == "source" and spine_sources is not None and value not in spine_sources:
                    err(f"{where}: {token!r} is not listed in spine.json sources")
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

    continuity = plan.get("continuity", [])
    continuity_ids: set[str] = set()
    if not isinstance(continuity, list):
        err("continuity must be a list of entities")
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
        checks = chapter.get("checkLineIds", [])
        if not isinstance(checks, list) or any(not isinstance(item, str) or not item.strip() for item in checks):
            err(f"chapter {chapter_id}.checkLineIds must be a list of line IDs (may be empty)")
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
        cap_mode = captions_cfg.get("mode")
        if not isinstance(cap_mode, str) or cap_mode not in CAPTIONS_MODES:
            err("captions.mode must be 'sidecar' or 'burned'")
        elif captions_mode is not None and cap_mode != captions_mode:
            err(f"captions.mode ({cap_mode!r}) must match presentation.captionsMode ({captions_mode!r})")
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
        err("delivery needs captions (mode, json, srt)")
    if stage == "lock" and captions_cfg is None:
        err("lock stage needs captions (mode, json, srt)")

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
        enter = scene.get("enter", {})
        exit_state = scene.get("exit", {})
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
        allow_speech_bridge = False
        transition_sfx: str | None = None
        scene_sfx_count = 0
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
            if carrier is None and ((reset and transition_kind == "cut") or (not continuity_ids and transition_kind == "cut")):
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
            raw_bridge = transition.get("allowSpeechBridge")
            if raw_bridge is None:
                allow_speech_bridge = bool(
                    transition_kind in SPEECH_BRIDGE_DEFAULT_KINDS and not reset
                )
            elif isinstance(raw_bridge, bool):
                allow_speech_bridge = raw_bridge
            else:
                err(f"{scene_id}: transitionIn.allowSpeechBridge must be true or false")
                allow_speech_bridge = False
            transition_sfx = check_sfx_ref(transition.get("sfx"), f"{scene_id}.transitionIn")
            if transition_sfx:
                scene_sfx_count += 1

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
                tts_numbers = re.findall(r"\d+(?:\.\d+)?", _strip_non_spoken(tts_text))
                if text_numbers and tts_numbers and not set(tts_numbers).issubset(set(text_numbers)):
                    err(f"{line_id}: ttsText contains a number absent from text")

            if "evidence" not in line:
                err(f"{line_id}.evidence is required")
            evidence = check_evidence_list(line.get("evidence", []), f"{line_id}.evidence")
            if line_kind == "claim" and not evidence:
                err(f"{line_id}: a claim line needs at least one evidence tag")

            delivery = line.get("delivery", "")
            if delivery is None:
                delivery = ""
            elif not isinstance(delivery, str):
                err(f"{line_id}.delivery must be a string when present")
                delivery = ""

            visual_beat = line.get("visualBeat")
            if visual_beat is not None and (not isinstance(visual_beat, str) or visual_beat not in VISUAL_BEATS):
                err(f"{line_id}.visualBeat must be one of {sorted(VISUAL_BEATS)}")
                visual_beat = None

            on_screen = line.get("onScreen", "")
            if on_screen is None:
                on_screen = ""
            elif not isinstance(on_screen, str):
                err(f"{line_id}.onScreen must be a string, possibly empty")
                on_screen = ""
            check_evidence_list(line.get("onScreenEvidence", []), f"{line_id}.onScreenEvidence")

            visual = line.get("visual")
            if not isinstance(visual, str) or not visual.strip():
                err(f"{line_id}.visual must be a non-empty string")
            for opt_str_key in ("stateChange", "invariant"):
                opt_val = line.get(opt_str_key, "")
                if opt_val is not None and not isinstance(opt_val, str):
                    err(f"{line_id}.{opt_str_key} must be a string when present")

            raw_cue = line.get("cue")
            if raw_cue is None:
                cue = ""
            elif isinstance(raw_cue, str):
                cue = raw_cue.strip()
            else:
                err(f"{line_id}.cue must be a string or null")
                cue = ""
            occurrence = line.get("cueOccurrence", 1)
            if not is_int(occurrence) or occurrence < 1:
                err(f"{line_id}.cueOccurrence must be a positive integer")
                occurrence = 1
            if cue:
                count_occ = cue_occurrences(tts_text, cue)
                if count_occ == 0:
                    err(f"{line_id}: cue {cue!r} does not occur as whole words in ttsText")
                elif occurrence > count_occ:
                    err(f"{line_id}.cueOccurrence {occurrence} exceeds {count_occ} occurrences of {cue!r}")

            raw_cues = line.get("cues", [])
            parsed_cues: list[dict] = []
            if raw_cues is None:
                raw_cues = []
            if not isinstance(raw_cues, list):
                err(f"{line_id}.cues must be a list of cue objects")
                raw_cues = []
            for cue_idx, item in enumerate(raw_cues):
                cue_where = f"{line_id}.cues[{cue_idx}]"
                if not isinstance(item, dict):
                    err(f"{cue_where} must be an object")
                    continue
                check_keys(item, CUE_ITEM_KEYS, cue_where)
                c_word = item.get("word")
                if not isinstance(c_word, str) or not c_word.strip():
                    err(f"{cue_where}.word must be a non-empty string")
                    continue
                c_occ = item.get("occurrence", 1)
                if not is_int(c_occ) or c_occ < 1:
                    err(f"{cue_where}.occurrence must be a positive integer")
                    c_occ = 1
                c_visual = item.get("visual", "")
                if c_visual is None:
                    c_visual = ""
                elif not isinstance(c_visual, str):
                    err(f"{cue_where}.visual must be a string when present")
                    c_visual = ""
                c_found = cue_occurrences(tts_text, c_word)
                if c_found == 0:
                    err(f"{cue_where}: word {c_word!r} does not occur as whole words in ttsText")
                elif c_occ > c_found:
                    err(f"{cue_where}.occurrence {c_occ} exceeds {c_found} occurrences of {c_word!r}")
                c_sfx = check_sfx_ref(item.get("sfx"), cue_where)
                if c_sfx:
                    scene_sfx_count += 1
                parsed_cues.append({"word": c_word.strip(), "occurrence": c_occ, "visual": c_visual, "sfx": c_sfx})

            line_sfx = check_sfx_ref(line.get("sfx"), line_id)
            if line_sfx:
                scene_sfx_count += 1

            anchors = line.get("anchors", [])
            if anchors is None:
                anchors = []
            if not isinstance(anchors, list) or any(not isinstance(item, str) for item in anchors):
                err(f"{line_id}.anchors must be a list of continuity ids")
                anchors = []
            elif len(set(anchors)) != len(anchors):
                err(f"{line_id}.anchors contains duplicates")
            for anchor in anchors:
                if anchor not in continuity_ids:
                    err(f"{line_id}: anchor {anchor!r} is not a continuity id")
                elif not ((enter and anchor in enter) or (exit_state and anchor in exit_state)):
                    err(f"{line_id}: anchor {anchor!r} must appear in the scene enter or exit state")

            if "leadInMs" not in line:
                err(f"{line_id}.leadInMs is required")
            lead_in = line.get("leadInMs", 0)
            if not is_int(lead_in) or lead_in < 0:
                err(f"{line_id}.leadInMs must be a non-negative integer")
                lead_in = 0
            if "holdAfterMs" not in line:
                err(f"{line_id}.holdAfterMs is required")
            hold_after = line.get("holdAfterMs", 0)
            if not is_int(hold_after) or hold_after < 0:
                err(f"{line_id}.holdAfterMs must be a non-negative integer")
                hold_after = 0
            if role == "check" and hold_after < CHECK_MIN_HOLD_MS:
                err(f"{line_id}: check lines need holdAfterMs >= {CHECK_MIN_HOLD_MS}")
            framing = line.get("framing")
            if framing is not None and (not isinstance(framing, str) or not framing.strip()):
                err(f"{line_id}.framing must be a non-empty string when present")

            t_errs, t_warns = spoken_prose_errors(text, f"{line_id}.text", is_tts=False, model_id=model_id)
            errors.extend(t_errs)
            warnings.extend(t_warns)
            if tts_text != text:
                tts_errs, tts_warns = spoken_prose_errors(tts_text, f"{line_id}.ttsText", is_tts=True, model_id=model_id)
                errors.extend(tts_errs)
                warnings.extend(tts_warns)

            if "narration" not in line:
                err(f"{line_id}.narration is required (use null before generation)")
            line_narration = line.get("narration")
            measured_ms = None
            cue_ms = None
            cue_ms_list: list[int] | None = None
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

                    alignment_doc = None
                    align_path = safe_relative(base, line_narration.get("alignmentFile"))
                    if align_path is None:
                        err(f"{line_id}: narration.alignmentFile must be a relative path inside the run folder")
                    elif not align_path.is_file():
                        err(f"{line_id}: alignment file not found: {line_narration.get('alignmentFile')}")
                    else:
                        try:
                            loaded_doc = json.loads(align_path.read_text(encoding="utf-8"))
                            if not isinstance(loaded_doc, dict) or (
                                not isinstance(loaded_doc.get("alignment"), dict)
                                and not isinstance(loaded_doc.get("characters"), list)
                            ):
                                raise ValueError("alignment object is missing")
                            alignment_doc = loaded_doc
                        except (OSError, json.JSONDecodeError, ValueError) as exc:
                            err(f"{line_id}: alignment file is invalid: {exc}")
                            alignment_doc = None

                    req_id = line_narration.get("requestId")
                    if req_id is not None and (not isinstance(req_id, str) or not req_id.strip()):
                        err(f"{line_id}: narration.requestId must be a non-empty string or null")
                    gen_at = line_narration.get("generatedAt")
                    if gen_at is not None and (not isinstance(gen_at, str) or not gen_at.strip()):
                        err(f"{line_id}: narration.generatedAt must be a non-empty ISO string or null")

                    measured_ms = line_narration.get("measuredMs")
                    if not is_int(measured_ms) or measured_ms <= 0:
                        err(f"{line_id}: narration.measuredMs must be a positive integer")
                        measured_ms = None

                    raw_cue_ms = line_narration.get("cueMs")
                    if cue:
                        if not is_int(raw_cue_ms) or raw_cue_ms < 0:
                            err(f"{line_id}: narration.cueMs must be a non-negative integer")
                        elif measured_ms is not None and raw_cue_ms > measured_ms:
                            err(f"{line_id}: narration.cueMs cannot exceed measuredMs")
                        else:
                            cue_ms = raw_cue_ms
                        if alignment_doc is not None and cue_ms is not None:
                            expected_cue = cue_ms_from_alignment(alignment_doc, cue, occurrence)
                            if expected_cue is None:
                                err(f"{line_id}: alignment cannot resolve cue {cue!r}")
                            elif cue_ms != expected_cue:
                                err(
                                    f"{line_id}: narration.cueMs {cue_ms} does not match alignment "
                                    f"{expected_cue} for cue {cue!r}; run narrate.py --sync-cues"
                                )
                    elif raw_cue_ms is not None:
                        err(f"{line_id}: narration.cueMs must be null or omitted when line.cue is empty")

                    raw_cue_ms_list = line_narration.get("cueMsList")
                    if parsed_cues:
                        if not isinstance(raw_cue_ms_list, list) or len(raw_cue_ms_list) != len(parsed_cues):
                            err(f"{line_id}: narration.cueMsList must have {len(parsed_cues)} entries matching line.cues")
                        else:
                            valid_list: list[int] = []
                            for c_idx, (c_val, c_spec) in enumerate(zip(raw_cue_ms_list, parsed_cues)):
                                if not is_int(c_val) or c_val < 0:
                                    err(f"{line_id}: narration.cueMsList[{c_idx}] must be a non-negative integer")
                                    valid_list.append(0)
                                    continue
                                if measured_ms is not None and c_val > measured_ms:
                                    err(f"{line_id}: narration.cueMsList[{c_idx}] cannot exceed measuredMs")
                                valid_list.append(c_val)
                                if alignment_doc is not None:
                                    expected_multi = cue_ms_from_alignment(
                                        alignment_doc, c_spec["word"], c_spec["occurrence"]
                                    )
                                    if expected_multi is None:
                                        err(f"{line_id}: alignment cannot resolve cues[{c_idx}] {c_spec['word']!r}")
                                    elif c_val != expected_multi:
                                        err(
                                            f"{line_id}: narration.cueMsList[{c_idx}] {c_val} does not match alignment "
                                            f"{expected_multi} for {c_spec['word']!r}; run narrate.py --sync-cues"
                                        )
                            cue_ms_list = valid_list
                    elif raw_cue_ms_list is not None and raw_cue_ms_list != []:
                        err(f"{line_id}: narration.cueMsList must be empty or omitted when line.cues is empty")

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
                cue_rel = (
                    cue_ms
                    if cue and cue_ms is not None
                    else (estimate_cue_ms(tts_text, cue, occurrence, speech_ms) if cue else None)
                )
            else:
                spoken_words = len(word_tokens(_strip_non_spoken(tts_text)))
                speech_ms = max(400, round(spoken_words * 60000 / planning_wpm))
                cue_rel = estimate_cue_ms(tts_text, cue, occurrence, speech_ms) if cue else None

            speech_start = cursor + lead_in
            speech_end = speech_start + speech_ms
            line_end = speech_end + hold_after

            if speech_ms > VISUAL_DROUGHT_WARN_MS and not parsed_cues:
                warn(
                    f"{line_id}: speech duration {speech_ms} ms exceeds {VISUAL_DROUGHT_WARN_MS} ms "
                    "with zero cues[]; add timed visual cues every 4-7s to avoid static frames"
                )

            resolved_cues: list[dict] = []
            for c_idx, c_spec in enumerate(parsed_cues):
                if cue_ms_list is not None and c_idx < len(cue_ms_list):
                    c_rel = cue_ms_list[c_idx]
                else:
                    c_rel = estimate_cue_ms(tts_text, c_spec["word"], c_spec["occurrence"], speech_ms)
                resolved_cues.append({
                    "word": c_spec["word"],
                    "occurrence": c_spec["occurrence"],
                    "visual": c_spec["visual"],
                    "sfx": c_spec.get("sfx"),
                    "cueMs": c_rel,
                    "cueLandMs": speech_start + c_rel,
                })

            record = {
                "id": line_id,
                "text": text,
                "ttsText": tts_text,
                "kind": line_kind,
                "role": role,
                "delivery": delivery,
                "visualBeat": visual_beat,
                "sfx": line_sfx,
                "anchors": anchors,
                "cues": resolved_cues,
                "chapter": chapter_id,
                "sceneId": scene_id,
                "startMs": cursor,
                "endMs": line_end,
                "speechStartMs": speech_start,
                "speechEndMs": speech_end,
                "cueLandMs": speech_start + cue_rel if cue_rel is not None else None,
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

        if scene_sfx_count > MAX_SCENE_SFX_WARN:
            warn(
                f"{scene_id}: triggers {scene_sfx_count} micro-SFX (> {MAX_SCENE_SFX_WARN} per scene); "
                "restrain SFX so presenter voice stays primary"
            )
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
                    "allowSpeechBridge": allow_speech_bridge,
                    "sfx": transition_sfx,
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

    line_order = {line_id: index for index, line_id in enumerate(line_map)}
    total_line_count = len(line_order)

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
            elif line_order[check_id] >= total_line_count - 1:
                err(f"chapter {chapter_id}: check line {check_id} needs a following answer/payoff line")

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
        if transition["kind"] != "cut" and not transition["allowSpeechBridge"]:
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

    if total_ms > 0 and speech_records:
        total_speech_ms = sum(end - start for start, end, _ in speech_records)
        dead_air_ratio = max(0.0, (total_ms - total_speech_ms) / total_ms)
        if dead_air_ratio > DEAD_AIR_WARN_RATIO:
            warn(
                f"pacing: dead-air ratio is {dead_air_ratio * 100:.1f}% (> {int(DEAD_AIR_WARN_RATIO * 100)}%); "
                "tighten leadInMs/holdAfterMs for presenter flow"
            )

    # Native ultra effort soft reminder: concrete analogies + explicit boundaries
    all_lines_flat = [line for sc in scene_records for line in sc["lines"]]
    if effort_value == "ultra" and all_lines_flat:
        kinds_present = {line.get("kind") for line in all_lines_flat}
        missing_ultra = [k for k in ("analogy", "boundary") if k not in kinds_present]
        if missing_ultra:
            warn(
                f"ultra: plan has zero {'/'.join(missing_ultra)} line(s); "
                "ultra effort builds from zero assumed background with concrete analogies and explicit boundaries"
            )

    # Guided (non-brittle) Delivery soft diagnostics: never hard-error on custom wording
    if all_lines_flat:
        blank_delivery = sum(1 for line in all_lines_flat if not (line.get("delivery") or "").strip())
        if provider == "elevenlabs" and blank_delivery > len(all_lines_flat) / 2:
            warn(
                f"delivery: {blank_delivery}/{len(all_lines_flat)} narrated lines have blank delivery; "
                "add vocal intent cues (e.g. hook/curious, lean-in/quiet, payoff/grounded)"
            )
        run_val = ""
        run_len = 0
        warned_runs: set[str] = set()
        for line in all_lines_flat:
            norm_deliv = normalize(line.get("delivery") or "").casefold()
            if norm_deliv and norm_deliv == run_val:
                run_len += 1
                if run_len == DELIVERY_MONOTONY_RUN_WARN and norm_deliv not in warned_runs:
                    warned_runs.add(norm_deliv)
                    warn(
                        f"delivery: {run_len}+ consecutive lines repeat {norm_deliv!r}; "
                        "vary vocal pace, volume, or tonality across beats"
                    )
            else:
                run_val = norm_deliv
                run_len = 1 if norm_deliv else 0

    timeline = (
        build_timeline(plan, meta, presentation_out, sound_design_out, sfx_kit_map, scene_records, transitions)
        if scene_records
        else None
    )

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
            blocking_mids = [
                item["previousEndMs"] - item["ms"] // 2
                for item in transitions
                if item["kind"] != "cut" and not item["allowSpeechBridge"]
            ]
            previous_end = None
            by_line: dict[str, list[dict]] = {}
            for index, cue_item in enumerate(cues):
                where = f"captions[{index}]"
                if not isinstance(cue_item, dict):
                    err(f"{where} must be an object")
                    continue
                line_id = cue_item.get("lineId")
                cue_text = cue_item.get("text")
                cue_start, cue_end = cue_item.get("startMs"), cue_item.get("endMs")
                timestamp_ms = cue_item.get("timestampMs")
                confidence = cue_item.get("confidence")
                if not isinstance(line_id, str) or line_id not in lines_timeline:
                    err(f"{where}.lineId does not match a plan line")
                    continue
                if not isinstance(cue_text, str) or not cue_text.strip():
                    err(f"{where}.text must be non-empty")
                    continue
                if not is_int(cue_start) or not is_int(cue_end) or cue_end <= cue_start or cue_start < 0:
                    err(f"{where}: startMs and endMs must be integers with endMs > startMs >= 0")
                    continue
                if not is_int(timestamp_ms) or timestamp_ms != cue_start:
                    err(f"{where}: timestampMs must equal startMs for @remotion/captions compatibility")
                if confidence is not None and (not is_number(confidence) or confidence < 0 or confidence > 1):
                    err(f"{where}: confidence must be null or a number between 0 and 1")
                line = lines_timeline[line_id]
                line_speech_ms = line["speechEndMs"] - line["speechStartMs"]
                if cue_start < line["speechStartMs"] or cue_end > line["speechEndMs"] + CAPTION_MAX_TAIL_MS:
                    err(f"{where}: cue lies outside the speech window plus {CAPTION_MAX_TAIL_MS} ms for {line_id}")
                if timeline is not None and cue_end > timeline["durationMs"]:
                    err(f"{where}: cue ends after video duration {timeline['durationMs']} ms")
                if previous_end is not None and cue_start < previous_end:
                    err(f"{where}: cues overlap or are out of order")
                previous_end = cue_end
                for midpoint in blocking_mids:
                    if cue_start < midpoint < cue_end:
                        err(f"{where}: cue straddles transition midpoint {midpoint} ms")
                duration = cue_end - cue_start
                min_allowed_ms = min(CAPTION_MIN_MS, max(1, line_speech_ms))
                if duration < min_allowed_ms:
                    err(f"{where}: cue is shorter than {min_allowed_ms} ms")
                cue_lines = cue_text.splitlines()
                if len(cue_lines) > CAPTION_MAX_LINES or any(len(item) > CAPTION_MAX_LINE_CHARS for item in cue_lines):
                    err(f"{where}: cue exceeds {CAPTION_MAX_LINES} lines of {CAPTION_MAX_LINE_CHARS} characters")
                word_count = len(re.findall(r"\S+", cue_text))
                if word_count >= 3:
                    wpm = word_count * 60000 / duration
                    if word_count >= 4 and wpm > CAPTION_MAX_WPM:
                        err(f"{where}: reading rate ({wpm:.0f} WPM) exceeds {CAPTION_MAX_WPM} WPM")
                    elif wpm > CAPTION_WARN_WPM:
                        warn(f"{where}: brisk reading rate ({wpm:.0f} WPM > {CAPTION_WARN_WPM} WPM)")
                by_line.setdefault(line_id, []).append(cue_item)
            for line_id, line in lines_timeline.items():
                line_cues = by_line.get(line_id, [])
                if not line_cues:
                    err(f"captions.json: no cue for line {line_id}")
                    continue
                joined = normalize(" ".join(item["text"] for item in line_cues))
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

    return errors, warnings, timeline


def self_test() -> None:
    root = Path(__file__).resolve().parents[1]
    example_plan_path = root / "assets" / "plan.example.json"
    example_script_path = root / "assets" / "script.example.md"
    example_plan = json.loads(example_plan_path.read_text(encoding="utf-8"))
    example_script = example_script_path.read_text(encoding="utf-8")

    # Helper checks: strip_tts_tags, cue_occurrences, cue_ms_from_alignment, voice_config_hash
    assert strip_tts_tags("[warmly] Wait [pause], look closely!") == "Wait, look closely!"
    assert cue_occurrences("[warmly] That is warmly told.", "warmly") == 1
    assert cue_occurrences("[excited] Check the middle card.", "excited") == 0
    assert cue_occurrences("[curious] One step, then one more.", "one") == 2

    tagged_stream = "[warmly] Alpha beta"
    raw_align = {
        "characters": list(tagged_stream),
        "character_start_times_seconds": [round(i * 0.1, 3) for i in range(len(tagged_stream))],
        "character_end_times_seconds": [round((i + 1) * 0.1, 3) for i in range(len(tagged_stream))],
    }
    assert cue_ms_from_alignment(raw_align, "warmly") is None
    assert cue_ms_from_alignment(raw_align, "Alpha") == 1400
    assert cue_ms_from_alignment(raw_align, "beta") == 1900

    # Fallback to normalized_alignment when primary alignment misses expanded text
    norm_text = "sixteen cards"
    fallback_payload = {
        "alignment": {
            "characters": list("16 cards"),
            "character_start_times_seconds": [round(i * 0.1, 3) for i in range(8)],
            "character_end_times_seconds": [round((i + 1) * 0.1, 3) for i in range(8)],
        },
        "normalized_alignment": {
            "characters": list(norm_text),
            "character_start_times_seconds": [round(i * 0.1, 3) for i in range(len(norm_text))],
            "character_end_times_seconds": [round((i + 1) * 0.1, 3) for i in range(len(norm_text))],
        },
    }
    assert cue_ms_from_alignment(fallback_payload, "sixteen") == 700

    # voice_config_hash includes stitching (default "auto") and excludes cosmetic fields
    n1 = {
        "provider": "elevenlabs", "envFile": "/a/.env", "voiceId": "v1",
        "voiceName": "Warm Host", "voiceNotes": "note A", "modelId": "eleven_v4",
        "outputFormat": "mp3_44100_128", "settings": {"stability": 0.4},
        "normalization": "auto", "pronunciationDictionary": None,
    }
    n2 = dict(n1, envFile="/b/.env", voiceName="Renamed", voiceNotes="note B", stitching="auto", audioEffects=None)
    n3 = dict(n1, stitching="text")
    n4 = dict(n1, audioEffects={})
    n5 = dict(n1, audioEffects={"environment_id": "small_room", "send_level": 0.15})
    assert voice_config_hash(n1) == voice_config_hash(n2) == voice_config_hash(n4)
    assert voice_config_hash(n1) != voice_config_hash(n3)
    assert voice_config_hash(n1) != voice_config_hash(n5)

    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)

        def check_plan(
            plan: dict,
            plan_name: str = "plan.json",
            script_text: str | None = None,
            stage: str = "plan",
        ):
            folder = work / plan_name.replace(".json", "")
            folder.mkdir(exist_ok=True)
            plan_path = folder / "plan.json"
            plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
            (folder / "script.md").write_text(
                script_text if script_text is not None else example_script, encoding="utf-8"
            )
            return validate(plan_path, stage=stage)

        # Example plan + script pass cleanly with zero warnings and v3 timeline fields
        errors, warnings, example_timeline = validate(example_plan_path, example_script_path, stage="plan")
        assert errors == [], errors
        assert warnings == [], warnings
        assert example_timeline["version"] == 3
        assert example_timeline["presentation"]["chrome"] == "none"
        assert example_timeline["presentation"]["captionsMode"] == "burned"
        assert example_timeline["sampleFrames"][-1] == example_timeline["durationFrames"] - 1
        assert ":::script" not in extract_prose(example_plan)

        # --write-script round-trip matches parser cleanly
        generated_script = render_script(example_plan)
        errs_rt, warns_rt, _ = check_plan(example_plan, "roundtrip.json", generated_script)
        assert errs_rt == [], errs_rt
        assert warns_rt == [], warns_rt

        # 5-column script backward compatibility
        five_col = """# Five col test

## S01: Scene one

| Line | Spoken line | Visual action | On-screen text | Tags |
|---|---|---|---|---|
| S01-L01 | That works—and it's fast. | Show card. | - | narrative |
"""
        five_plan = copy.deepcopy(example_plan)
        five_plan["insights"] = [{"id": "I01", "text": "Core.", "status": "core"}]
        five_plan["promises"] = []
        five_plan["chapters"] = [{
            "id": "CH01", "title": "One", "question": "Q?", "mainIdea": "M.",
            "insightIds": ["I01"], "checkLineIds": [],
        }]
        five_plan["scenes"] = [{
            "id": "S01", "title": "Scene one", "purpose": "Test 5-col.", "chapter": "CH01",
            "enter": {}, "exit": {}, "reset": False, "tailMs": 0, "transitionIn": None,
            "lines": [{
                "id": "S01-L01", "text": "That works—and it's fast.", "kind": "narrative",
                "evidence": [], "visual": "Show card.", "role": "hook",
                "leadInMs": 100, "holdAfterMs": 200, "narration": None,
            }],
        }]
        errs5, _, _ = check_plan(five_plan, "five_col.json", five_col)
        assert errs5 == [], errs5

        # Generated captions have @remotion/captions fields
        generated = make_captions(example_plan, example_timeline)
        assert generated and all(
            c["timestampMs"] == c["startMs"] and c["confidence"] is None for c in generated
        )

        # Helpful error for v2 plan
        v2 = copy.deepcopy(example_plan)
        v2["version"] = 2
        assert any("upgrade to version 3" in item for item in check_plan(v2, "v2.json")[0])

        # Presentation chrome & silent captionsMode validation
        bad = copy.deepcopy(example_plan)
        bad["presentation"]["captionsMode"] = "sidecar"
        assert any("must be 'burned'" in item for item in check_plan(bad, "silent_sidecar.json")[0])

        bad = copy.deepcopy(example_plan)
        bad["presentation"]["chrome"] = "hud"
        assert any("presentation.chrome" in item for item in check_plan(bad, "bad_chrome.json")[0])

        bad = copy.deepcopy(example_plan)
        bad["presentation"]["chrome"] = "minimal"
        assert any("presentation.chrome" in item for item in check_plan(bad, "minimal_chrome.json")[0])

        bad = copy.deepcopy(example_plan)
        del bad["presentation"]["chrome"]
        assert any("presentation.chrome" in item for item in check_plan(bad, "missing_chrome.json")[0])

        # Native ultra effort passes and emits soft warning if analogy/boundary lines are missing
        ultra_plan = copy.deepcopy(example_plan)
        ultra_plan["meta"]["effort"] = "ultra"
        u_errs, u_warns, _ = check_plan(ultra_plan, "ultra_warn.json")
        assert u_errs == [], u_errs
        assert any("ultra:" in w and "analogy/boundary" in w for w in u_warns), u_warns

        # Canonical spinePath linkage verifies claims, concepts, sources, and exports.json
        spine_dir = work / "spine_case" / "spine"
        video_dir = work / "spine_case" / "video"
        spine_dir.mkdir(parents=True)
        video_dir.mkdir(parents=True)
        (spine_dir / "spine.json").write_text(json.dumps({
            "version": 1, "slug": "binary-search", "title": "Test", "depth": "medium",
            "entryState": [{"id": "E01", "label": "Counting"}],
            "sources": [{"id": "SRC01", "label": "Book", "kind": "citation"}],
            "concepts": [{"id": "K01", "name": "Halving", "status": "core", "sourceStatus": "explicit", "summary": "S", "boundary": "B", "sourceRefs": ["SRC01"]}],
            "edges": [], "symbols": [],
            "claims": [
                {"id": "C01", "kind": "computed", "statement": "S1", "epistemic": "verified", "scope": "n=16", "exportKey": "C01", "conceptIds": ["K01"], "sourceRefs": ["SRC01"]},
                {"id": "C02", "kind": "computed", "statement": "S2", "epistemic": "verified", "scope": "n=16", "exportKey": "C02", "conceptIds": ["K01"], "sourceRefs": ["SRC01"]},
                {"id": "C03", "kind": "computed", "statement": "S3", "epistemic": "verified", "scope": "n=16", "exportKey": "C03", "conceptIds": ["K01"], "sourceRefs": ["SRC01"]},
            ],
            "model": {"mode": "executable", "exportsPath": "exports.json"},
        }), encoding="utf-8")
        (spine_dir / "exports.json").write_text(json.dumps({
            "version": 1, "spineSlug": "binary-search", "values": {},
            "claims": {
                "C01": {"passed": True},
                "C02": {"passed": True},
                "C03": {"passed": True},
            },
        }), encoding="utf-8")
        linked_plan = copy.deepcopy(example_plan)
        linked_plan["spinePath"] = "../spine/spine.json"
        (video_dir / "plan.json").write_text(json.dumps(linked_plan, indent=2), encoding="utf-8")
        (video_dir / "script.md").write_text(example_script, encoding="utf-8")
        sp_errs, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert sp_errs == [], sp_errs

        # Mutated exports.json claim ID is rejected by check_plan.py
        (spine_dir / "exports.json").write_text(json.dumps({
            "version": 1, "spineSlug": "binary-search", "values": {},
            "claims": {"C01": {"passed": True}, "C99": {"passed": True}, "C03": {"passed": True}},
        }), encoding="utf-8")
        sp_bad_errs, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert any("missing from exports.json" in e for e in sp_bad_errs), sp_bad_errs

        # Zero-FP technical terms pass cleanly in spoken prose
        tech_ok = copy.deepcopy(five_plan)
        tech_line = "High CPU utilization, a leading underscore, and a smooth loss landscape all show high leverage."
        tech_ok["scenes"][0]["lines"][0]["text"] = tech_line
        t_ok_errs, _, _ = check_plan(tech_ok, "tech_ok.json", five_col.replace("That works—and it's fast.", tech_line))
        assert t_ok_errs == [], t_ok_errs

        # Unmapped insight, early promise, extra field, number mismatch
        bad = copy.deepcopy(example_plan)
        bad["chapters"][0]["insightIds"] = ["I02"]
        assert any("core insight I01 is not mapped" in item for item in check_plan(bad, "unmapped_insight.json")[0])

        bad = copy.deepcopy(example_plan)
        bad["promises"][0]["deliveredBy"] = ["S01-L01"]
        assert any("must come after" in item for item in check_plan(bad, "early_promise.json")[0])

        bad = copy.deepcopy(example_plan)
        bad["surprise"] = True
        assert any("allowed top-level field" in item for item in check_plan(bad, "extra_field.json")[0])

        bad = copy.deepcopy(example_plan)
        bad["scenes"][0]["lines"][1]["text"] = "Check 32 cards one at a time."
        bad["scenes"][0]["lines"][1]["ttsText"] = "[warmly] Check 16 cards one at a time."
        assert any("number absent from text" in item for item in check_plan(bad, "number_mismatch.json")[0])

        # Spoken prose rules: allow em-dash, ellipses, contractions, This/That/It; ban Tier-1 slop, tags in text, slashes
        bad = copy.deepcopy(five_plan)
        bad["scenes"][0]["lines"][0]["text"] = "Let us delve into this vibrant tapestry."
        slop_errs = check_plan(bad, "ai_slop.json", five_col.replace("That works—and it's fast.", bad["scenes"][0]["lines"][0]["text"]))[0]
        assert any("AI-slop" in item for item in slop_errs), slop_errs

        bad = copy.deepcopy(five_plan)
        bad["scenes"][0]["lines"][0]["text"] = "[warmly] Hello world."
        tag_errs = check_plan(bad, "tag_in_text.json", five_col.replace("That works—and it's fast.", "[warmly] Hello world."))[0]
        assert any("audio tags belong in ttsText" in item for item in tag_errs), tag_errs

        bad = copy.deepcopy(five_plan)
        bad["scenes"][0]["lines"][0]["text"] = "Read input/output cleanly."
        slash_errs = check_plan(bad, "slash.json", five_col.replace("That works—and it's fast.", "Read input/output cleanly."))[0]
        assert any("slash token" in item for item in slash_errs), slash_errs

        # Long sentence > 30 words is a SOFT WARNING, not a hard error
        long_text = (
            "Imagine walking into a quiet library where every single book on every single shelf "
            "sits in exact alphabetical order so that one glance at the middle shelf immediately "
            "rules out half the entire building without touching another book."
        )
        long_plan = copy.deepcopy(five_plan)
        long_plan["scenes"][0]["lines"][0]["text"] = long_text
        l_errs, l_warns, _ = check_plan(long_plan, "long_warn.json", five_col.replace("That works—and it's fast.", long_text))
        assert l_errs == [], l_errs
        assert any("soft target" in item for item in l_warns), l_warns

        # Dead air > 35% is a SOFT WARNING
        slow_plan = copy.deepcopy(five_plan)
        slow_plan["scenes"][0]["lines"][0]["holdAfterMs"] = 5000
        s_errs, s_warns, _ = check_plan(slow_plan, "dead_air.json", five_col)
        assert s_errs == [], s_errs
        assert any("dead-air ratio" in item for item in s_warns), s_warns

        # Optional checkLineIds: [] passes; check at final line fails
        bad_check = copy.deepcopy(five_plan)
        bad_check["chapters"][0]["checkLineIds"] = ["S01-L01"]
        bad_check["scenes"][0]["lines"][0]["role"] = "check"
        bad_check["scenes"][0]["lines"][0]["holdAfterMs"] = 1500
        assert any("following answer/payoff line" in item for item in check_plan(bad_check, "final_check.json", five_col)[0])

        # Speech-bridged transition vs blocking transition
        bridge_plan = copy.deepcopy(example_plan)
        # S02 transitionIn is match, ms=600, allowSpeechBridge=True.
        # Make S02-L01 leadInMs=0 and S01-L04 holdAfterMs=1200 so S02-L01 starts at prev_end-600 and straddles midpoint (prev_end-300).
        bridge_plan["scenes"][0]["lines"][-1]["holdAfterMs"] = 1200
        bridge_plan["scenes"][1]["lines"][0]["leadInMs"] = 0
        bridge_plan["scenes"][1]["transitionIn"]["allowSpeechBridge"] = True
        b_errs, _, b_tl = check_plan(bridge_plan, "bridge_ok.json", example_script)
        assert b_errs == [], b_errs
        assert b_tl["transitions"][0]["allowSpeechBridge"] is True

        no_bridge = copy.deepcopy(bridge_plan)
        no_bridge["scenes"][1]["transitionIn"]["allowSpeechBridge"] = False
        nb_errs, _, _ = check_plan(no_bridge, "bridge_blocked.json", example_script)
        assert any("straddles transition midpoint" in item for item in nb_errs), nb_errs

        # Locked narrated sidecar plan with [audio tags], multi-cues[], null cue, short punchline <700ms, fast >195 WPM
        folder = work / "locked_v3"
        (folder / "narration").mkdir(parents=True)
        audio1 = b"ID3fake-audio-1"
        audio2 = b"ID3fake-audio-2"
        (folder / "narration" / "S01-L01.mp3").write_bytes(audio1)
        (folder / "narration" / "S01-L02.mp3").write_bytes(audio2)

        text1 = "Not even close."
        tts1 = "[warmly] Not even close."
        # 450 ms punchline (< 700 ms, valid!)
        align1 = {
            "characters": list(tts1),
            "character_start_times_seconds": [round(i * 0.015, 4) for i in range(len(tts1))],
            "character_end_times_seconds": [round((i + 1) * 0.015, 4) for i in range(len(tts1))],
        }
        (folder / "narration" / "S01-L01.alignment.json").write_text(
            json.dumps({"alignment": align1}), encoding="utf-8"
        )

        # Brisk 6-word line in 1700 ms (~212 WPM -> soft warning >195, passes <240!)
        text2 = "Check the middle card, drop half."
        tts2 = "[excited] Check the middle card, drop half."
        align2 = {
            "characters": list(tts2),
            "character_start_times_seconds": [round(i * 0.035, 4) for i in range(len(tts2))],
            "character_end_times_seconds": [round((i + 1) * 0.035, 4) for i in range(len(tts2))],
        }
        align2_doc = {"alignment": align2}
        (folder / "narration" / "S01-L02.alignment.json").write_text(json.dumps(align2_doc), encoding="utf-8")
        c1_ms = cue_ms_from_alignment(align2_doc, "middle", 1)
        c2_ms = cue_ms_from_alignment(align2_doc, "half", 1)
        assert c1_ms is not None and c2_ms is not None

        narration = {
            "provider": "elevenlabs",
            "envFile": "/tmp/mimesis-test.env",
            "voiceId": "voice-1",
            "voiceName": "Warm Presenter",
            "voiceNotes": "Conversational educator",
            "modelId": "eleven_v4",
            "outputFormat": "mp3_44100_128",
            "settings": {"stability": 0.4, "similarity_boost": 0.75},
            "normalization": "auto",
            "pronunciationDictionary": None,
            "stitching": "auto",
        }
        locked_plan = {
            "version": 3,
            "meta": {
                "slug": "locked-v3", "title": "Locked v3 test", "compositionId": "LockedV3",
                "effort": "low", "fps": 30, "width": 1920, "height": 1080, "planningWpm": 155,
            },
            "presentation": {"chrome": "none", "captionsMode": "sidecar", "styleBrief": "Clean editorial."},
            "narration": narration,
            "timing": {"mode": "locked"},
            "claims": [], "ledger": [], "sources": [],
            "insights": [{"id": "I01", "text": "Halving beats scanning.", "status": "core"}],
            "promises": [],
            "continuity": [{"id": "cards", "label": "Cards", "symbols": [], "visualToken": "cards"}],
            "chapters": [{
                "id": "CH01", "title": "Fast cut", "question": "Why halve?",
                "mainIdea": "One check removes half.", "insightIds": ["I01"], "checkLineIds": [],
            }],
            "captions": {"mode": "sidecar", "json": "captions.json", "srt": "captions.srt"},
            "scenes": [{
                "id": "S01", "title": "Fast cut", "purpose": "Verify locked v3.", "chapter": "CH01",
                "enter": {"cards": "full"}, "exit": {"cards": "half"}, "reset": False,
                "tailMs": 100, "transitionIn": None,
                "lines": [
                    {
                        "id": "S01-L01", "text": text1, "ttsText": tts1, "kind": "narrative",
                        "evidence": [], "delivery": "punchy drop", "visualBeat": "kinetic-type",
                        "onScreen": "", "cue": None, "visual": "Full-bleed punchline.",
                        "anchors": [], "role": "hook", "leadInMs": 50, "holdAfterMs": 150,
                        "narration": {
                            "audioFile": "narration/S01-L01.mp3",
                            "alignmentFile": "narration/S01-L01.alignment.json",
                            "measuredMs": 450, "requestId": "req-1",
                            "textSha256": sha256_text(tts1),
                            "voiceConfigHash": voice_config_hash(narration),
                            "audioSha256": hashlib.sha256(audio1).hexdigest(),
                        },
                    },
                    {
                        "id": "S01-L02", "text": text2, "ttsText": tts2, "kind": "narrative",
                        "evidence": [], "delivery": "crisp reveal", "visualBeat": "diagram-build",
                        "onScreen": "", "cue": None,
                        "cues": [
                            {"word": "middle", "occurrence": 1, "visual": "Spotlight middle card"},
                            {"word": "half", "occurrence": 1, "visual": "Fade left half"},
                        ],
                        "visual": "Reveal middle and drop half.", "anchors": ["cards"],
                        "role": "example", "leadInMs": 50, "holdAfterMs": 200,
                        "narration": {
                            "audioFile": "narration/S01-L02.mp3",
                            "alignmentFile": "narration/S01-L02.alignment.json",
                            "measuredMs": 1700, "cueMsList": [c1_ms, c2_ms], "requestId": "req-2",
                            "textSha256": sha256_text(tts2),
                            "voiceConfigHash": voice_config_hash(narration),
                            "audioSha256": hashlib.sha256(audio2).hexdigest(),
                        },
                    },
                ],
            }],
        }
        (folder / "plan.json").write_text(json.dumps(locked_plan, indent=2), encoding="utf-8")
        (folder / "script.md").write_text(render_script(locked_plan), encoding="utf-8")
        # Build captions directly from plan-stage timeline
        _, _, pre_tl = validate(folder / "plan.json", stage="plan")
        assert pre_tl is not None
        # For punchline 450ms + 150ms hold + 50ms leadIn -> 650ms available; test caption generation & validation
        cues = make_captions(locked_plan, pre_tl)
        (folder / "captions.json").write_text(json.dumps(cues, indent=2), encoding="utf-8")
        (folder / "captions.srt").write_text(render_srt(cues), encoding="utf-8")
        deliv_errs, deliv_warns, deliv_tl = validate(folder / "plan.json", stage="deliver")
        assert deliv_errs == [], deliv_errs
        assert deliv_tl["presentation"]["captionsMode"] == "sidecar"
        assert deliv_tl["scenes"][0]["lines"][0]["cueFrame"] is None
        assert len(deliv_tl["scenes"][0]["lines"][1]["cues"]) == 2

        # Verify >195 WPM soft warning triggers when cue is brisk (~212 WPM)
        brisk_cues = [
            {"lineId": "S01-L01", "text": text1, "startMs": 50, "endMs": 500, "timestampMs": 50, "confidence": None},
            {"lineId": "S01-L02", "text": text2, "startMs": 700, "endMs": 2400, "timestampMs": 700, "confidence": None},
        ]
        (folder / "captions.json").write_text(json.dumps(brisk_cues, indent=2), encoding="utf-8")
        (folder / "captions.srt").write_text(render_srt(brisk_cues), encoding="utf-8")
        b_errs2, b_warns2, _ = validate(folder / "plan.json", stage="deliver")
        assert b_errs2 == [], b_errs2
        assert any("brisk reading rate" in item for item in b_warns2), b_warns2

        # Verify >240 WPM hard error triggers on a 4+ word cue compressed too short (360 WPM)
        too_fast_cues = [
            {"lineId": "S01-L01", "text": text1, "startMs": 50, "endMs": 500, "timestampMs": 50, "confidence": None},
            {"lineId": "S01-L02", "text": text2, "startMs": 700, "endMs": 1700, "timestampMs": 700, "confidence": None},
        ]
        (folder / "captions.json").write_text(json.dumps(too_fast_cues, indent=2), encoding="utf-8")
        (folder / "captions.srt").write_text(render_srt(too_fast_cues), encoding="utf-8")
        tf_errs, _, _ = validate(folder / "plan.json", stage="deliver")
        assert any("exceeds 240 WPM" in item for item in tf_errs), tf_errs

        # <break> SSML rejected on eleven_v4
        ssml_bad = copy.deepcopy(locked_plan)
        ssml_bad["scenes"][0]["lines"][0]["ttsText"] = 'Not even <break time="0.5s" /> close.'
        (folder / "plan.json").write_text(json.dumps(ssml_bad, indent=2), encoding="utf-8")
        ssml_errs = validate(folder / "plan.json", stage="plan")[0]
        assert any("unsupported on eleven_v4" in item for item in ssml_errs), ssml_errs

        # SoundDesign validation, sfxEvents anticipation timing, >2 SFX/scene restraint & >7s visual drought warnings
        sfx_folder = work / "sfx_test"
        (sfx_folder / "sfx").mkdir(parents=True)
        (sfx_folder / "sfx" / "room-tone.mp3").write_bytes(b"ID3room")
        (sfx_folder / "sfx" / "swish.mp3").write_bytes(b"ID3swish")
        (sfx_folder / "sfx" / "tap.mp3").write_bytes(b"ID3tap")
        sfx_plan = copy.deepcopy(example_plan)
        sfx_plan["soundDesign"] = {
            "mode": "minimal",
            "roomTone": {
                "prompt": "Subtle warm studio room tone",
                "file": "sfx/room-tone.mp3",
                "volumeDb": -22,
                "loop": True,
                "durationSeconds": 10.0,
                "promptInfluence": 0.6,
            },
            "kit": [
                {
                    "id": "swish",
                    "prompt": "Soft airy whoosh",
                    "durationSeconds": 0.5,
                    "promptInfluence": 0.75,
                    "file": "sfx/swish.mp3",
                    "volumeDb": -18,
                    "timing": "anticipation",
                },
                {
                    "id": "tap",
                    "prompt": "Crisp dry wooden UI tap",
                    "durationSeconds": 0.5,
                    "promptInfluence": 0.75,
                    "loop": False,
                    "file": "sfx/tap.mp3",
                    "volumeDb": -16,
                    "timing": "cue",
                },
            ],
        }
        sfx_plan["scenes"][1]["transitionIn"]["sfx"] = "swish"
        sfx_plan["scenes"][1]["lines"][0]["cues"][0]["sfx"] = "tap"
        sfx_plan["captions"] = None
        (sfx_folder / "plan.json").write_text(json.dumps(sfx_plan, indent=2), encoding="utf-8")
        (sfx_folder / "script.md").write_text(render_script(sfx_plan), encoding="utf-8")
        sfx_errs, sfx_warns, sfx_tl = validate(sfx_folder / "plan.json", stage="plan")
        assert sfx_errs == [], sfx_errs
        assert sfx_warns == [], sfx_warns
        assert sfx_tl["soundDesign"]["mode"] == "minimal"
        assert len(sfx_tl["sfxEvents"]) == 2
        swish_ev = next(e for e in sfx_tl["sfxEvents"] if e["id"] == "swish")
        tap_ev = next(e for e in sfx_tl["sfxEvents"] if e["id"] == "tap")
        assert swish_ev["frame"] == max(0, sfx_tl["transitions"][0]["midpointFrame"] - SFX_ANTICIPATION_FRAMES)
        assert tap_ev["frame"] == sfx_tl["scenes"][1]["lines"][0]["cues"][0]["cueFrame"]

        # Verify deliver stage checks SFX files exist
        sfx_plan["captions"] = {"mode": "burned", "json": "captions.json", "srt": "captions.srt"}
        (sfx_folder / "plan.json").write_text(json.dumps(sfx_plan, indent=2), encoding="utf-8")
        sfx_cues = make_captions(sfx_plan, sfx_tl)
        (sfx_folder / "captions.json").write_text(json.dumps(sfx_cues, indent=2), encoding="utf-8")
        (sfx_folder / "captions.srt").write_text(render_srt(sfx_cues), encoding="utf-8")
        del_sfx_errs, _, _ = validate(sfx_folder / "plan.json", stage="deliver")
        assert del_sfx_errs == [], del_sfx_errs

        # Reject missing SFX file at deliver stage
        missing_sfx_plan = copy.deepcopy(sfx_plan)
        missing_sfx_plan["soundDesign"]["kit"][0]["file"] = "sfx/missing.mp3"
        (sfx_folder / "plan.json").write_text(json.dumps(missing_sfx_plan, indent=2), encoding="utf-8")
        miss_errs = validate(sfx_folder / "plan.json", stage="deliver")[0]
        assert any("file not found" in e for e in miss_errs), miss_errs

        # Reject unknown SFX id and SFX when mode is off
        sfx_plan["captions"] = None
        bad_sfx = copy.deepcopy(sfx_plan)
        bad_sfx["scenes"][0]["lines"][0]["sfx"] = "missing"
        assert any("not listed in soundDesign.kit" in e for e in check_plan(bad_sfx, "bad_sfx_id.json", render_script(bad_sfx))[0])

        bad_sfx_off = copy.deepcopy(example_plan)
        bad_sfx_off["scenes"][0]["lines"][0]["sfx"] = "tap"
        assert any("requires soundDesign.mode 'minimal'" in e for e in check_plan(bad_sfx_off, "bad_sfx_off.json")[0])

        # Soft warning when >2 micro-SFX in one scene
        noisy_sfx = copy.deepcopy(sfx_plan)
        noisy_sfx["scenes"][1]["lines"][0]["cues"][1]["sfx"] = "tap"
        n_errs, n_warns, _ = check_plan(noisy_sfx, "noisy_sfx.json", render_script(noisy_sfx))
        assert n_errs == [], n_errs
        assert any("triggers 3 micro-SFX" in w for w in n_warns), n_warns

        # Soft warning when a single line exceeds 7000 ms with zero cues[]
        drought = copy.deepcopy(five_plan)
        drought_text = (
            "Walk across sixteen sorted cards one by one and notice how every single check "
            "gives you almost nothing about the rest of the untouched row waiting ahead."
        )
        drought["scenes"][0]["lines"][0]["text"] = drought_text
        d_errs, d_warns, _ = check_plan(
            drought, "drought.json", five_col.replace("That works—and it's fast.", drought_text)
        )
        assert d_errs == [], d_errs
        assert any("exceeds 7000 ms with zero cues" in w for w in d_warns), d_warns


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", nargs="?", help="Path to plan.json")
    parser.add_argument("--script", help="Path to script.md (default: script.md beside plan.json)")
    parser.add_argument("--stage", choices=("plan", "lock", "deliver"), default="deliver")
    parser.add_argument("--write-timeline", help="Write derived timeline JSON when validation passes")
    parser.add_argument("--write-captions", action="store_true", help="Generate captions.json and captions.srt from the plan")
    parser.add_argument("--write-script", help="Write a 6-column script.md from plan.json")
    parser.add_argument("--extract-prose", help="Write spoken lines as plain Markdown")
    parser.add_argument("--script-prose", help="Lint a screenplay's Spoken column before plan.json exists")
    parser.add_argument("--lint-style", help="Optional explicit path to clear-guide-writing/scripts/lint_style.py")
    parser.add_argument("--self-test", action="store_true", help="Run built-in fixture checks")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if args.script_prose:
        prose_md, prose_errors, prose_warnings = extract_script_prose(Path(args.script_prose))
        if args.extract_prose:
            target = Path(args.extract_prose)
            if not target.is_absolute():
                target = Path(args.script_prose).resolve().parent / target
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(prose_md, encoding="utf-8")
        peer_lint = find_peer_script(
            "clear-guide-writing",
            "scripts/lint_style.py",
            explicit=args.lint_style,
            env_var="CLEAR_GUIDE_LINT",
            anchor_file=Path(__file__),
        )
        if peer_lint is not None:
            proc = subprocess.run(
                [sys.executable, str(peer_lint), "--register", "spoken", "--format", "json", "-"],
                input=prose_md,
                capture_output=True,
                text=True,
            )
            if proc.returncode in (0, 1) and proc.stdout.strip():
                try:
                    lint_data = json.loads(proc.stdout)
                except json.JSONDecodeError:
                    lint_data = None
                if isinstance(lint_data, dict):
                    lint_errors_found = False
                    for file_entry in lint_data.get("files", []):
                        if not isinstance(file_entry, dict):
                            continue
                        for item in file_entry.get("errors", []):
                            if not isinstance(item, dict):
                                continue
                            lint_errors_found = True
                            msg = f"lint_style ({item.get('rule', 'spoken')}): {item.get('message', '')}"
                            if msg not in prose_errors:
                                prose_errors.append(msg)
                        for item in file_entry.get("advisories", []):
                            if not isinstance(item, dict):
                                continue
                            msg = f"lint_style ({item.get('rule', 'spoken')}): {item.get('message', '')}"
                            if msg not in prose_warnings:
                                prose_warnings.append(msg)
                    for item in lint_data.get("issues", []):
                        if not isinstance(item, dict):
                            continue
                        sev = item.get("severity")
                        msg = f"lint_style ({item.get('rule', 'spoken')}): {item.get('message', '')}"
                        if sev == "error":
                            lint_errors_found = True
                            if msg not in prose_errors:
                                prose_errors.append(msg)
                        elif sev == "advisory" and msg not in prose_warnings:
                            prose_warnings.append(msg)
                    if proc.returncode == 1 and not lint_errors_found:
                        prose_errors.append("lint_style exited with status 1")
                elif proc.returncode == 1:
                    prose_errors.append(f"lint_style failed: {proc.stderr.strip() or proc.stdout.strip() or 'exit 1'}")
            elif proc.returncode == 1:
                prose_errors.append(f"lint_style failed: {proc.stderr.strip() or 'exit 1'}")
        else:
            print(
                "INFO: clear-guide-writing not installed; using built-in spoken checks "
                "(install with: npx skills add Akhil-Theerthala/rhapsode --skill clear-guide-writing)",
                file=sys.stderr,
            )
        for item in prose_warnings:
            print(f"WARN: {item}", file=sys.stderr)
        if prose_errors:
            for item in prose_errors:
                print(f"FAIL: {item}", file=sys.stderr)
            print(f"{len(prose_errors)} failure(s)", file=sys.stderr)
            return 1
        print(f"PASS: screenplay spoken checks passed ({len(prose_warnings)} warning(s))")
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
    if args.extract_prose or args.write_captions or args.write_script:
        try:
            plan_obj = json.loads(plan_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"FAIL: cannot read plan: {exc}", file=sys.stderr)
            return 1

    if args.write_script:
        try:
            write_output(args.write_script, render_script(plan_obj))
            if script_path is None:
                script_path = output_path(args.write_script)
        except OSError as exc:
            print(f"FAIL: cannot write script: {exc}", file=sys.stderr)
            return 1

    if args.extract_prose:
        try:
            write_output(args.extract_prose, extract_prose(plan_obj))
        except OSError as exc:
            print(f"FAIL: cannot write prose: {exc}", file=sys.stderr)
            return 1

    errors, warnings, timeline = validate(plan_path, script_path, stage=args.stage)
    if timeline is not None and args.write_captions:
        captions_cfg = plan_obj.get("captions") if isinstance(plan_obj, dict) else None
        base = plan_path.resolve().parent
        if not isinstance(captions_cfg, dict):
            errors.append("write-captions needs captions (mode, json, srt) in plan.json")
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
                    errors, warnings, timeline = validate(plan_path, script_path, stage=args.stage)
    if timeline is not None and args.write_timeline and not errors:
        try:
            write_output(args.write_timeline, json.dumps(timeline, indent=2) + "\n")
        except OSError as exc:
            print(f"FAIL: cannot write timeline: {exc}", file=sys.stderr)
            return 1
    for item in warnings:
        print(f"WARN: {item}", file=sys.stderr)
    if errors:
        for item in errors:
            print(f"FAIL: {item}", file=sys.stderr)
        print(f"{len(errors)} failure(s)", file=sys.stderr)
        return 1
    print(
        f"PASS: {args.stage} checks passed; derived runtime {timeline['durationMs']} ms "
        f"({len(warnings)} warning(s))"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
