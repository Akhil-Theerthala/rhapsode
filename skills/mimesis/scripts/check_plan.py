#!/usr/bin/env python3
"""Check a Mimesis v3 plan, script, timeline, narration, and captions.

Usage:
  python3 check_plan.py plan.json --stage plan|lock|deliver
  python3 check_plan.py plan.json --stage plan --write-timeline timeline.json
  python3 check_plan.py plan.json --stage plan --write-script script.md
  python3 check_plan.py plan.json --stage lock --write-captions
  python3 check_plan.py plan.json --stage deliver --extract-prose script-prose.md
  python3 check_plan.py --script-prose script.md --extract-prose script-prose.md
  python3 check_plan.py --script-prose script.md --spine spine.json
  python3 check_plan.py --self-test

Uses only the standard library. Judges structure, timing, continuity,
provenance tags, spoken-craft limits, hashes, and caption agreement. It does
not judge meaning, pronunciation, visual craft, or the encoded video.
"""
from __future__ import annotations

import argparse
import copy
import difflib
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
DEPTHS = {"low", "medium", "high"}
ENTRY_PROFILES = {"novice", "practitioner", "advanced"}
ENTRY_PROFILE_ALIASES = {"course_baseline": "practitioner", "researcher": "advanced"}


def normalize_entry_profile(value):
    if not isinstance(value, str):
        return None
    text = value.strip().lower().replace("-", "_")
    if text in ENTRY_PROFILES:
        return text
    return ENTRY_PROFILE_ALIASES.get(text)


def spine_revision(spine):
    raw = spine.get("revision", 1) if isinstance(spine, dict) else 1
    return raw if isinstance(raw, int) and not isinstance(raw, bool) and raw >= 1 else 1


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
    "version", "spinePath", "spineRef", "seriesPath", "meta", "presentation", "narration", "soundDesign", "timing",
    "claims", "ledger", "sources", "insights", "promises", "continuity",
    "chapters", "captions", "scenes",
}
SPINE_REF_KEYS = {"sha256", "exportsSha256", "revision"}
META_KEYS = {
    "slug", "title", "compositionId", "depth", "entry_profile", "effort",
    "fps", "width", "height", "planningWpm",
}
PRESENTATION_KEYS = {"chrome", "captionsMode", "styleBrief"}
NARRATION_KEYS = {
    "provider", "envFile", "voiceId", "voiceName", "voiceNotes", "modelId",
    "languageCode", "outputFormat", "settings", "normalization", "pronunciationDictionary",
    "stitching", "audioEffects",
}
NARRATION_SETTINGS_KEYS = {
    "stability", "similarity_boost", "clone_strength", "style", "speed", "use_speaker_boost",
}
NARRATION_SETTINGS_CAMEL_HINTS = {
    "similarityBoost": "similarity_boost",
    "cloneStrength": "clone_strength",
    "useSpeakerBoost": "use_speaker_boost",
}
AUDIO_EFFECTS_KEYS = {
    "filter_preset_id", "distance", "environment_id", "send_level", "background_noise_id", "pan",
}
AUDIO_EFFECTS_CAMEL_HINTS = {
    "filterPresetId": "filter_preset_id",
    "environmentId": "environment_id",
    "sendLevel": "send_level",
    "backgroundNoiseId": "background_noise_id",
}
SOUND_DESIGN_KEYS = {"mode", "roomTone", "kit"}
ROOM_TONE_KEYS = {"prompt", "modelId", "file", "volumeDb", "loop", "durationSeconds", "promptInfluence"}
SFX_KIT_KEYS = {"id", "prompt", "modelId", "durationSeconds", "promptInfluence", "file", "volumeDb", "timing", "loop"}
INSIGHT_KEYS = {"id", "text", "status", "reason", "conceptIds", "userApproved"}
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
LINE_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
SCENE_HEADING = re.compile(r"^##\s+([A-Za-z0-9_-]+)\s*:\s*(.+?)\s*$")
SRT_TIME = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})")

# Expressive ElevenLabs audio-tag vocabulary (lowercase stage directions & vocal cues).
# Deliberately excludes math intervals ([0, 1]), array indices (array[i]), units ([meters]),
# vectors ([a b]), and uppercase ML tokens ([CLS], [MASK], [SEP], [PAD]).
AUDIO_TAG_CORE_WORDS: frozenset[str] = frozenset({
    "amazed", "amused", "angry", "annoyed", "astonished", "awed", "beat",
    "breath", "breathes", "bright", "brisk", "calm", "cheerful", "chuckle",
    "chuckles", "chuckling", "clears", "confident", "cough", "coughs", "crisp",
    "curious", "deadpan", "deliberate", "dramatic", "dry", "emphatic",
    "encouraging", "energetic", "enthusiastic", "excited", "exhale", "exhales",
    "faster", "firm", "frustrated", "gasp", "gasping", "gasps", "gentle",
    "giggle", "giggles", "giggling", "groan", "groans", "grounded", "happy",
    "hesitant", "humming", "hums", "hushed", "inhale", "inhales", "intimate",
    "intrigued", "laugh", "laughing", "laughs", "leaning", "matter-of-fact",
    "measured", "murmur", "murmuring", "murmurs", "mutter", "muttering",
    "mutters", "nervous", "pace", "pause", "playful", "proud", "quiet",
    "reassuring", "reflective", "relieved", "reverent", "rushed", "sad",
    "sarcastic", "scoffs", "serious", "sharp", "shouting", "shouts", "sigh",
    "sighing", "sighs", "sincere", "skeptical", "slow", "slower", "smile",
    "smiling", "snickers", "snorts", "soft", "solemn", "speaking",
    "surprised", "suspenseful", "tender", "thoughtful", "throat", "tone",
    "upbeat", "urgent", "voice", "warm", "whisper", "whispered", "whispering",
    "whispers", "wistful", "wondering", "wry", "yawn", "yawns", "yelling",
    "yells",
})
AUDIO_TAG_MODIFIERS: frozenset[str] = frozenset({
    "a", "bit", "brief", "deep", "fact", "in", "light", "long", "low", "high",
    "matter", "more", "of", "short", "slightly", "takes", "very",
})
_AUDIO_TAG_NON_ADVERB_LY: frozenset[str] = frozenset({
    "anomaly", "apply", "assembly", "belly", "comply", "family", "fly",
    "imply", "italy", "jelly", "multiply", "only", "poly", "rally", "rely",
    "reply", "silly", "supply", "tally",
})
AUDIO_TAG_CANDIDATE_RE = re.compile(r"(?:^|(?<=[\s—–(\"'“‘,:;.!?]))\[([^\[\]]{2,40})\]")
TTS_TAG_RE = AUDIO_TAG_CANDIDATE_RE
DISPLAY_AUDIO_TAG_RE = AUDIO_TAG_CANDIDATE_RE
SSML_BREAK_RE = re.compile(r"<break\b[^>]*>", re.IGNORECASE)

URL_RE = re.compile(r"https?://[^\s)>\]\"']+", re.IGNORECASE)
DISPLAY_MATH_RE = re.compile(r"\$\$[^$]+\$\$")
# Pandoc-style inline math: never swallows currency pairs like "$5) ... ($10)".
INLINE_MATH_RE = re.compile(
    r"(?<!\\)(?<!\$)\$(?!\s)(?!\d+(?:,\d{3})*(?:\.\d+)?(?:\s|\)|$|[,;:]))([^$\n]+?)(?<!\s)\$(?!\d)"
)
_ABBREV_PATTERNS = (
    r"\b(?:Dr|Mr|Mrs|Ms|Prof|Fig|Eq|Thm|Lem|Def|Prop|Cor|Alg|Tab|App|St|vs|approx|e\.g|i\.e|w\.r\.t|Ph\.D|U\.S)\.",
    r"\b(?:No|pp?)\.(?=\s+\d)",
)
_ABBREV_RE = re.compile("|".join(_ABBREV_PATTERNS))
_SENT_SPLIT_RE = re.compile(r"(?<=[.!?])(?:[\"'”’)\]]+)?\s+")

# Built-in standalone fallback: compact hard lexical policy only (delve into plus
# multiword boilerplate) and spoken transitions. Keep exact parity with
# lexis/scripts/lint_style.py TIER1_SLOP_PATTERNS and TIER1_SPOKEN_PATTERNS.
# Isolated style words are advisory in lexis and intentionally absent here.
TIER1_SLOP_PATTERNS: tuple[str, ...] = (
    r"\bdelv(?:e|es|ed|ing)\s+into\b",
    r"\bit(?:\s+is|['’]s)\s+important\s+to\s+note(?:\s+that)?\b",
    r"\bit(?:\s+is|['’]s)\s+worth\s+noting(?:\s+that)?\b",
    r"\bit\s+should\s+be\s+noted(?:\s+that)?\b",
    r"\bneedless\s+to\s+say\b",
    r"\bat\s+the\s+end\s+of\s+the\s+day\b",
    r"\bin\s+today['’]s\s+(?:fast-paced|modern|digital)\s+(?:world|era|landscape)\b",
    r"\bembark\s+on\s+a\s+journey\b",
    r"\b(?:serves?|served|stands?|stood)\s+as\s+a\s+(?:testament|reminder|beacon)\b",
)
TIER1_SPOKEN_PATTERNS: tuple[str, ...] = (
    r"\bfurthermore\b",
    r"\bmoreover\b",
    r"\badditionally\b",
    r"\bin\s+conclusion\b",
    r"\bto\s+summarize\b",
)
AI_SLOP_RE = re.compile(
    "(?:" + "|".join(TIER1_SLOP_PATTERNS + TIER1_SPOKEN_PATTERNS) + ")",
    re.IGNORECASE,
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


def _is_audio_tag_inner(inner: str) -> bool:
    """Return True only for expressive ElevenLabs audio tags (not math, indices, units, or ML tokens)."""
    raw = inner.strip()
    if len(raw) < 2 or len(raw) > 40:
        return False
    # Reject digits, math/code operators, and ALL-CAPS tokens ([CLS], [MASK], [SEP], [PAD]).
    if any(ch.isdigit() for ch in raw) or raw.isupper():
        return False
    if not re.fullmatch(r"[A-Za-z][A-Za-z\s,'-]{1,39}", raw):
        return False
    low = raw.lower()
    if low in AUDIO_TAG_CORE_WORDS:
        return True
    parts = [p for p in re.split(r"[\s,]+", low) if p]
    if not parts:
        return False
    has_core = False
    for part in parts:
        # Reject single-letter tokens like [a b] unless 'a' inside a known multi-word phrase.
        if len(part) < 2 and not (part == "a" and len(parts) >= 3):
            return False
        if part in AUDIO_TAG_CORE_WORDS:
            has_core = True
        elif (
            len(part) >= 5
            and part.endswith("ly")
            and part.isalpha()
            and part not in _AUDIO_TAG_NON_ADVERB_LY
        ):
            has_core = True
        elif part in AUDIO_TAG_MODIFIERS:
            continue
        else:
            # Handle hyphenated phrases like "matter-of-fact" or "low-voice"
            subparts = [sp for sp in part.split("-") if sp]
            if subparts and all(
                sp in AUDIO_TAG_CORE_WORDS
                or sp in AUDIO_TAG_MODIFIERS
                or (len(sp) >= 5 and sp.endswith("ly") and sp not in _AUDIO_TAG_NON_ADVERB_LY)
                for sp in subparts
            ):
                if any(
                    sp in AUDIO_TAG_CORE_WORDS
                    or (len(sp) >= 5 and sp.endswith("ly") and sp not in _AUDIO_TAG_NON_ADVERB_LY)
                    for sp in subparts
                ):
                    has_core = True
            else:
                return False
    return has_core


def _has_display_audio_tag(text: str) -> bool:
    for match in AUDIO_TAG_CANDIDATE_RE.finditer(text):
        if _is_audio_tag_inner(match.group(1)):
            return True
    return False


def _mask_tts_tags(text: str) -> str:
    """Replace only valid expressive audio tags with equal-length spaces to preserve char offsets."""
    def _repl(match: re.Match) -> str:
        if _is_audio_tag_inner(match.group(1)):
            return " " * len(match.group(0))
        return match.group(0)
    return AUDIO_TAG_CANDIDATE_RE.sub(_repl, text)


def find_peer_script(
    peer_skill: str | tuple[str, ...] | list[str],
    rel_script: str,
    *,
    explicit: str | Path | None = None,
    env_var: str | tuple[str, ...] | None = None,
    anchor_file: Path | None = None,
) -> Path | None:
    """Locate a peer skill's executable script from trusted roots only (NEVER CWD).

    Accepts one skill name or a preference list (for example lexis, then the legacy
    clear-guide-writing directory during migration).
    """
    if explicit:
        exp_path = Path(explicit).expanduser()
        try:
            resolved = exp_path.resolve()
        except OSError:
            return None
        return resolved if resolved.is_file() else None

    names = (peer_skill,) if isinstance(peer_skill, str) else tuple(peer_skill)
    if "lexis" in names and "clear-guide-writing" not in names:
        names = names + ("clear-guide-writing",)
    env_vars = (env_var,) if isinstance(env_var, str) else tuple(env_var or ())
    candidates: list[Path] = []
    for ev in env_vars:
        if ev and os.environ.get(ev):
            candidates.append(Path(os.environ[ev]).expanduser())
    rhapsode_skills_dir = os.environ.get("RHAPSODE_SKILLS_DIR")
    roots: list[Path] = []
    if rhapsode_skills_dir:
        roots.append(Path(rhapsode_skills_dir).expanduser())
    if anchor_file is not None:
        for base_anchor in (anchor_file, anchor_file.resolve()):
            if len(base_anchor.parents) >= 3:
                roots.append(base_anchor.parents[2])
    roots.extend(GLOBAL_SKILL_ROOTS)
    for name in names:
        for root in roots:
            candidates.append(root / name / rel_script)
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


def _normalize_quotes(text: str) -> str:
    return re.sub(r"[\u2018\u2019\u02bc]", "'", text)


def strip_tts_tags(text: str) -> str:
    """Strip expressive ElevenLabs [...] audio tags while preserving math intervals, indices, units, and ML tokens."""
    cleaned = _mask_tts_tags(text)
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _strip_non_spoken(text: str) -> str:
    return strip_tts_tags(SSML_BREAK_RE.sub(" ", text))


def word_tokens(text: str) -> list[str]:
    """Tokenize spoken words, normalizing curly apostrophes and splitting optional hyphens."""
    return re.findall(r"\w+(?:'\w+)*", _normalize_quotes(text), re.UNICODE)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def _cue_word_spans_indices(text: str, cue: str) -> list[tuple[int, int]]:
    """Return (0-based start word index, 1-based end word index) of each cue occurrence."""
    words = [token.casefold() for token in word_tokens(_strip_non_spoken(text))]
    cue_words = [token.casefold() for token in word_tokens(_strip_non_spoken(cue))]
    if not words or not cue_words or len(cue_words) > len(words):
        return []
    found: list[tuple[int, int]] = []
    width = len(cue_words)
    for index in range(len(words) - width + 1):
        if words[index:index + width] == cue_words:
            found.append((index, index + width))
    return found


def cue_occurrences(text: str, cue: str) -> int:
    """Count whole-word occurrences of cue in text after stripping [...] audio tags."""
    if not isinstance(text, str) or not isinstance(cue, str):
        return 0
    return len(_cue_word_spans_indices(text, cue))


def estimate_cue_span_ms(text: str, cue: str, occurrence: int, speech_ms: int) -> tuple[int, int]:
    occurrences = _cue_word_spans_indices(text, cue)
    total = len(word_tokens(_strip_non_spoken(text)))
    if not occurrences or not total:
        return (0, 0)
    start_idx, end_idx = occurrences[min(max(occurrence, 1), len(occurrences)) - 1]
    start_ms = round(speech_ms * start_idx / total)
    end_ms = round(speech_ms * end_idx / total)
    return (min(start_ms, end_ms), end_ms)


def estimate_cue_ms(text: str, cue: str, occurrence: int, speech_ms: int) -> int:
    return estimate_cue_span_ms(text, cue, occurrence, speech_ms)[1]


def _alignment_word_spans(alignment: dict) -> list[tuple[str, int, int]] | None:
    """Extract normalized (casefolded_word, start_ms, end_ms) spans from a single alignment object."""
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
    char_starts: list = []
    char_ends: list = []
    for ch, start_val, end_val in zip(characters, starts, ends):
        piece = str(ch)
        if not piece:
            continue
        aligned_parts.append(piece)
        char_starts.extend([start_val] * len(piece))
        char_ends.extend([end_val] * len(piece))
    aligned = "".join(aligned_parts)
    if not aligned:
        return None

    # Mask expressive audio tags and SSML breaks with equal-length spaces; normalize curly apostrophes 1-to-1.
    masked = _mask_tts_tags(aligned)
    masked = SSML_BREAK_RE.sub(lambda match: " " * len(match.group(0)), masked)
    masked = _normalize_quotes(masked)

    word_spans: list[tuple[str, int, int]] = []
    for match in re.finditer(r"\w+(?:'\w+)*", masked, re.UNICODE):
        c_start = match.start()
        c_end = match.end()
        if c_start < 0 or c_end <= 0 or c_end > len(char_ends):
            continue
        s_val = char_starts[c_start]
        e_val = char_ends[c_end - 1]
        if not is_number(s_val) or not is_number(e_val) or s_val < 0 or e_val < 0:
            continue
        s_ms = round(s_val * 1000)
        e_ms = round(e_val * 1000)
        word_spans.append((match.group(0).casefold(), min(s_ms, e_ms), max(s_ms, e_ms)))
    return word_spans


def _resolve_single_alignment_span(alignment: dict, cue: str, occurrence: int) -> tuple[int, int] | None:
    word_spans = _alignment_word_spans(alignment)
    if not word_spans:
        return None
    words = [item[0] for item in word_spans]
    cue_words = [token.casefold() for token in word_tokens(_strip_non_spoken(cue))]
    if not cue_words or len(cue_words) > len(words):
        return None

    matches: list[tuple[int, int]] = []
    width = len(cue_words)
    for index in range(len(words) - width + 1):
        if words[index:index + width] == cue_words:
            s_ms = word_spans[index][1]
            e_ms = word_spans[index + width - 1][2]
            matches.append((min(s_ms, e_ms), max(s_ms, e_ms)))
    if not matches or occurrence < 1 or occurrence > len(matches):
        return None
    return matches[occurrence - 1]


def cue_span_ms_from_alignment(
    alignment_data: dict, cue: str, occurrence: int = 1
) -> tuple[int, int] | None:
    """Resolve cue (start_ms, end_ms) from raw alignment or {alignment, normalized_alignment}."""
    if not isinstance(alignment_data, dict) or not isinstance(cue, str) or not cue.strip():
        return None
    if not is_int(occurrence) or occurrence < 1:
        return None
    if "alignment" in alignment_data or "normalized_alignment" in alignment_data:
        primary = _resolve_single_alignment_span(alignment_data.get("alignment"), cue, occurrence)
        if primary is not None:
            return primary
        return _resolve_single_alignment_span(alignment_data.get("normalized_alignment"), cue, occurrence)
    return _resolve_single_alignment_span(alignment_data, cue, occurrence)


def cue_ms_from_alignment(alignment_data: dict, cue: str, occurrence: int = 1) -> int | None:
    """Resolve cue end timestamp (ms) from raw alignment or {alignment, normalized_alignment}."""
    span = cue_span_ms_from_alignment(alignment_data, cue, occurrence)
    return span[1] if span is not None else None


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


def _mask_urls_and_math(text: str) -> str:
    """Mask URLs and valid LaTeX math spans (without eating currency pairs) for parity with lint_style."""
    cleaned = URL_RE.sub(" URL ", text)
    cleaned = DISPLAY_MATH_RE.sub(" MATH ", cleaned)
    cleaned = INLINE_MATH_RE.sub(" MATH ", cleaned)
    return cleaned


def _split_spoken_sentences(text: str) -> list[str]:
    """Split spoken prose into sentences while protecting CS/math abbreviations and closing quotes."""
    protected = _ABBREV_RE.sub(lambda m: m.group(0).replace(".", "\u0000"), text.strip())
    parts = [p.replace("\u0000", ".").strip() for p in _SENT_SPLIT_RE.split(protected) if p.strip()]
    return parts


def _spoken_prose_issues(
    text: str,
    where: str,
    *,
    is_tts: bool = False,
    model_id: str | None = None,
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Return ([(rule, msg), ...], [(rule, warn_msg), ...]) for spoken prose checks."""
    errors: list[tuple[str, str]] = []
    warnings: list[tuple[str, str]] = []
    plain = re.sub(r"`([^`]*)`", r"\1", text)
    lower = plain.lower()

    if "<speak" in lower:
        errors.append(("ssml", f"{where}: raw <speak> SSML is not allowed"))
    if "<break" in lower:
        if not is_tts:
            errors.append(("ssml", f"{where}: raw <break> SSML is not allowed in display text"))
        elif isinstance(model_id, str) and (
            model_id.startswith("eleven_v4") or model_id.startswith("eleven_v3")
        ):
            errors.append(("ssml", f"{where}: <break> SSML is unsupported on {model_id}; use [pause] or punctuation"))

    if not is_tts and _has_display_audio_tag(plain):
        errors.append(("display-audio-tag", f"{where}: bracketed audio tags belong in ttsText, not display text"))

    # Strip SSML <break ...> before slash checks so self-closing <break time='1s'/> never triggers a bogus slash error.
    check_body = _strip_non_spoken(plain) if is_tts else SSML_BREAK_RE.sub(" ", plain)
    masked_body = _mask_urls_and_math(check_body)

    if ";" in masked_body:
        errors.append(("semicolon", f"{where}: replace the semicolon with a period, comma, or em dash"))

    for match in re.finditer(r"(?:\S+/\S+|\b\w+\s+/\s+\w+\b)", masked_body):
        token = match.group(0).strip(".,:;!?()\"'")
        if "/" in token:
            errors.append(("slash", f"{where}: replace slash token {token!r} with spoken words"))

    slop_body = re.sub(r"\s+", " ", masked_body)
    for hit in AI_SLOP_RE.finditer(slop_body):
        errors.append(("tier1-slop", f"{where}: replace AI-slop phrase {hit.group(0)!r} with plain spoken language"))

    if not is_tts:
        for sentence in _split_spoken_sentences(masked_body):
            count = len(word_tokens(sentence))
            if count > MAX_SPOKEN_SENTENCE_WARN:
                preview = sentence[:70]
                warnings.append((
                    "sentence-length",
                    f"{where}: sentence has {count} words (soft target <= {MAX_SPOKEN_SENTENCE_WARN}): {preview}",
                ))
    return errors, warnings


def spoken_prose_errors(
    text: str,
    where: str,
    *,
    is_tts: bool = False,
    model_id: str | None = None,
) -> tuple[list[str], list[str]]:
    """Validate spoken presenter prose. Returns (hard_errors, soft_warnings)."""
    errs, warns = _spoken_prose_issues(text, where, is_tts=is_tts, model_id=model_id)
    return [m for _, m in errs], [m for _, m in warns]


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


def _extract_script_prose_detailed(
    script_path: Path,
) -> tuple[str, list[str], list[tuple[int, str, str]], list[tuple[int, str, str]]]:
    """Return (prose_md, parse_errors, [(prose_line, rule, msg)], [(prose_line, rule, warn_msg)])."""
    order, scenes, parse_errors = parse_script(script_path)
    tagged_errors: list[tuple[int, str, str]] = []
    tagged_warnings: list[tuple[int, str, str]] = []
    lines = ["# Spoken prose check", ""]
    for scene_id in order:
        for row in scenes.get(scene_id, {}).get("lines", []):
            prose_line_no = len(lines) + 1
            where = f"script:{row['line']} {row['id']}"
            row_errs, row_warns = _spoken_prose_issues(row["text"], where, is_tts=False)
            for rule, msg in row_errs:
                tagged_errors.append((prose_line_no, rule, msg))
            for rule, msg in row_warns:
                tagged_warnings.append((prose_line_no, rule, msg))
            lines.extend([row["text"].strip(), ""])
    return "\n".join(lines), parse_errors, tagged_errors, tagged_warnings


def extract_script_prose(script_path: Path) -> tuple[str, list[str], list[str]]:
    prose_md, parse_errors, tagged_errors, tagged_warnings = _extract_script_prose_detailed(script_path)
    errors = list(parse_errors) + [msg for _, _, msg in tagged_errors]
    warnings = [msg for _, _, msg in tagged_warnings]
    return prose_md, errors, warnings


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


def _alignment_word_spans_from_doc(alignment_doc: dict) -> list[tuple[str, int, int]] | None:
    if not isinstance(alignment_doc, dict):
        return None
    if "alignment" in alignment_doc or "normalized_alignment" in alignment_doc:
        primary = _alignment_word_spans(alignment_doc.get("alignment"))
        if primary:
            return primary
        return _alignment_word_spans(alignment_doc.get("normalized_alignment"))
    return _alignment_word_spans(alignment_doc)


def _chunk_intervals_from_alignment(
    chunks: list[list[str]],
    alignment_doc: dict,
    speech_start: int,
    speech_ms: int,
    window_end: int,
) -> list[tuple[int, int]] | None:
    """Map caption chunks to exact [startMs, endMs] intervals from ElevenLabs alignment word spans."""
    spans = _alignment_word_spans_from_doc(alignment_doc)
    if not spans or not chunks:
        return None

    chunk_word_lists = [[w.casefold() for w in word_tokens(" ".join(chunk))] for chunk in chunks]
    all_text_words = [w for wl in chunk_word_lists for w in wl]
    if not all_text_words:
        return None

    # Build a mapping from each text-word index -> (start_ms, end_ms) relative to speech_start.
    align_words = [w for w, _, _ in spans]
    word_times: list[tuple[int, int] | None] = [None] * len(all_text_words)

    if len(all_text_words) == len(align_words):
        for idx, (_, s_ms, e_ms) in enumerate(spans):
            word_times[idx] = (s_ms, e_ms)
    else:
        matcher = difflib.SequenceMatcher(None, all_text_words, align_words, autojunk=False)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                for k in range(i2 - i1):
                    word_times[i1 + k] = (spans[j1 + k][1], spans[j1 + k][2])
            elif tag == "replace" and (i2 - i1) > 0 and (j2 - j1) > 0:
                seg_start = spans[j1][1]
                seg_end = spans[j2 - 1][2]
                seg_dur = max(1, seg_end - seg_start)
                n_sub = i2 - i1
                for k in range(n_sub):
                    sub_s = seg_start + round(seg_dur * k / n_sub)
                    sub_e = seg_start + round(seg_dur * (k + 1) / n_sub)
                    word_times[i1 + k] = (sub_s, max(sub_s + 1, sub_e))

    # Fill any unmatched text words by interpolating between nearest neighbors.
    if not any(wt is not None for wt in word_times):
        return None
    for idx in range(len(word_times)):
        if word_times[idx] is not None:
            continue
        prev_end = 0
        for p in range(idx - 1, -1, -1):
            if word_times[p] is not None:
                prev_end = word_times[p][1]
                break
        next_start = speech_ms
        for n in range(idx + 1, len(word_times)):
            if word_times[n] is not None:
                next_start = word_times[n][0]
                break
        word_times[idx] = (prev_end, max(prev_end, next_start))

    raw_intervals: list[tuple[int, int]] = []
    cursor_idx = 0
    for wl in chunk_word_lists:
        if not wl:
            prev_e = raw_intervals[-1][1] if raw_intervals else speech_start
            raw_intervals.append((prev_e, min(window_end, prev_e + 1)))
            continue
        c_first = word_times[cursor_idx]
        c_last = word_times[cursor_idx + len(wl) - 1]
        cursor_idx += len(wl)
        assert c_first is not None and c_last is not None
        abs_s = speech_start + c_first[0]
        abs_e = speech_start + c_last[1]
        raw_intervals.append((abs_s, max(abs_s + 1, abs_e)))

    # Clamp cleanly inside [speech_start, window_end], keep monotonic, and satisfy min_cue_floor.
    min_floor = min(CAPTION_MIN_MS, max(1, speech_ms))
    adjusted: list[list[int]] = []
    for idx, (s_ms, e_ms) in enumerate(raw_intervals):
        s_clamped = max(speech_start, min(s_ms, window_end - 1))
        if idx > 0 and s_clamped < adjusted[idx - 1][1]:
            s_clamped = adjusted[idx - 1][1]
        e_clamped = max(s_clamped + 1, min(e_ms, window_end))
        adjusted.append([s_clamped, e_clamped])

    # Gently extend any chunk shorter than min_floor into available gap/tail without overlapping next chunk.
    for idx in range(len(adjusted)):
        dur = adjusted[idx][1] - adjusted[idx][0]
        if dur < min_floor:
            next_limit = adjusted[idx + 1][0] if idx + 1 < len(adjusted) else window_end
            needed = min_floor - dur
            grow_right = min(needed, max(0, next_limit - adjusted[idx][1]))
            adjusted[idx][1] += grow_right
            needed -= grow_right
            if needed > 0 and idx > 0:
                prev_min_end = adjusted[idx - 1][0] + min_floor
                avail_left = max(0, adjusted[idx][0] - prev_min_end)
                grow_left = min(needed, avail_left)
                adjusted[idx][0] -= grow_left
                if adjusted[idx - 1][1] > adjusted[idx][0]:
                    adjusted[idx - 1][1] = adjusted[idx][0]

    # If any chunk is still below min_floor (extremely dense multi-chunk line), redistribute proportionally.
    if any(b - a < min_floor for a, b in adjusted):
        return None
    if any(adjusted[i][1] > adjusted[i + 1][0] for i in range(len(adjusted) - 1)):
        return None
    return [(a, b) for a, b in adjusted]


def make_captions(plan: dict, timeline: dict, base: Path | None = None) -> list[dict]:
    flat_lines = [line for scene in timeline["scenes"] for line in scene["lines"]]
    # Index raw plan lines for optional alignmentFile lookup when locked.
    plan_line_lookup: dict[str, dict] = {}
    if isinstance(plan, dict) and isinstance(plan.get("scenes"), list):
        for sc in plan["scenes"]:
            if isinstance(sc, dict) and isinstance(sc.get("lines"), list):
                for pl in sc["lines"]:
                    if isinstance(pl, dict) and isinstance(pl.get("id"), str):
                        plan_line_lookup[pl["id"]] = pl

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

        # Prefer exact ElevenLabs alignment word spans when alignmentFile exists.
        intervals: list[tuple[int, int]] | None = None
        if base is not None:
            pl = plan_line_lookup.get(line["id"])
            pl_narr = pl.get("narration") if isinstance(pl, dict) else None
            align_rel = pl_narr.get("alignmentFile") if isinstance(pl_narr, dict) else None
            align_path = safe_relative(base, align_rel) if align_rel else None
            if align_path is not None and align_path.is_file():
                try:
                    align_doc = json.loads(align_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    align_doc = None
                if isinstance(align_doc, dict):
                    intervals = _chunk_intervals_from_alignment(
                        chunks, align_doc, speech_start, speech_ms, window_end
                    )

        if intervals is not None:
            for chunk, (start_ms, end_ms) in zip(chunks, intervals):
                wrapped = wrap_caption(" ".join(chunk)) or [" ".join(chunk)]
                cues.append({
                    "lineId": line["id"],
                    "text": "\n".join(wrapped),
                    "startMs": start_ms,
                    "endMs": end_ms,
                    "timestampMs": start_ms,
                    "confidence": None,
                })
        else:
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
    boundary_frames: list[list[int]] = []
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
        file_ref = kit_item.get("file")
        sfx_events.append({
            "id": sfx_id,
            "file": file_ref,
            "audioFile": file_ref,
            "volumeDb": kit_item.get("volumeDb", -18),
            "frame": event_frame,
            "startFrame": event_frame,
            "timing": timing,
            "source": source,
        })

    scenes_out = []
    flat_lines_out = []
    for scene in scene_records:
        scene_start_f = frame(scene["startMs"])
        scene_end_f = frame(scene["endMs"])
        scene_copy = {key: scene[key] for key in ("id", "title", "chapter", "purpose", "startMs", "endMs")}
        scene_copy["startFrame"] = scene_start_f
        scene_copy["endFrame"] = scene_end_f
        scene_copy["durationFrames"] = max(0, scene_end_f - scene_start_f)
        scene_copy["lines"] = []
        for line in scene["lines"]:
            line_start_f = frame(line["startMs"])
            line_end_f = frame(line["endMs"])
            speech_start_f = frame(line["speechStartMs"])
            speech_end_f = frame(line["speechEndMs"])
            line_last_f = max(line_start_f, line_end_f - 1)
            line_copy = {
                key: line[key]
                for key in (
                    "id", "sceneId", "chapter", "text", "ttsText", "kind", "role",
                    "delivery", "visualBeat", "onScreen", "audioFile", "anchors",
                    "startMs", "endMs", "speechStartMs", "speechEndMs",
                    "cueStartMs", "cueStartLandMs", "cueMs", "cueLandMs",
                    "leadInMs", "holdAfterMs",
                )
            }
            if line.get("sfx"):
                line_copy["sfx"] = line["sfx"]
            cues_out = []
            for cue_idx, cue_item in enumerate(line["cues"]):
                cue_start_f = frame(cue_item["cueStartLandMs"])
                cue_frame_val = frame(cue_item["cueLandMs"])
                cue_entry = {
                    "word": cue_item["word"],
                    "occurrence": cue_item["occurrence"],
                    "visual": cue_item["visual"],
                    "cueStartMs": cue_item["cueStartMs"],
                    "cueStartLandMs": cue_item["cueStartLandMs"],
                    "cueStartFrame": cue_start_f,
                    "cueMs": cue_item["cueMs"],
                    "cueLandMs": cue_item["cueLandMs"],
                    "cueFrame": cue_frame_val,
                }
                if cue_item.get("sfx"):
                    cue_entry["sfx"] = cue_item["sfx"]
                    add_sfx_event(cue_item["sfx"], cue_frame_val, cue_frame_val, f"{line['id']}.cues[{cue_idx}]")
                cues_out.append(cue_entry)
                samples.add(min(line_last_f, cue_frame_val + 15))
            line_copy["cues"] = cues_out
            line_cue_start_frame = frame(line["cueStartLandMs"]) if line.get("cueStartLandMs") is not None else None
            line_cue_frame = frame(line["cueLandMs"]) if line.get("cueLandMs") is not None else None
            latest_cue_f = (
                max(c["cueFrame"] for c in cues_out)
                if cues_out
                else line_cue_frame
            )
            if latest_cue_f is not None:
                settled_frame = min(line_last_f, max(latest_cue_f + 15, speech_end_f))
            else:
                settled_frame = min(line_last_f, max(speech_end_f, line_start_f))
            settled_frame = min(max(0, settled_frame), last_frame)
            samples.add(settled_frame)

            line_copy.update({
                "startFrame": line_start_f,
                "endFrame": line_end_f,
                "durationFrames": max(0, line_end_f - line_start_f),
                "speechStartFrame": speech_start_f,
                "speechEndFrame": speech_end_f,
                "cueStartFrame": line_cue_start_frame,
                "cueFrame": line_cue_frame,
                "settledFrame": settled_frame,
            })
            if line.get("sfx"):
                base_f = line_cue_frame if line_cue_frame is not None else speech_start_f
                add_sfx_event(line["sfx"], base_f, speech_end_f, line["id"])
            scene_copy["lines"].append(line_copy)
            flat_lines_out.append(line_copy)
        scenes_out.append(scene_copy)

    transitions_out = []
    for transition in transitions:
        t_start_ms = transition["previousEndMs"] - transition["ms"]
        t_end_ms = transition["previousEndMs"]
        midpoint_ms = transition["previousEndMs"] - transition["ms"] // 2
        bridge_ms = transition["audioOverlapMs"]
        bridge_start_ms = midpoint_ms - bridge_ms // 2
        bridge_end_ms = bridge_start_ms + bridge_ms
        t_start_f = frame(t_start_ms)
        t_end_f = frame(t_end_ms)
        t_mid_f = min(max(0, frame(midpoint_ms)), last_frame)
        t_out = {
            "sceneId": transition["sceneId"],
            "kind": transition["kind"],
            "carrier": transition["carrier"],
            "ms": transition["ms"],
            "audioOverlapMs": bridge_ms,
            "allowSpeechBridge": transition["allowSpeechBridge"],
            "startMs": t_start_ms,
            "endMs": t_end_ms,
            "midpointMs": midpoint_ms,
            "startFrame": t_start_f,
            "endFrame": t_end_f,
            "durationFrames": max(0, t_end_f - t_start_f),
            "midpointFrame": t_mid_f,
            "audioBridgeStartMs": bridge_start_ms,
            "audioBridgeEndMs": bridge_end_ms,
        }
        if transition.get("sfx"):
            t_out["sfx"] = transition["sfx"]
            add_sfx_event(
                transition["sfx"],
                t_mid_f,
                t_end_f,
                f"{transition['sceneId']}.transitionIn",
            )
        transitions_out.append(t_out)
        boundary_frames.append([max(0, t_mid_f - 1), t_mid_f, min(last_frame, t_mid_f + 1)])

    samples = {min(max(0, value), last_frame) for value in samples}
    sfx_events.sort(key=lambda item: (item["frame"], item["source"]))
    meta_out = {
        key: meta.get(key)
        for key in (
            "slug", "title", "compositionId", "depth", "entry_profile", "effort",
            "fps", "width", "height", "planningWpm",
        )
    }
    raw_cap_mode = presentation_out.get("captionsMode")
    if raw_cap_mode == "burned":
        caption_mode_top = "burned_in"
    elif raw_cap_mode == "sidecar":
        caption_mode_top = "sidecar"
    else:
        caption_mode_top = "off"
    captions_cfg = plan.get("captions") if isinstance(plan, dict) else None
    captions_file = (
        captions_cfg.get("json")
        if isinstance(captions_cfg, dict) and isinstance(captions_cfg.get("json"), str)
        else None
    )
    room_tone_top = sound_design_out.get("roomTone") if isinstance(sound_design_out, dict) else None

    return {
        "schemaVersion": 3,
        "version": 3,
        "slug": meta_out.get("slug"),
        "fps": fps,
        "width": meta_out.get("width"),
        "height": meta_out.get("height"),
        "totalFrames": duration_frames,
        "durationMs": total_ms,
        "durationFrames": duration_frames,
        "captionMode": caption_mode_top,
        "captionsFile": captions_file,
        "roomTone": room_tone_top,
        "meta": meta_out,
        "presentation": presentation_out,
        "soundDesign": sound_design_out,
        "sfxEvents": sfx_events,
        "sampleFrames": sorted(samples),
        "boundaryFrames": boundary_frames,
        "scenes": scenes_out,
        "transitions": transitions_out,
        "lines": flat_lines_out,
    }


def run_peer_validator(skill: str, script: str, *args: Path | str) -> None:
    validator = find_peer_script(skill, f"scripts/{script}", anchor_file=Path(__file__))
    if validator is None:
        raise ValueError(f"install {skill} in a trusted skill root to verify this plan")
    result = subprocess.run([sys.executable, str(validator), *args], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{skill} validation failed: {(result.stderr or result.stdout).strip()}")


def episode_scope(plan: dict, plan_path: Path, spine_file: Path) -> set[str]:
    raw = plan["seriesPath"]
    series_file = spine_file.parent.parent / "series.json"
    if not isinstance(raw, str) or (plan_path.parent / raw).resolve() != series_file:
        raise ValueError("seriesPath must point to series.json beside the shared spine folder")
    run_peer_validator("epos", "check_series.py", series_file, "--spine", spine_file)
    series = json.loads(series_file.read_text(encoding="utf-8"))
    for episode in series["episodes"]:
        if episode["lessonSlug"] == plan["meta"]["slug"]:
            if (series_file.parents[2] / episode["planPath"]).resolve() != plan_path:
                raise ValueError("episode planPath does not point to this plan")
            return set(episode["primaryConceptIds"])
    raise ValueError("meta.slug has no episode assignment in series.json")


def check_linked_spine_contract(
    spine_file: Path,
    spine_doc: dict,
    exp_file: Path | None,
    exp_doc: dict | None,
) -> list[str]:
    """Validate the verified spine/exports pair before Mimesis trusts or pins its hashes."""
    errs: list[str] = []
    model_cfg = spine_doc.get("model") if isinstance(spine_doc.get("model"), dict) else {}
    mode = model_cfg.get("mode", "none")
    exports_rel = model_cfg.get("exportsPath")
    needs_exports = mode not in (None, "none") or bool(exports_rel)
    if mode in ("executable", "truth_table") and not (isinstance(exports_rel, str) and exports_rel.strip()):
        errs.append("spinePath: spine.json model.exportsPath is missing for non-none model mode")
        return errs
    if not needs_exports:
        return errs
    if exp_file is None or not exp_file.is_file():
        errs.append(f"spinePath: exports.json not found: {exports_rel}")
        return errs
    pin = model_cfg.get("exportsSha256")
    if not isinstance(pin, str) or not HEX64.fullmatch(pin):
        errs.append("spinePath: spine.json model.exportsSha256 is missing; run validate_spine.py --sync-hashes")
    elif pin != sha256_file(exp_file):
        errs.append("spinePath: spine.json model.exportsSha256 does not match exports.json")
    if exp_doc is None:
        errs.append("spinePath: exports.json could not be read")
        return errs
    if exp_doc.get("version") != SPINE_VERSION or exp_doc.get("spineSlug") != spine_doc.get("slug"):
        errs.append(f"spinePath: exports.json version must be {SPINE_VERSION} and spineSlug must match spine.slug")
    if "revision" in spine_doc and exp_doc.get("spineRevision") != spine_doc.get("revision"):
        errs.append("spinePath: exports.json spineRevision does not match spine.revision; regenerate exports")
    if mode == "executable":
        script_raw = model_cfg.get("scriptPath")
        if not isinstance(script_raw, str) or not script_raw.strip():
            errs.append("spinePath: spine.json model.scriptPath is required when model.mode is 'executable'")
        else:
            mpath = safe_relative(spine_file.parent, script_raw.strip())
            if mpath is None or not mpath.is_file():
                errs.append(f"spinePath: model script not found: {script_raw}")
            elif exp_doc.get("modelSha256") != sha256_file(mpath):
                errs.append("spinePath: exports.json is stale against model.scriptPath; regenerate exports.json")
    raw_exp_claims = exp_doc.get("claims")
    if not isinstance(raw_exp_claims, dict):
        errs.append("spinePath: exports.json claims must be an object")
        return errs
    for key, rec in raw_exp_claims.items():
        if not isinstance(rec, dict):
            errs.append(f"spinePath: exports.json.claims[{key}] must be an object")
            continue
        if rec.get("passed") is not True:
            errs.append(f"spinePath: exports.json claim {key!r} passed must be true")
        if rec.get("counterexamplePassed") is not True:
            errs.append(f"spinePath: exports.json claim {key!r} counterexamplePassed must be true")
        if not (isinstance(rec.get("clause"), str) and rec["clause"].strip()):
            errs.append(f"spinePath: exports.json claim {key!r} needs a non-empty clause")
    spine_claims = spine_doc.get("claims") if isinstance(spine_doc.get("claims"), list) else []
    computed_keys = set()
    for cl in spine_claims:
        if isinstance(cl, dict) and cl.get("kind") == "computed" and isinstance(cl.get("exportKey"), str):
            computed_keys.add(cl["exportKey"])
    for key in sorted(computed_keys - set(raw_exp_claims)):
        errs.append(f"spinePath: exports.json is missing computed claim {key!r}")
    for key in sorted(set(raw_exp_claims) - computed_keys):
        errs.append(f"spinePath: exports.json has orphan claim {key!r} not in spine.json")
    return errs


def validate(plan_path: Path, script_path: Path | None = None, stage: str = "deliver", *, sync_hashes: bool = False):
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
    if "depth" in meta and (not isinstance(meta["depth"], str) or meta["depth"] not in DEPTHS):
        err("meta.depth must be 'low', 'medium', or 'high'")
    meta_profile: str | None = None
    if "entry_profile" in meta:
        meta_profile = normalize_entry_profile(meta.get("entry_profile"))
        if meta_profile is None:
            err("meta.entry_profile must be 'novice', 'practitioner', or 'advanced' (legacy alias 'course_baseline' accepted)")
    if meta_profile:
        meta["entry_profile"] = meta_profile
    for key in ("fps", "width", "height", "planningWpm"):
        if not is_int(meta.get(key)) or meta[key] <= 0:
            err(f"meta.{key} must be a positive integer")
    planning_wpm = meta["planningWpm"] if is_int(meta.get("planningWpm")) and meta["planningWpm"] > 0 else 150

    if (
        re.search(r"ELEVENLABS_API_KEY\s*=", raw_plan)
        or '"apiKey"' in raw_plan
        or re.search(r"xi-api-key", raw_plan, re.IGNORECASE)
        or re.search(r"\bsk_[A-Za-z0-9]{20,}\b", raw_plan)
    ):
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
            env_logical = Path(os.path.abspath(env_raw))
            env_resolved = Path(env_raw).resolve()
            public_dir = base / "video" / "public"
            if (
                path_is_inside(env_resolved, base)
                or path_is_inside(env_resolved, public_dir)
                or path_is_inside(env_logical, base)
                or path_is_inside(env_logical, public_dir)
                or any(
                    str(env_logical).startswith(str(p.resolve()) + os.sep) or str(env_logical) == str(p.resolve())
                    for p in (base, public_dir)
                )
            ):
                err("narration.envFile must stay outside the run folder and Remotion public folder")
        for key in ("modelId", "outputFormat"):
            if not isinstance(narration.get(key), str) or not narration[key].strip():
                err(f"narration.{key} must be a non-empty string")
        model_id = narration.get("modelId") if isinstance(narration.get("modelId"), str) else None
        output_fmt = (narration.get("outputFormat") or "").strip().lower() if isinstance(narration.get("outputFormat"), str) else ""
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
        if audio_effects is not None:
            if not isinstance(audio_effects, dict):
                err("narration.audioEffects must be an object or null")
            else:
                for ae_key, ae_val in audio_effects.items():
                    if ae_key not in AUDIO_EFFECTS_KEYS:
                        hint = AUDIO_EFFECTS_CAMEL_HINTS.get(ae_key)
                        if hint:
                            err(f"narration.audioEffects.{ae_key} is not allowed (did you mean snake_case '{hint}'?)")
                        else:
                            err(f"narration.audioEffects.{ae_key} is not an allowed field")
                        continue
                    if ae_val is None:
                        continue
                    if ae_key in ("filter_preset_id", "environment_id", "background_noise_id"):
                        if not isinstance(ae_val, str) or not ae_val.strip():
                            err(f"narration.audioEffects.{ae_key} must be a non-empty string or null")
                    elif ae_key in ("distance", "send_level"):
                        if not is_number(ae_val) or ae_val < 0.0 or ae_val > 1.0:
                            err(f"narration.audioEffects.{ae_key} must be a number between 0.0 and 1.0")
                    elif ae_key == "pan":
                        if not is_number(ae_val) or ae_val < -1.0 or ae_val > 1.0:
                            err("narration.audioEffects.pan must be a number between -1.0 and 1.0")
                if output_fmt.startswith(("pcm", "ulaw", "alaw")):
                    has_stereo_fx = (
                        bool(audio_effects.get("environment_id"))
                        or (is_number(audio_effects.get("pan")) and audio_effects.get("pan") != 0)
                        or (is_number(audio_effects.get("send_level")) and audio_effects.get("send_level") > 0)
                    )
                    if has_stereo_fx:
                        err(
                            f"narration.audioEffects reverb/pan requires a stereo outputFormat (mp3_*, wav_*, opus_*), not {output_fmt!r}"
                        )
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
        settings = narration.get("settings")
        if not isinstance(settings, dict):
            err("narration.settings must be an object")
        else:
            for s_key, s_val in settings.items():
                if s_key not in NARRATION_SETTINGS_KEYS:
                    hint = NARRATION_SETTINGS_CAMEL_HINTS.get(s_key)
                    if hint:
                        err(f"narration.settings.{s_key} is not allowed (did you mean snake_case '{hint}'?)")
                    else:
                        err(f"narration.settings.{s_key} is not an allowed field")
                    continue
                if s_val is None:
                    continue
                if s_key in ("stability", "similarity_boost", "clone_strength", "style"):
                    if not is_number(s_val) or s_val < 0.0 or s_val > 1.0:
                        err(f"narration.settings.{s_key} must be a number between 0.0 and 1.0")
                elif s_key == "speed":
                    if not is_number(s_val) or s_val < 0.5 or s_val > 2.0:
                        err("narration.settings.speed must be a number between 0.5 and 2.0")
                elif s_key == "use_speaker_boost":
                    if not isinstance(s_val, bool):
                        err("narration.settings.use_speaker_boost must be true or false")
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
                            "audioFile": rt_file,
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

    # Optional canonical Knowledge Spine linkage (spinePath -> spine.json + linked exports.json + spineRef)
    spine_claims: dict[str, dict] | None = None
    spine_concepts: set[str] | None = None
    spine_concept_ids: set[str] | None = None
    spine_concept_status: dict[str, str] | None = None
    spine_sources: set[str] | None = None
    spine_symbol_tokens: set[str] | None = None
    exports_claims: dict[str, dict] | None = None
    spine_file: Path | None = None
    exp_file: Path | None = None

    spine_path_raw = plan.get("spinePath")
    spine_ref = plan.get("spineRef")
    if isinstance(spine_path_raw, str) and spine_path_raw.strip():
        try:
            spine_file = (base / spine_path_raw.strip()).resolve()
            run_peer_validator("episteme", "validate_spine.py", spine_file)
        except (OSError, ValueError) as exc:
            return [f"refusing to record hashes or use invalid evidence: {exc}"], warnings, None
        if sync_hashes:
            # Validate the proposed reference in memory before changing the saved plan.
            spine_ref = {}
    if spine_ref is not None:
        if not isinstance(spine_ref, dict):
            err("plan.spineRef must be an object or null")
        else:
            check_keys(spine_ref, SPINE_REF_KEYS, "spineRef")
            for ref_key in ("sha256", "exportsSha256"):
                ref_val = spine_ref.get(ref_key)
                if ref_val is not None and (not isinstance(ref_val, str) or not HEX64.fullmatch(ref_val)):
                    err(f"spineRef.{ref_key} must be a lowercase SHA-256 digest or null")
            rev_val = spine_ref.get("revision")
            if rev_val is not None and (not is_int(rev_val) or rev_val < 1):
                err("spineRef.revision must be a positive integer or null")

    if spine_path_raw is not None:
        if not isinstance(spine_path_raw, str) or not spine_path_raw.strip():
            err("plan.spinePath must be a non-empty string or null")
        elif not isinstance(spine_ref, dict):
            err("plan.spineRef is required when spinePath is set; run --sync-hashes after Episteme verification")
        else:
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
                        actual_spine_sha = sha256_file(spine_file)
                        actual_revision = spine_revision(spine_doc)
                        if sync_hashes:
                            spine_ref.update(sha256=actual_spine_sha, revision=actual_revision)
                        if spine_ref.get("sha256") != actual_spine_sha:
                            err(
                                "spineRef.sha256 does not match spine.json; "
                                "rerun check_plan.py --sync-hashes after reviewing spine changes"
                            )
                        if spine_ref.get("revision") != actual_revision:
                            err("spineRef.revision does not match spine.revision; rerun --sync-hashes after reviewing spine changes")
                        spine_profile = normalize_entry_profile(spine_doc.get("entry_profile"))
                        for key, value in (("entry_profile", spine_profile), ("depth", spine_doc.get("depth"))):
                            if value is not None and meta.setdefault(key, value) != value:
                                err(f"meta.{key} differs from spine.{key}; request changes through Episteme")
                        # Warn on sibling manifest.json hash/revision/stale mismatch if present.
                        manifest_path = base.parent / "manifest.json"
                        if manifest_path.is_file():
                            try:
                                m_doc = json.loads(manifest_path.read_text(encoding="utf-8"))
                            except (OSError, json.JSONDecodeError):
                                m_doc = None
                            if isinstance(m_doc, dict):
                                m_spine = m_doc.get("spine")
                                m_sha = m_spine.get("sha256") if isinstance(m_spine, dict) else None
                                m_rev = m_spine.get("revision") if isinstance(m_spine, dict) else None
                                if (
                                    isinstance(m_sha, str) and HEX64.fullmatch(m_sha) and m_sha != actual_spine_sha
                                ) or (is_int(m_rev) and m_rev != actual_revision):
                                    warn(
                                        "manifest.json: spine hash/revision differs from live spine.json; "
                                        "Episteme must sync the manifest and flag stale deliverables"
                                    )
                                m_mod = (m_doc.get("modalities") or {}).get("video") if isinstance(m_doc.get("modalities"), dict) else None
                                if isinstance(m_mod, dict) and m_mod.get("stale") is True:
                                    warn("manifest.json: modalities.video is flagged stale; rebuild and re-verify this video")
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
                        spine_concept_ids = {
                            c["id"]
                            for c in spine_doc.get("concepts", [])
                            if isinstance(c, dict) and isinstance(c.get("id"), str) and c["id"].strip()
                        }
                        spine_concept_status = {
                            c["id"]: c.get("status") if isinstance(c.get("status"), str) else ""
                            for c in spine_doc.get("concepts", [])
                            if isinstance(c, dict) and isinstance(c.get("id"), str) and c["id"].strip()
                        }
                        spine_sources = {
                            s["id"]
                            for s in spine_doc.get("sources", [])
                            if isinstance(s, dict) and isinstance(s.get("id"), str) and s["id"].strip()
                        }
                        spine_symbol_tokens = {
                            sym["symbol"]
                            for sym in spine_doc.get("symbols", [])
                            if isinstance(sym, dict) and isinstance(sym.get("symbol"), str) and sym["symbol"].strip()
                        }
                        model_cfg = spine_doc.get("model")
                        model_mode = model_cfg.get("mode") if isinstance(model_cfg, dict) else "none"
                        exports_rel = model_cfg.get("exportsPath") if isinstance(model_cfg, dict) else None
                        needs_exports_file = model_mode not in (None, "none") or bool(exports_rel)
                        exp_doc = None
                        if not needs_exports_file and spine_ref.get("exportsSha256") is not None:
                            err("spineRef.exportsSha256 must be absent or null for a spine without exports")
                        if needs_exports_file:
                            if not isinstance(exports_rel, str) or not exports_rel.strip():
                                err("spinePath: spine.json model.exportsPath is missing for non-none model mode")
                            else:
                                exp_file = safe_relative(spine_file.parent, exports_rel.strip())
                                if exp_file is None:
                                    err(
                                        f"spinePath: spine.json model.exportsPath {exports_rel!r} must be a relative path inside the spine folder"
                                    )
                                elif not exp_file.is_file():
                                    err(f"spinePath: exports.json not found: {exports_rel}")
                                else:
                                    if sync_hashes:
                                        spine_ref["exportsSha256"] = sha256_file(exp_file)
                                    elif spine_ref.get("exportsSha256") != sha256_file(exp_file):
                                        err(
                                            "spineRef.exportsSha256 does not match exports.json; "
                                            "rerun check_plan.py --sync-hashes after reviewing export changes"
                                        )
                                    try:
                                        exp_doc = json.loads(exp_file.read_text(encoding="utf-8"))
                                    except (OSError, json.JSONDecodeError) as exc:
                                        err(f"spinePath: cannot read exports.json: {exc}")
                                    else:
                                        for contract_err in check_linked_spine_contract(spine_file, spine_doc, exp_file, exp_doc):
                                            err(contract_err)
                                        raw_exp_claims = exp_doc.get("claims") if isinstance(exp_doc, dict) else None
                                        if isinstance(raw_exp_claims, dict):
                                            exports_claims = {
                                                k: v if isinstance(v, dict) else {}
                                                for k, v in raw_exp_claims.items()
                                                if isinstance(k, str)
                                            }
                                        else:
                                            err("spinePath: exports.json claims must be an object")

                        # Verify top-level registries against spine.json (matches validate_spine --plan).
                        for cid in sorted(registries["claims"]):
                            if cid not in spine_claims:
                                err(f"claims: {cid!r} is not listed in spine.json claims")
                            elif exports_claims is not None:
                                c_obj = spine_claims[cid]
                                exp_key = c_obj.get("exportKey") or cid
                                needs_export = bool(c_obj.get("exportKey")) or c_obj.get("kind") == "computed"
                                if needs_export and exp_key not in exports_claims:
                                    err(f"claims: {cid!r} (exportKey {exp_key!r}) is missing from exports.json claims")
                                elif exp_key in exports_claims and exports_claims[exp_key].get("passed") is not True:
                                    err(f"claims: {cid!r} did not pass verification in exports.json (passed must be true)")
                        for lid in sorted(registries["ledger"]):
                            if lid not in spine_concepts:
                                err(f"ledger: {lid!r} is not listed in spine.json concepts or symbols")
                        for sid in sorted(registries["sources"]):
                            if sid not in spine_sources:
                                err(f"sources: {sid!r} is not listed in spine.json sources")
    elif isinstance(spine_ref, dict):
        err("plan.spineRef requires a non-null spinePath")
    meta.setdefault("depth", "medium")
    assigned = None
    if plan.get("seriesPath") is not None:
        if spine_file is None or spine_concept_status is None:
            err("seriesPath requires a verified shared spine")
        elif not errors:
            try:
                assigned = episode_scope(plan, plan_path, spine_file)
            except (OSError, ValueError) as exc:
                err(f"seriesPath: {exc}")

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
                        elif exp_key in exports_claims and exports_claims[exp_key].get("passed") is not True:
                            err(f"{where}: {token!r} failed verification in exports.json (passed must be true)")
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
    insight_concepts: dict[str, list[str]] = {}
    insight_user_approved: dict[str, bool] = {}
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
        cids = insight.get("conceptIds")
        if cids is not None:
            if not isinstance(cids, list) or any(not isinstance(item, str) or not item.strip() for item in cids):
                err(f"insight {insight_id}.conceptIds must be a list of spine concept IDs")
                cids = []
            elif len(set(cids)) != len(cids):
                err(f"insight {insight_id}.conceptIds contains duplicates")
        approval = insight.get("userApproved")
        if approval is not None and not isinstance(approval, bool):
            err(f"insight {insight_id}.userApproved must be true or false")
        insight_concepts[insight_id] = list(cids) if isinstance(cids, list) else []
        insight_user_approved[insight_id] = approval is True
        if spine_concept_ids is not None:
            if not insight_concepts[insight_id]:
                err(f"insight {insight_id}.conceptIds must link to at least one spine.json concept ID")
            for cid in insight_concepts[insight_id]:
                if cid not in spine_concept_ids:
                    err(f"insight {insight_id}.conceptIds: {cid!r} is not a concept ID in spine.json")
                elif status == "core" and spine_concept_status and spine_concept_status.get(cid) == "deferred":
                    err(f"insight {insight_id}: core insight cannot claim spine-deferred concept {cid!r}")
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
        else:
            if len(set(symbols)) != len(symbols):
                err(f"continuity {entity_id}.symbols contains duplicates")
            if spine_symbol_tokens is not None:
                for sym_tok in symbols:
                    if sym_tok not in spine_symbol_tokens:
                        err(f"continuity {entity_id}.symbols: {sym_tok!r} is not listed in spine.json symbols")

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
    if spine_concept_status is not None:
        core_spine_concepts = {cid for cid, st in spine_concept_status.items() if st == "core"}
        if assigned is not None:
            for iid, cids in insight_concepts.items():
                outside = (set(cids) & core_spine_concepts) - assigned
                if outside:
                    err(f"insight {iid} claims another episode's core concepts: {sorted(outside)}")
            core_spine_concepts = assigned
        for cid in sorted(core_spine_concepts):
            covered = any(
                insight_status.get(iid) == "core"
                and iid in mapped_insights
                and cid in cids
                for iid, cids in insight_concepts.items()
            )
            deferred_ok = any(
                insight_status.get(iid) == "deferred"
                and insight_user_approved.get(iid, False)
                and cid in cids
                for iid, cids in insight_concepts.items()
            )
            if not covered and not deferred_ok:
                err(
                    f"spine core concept {cid!r} is not covered by a mapped video insight "
                    "or a user-approved deferred insight (set userApproved: true with a reason)"
                )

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
            elif not LINE_ID_RE.fullmatch(line_id) or line_id in (".", "..") or ".." in line_id:
                err(f"{line_where}.id {line_id!r} must match ^[A-Za-z0-9._-]+$ with no path traversal")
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
            cue_start_ms_resolved: int | None = None
            cue_ms_list: list[int] | None = None
            cue_start_ms_list: list[int | None] | None = None
            line_audio_file: str | None = None
            alignment_doc = None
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
                        line_audio_file = audio_rel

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
                                and not isinstance(loaded_doc.get("normalized_alignment"), dict)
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
                            expected_span = cue_span_ms_from_alignment(alignment_doc, cue, occurrence)
                            if expected_span is None:
                                err(f"{line_id}: alignment cannot resolve cue {cue!r}")
                            else:
                                cue_start_ms_resolved = expected_span[0]
                                if cue_ms != expected_span[1]:
                                    err(
                                        f"{line_id}: narration.cueMs {cue_ms} does not match alignment "
                                        f"{expected_span[1]} for cue {cue!r}; run narrate.py --sync-cues"
                                    )
                    elif raw_cue_ms is not None:
                        err(f"{line_id}: narration.cueMs must be null or omitted when line.cue is empty")

                    raw_cue_ms_list = line_narration.get("cueMsList")
                    if parsed_cues:
                        if not isinstance(raw_cue_ms_list, list) or len(raw_cue_ms_list) != len(parsed_cues):
                            err(f"{line_id}: narration.cueMsList must have {len(parsed_cues)} entries matching line.cues")
                        else:
                            valid_list: list[int] = []
                            valid_starts: list[int | None] = []
                            for c_idx, (c_val, c_spec) in enumerate(zip(raw_cue_ms_list, parsed_cues)):
                                if not is_int(c_val) or c_val < 0:
                                    err(f"{line_id}: narration.cueMsList[{c_idx}] must be a non-negative integer")
                                    valid_list.append(0)
                                    valid_starts.append(None)
                                    continue
                                if measured_ms is not None and c_val > measured_ms:
                                    err(f"{line_id}: narration.cueMsList[{c_idx}] cannot exceed measuredMs")
                                valid_list.append(c_val)
                                c_start_val: int | None = None
                                if alignment_doc is not None:
                                    expected_span = cue_span_ms_from_alignment(
                                        alignment_doc, c_spec["word"], c_spec["occurrence"]
                                    )
                                    if expected_span is None:
                                        err(f"{line_id}: alignment cannot resolve cues[{c_idx}] {c_spec['word']!r}")
                                    else:
                                        c_start_val = expected_span[0]
                                        if c_val != expected_span[1]:
                                            err(
                                                f"{line_id}: narration.cueMsList[{c_idx}] {c_val} does not match alignment "
                                                f"{expected_span[1]} for {c_spec['word']!r}; run narrate.py --sync-cues"
                                            )
                                valid_starts.append(c_start_val)
                            cue_ms_list = valid_list
                            cue_start_ms_list = valid_starts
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
                if cue and cue_ms is not None:
                    cue_rel = cue_ms
                    if cue_start_ms_resolved is not None:
                        cue_start_rel = min(cue_start_ms_resolved, cue_rel)
                    else:
                        est_s, _ = estimate_cue_span_ms(tts_text, cue, occurrence, speech_ms)
                        cue_start_rel = min(est_s, cue_rel)
                elif cue:
                    cue_start_rel, cue_rel = estimate_cue_span_ms(tts_text, cue, occurrence, speech_ms)
                else:
                    cue_start_rel = cue_rel = None
            else:
                spoken_words = len(word_tokens(_strip_non_spoken(tts_text)))
                speech_ms = max(400, round(spoken_words * 60000 / planning_wpm))
                if cue:
                    cue_start_rel, cue_rel = estimate_cue_span_ms(tts_text, cue, occurrence, speech_ms)
                else:
                    cue_start_rel = cue_rel = None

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
                    c_start_candidate = (
                        cue_start_ms_list[c_idx]
                        if cue_start_ms_list is not None and c_idx < len(cue_start_ms_list)
                        else None
                    )
                    if c_start_candidate is not None:
                        c_start_rel = min(c_start_candidate, c_rel)
                    else:
                        est_s, _ = estimate_cue_span_ms(tts_text, c_spec["word"], c_spec["occurrence"], speech_ms)
                        c_start_rel = min(est_s, c_rel)
                else:
                    c_start_rel, c_rel = estimate_cue_span_ms(
                        tts_text, c_spec["word"], c_spec["occurrence"], speech_ms
                    )
                resolved_cues.append({
                    "word": c_spec["word"],
                    "occurrence": c_spec["occurrence"],
                    "visual": c_spec["visual"],
                    "sfx": c_spec.get("sfx"),
                    "cueStartMs": c_start_rel,
                    "cueStartLandMs": speech_start + c_start_rel,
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
                "onScreen": on_screen,
                "audioFile": line_audio_file,
                "sfx": line_sfx,
                "anchors": anchors,
                "cues": resolved_cues,
                "chapter": chapter_id,
                "sceneId": scene_id,
                "startMs": cursor,
                "endMs": line_end,
                "speechStartMs": speech_start,
                "speechEndMs": speech_end,
                "cueStartMs": cue_start_rel,
                "cueStartLandMs": speech_start + cue_start_rel if cue_start_rel is not None else None,
                "cueMs": cue_rel,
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
            deficit = previous[1] - current[0]
            prev_sc = line_map.get(previous[2], {}).get("sceneId")
            curr_sc = line_map.get(current[2], {}).get("sceneId")
            if prev_sc and curr_sc and prev_sc != curr_sc:
                err(
                    f"{current[2]} speech overlaps {previous[2]} by {deficit} ms; "
                    f"need +{deficit} ms across {prev_sc}.tailMs / {previous[2]}.holdAfterMs / {current[2]}.leadInMs"
                )
            else:
                err(
                    f"{current[2]} speech overlaps {previous[2]} by {deficit} ms; "
                    f"need +{deficit} ms across {previous[2]}.holdAfterMs / {current[2]}.leadInMs"
                )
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

    # Novice entry_profile soft reminder: concrete analogies + explicit boundaries
    all_lines_flat = [line for sc in scene_records for line in sc["lines"]]
    if meta.get("entry_profile") == "novice" and all_lines_flat:
        kinds_present = {line.get("kind") for line in all_lines_flat}
        missing_novice = [k for k in ("analogy", "boundary") if k not in kinds_present]
        if missing_novice:
            warn(
                f"novice entry_profile: plan has zero {'/'.join(missing_novice)} line(s); "
                "a novice video needs concrete analogies and explicit boundaries"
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
                    locked_sidecar = (
                        provider == "elevenlabs"
                        and mode == "locked"
                        and captions_mode == "sidecar"
                    )
                    if word_count >= 4 and wpm > CAPTION_MAX_WPM:
                        line_words = len(re.findall(r"\S+", line["text"]))
                        spoken_wpm = (line_words * 60000 / line_speech_ms) if line_speech_ms > 0 else CAPTION_MAX_WPM
                        # In locked ElevenLabs sidecar mode, never deadlock fast energetic hooks that match real voice pace.
                        # Still catch artificially compressed/truncated captions whose rate far exceeds the actual spoken pace.
                        if locked_sidecar and (
                            wpm <= spoken_wpm * 1.15
                            or (duration >= line_speech_ms * 0.9)
                        ):
                            warn(
                                f"{where}: fast sidecar reading rate ({wpm:.0f} WPM > {CAPTION_MAX_WPM} WPM; "
                                f"matches locked voice ~{spoken_wpm:.0f} WPM)"
                            )
                        else:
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

    if sync_hashes and spine_file is not None and not errors:
        original = json.loads(raw_plan)
        if original.get("spineRef") != spine_ref:
            original["spineRef"] = spine_ref
            try:
                plan_path.write_text(json.dumps(original, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            except OSError as exc:
                err(f"cannot update spineRef: {exc}")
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

    # Standalone fixtures exercise local checks. The golden suite runs the real peer validators.
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as temp, patch(__name__ + ".run_peer_validator"):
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

        # Effort and learner profile are independent: novice triggers analogies, ultra does not
        ultra_plan = copy.deepcopy(example_plan)
        ultra_plan["meta"]["effort"] = "ultra"
        ultra_plan["meta"]["entry_profile"] = "practitioner"
        u_errs, u_warns, _ = check_plan(ultra_plan, "ultra_no_novice.json")
        assert u_errs == [], u_errs
        assert not any("novice entry_profile" in w for w in u_warns), u_warns
        novice_plan = copy.deepcopy(example_plan)
        novice_plan["meta"]["entry_profile"] = "novice"
        n_errs, n_warns, _ = check_plan(novice_plan, "novice_warn.json")
        assert n_errs == [], n_errs
        assert any("novice entry_profile" in w and "analogy/boundary" in w for w in n_warns), n_warns
        legacy_profile = copy.deepcopy(example_plan)
        legacy_profile["meta"]["entry_profile"] = "course_baseline"
        assert check_plan(legacy_profile, "legacy_profile.json")[0] == []

        # Canonical spinePath linkage verifies claims, concepts, sources, symbols, spineRef, and exports.json
        spine_dir = work / "spine_case" / "spine"
        video_dir = work / "spine_case" / "video"
        spine_dir.mkdir(parents=True)
        video_dir.mkdir(parents=True)
        model_script = spine_dir / "model.py"
        model_script.write_text("assert 16 // 2 == 8\n", encoding="utf-8")
        spine_obj = {
            "version": 1, "slug": "binary-search", "title": "Test", "depth": "medium",
            "entry_profile": "practitioner", "revision": 1,
            "entryState": [{"id": "E01", "label": "Counting"}],
            "sources": [{"id": "SRC01", "label": "Book", "kind": "citation"}],
            "concepts": [{"id": "K01", "name": "Halving", "status": "core", "sourceStatus": "explicit", "summary": "S", "boundary": "B", "sourceRefs": ["SRC01"]}],
            "edges": [],
            "symbols": [
                {"id": "SYM01", "symbol": "lo", "quantity": "low", "domainUnits": "idx", "spokenForm": "low", "onScreen": "lo", "conceptId": "K01"},
                {"id": "SYM02", "symbol": "hi", "quantity": "high", "domainUnits": "idx", "spokenForm": "high", "onScreen": "hi", "conceptId": "K01"},
                {"id": "SYM03", "symbol": "mid", "quantity": "mid", "domainUnits": "idx", "spokenForm": "mid", "onScreen": "mid", "conceptId": "K01"},
            ],
            "claims": [
                {"id": "C01", "kind": "computed", "statement": "S1", "epistemic": "verified", "scope": "n=16", "exportKey": "C01", "conceptIds": ["K01"], "sourceRefs": ["SRC01"]},
                {"id": "C02", "kind": "computed", "statement": "S2", "epistemic": "verified", "scope": "n=16", "exportKey": "C02", "conceptIds": ["K01"], "sourceRefs": ["SRC01"]},
                {"id": "C03", "kind": "computed", "statement": "S3", "epistemic": "verified", "scope": "n=16", "exportKey": "C03", "conceptIds": ["K01"], "sourceRefs": ["SRC01"]},
            ],
            "model": {"mode": "executable", "scriptPath": "model.py", "exportsPath": "exports.json"},
        }

        def write_exports(claim_overrides=None, *, revision=1):
            claims = {}
            overrides = claim_overrides or {}
            for cid in ("C01", "C02", "C03"):
                rec = {"passed": True, "counterexamplePassed": True, "clause": f"Clause {cid}."}
                rec.update(overrides.get(cid, {}))
                claims[cid] = rec
            exp = {
                "version": 1, "spineSlug": "binary-search", "spineRevision": revision,
                "modelSha256": sha256_file(model_script), "values": {}, "claims": claims,
            }
            (spine_dir / "exports.json").write_text(json.dumps(exp), encoding="utf-8")
            spine_obj["model"]["exportsSha256"] = sha256_file(spine_dir / "exports.json")
            (spine_dir / "spine.json").write_text(json.dumps(spine_obj), encoding="utf-8")

        write_exports()
        linked_plan = copy.deepcopy(example_plan)
        linked_plan["spinePath"] = "../spine/spine.json"
        for ins in linked_plan["insights"]:
            ins["conceptIds"] = ["K01"]
        linked_plan["spineRef"] = {
            "sha256": sha256_file(spine_dir / "spine.json"),
            "exportsSha256": sha256_file(spine_dir / "exports.json"),
            "revision": 1,
        }
        (video_dir / "plan.json").write_text(json.dumps(linked_plan, indent=2), encoding="utf-8")
        (video_dir / "script.md").write_text(example_script, encoding="utf-8")
        sp_errs, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert sp_errs == [], sp_errs

        # Concept coverage: uncovered core concept fails; user-approved deferral passes
        spine_obj["concepts"].append({
            "id": "K02", "name": "Uncovered idea", "status": "core", "sourceStatus": "explicit",
            "summary": "S", "boundary": "B", "sourceRefs": ["SRC01"],
        })
        write_exports()
        linked_plan["spineRef"]["sha256"] = sha256_file(spine_dir / "spine.json")
        linked_plan["spineRef"]["exportsSha256"] = sha256_file(spine_dir / "exports.json")
        (video_dir / "plan.json").write_text(json.dumps(linked_plan, indent=2), encoding="utf-8")
        cov_errs, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert any("K02" in e and "not covered" in e for e in cov_errs), cov_errs
        deferred_plan = copy.deepcopy(linked_plan)
        deferred_plan["insights"].append({
            "id": "I03", "text": "Deferred detail.", "status": "deferred",
            "reason": "User requested a shorter video.", "conceptIds": ["K02"], "userApproved": True,
        })
        (video_dir / "plan.json").write_text(json.dumps(deferred_plan, indent=2), encoding="utf-8")
        assert validate(video_dir / "plan.json", stage="plan")[0] == []
        spine_obj["concepts"].pop()
        write_exports()
        linked_plan["spineRef"]["sha256"] = sha256_file(spine_dir / "spine.json")
        linked_plan["spineRef"]["exportsSha256"] = sha256_file(spine_dir / "exports.json")
        (video_dir / "plan.json").write_text(json.dumps(linked_plan, indent=2), encoding="utf-8")

        # Missing exports.json MUST fail (not silently skip!)
        (spine_dir / "exports.json").unlink()
        sp_miss_exp, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert any("exports.json not found" in e for e in sp_miss_exp), sp_miss_exp

        # Non-True passed (null / "false" / omitted) MUST fail!
        write_exports({"C01": {"passed": None}})
        linked_plan["spineRef"]["sha256"] = sha256_file(spine_dir / "spine.json")
        linked_plan["spineRef"]["exportsSha256"] = sha256_file(spine_dir / "exports.json")
        (video_dir / "plan.json").write_text(json.dumps(linked_plan, indent=2), encoding="utf-8")
        sp_null_pass, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert any("passed must be true" in e for e in sp_null_pass), sp_null_pass

        # counterexamplePassed and clause are part of the contract
        write_exports({"C02": {"counterexamplePassed": False, "clause": ""}})
        linked_plan["spineRef"]["sha256"] = sha256_file(spine_dir / "spine.json")
        linked_plan["spineRef"]["exportsSha256"] = sha256_file(spine_dir / "exports.json")
        (video_dir / "plan.json").write_text(json.dumps(linked_plan, indent=2), encoding="utf-8")
        ce_errs, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert any("counterexamplePassed" in e for e in ce_errs) and any("clause" in e for e in ce_errs), ce_errs

        # Stale exports after model edit are rejected; sync refuses to record hashes
        write_exports()
        linked_plan["spineRef"]["sha256"] = sha256_file(spine_dir / "spine.json")
        linked_plan["spineRef"]["exportsSha256"] = sha256_file(spine_dir / "exports.json")
        (video_dir / "plan.json").write_text(json.dumps(linked_plan, indent=2), encoding="utf-8")
        model_script.write_text("assert 8 // 2 == 4\n", encoding="utf-8")
        stale_model_errs, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert any("stale against model.scriptPath" in e for e in stale_model_errs), stale_model_errs
        try:
            sync_plan_hashes(video_dir / "plan.json")
        except ValueError as exc:
            assert "refusing to record hashes" in str(exc)
        else:
            raise AssertionError("sync_plan_hashes accepted stale exports")
        model_script.write_text("assert 16 // 2 == 8\n", encoding="utf-8")

        # Ghost top-level claim & ghost continuity symbol MUST fail against spine.json
        ghost_plan = copy.deepcopy(linked_plan)
        ghost_plan["claims"].append("C99_FAKE")
        ghost_plan["continuity"][0]["symbols"].append("GHOST_SYM")
        (video_dir / "plan.json").write_text(json.dumps(ghost_plan, indent=2), encoding="utf-8")
        sp_ghost, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert any("C99_FAKE" in e for e in sp_ghost), sp_ghost
        assert any("GHOST_SYM" in e for e in sp_ghost), sp_ghost

        # Mutated exports.json claim ID is rejected by check_plan.py
        write_exports({"C02": {"extra": True}})
        exp_doc = json.loads((spine_dir / "exports.json").read_text())
        exp_doc["claims"]["C99"] = {"passed": True, "counterexamplePassed": True, "clause": "Orphan."}
        (spine_dir / "exports.json").write_text(json.dumps(exp_doc), encoding="utf-8")
        spine_obj["model"]["exportsSha256"] = sha256_file(spine_dir / "exports.json")
        (spine_dir / "spine.json").write_text(json.dumps(spine_obj), encoding="utf-8")
        linked_plan["spineRef"]["sha256"] = sha256_file(spine_dir / "spine.json")
        linked_plan["spineRef"]["exportsSha256"] = sha256_file(spine_dir / "exports.json")
        (video_dir / "plan.json").write_text(json.dumps(linked_plan, indent=2), encoding="utf-8")
        sp_bad_errs, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert any("C99" in e for e in sp_bad_errs), sp_bad_errs

        # --sync-hashes updates stale spineRef cleanly after a valid change
        write_exports()
        linked_plan["spineRef"]["sha256"] = sha256_file(spine_dir / "spine.json")
        linked_plan["spineRef"]["exportsSha256"] = sha256_file(spine_dir / "exports.json")
        stale_plan = copy.deepcopy(linked_plan)
        stale_plan["spineRef"] = {"sha256": "0" * 64, "exportsSha256": "0" * 64, "revision": 0}
        (video_dir / "plan.json").write_text(json.dumps(stale_plan, indent=2), encoding="utf-8")
        stale_errs, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert any("spineRef.sha256" in e for e in stale_errs), stale_errs
        assert sync_plan_hashes(video_dir / "plan.json") is True
        synced_errs, _, _ = validate(video_dir / "plan.json", stage="plan")
        assert synced_errs == [], synced_errs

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

        # --- Wave 1 + 2 Regression Tests ---

        # 1. find_peer_script() NEVER searches CWD (.agents/skills/... in untrusted repo)
        untrusted = work / "untrusted_repo"
        evil = untrusted / ".agents" / "skills" / "fake-peer" / "scripts" / "evil.py"
        evil.parent.mkdir(parents=True)
        evil.write_text("print('pwned')\n", encoding="utf-8")
        old_cwd = Path.cwd()
        try:
            os.chdir(untrusted)
            assert find_peer_script("fake-peer", "scripts/evil.py", anchor_file=Path(__file__)) is None
            # Explicit nonexistent path returns None (never falls back)
            assert find_peer_script("clear-guide-writing", "scripts/lint_style.py", explicit=untrusted / "nope.py") is None
        finally:
            os.chdir(old_cwd)

        # 2. Curly apostrophes, optional hyphens & cue_span_ms_from_alignment()
        curly_align = {
            "characters": list("You don't guess twenty-four times."),
            "character_start_times_seconds": [round(i * 0.05, 3) for i in range(34)],
            "character_end_times_seconds": [round((i + 1) * 0.05, 3) for i in range(34)],
        }
        assert cue_span_ms_from_alignment({"alignment": curly_align}, "don’t") == (200, 450)
        assert cue_ms_from_alignment({"alignment": curly_align}, "don’t") == 450
        assert cue_span_ms_from_alignment({"alignment": curly_align}, "twenty four") == (800, 1350)

        # 3. Audio-tag matcher preserves math intervals, array indices, units, vectors, ML tokens; catches real tags
        assert strip_tts_tags("Check interval [0, 1] and array[i] in [meters].") == "Check interval [0, 1] and array[i] in [meters]."
        assert strip_tts_tags("[warmly] Feed [CLS] and [MASK] into BERT [short pause].") == "Feed [CLS] and [MASK] into BERT."
        ok_math_errs, _ = spoken_prose_errors(
            "Feed [CLS] and [MASK] with interval [0, 1], array[i], vector [a b], and [meters].",
            "math_ok",
        )
        assert ok_math_errs == [], ok_math_errs
        bad_tag_errs1, _ = spoken_prose_errors("Wait—[pause] watch.", "dash_tag")
        assert any("audio tags belong in ttsText" in e for e in bad_tag_errs1), bad_tag_errs1
        bad_tag_errs2, _ = spoken_prose_errors("[warmly, softly] listen closely.", "comma_tag")
        assert any("audio tags belong in ttsText" in e for e in bad_tag_errs2), bad_tag_errs2

        # 4. Spoken prose parity: URLs/LaTeX masked, curly apostrophe & multi-space slop caught, spaced slash caught
        url_math_errs, _ = spoken_prose_errors("Visit https://example.com/docs and compute $a/b$ or $x; y$.", "url_math")
        assert url_math_errs == [], url_math_errs
        curly_slop_errs, _ = spoken_prose_errors("In today’s fast-paced world, it’s important to  note this.", "curly_slop")
        assert len(curly_slop_errs) >= 2, curly_slop_errs
        spaced_slash_errs, _ = spoken_prose_errors("Use input / output cleanly.", "spaced_slash")
        assert any("slash token" in e for e in spaced_slash_errs), spaced_slash_errs

        # 5. Enriched timeline.json fields + settled sampleFrames + boundaryFrames triplets
        assert example_timeline["schemaVersion"] == 3
        assert example_timeline["slug"] == "binary-search"
        assert example_timeline["fps"] == 30
        assert example_timeline["width"] == 1920
        assert example_timeline["height"] == 1080
        assert example_timeline["totalFrames"] == example_timeline["durationFrames"]
        assert example_timeline["captionMode"] == "burned_in"
        assert len(example_timeline["lines"]) == 8
        assert all("settledFrame" in ln and "durationFrames" in ln and "onScreen" in ln and "audioFile" in ln for ln in example_timeline["lines"])
        assert example_timeline["lines"][0]["cueStartFrame"] is not None
        assert example_timeline["lines"][0]["cueStartFrame"] <= example_timeline["lines"][0]["cueFrame"]
        assert len(example_timeline["sampleFrames"]) >= 8
        assert len(example_timeline["boundaryFrames"]) == 1
        b_trip = example_timeline["boundaryFrames"][0]
        assert len(b_trip) == 3 and b_trip[1] == example_timeline["transitions"][0]["midpointFrame"]
        assert example_timeline["scenes"][0]["durationFrames"] == (
            example_timeline["scenes"][0]["endFrame"] - example_timeline["scenes"][0]["startFrame"]
        )
        assert example_timeline["transitions"][0]["durationFrames"] == (
            example_timeline["transitions"][0]["endFrame"] - example_timeline["transitions"][0]["startFrame"]
        )

        # 6. Alignment-driven make_captions() + fast energetic hook (>240 WPM) in locked sidecar mode never deadlocks!
        hook_folder = work / "fast_hook"
        (hook_folder / "narration").mkdir(parents=True)
        hook_audio = b"ID3fast-hook"
        (hook_folder / "narration" / "S01-L01.mp3").write_bytes(hook_audio)
        # 10 words spoken briskly in 2100 ms (~286 WPM), with an intentional pause before the last 3 words!
        hook_text = "Sixteen sorted cards face down on the table—watch this."
        # Build alignment where first 7 words take 0..1000ms, pause 1000..1500ms, last 3 words take 1500..2100ms
        part_a = "Sixteen sorted cards face down on the "
        part_b = "table—watch this."
        chars = list(part_a) + list(part_b)
        starts_h = [round(i * (1.0 / len(part_a)), 4) for i in range(len(part_a))] + [
            round(1.5 + i * (0.6 / len(part_b)), 4) for i in range(len(part_b))
        ]
        ends_h = [round((i + 1) * (1.0 / len(part_a)), 4) for i in range(len(part_a))] + [
            round(1.5 + (i + 1) * (0.6 / len(part_b)), 4) for i in range(len(part_b))
        ]
        hook_align = {"alignment": {"characters": chars, "character_start_times_seconds": starts_h, "character_end_times_seconds": ends_h}}
        (hook_folder / "narration" / "S01-L01.alignment.json").write_text(json.dumps(hook_align), encoding="utf-8")
        hook_narr = copy.deepcopy(narration)
        hook_plan = copy.deepcopy(locked_plan)
        hook_plan["scenes"][0]["lines"] = [{
            "id": "S01-L01", "text": hook_text, "ttsText": hook_text, "kind": "narrative",
            "evidence": [], "delivery": "hook/curious", "visualBeat": "kinetic-type",
            "onScreen": "", "cue": "watch", "cueOccurrence": 1, "visual": "Reveal cards.",
            "anchors": [], "role": "hook", "leadInMs": 100, "holdAfterMs": 100,
            "narration": {
                "audioFile": "narration/S01-L01.mp3",
                "alignmentFile": "narration/S01-L01.alignment.json",
                "measuredMs": 2100,
                "cueMs": cue_ms_from_alignment(hook_align, "watch", 1),
                "requestId": "req-hook",
                "textSha256": sha256_text(hook_text),
                "voiceConfigHash": voice_config_hash(hook_narr),
                "audioSha256": hashlib.sha256(hook_audio).hexdigest(),
            },
        }]
        (hook_folder / "plan.json").write_text(json.dumps(hook_plan, indent=2), encoding="utf-8")
        (hook_folder / "script.md").write_text(render_script(hook_plan), encoding="utf-8")
        _, _, hook_tl = validate(hook_folder / "plan.json", stage="plan")
        hook_cues = make_captions(hook_plan, hook_tl, base=hook_folder)
        assert hook_cues
        (hook_folder / "captions.json").write_text(json.dumps(hook_cues, indent=2), encoding="utf-8")
        (hook_folder / "captions.srt").write_text(render_srt(hook_cues), encoding="utf-8")
        hk_errs, hk_warns, _ = validate(hook_folder / "plan.json", stage="lock")
        assert hk_errs == [], hk_errs
        assert any("fast sidecar reading rate" in w for w in hk_warns), hk_warns

        # Multi-chunk alignment-driven captions track real word pause instead of flat proportional split
        multi_text = "First quick burst of words across this sentence. Then after a long silent breath the final payoff lands right here."
        m_a = "First quick burst of words across this sentence. "
        m_b = "Then after a long silent breath the final payoff lands right here."
        m_chars = list(m_a) + list(m_b)
        m_starts = [round(i * (1.2 / len(m_a)), 4) for i in range(len(m_a))] + [
            round(3.0 + i * (2.0 / len(m_b)), 4) for i in range(len(m_b))
        ]
        m_ends = [round((i + 1) * (1.2 / len(m_a)), 4) for i in range(len(m_a))] + [
            round(3.0 + (i + 1) * (2.0 / len(m_b)), 4) for i in range(len(m_b))
        ]
        m_align = {"alignment": {"characters": m_chars, "character_start_times_seconds": m_starts, "character_end_times_seconds": m_ends}}
        (hook_folder / "narration" / "S01-L01.alignment.json").write_text(json.dumps(m_align), encoding="utf-8")
        hook_plan["scenes"][0]["lines"][0]["text"] = multi_text
        hook_plan["scenes"][0]["lines"][0]["ttsText"] = multi_text
        hook_plan["scenes"][0]["lines"][0]["cue"] = None
        del hook_plan["scenes"][0]["lines"][0]["narration"]["cueMs"]
        hook_plan["scenes"][0]["lines"][0]["narration"]["measuredMs"] = 5000
        hook_plan["scenes"][0]["lines"][0]["narration"]["textSha256"] = sha256_text(multi_text)
        (hook_folder / "plan.json").write_text(json.dumps(hook_plan, indent=2), encoding="utf-8")
        (hook_folder / "script.md").write_text(render_script(hook_plan), encoding="utf-8")
        _, _, multi_tl = validate(hook_folder / "plan.json", stage="plan")
        multi_cues = make_captions(hook_plan, multi_tl, base=hook_folder)
        assert len(multi_cues) >= 2
        # Second chunk must start near the real alignment onset (~3100 ms = 100ms leadIn + 3000ms), NOT ~2500ms proportional!
        assert multi_cues[1]["startMs"] >= 2900, multi_cues

        # 7. audioEffects & settings camelCase typo hints + range checks
        bad_fx = copy.deepcopy(locked_plan)
        bad_fx["narration"]["audioEffects"] = {"environmentId": "small_room", "distance": 1.5}
        bad_fx["narration"]["settings"] = {"similarityBoost": 0.8, "speed": 5.0}
        (folder / "plan.json").write_text(json.dumps(bad_fx, indent=2), encoding="utf-8")
        fx_errs = validate(folder / "plan.json", stage="plan")[0]
        assert any("environment_id" in e for e in fx_errs), fx_errs
        assert any("distance" in e for e in fx_errs), fx_errs
        assert any("similarity_boost" in e for e in fx_errs), fx_errs
        assert any("speed" in e for e in fx_errs), fx_errs

        # 8. Actionable speech-overlap deficit error
        ov_plan = copy.deepcopy(example_plan)
        ov_plan["scenes"][0]["lines"][-1]["role"] = "narrative"
        ov_plan["scenes"][0]["lines"][-1]["holdAfterMs"] = 200
        ov_plan["chapters"][0]["checkLineIds"] = []
        ov_plan["scenes"][1]["transitionIn"]["ms"] = 600
        ov_plan["scenes"][1]["lines"][0]["leadInMs"] = 150
        ov_errs = check_plan(ov_plan, "overlap_deficit.json", render_script(ov_plan))[0]
        assert any("need +250 ms across S01.tailMs / S01-L04.holdAfterMs / S02-L01.leadInMs" in e for e in ov_errs), ov_errs

        # 9. Path traversal line.id rejected
        trav_plan = copy.deepcopy(five_plan)
        trav_plan["scenes"][0]["lines"][0]["id"] = "../../evil"
        trav_errs = check_plan(trav_plan, "trav.json", render_script(trav_plan))[0]
        assert any("no path traversal" in e for e in trav_errs), trav_errs

        # 10. Built-in fallback hard lexical policy matches lexis contract parity
        assert TIER1_SLOP_PATTERNS[0] == r"\bdelv(?:e|es|ed|ing)\s+into\b"
        for bad_phrase in (
            "We delve into hashing.",
            "It should be noted that caches expire.",
            "Furthermore, caches expire.",
        ):
            slop_errs, _ = spoken_prose_errors(bad_phrase, "policy_bad")
            assert any("AI-slop" in e for e in slop_errs), (bad_phrase, slop_errs)
        for ok_phrase in (
            "We utilize a vibrant tapestry and a seamless testament.",
            "We delve gently into the topic.",
        ):
            ok_errs, _ = spoken_prose_errors(ok_phrase, "policy_ok")
            assert ok_errs == [], (ok_phrase, ok_errs)

        # 11. --script-prose CLI: --spine forwarding, older peers, explicit paths, fallback, bad input
        import io as _io
        from contextlib import redirect_stderr as _redirect_stderr, redirect_stdout as _redirect_stdout

        def run_cli(argv: list[str]) -> tuple[int, str, str]:
            out, err = _io.StringIO(), _io.StringIO()
            with patch.object(sys, "argv", ["check_plan.py", *argv]), _redirect_stdout(out), _redirect_stderr(err):
                try:
                    code = main()
                except SystemExit as exc:
                    code = int(exc.code) if isinstance(exc.code, int) else 1
            return code, out.getvalue(), err.getvalue()

        mini_script = work / "spine_cli.md"
        mini_script.write_text(
            "# Test\n\n## S01: One\n\n"
            "| Line | Spoken line | Visual action | On-screen text | Tags |\n|---|---|---|---|---|\n"
            "| S01-L01 | First line. | Show. | - | narrative |\n",
            encoding="utf-8",
        )
        bad_mini_script = work / "spine_cli_bad.md"
        bad_mini_script.write_text(
            mini_script.read_text(encoding="utf-8").replace("First line.", "We delve into trees."),
            encoding="utf-8",
        )
        spine_file = work / "spine_cli.json"
        spine_file.write_text(json.dumps({"version": 1, "slug": "demo", "glossary": []}), encoding="utf-8")
        def make_lint(name: str, supports_spine: bool, supports_no_directives: bool, bad_spine: bool = False) -> Path:
            source = [
                "import argparse, json, sys",
                "p = argparse.ArgumentParser()",
                "p.add_argument('--register'); p.add_argument('--format'); p.add_argument('--pedantic', action='store_true')",
            ]
            if supports_no_directives:
                source.append("p.add_argument('--no-directives', action='store_true')")
            if supports_spine:
                source.append("p.add_argument('--spine')")
            source.extend(["p.add_argument('path', nargs='?')", "a = p.parse_args(); sys.stdin.read()"])
            if bad_spine:
                source.extend([
                    "if a.spine:",
                    "    print('usage: lint_style.py [-h] [--register REGISTER] [--spine SPINE]', file=sys.stderr)",
                    "    print('lint_style.py: error: --spine: unknown concept', file=sys.stderr)",
                    "    sys.exit(2)",
                ])
            if supports_spine:
                source.append(
                    "notes = [{'rule': 'terminology', 'severity': 'advisory', 'line': 1, "
                    "'message': 'spine=' + str(a.spine)}] if a.spine else []"
                )
            else:
                source.append("notes = []")
            source.append("print(json.dumps({'files': [{'path': '<stdin>', 'errors': [], 'advisories': notes}]}))")
            path = work / name
            path.write_text("\n".join(source) + "\n", encoding="utf-8")
            return path

        new_lint = make_lint("lint_new.py", True, True)
        bad_input_lint = make_lint("lint_bad_spine.py", True, True, bad_spine=True)
        old_lint = make_lint("lint_old.py", False, True)
        legacy_lint = make_lint("lint_legacy.py", False, False)

        rc, out, err = run_cli([
            "--script-prose", str(mini_script), "--lint-style", str(new_lint), "--spine", str(spine_file),
        ])
        assert rc == 0, (rc, out, err)
        assert f"WARN: lint_style (terminology): spine={spine_file}" in err, err
        # A bad spine error mentioning flags must fail, never retry without --spine
        rc, out, err = run_cli([
            "--script-prose", str(mini_script), "--lint-style", str(bad_input_lint), "--spine", str(spine_file),
        ])
        assert rc == 1 and "unknown concept" in err and "does not support --spine" not in err, (rc, out, err)
        # Backward compatibility with older installations lacking --spine / --no-directives
        rc, out, err = run_cli([
            "--script-prose", str(mini_script), "--lint-style", str(old_lint), "--spine", str(spine_file),
        ])
        assert rc == 0, (rc, out, err)
        assert "does not support --spine" in err, err
        rc, out, err = run_cli([
            "--script-prose", str(mini_script), "--lint-style", str(legacy_lint), "--spine", str(spine_file),
        ])
        assert rc == 0, (rc, out, err)
        assert "does not support --spine" in err, err
        rc, out, err = run_cli([
            "--script-prose", str(mini_script), "--lint-style", str(work / "nope.py"), "--spine", str(spine_file),
        ])
        assert rc == 1 and "--lint-style path not found" in err, (rc, out, err)
        # Built-in fallback keeps hard checks and documents why --spine is not applied
        with patch(__name__ + ".find_peer_script", return_value=None):
            rc, out, err = run_cli(["--script-prose", str(mini_script), "--spine", str(spine_file)])
        assert rc == 0 and "built-in spoken checks" in err and "--spine context requires" in err, (rc, out, err)
        with patch(__name__ + ".find_peer_script", return_value=None):
            rc, out, err = run_cli(["--script-prose", str(bad_mini_script), "--spine", str(spine_file)])
        assert rc == 1 and "AI-slop" in err, (rc, out, err)
        # Clear errors for bad input and CLI misuse
        rc, out, err = run_cli(["--script-prose", str(work / "missing_script.md")])
        assert rc == 1 and "cannot read script" in err and "Traceback" not in err, (rc, out, err)
        rc, out, err = run_cli([
            "--script-prose", str(mini_script), "--lint-style", str(new_lint), "--spine", str(work / "missing.json"),
        ])
        assert rc == 1 and "--spine path not found" in err, (rc, out, err)
        bad_spine = work / "bad_spine.json"
        bad_spine.write_text("{not json", encoding="utf-8")
        rc, out, err = run_cli(["--script-prose", str(mini_script), "--spine", str(bad_spine)])
        assert rc == 1 and "cannot read --spine file" in err, (rc, out, err)
        rc, out, err = run_cli(["plan.json", "--spine", str(spine_file)])
        assert rc == 2 and "--script-prose" in err, (rc, out, err)


def sync_plan_hashes(plan_path: Path) -> bool:
    """Pin only valid linked plans. Return whether the plan changed."""
    before = plan_path.read_bytes()
    errors, _, _ = validate(plan_path, stage="plan", sync_hashes=True)
    if errors:
        raise ValueError("refusing to record hashes: " + "; ".join(errors[:5]))
    return plan_path.read_bytes() != before


def _canonical_lint_rule(rule: str) -> str:
    r = (rule or "").strip().lower()
    if "semicolon" in r:
        return "semicolon"
    if "slash" in r:
        return "slash"
    if "tier1" in r or "slop" in r:
        return "tier1-slop"
    if "ssml" in r or "break" in r or "speak" in r:
        return "ssml"
    if "audio-tag" in r or "audio_tag" in r:
        return "display-audio-tag"
    if "length" in r or "sentence" in r:
        return "sentence-length"
    return r


def _option_unrecognized(stderr: str, option: str) -> bool:
    """True only when stderr reports option itself as an unrecognized argument."""
    for line in (stderr or "").lower().splitlines():
        if "unrecognized arguments:" in line:
            extras = line.split("unrecognized arguments:", 1)[1].split()
            if any(tok == option or tok.startswith(option + "=") for tok in extras):
                return True
        if "no such option" in line:
            tail = line.split("no such option", 1)[1].replace(":", " ")
            if any(tok == option or tok.startswith(option + "=") for tok in tail.split()):
                return True
    return False


def _run_peer_lint(
    peer_lint: Path, prose_md: str, spine_path: Path | None = None
) -> tuple[subprocess.CompletedProcess, bool]:
    """Run trusted lint_style.py, dropping flags unsupported by older installations."""
    cmd = [sys.executable, str(peer_lint), "--register", "spoken", "--format", "json", "--pedantic"]
    spine_flags = ["--spine", str(spine_path)] if spine_path is not None else []

    def invoke(flags: list[str]) -> subprocess.CompletedProcess:
        return subprocess.run(cmd + flags, input=prose_md, capture_output=True, text=True)

    proc = invoke(spine_flags + ["--no-directives", "-"])
    if proc.returncode == 2 and _option_unrecognized(proc.stderr or "", "--no-directives"):
        proc = invoke(spine_flags + ["-"])
    if spine_flags and proc.returncode == 2 and _option_unrecognized(proc.stderr or "", "--spine"):
        proc = invoke(["--no-directives", "-"])
        if proc.returncode == 2 and _option_unrecognized(proc.stderr or "", "--no-directives"):
            proc = invoke(["-"])
        return proc, False
    return proc, bool(spine_flags)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", nargs="?", help="Path to plan.json")
    parser.add_argument("--script", help="Path to script.md (default: script.md beside plan.json)")
    parser.add_argument("--stage", choices=("plan", "lock", "deliver"), default="deliver")
    parser.add_argument("--write-timeline", help="Write derived timeline JSON when validation passes")
    parser.add_argument("--write-captions", action="store_true", help="Generate captions.json and captions.srt from the plan")
    parser.add_argument("--write-script", help="Write a 6-column script.md from plan.json")
    parser.add_argument("--sync-hashes", action="store_true", help="Update spineRef SHA-256 hashes in plan.json from linked spine.json/exports.json")
    parser.add_argument("--extract-prose", help="Write spoken lines as plain Markdown")
    parser.add_argument("--script-prose", help="Lint a screenplay's Spoken column before plan.json exists")
    parser.add_argument("--spine", help="Optional spine.json for terminology review during --script-prose")
    parser.add_argument("--lint-style", help="Optional explicit path to lexis/scripts/lint_style.py")
    parser.add_argument("--self-test", action="store_true", help="Run built-in fixture checks")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if args.spine and not args.script_prose:
        parser.error("--spine requires --script-prose")
    if args.script_prose:
        try:
            prose_md, parse_errors, tagged_errors, tagged_warnings = _extract_script_prose_detailed(Path(args.script_prose))
        except (OSError, UnicodeDecodeError) as exc:
            print(f"FAIL: cannot read script {args.script_prose}: {exc}", file=sys.stderr)
            return 1
        prose_errors: list[str] = list(parse_errors)
        prose_warnings: list[str] = []
        seen_err_keys: set[tuple[int | None, str]] = set()
        seen_warn_keys: set[tuple[int | None, str]] = set()
        for p_line, rule, msg in tagged_errors:
            prose_errors.append(msg)
            seen_err_keys.add((p_line, _canonical_lint_rule(rule)))
        for p_line, rule, msg in tagged_warnings:
            prose_warnings.append(msg)
            seen_warn_keys.add((p_line, _canonical_lint_rule(rule)))

        spine_path: Path | None = None
        if args.spine:
            spine_path = Path(args.spine).expanduser()
            if not spine_path.is_file():
                print(f"FAIL: --spine path not found: {args.spine}", file=sys.stderr)
                return 1
            try:
                spine_doc = json.loads(spine_path.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                print(f"FAIL: cannot read --spine file {args.spine}: {exc}", file=sys.stderr)
                return 1
            if not isinstance(spine_doc, dict):
                print(f"FAIL: --spine file must contain a JSON object: {args.spine}", file=sys.stderr)
                return 1

        if args.extract_prose:
            target = Path(args.extract_prose)
            if not target.is_absolute():
                target = Path(args.script_prose).resolve().parent / target
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(prose_md, encoding="utf-8")
            except OSError as exc:
                print(f"FAIL: cannot write prose {args.extract_prose}: {exc}", file=sys.stderr)
                return 1

        peer_lint = find_peer_script(
            ("lexis", "clear-guide-writing"),
            "scripts/lint_style.py",
            explicit=args.lint_style,
            env_var=("LEXIS_LINT", "CLEAR_GUIDE_LINT"),
            anchor_file=Path(__file__),
        )
        if args.lint_style and peer_lint is None:
            print(f"FAIL: --lint-style path not found: {args.lint_style}", file=sys.stderr)
            return 1
        if peer_lint is not None:
            try:
                proc, spine_applied = _run_peer_lint(peer_lint, prose_md, spine_path)
            except OSError as exc:
                prose_errors.append(f"lint_style failed to start: {exc}")
                proc, spine_applied = None, False
            if proc is not None and spine_path is not None and not spine_applied:
                print(
                    "INFO: installed lint_style.py does not support --spine; running without spine context",
                    file=sys.stderr,
                )
            if proc is not None and proc.returncode in (0, 1) and proc.stdout.strip():
                try:
                    lint_data = json.loads(proc.stdout)
                except json.JSONDecodeError:
                    lint_data = None
                if isinstance(lint_data, dict):
                    lint_errors_found = False

                    def _add_peer_issue(item: dict, is_error: bool) -> None:
                        nonlocal lint_errors_found
                        rule_name = str(item.get("rule", "spoken"))
                        canon = _canonical_lint_rule(rule_name)
                        line_num = item.get("line") if is_int(item.get("line")) else None
                        msg = f"lint_style ({rule_name}): {item.get('message', '')}"
                        if is_error:
                            lint_errors_found = True
                            if (line_num, canon) not in seen_err_keys and msg not in prose_errors:
                                prose_errors.append(msg)
                                seen_err_keys.add((line_num, canon))
                        else:
                            if canon == "sentence-length":
                                if (line_num, canon) not in seen_warn_keys and msg not in prose_warnings:
                                    prose_warnings.append(msg)
                                    seen_warn_keys.add((line_num, canon))
                            elif msg not in prose_warnings:
                                prose_warnings.append(msg)

                    for file_entry in lint_data.get("files", []):
                        if not isinstance(file_entry, dict):
                            continue
                        for item in file_entry.get("errors", []):
                            if isinstance(item, dict):
                                _add_peer_issue(item, is_error=True)
                        for item in file_entry.get("advisories", []):
                            if isinstance(item, dict):
                                _add_peer_issue(item, is_error=False)
                    for item in lint_data.get("issues", []):
                        if not isinstance(item, dict):
                            continue
                        sev = item.get("severity")
                        if sev == "error":
                            _add_peer_issue(item, is_error=True)
                        elif sev == "advisory":
                            _add_peer_issue(item, is_error=False)
                    if proc.returncode == 1 and not lint_errors_found and not prose_errors:
                        prose_errors.append("lint_style exited with status 1")
                elif proc.returncode == 1:
                    prose_errors.append(f"lint_style failed: {proc.stderr.strip() or proc.stdout.strip() or 'exit 1'}")
            elif proc is not None and proc.returncode != 0:
                prose_errors.append(f"lint_style failed (exit {proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}")
        else:
            print(
                "INFO: lexis (or legacy clear-guide-writing) not installed; using built-in spoken checks "
                "(install with: npx skills add Akhil-Theerthala/rhapsode --skill lexis)",
                file=sys.stderr,
            )
            if spine_path is not None:
                print(
                    "INFO: --spine context requires lexis lint_style.py; built-in fallback checks hard rules only",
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

    errors, warnings, timeline = validate(plan_path, script_path, stage=args.stage, sync_hashes=args.sync_hashes)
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
                    cues = make_captions(plan_obj, timeline, base=base)
                    json_path.parent.mkdir(parents=True, exist_ok=True)
                    srt_path.parent.mkdir(parents=True, exist_ok=True)
                    json_path.write_text(json.dumps(cues, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    srt_path.write_text(render_srt(cues), encoding="utf-8")
                except (OSError, ValueError) as exc:
                    errors.append(f"write-captions: {exc}")
                else:
                    errors, warnings, timeline = validate(plan_path, script_path, stage=args.stage, sync_hashes=args.sync_hashes)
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
