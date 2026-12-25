#!/usr/bin/env python3
"""Generate ElevenLabs narration and discover/audition voices without exposing the API key.

The script reads the user-named .env file in its own process, calls
ElevenLabs APIs, writes audio and alignment files, updates plan.json with
measured timing and hashes, and scans outputs for the literal key. The agent
only sees voice metadata, line IDs, paths, durations, and sanitized errors.

Usage:
  python3 narrate.py --env-file /path/to/.env --list-voices
  python3 narrate.py --env-file /path/to/.env --search-voices --use-case conversational --download-previews previews/
  python3 narrate.py --env-file /path/to/.env --add-voice PUBLIC_OWNER_ID VOICE_ID --name "Warm Educator"
  python3 narrate.py --env-file /path/to/.env --design-voice "Warm, articulate educator..." --design-out design-previews/
  python3 narrate.py --env-file /path/to/.env --save-designed-voice GEN_VOICE_ID --name "Series Host"
  python3 narrate.py --env-file /path/to/.env --voice-id VOICE_ID --sample-text "Test phrase." --sample-out sample.mp3
  python3 narrate.py --env-file /path/to/.env --sfx-prompt "Soft muted wooden tap, dry close mic" --sfx-out tap.mp3 --sfx-duration 0.5
  python3 narrate.py plan.json --env-file /path/to/.env --generate-sfx
  python3 narrate.py plan.json --env-file /path/to/.env
  python3 narrate.py plan.json --env-file /path/to/.env --line S01-L02
  python3 narrate.py plan.json --env-file /path/to/.env --voice-id VOICE_ID --force
  python3 narrate.py plan.json --sync-cues
  python3 narrate.py --self-test
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import dataclasses
from datetime import datetime, timezone
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path
from typing import Callable

from check_plan import (
    cue_ms_from_alignment,
    cue_occurrences,
    path_is_inside,
    sha256_text,
    voice_config_hash,
)

try:
    from check_plan import strip_tts_tags
except ImportError:  # Fallback during parallel check_plan v3 rollout
    def strip_tts_tags(text: str) -> str:
        cleaned = re.sub(r"\[[^\[\]]+\]", " ", text)
        return re.sub(r"\s+", " ", cleaned).strip()


ENV_LINE = re.compile(r"^\s*(?:export\s+)?ELEVENLABS_API_KEY\s*=\s*(.*?)\s*$")
DEFAULT_MODEL_ID = "eleven_v4"
DEFAULT_OUTPUT_FORMAT = "mp3_44100_128"
DEFAULT_STABILITY = 0.40
DEFAULT_SIMILARITY = 0.75
DEFAULT_DESIGN_MODEL = "eleven_ttv_v4"
DEFAULT_SFX_MODEL = "eleven_text_to_sound_v3"
DEFAULT_SFX_INFLUENCE = 0.75
FREE_PLAN_402_HINT = (
    "Hint: Voice Library voices require a paid ElevenLabs plan; free plans can use "
    "pre-made voices via --list-voices (e.g., George JBFqnCBsd6RMkjVDRZzb, "
    "Sarah EXAVITQu4vr4xnSDxMaL, Daniel onwK4e9ZLuTAKqWW03F9)."
)
DEFAULT_DESIGN_TEXT = (
    "Here's a quick puzzle — imagine sixteen sorted cards face down on a table. "
    "Most people start flipping from the left, one by one. "
    "Wait... what if a single flip in the middle lets you throw away half the table?"
)
V3_VALID_STABILITIES = (0.0, 0.5, 1.0)
RETRYABLE_STATUSES = {429, 500, 503}
REQUEST_ID_MAX_AGE_SECONDS = 25 * 60


@dataclasses.dataclass
class HttpResponse:
    status: int
    headers: dict[str, str]
    body: bytes


Transport = Callable[[str, str, dict[str, str], bytes | None, int], HttpResponse]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", nargs="?", help="Optional path to plan.json")
    parser.add_argument("--env-file", help="User-named .env file containing ELEVENLABS_API_KEY")
    parser.add_argument("--line", action="append", default=[], help="Line ID to generate; repeat for more")
    parser.add_argument("--voice-id", help="Voice ID to use and record in the plan")
    parser.add_argument("--force", action="store_true", help="Regenerate lines even when current audio exists")
    parser.add_argument(
        "--sync-cues", action="store_true",
        help="Recompute cueMs/cueMsList from existing alignment files without API calls",
    )

    # Sample audition (works with or without plan.json)
    parser.add_argument("--sample-text", help="Generate one voice sample without changing plan lines")
    parser.add_argument("--sample-out", default="voice-sample.mp3", help="Output path for --sample-text")
    parser.add_argument("--model-id", default=DEFAULT_MODEL_ID, help="Model ID for standalone --sample-text")
    parser.add_argument("--stability", type=float, default=DEFAULT_STABILITY, help="Stability for standalone sample")
    parser.add_argument("--similarity", type=float, default=DEFAULT_SIMILARITY, help="Similarity boost for standalone sample")
    parser.add_argument("--output-format", default=DEFAULT_OUTPUT_FORMAT, help="Output format for standalone sample/design")

    # Voice discovery & management
    parser.add_argument("--list-voices", action="store_true", help="List account/saved voices via GET /v2/voices")
    parser.add_argument("--search-voices", action="store_true", help="Search Voice Library via GET /v1/shared-voices")
    parser.add_argument("--page-size", type=int, default=None, help="Result count (default 50 for list, 10 for search)")
    parser.add_argument("--voice-type", help="Filter for --list-voices (personal, saved, non-default, workspace, etc.)")
    parser.add_argument("--include-legacy", action="store_true", help="Include legacy default voices in --list-voices")
    parser.add_argument("--search", help="Free-text search term for --list-voices or --search-voices")
    parser.add_argument("--use-case", default="conversational", help="Use case filter for --search-voices")
    parser.add_argument("--category", help="Category filter for --search-voices (professional, high_quality, famous)")
    parser.add_argument("--language", default="en", help="Language code for --search-voices (default: en)")
    parser.add_argument("--sort", default="usage_character_count_1y", help="Sort order for --search-voices")
    parser.add_argument("--gender", help="Gender filter for --search-voices (male, female, neutral)")
    parser.add_argument("--accent", help="Accent filter for --search-voices (american, british, etc.)")
    parser.add_argument("--descriptive", help="Descriptive tag for --search-voices (warm, calm, friendly, etc.)")
    parser.add_argument("--featured", action="store_true", help="Only featured voices in --search-voices")
    parser.add_argument("--download-previews", help="Directory to save free preview_url MP3s from --search-voices")

    parser.add_argument(
        "--add-voice", nargs=2, metavar=("PUBLIC_OWNER_ID", "VOICE_ID"),
        help="Save a shared Voice Library voice to your account",
    )
    parser.add_argument("--name", help="Voice name for --add-voice or --save-designed-voice")

    # Voice Design v4
    parser.add_argument("--design-voice", metavar="PROMPT", help="Design 3 voice previews from a text prompt")
    parser.add_argument("--design-out", default="voice-design-previews", help="Output directory for --design-voice MP3s")
    parser.add_argument("--design-text", default=DEFAULT_DESIGN_TEXT, help="Preview script (>=100 chars) for --design-voice")
    parser.add_argument("--design-model", default=DEFAULT_DESIGN_MODEL, help="Voice Design model (default: eleven_ttv_v4)")
    parser.add_argument("--guidance-scale", type=float, default=4.5, help="Prompt guidance scale (2.5-7.5 for v4)")
    parser.add_argument(
        "--save-designed-voice", metavar="GENERATED_VOICE_ID",
        help="Permanently save a preview from --design-voice",
    )
    parser.add_argument("--description", help="Voice description for --save-designed-voice")

    # Audio Effects catalog discovery
    parser.add_argument(
        "--list-audio-effects", action="store_true",
        help="List valid audio_effects catalog IDs via GET /v1/audio-effects/catalog",
    )

    # ElevenLabs Sound Effects (eleven_text_to_sound_v3)
    parser.add_argument(
        "--generate-sfx", action="store_true",
        help="Generate soundDesign.roomTone and soundDesign.kit assets declared in plan.json",
    )
    parser.add_argument("--sfx-prompt", metavar="TEXT", help="Generate one standalone SFX/room-tone asset without plan.json")
    parser.add_argument("--sfx-out", default="sfx-output.mp3", help="Output path for standalone --sfx-prompt")
    parser.add_argument("--sfx-duration", type=float, default=None, help="Duration in seconds (0.5-30.0) for --sfx-prompt")
    parser.add_argument("--sfx-influence", type=float, default=DEFAULT_SFX_INFLUENCE, help="Prompt influence (0.0-1.0) for --sfx-prompt")
    parser.add_argument("--sfx-loop", action="store_true", help="Generate seamlessly looping audio for --sfx-prompt")
    parser.add_argument("--sfx-model", default=DEFAULT_SFX_MODEL, help="SFX model (default: eleven_text_to_sound_v3)")

    parser.add_argument("--api-base", default="https://api.elevenlabs.io", help=argparse.SUPPRESS)
    parser.add_argument("--self-test", action="store_true", help="Run an in-process fake-API self-test")
    return parser.parse_args(argv)


def read_env_key(env_path: Path, plan_dir: Path | None = None) -> str:
    resolved = env_path.resolve()
    if not resolved.is_file():
        raise ValueError("env file does not exist or is not a regular file")
    if resolved.stat().st_size > 65536:
        raise ValueError("env file exceeds the 64 KB limit")
    if plan_dir is not None:
        if path_is_inside(resolved, plan_dir) or path_is_inside(resolved, plan_dir / "video" / "public"):
            raise ValueError("env file must stay outside the run folder and Remotion public folder")
    text = resolved.read_text(encoding="utf-8")
    match = None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        found = ENV_LINE.match(line)
        if found:
            match = found
    if not match:
        raise ValueError("ELEVENLABS_API_KEY is missing from the env file")
    value = match.group(1).strip()
    if value[:1] in ("'", '"'):
        quote = value[0]
        end = value.find(quote, 1)
        if end == -1:
            raise ValueError("ELEVENLABS_API_KEY has an unclosed quote")
        value = value[1:end]
    else:
        value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
    if not value:
        raise ValueError("ELEVENLABS_API_KEY is empty")
    return value


def _urllib_transport(
    method: str, url: str, headers: dict[str, str], body: bytes | None, timeout: int
) -> HttpResponse:
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            hdrs = {k.lower(): v for k, v in response.headers.items()}
            return HttpResponse(response.status, hdrs, response.read())
    except urllib.error.HTTPError as exc:
        hdrs = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
        try:
            err_body = exc.read(8192)
        except OSError:
            err_body = b""
        return HttpResponse(exc.code, hdrs, err_body)


def _redact_secret(text: str, key: str) -> str:
    if not key:
        return text
    return text.replace(key, "[REDACTED]")


def _sanitize_error_detail(body: bytes, key: str) -> str:
    raw = _redact_secret(body[:4096].decode("utf-8", errors="replace"), key).strip()
    if not raw:
        return ""
    detail_text = ""
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        detail_text = re.sub(r"\s+", " ", raw)
    else:
        detail = parsed.get("detail") if isinstance(parsed, dict) else parsed
        if isinstance(detail, dict):
            parts = []
            if detail.get("status"):
                parts.append(str(detail["status"]))
            if detail.get("message"):
                parts.append(str(detail["message"]))
            detail_text = ": ".join(parts)
        elif isinstance(detail, list) and detail:
            first = detail[0]
            if isinstance(first, dict):
                loc = ".".join(str(x) for x in first.get("loc", []))
                msg = str(first.get("msg", ""))
                detail_text = f"{loc}: {msg}".strip(": ")
            else:
                detail_text = str(first)
        elif isinstance(detail, str):
            detail_text = detail
        elif isinstance(parsed, dict) and parsed.get("message"):
            detail_text = str(parsed["message"])
    detail_text = _redact_secret(re.sub(r"\s+", " ", detail_text).strip(), key)
    if len(detail_text) > 220:
        detail_text = detail_text[:217] + "..."
    return detail_text


def _retry_delay(status: int, headers: dict[str, str], attempt: int) -> float:
    if status == 429:
        retry_after = headers.get("retry-after")
        if retry_after is not None:
            try:
                seconds = float(retry_after.strip())
                return max(1.0, min(30.0, seconds))
            except ValueError:
                pass
    return float(2 ** attempt)


def _request_json(
    method: str,
    url: str,
    key: str,
    payload: dict | None = None,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
    timeout: int = 120,
) -> tuple[dict, dict[str, str]]:
    headers = {"xi-api-key": key, "Accept": "application/json"}
    body: bytes | None = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload).encode("utf-8")

    for attempt in range(3):
        try:
            resp = transport(method, url, headers, body, timeout)
        except (urllib.error.URLError, TimeoutError, OSError):
            if attempt < 2:
                sleep_fn(float(2 ** attempt))
                continue
            raise RuntimeError("ElevenLabs request failed after retries") from None

        if 200 <= resp.status < 300:
            try:
                data = json.loads(resp.body.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise RuntimeError(f"ElevenLabs returned non-JSON response (HTTP {resp.status})") from None
            return data, resp.headers

        if resp.status in RETRYABLE_STATUSES and attempt < 2:
            sleep_fn(_retry_delay(resp.status, resp.headers, attempt))
            continue

        detail = _sanitize_error_detail(resp.body, key)
        suffix = f" ({detail})" if detail else ""
        hint = f" {FREE_PLAN_402_HINT}" if (resp.status == 402 or "paid_plan_required" in detail.lower()) else ""
        msg = _redact_secret(
            f"ElevenLabs returned HTTP {resp.status}{suffix}; fix the request or credentials before retrying.{hint}",
            key,
        )
        raise RuntimeError(msg) from None

    raise RuntimeError("ElevenLabs request failed")


def _request_audio_bytes(
    method: str,
    url: str,
    key: str,
    payload: dict | None = None,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
    timeout: int = 120,
) -> tuple[bytes, dict[str, str]]:
    headers = {"xi-api-key": key, "Accept": "audio/*, application/octet-stream"}
    body: bytes | None = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload).encode("utf-8")

    for attempt in range(3):
        try:
            resp = transport(method, url, headers, body, timeout)
        except (urllib.error.URLError, TimeoutError, OSError):
            if attempt < 2:
                sleep_fn(float(2 ** attempt))
                continue
            raise RuntimeError("ElevenLabs audio request failed after retries") from None

        if 200 <= resp.status < 300:
            if not resp.body:
                raise RuntimeError(f"ElevenLabs returned empty audio body (HTTP {resp.status})")
            return resp.body, resp.headers

        if resp.status in RETRYABLE_STATUSES and attempt < 2:
            sleep_fn(_retry_delay(resp.status, resp.headers, attempt))
            continue

        detail = _sanitize_error_detail(resp.body, key)
        suffix = f" ({detail})" if detail else ""
        hint = f" {FREE_PLAN_402_HINT}" if (resp.status == 402 or "paid_plan_required" in detail.lower()) else ""
        msg = _redact_secret(
            f"ElevenLabs returned HTTP {resp.status}{suffix}; fix the request or credentials before retrying.{hint}",
            key,
        )
        raise RuntimeError(msg) from None

    raise RuntimeError("ElevenLabs audio request failed")


def _download_bytes(
    url: str,
    transport: Transport = _urllib_transport,
    timeout: int = 60,
) -> bytes:
    resp = transport("GET", url, {"Accept": "audio/mpeg, audio/*, */*"}, None, timeout)
    if 200 <= resp.status < 300 and resp.body:
        return resp.body
    raise RuntimeError(f"Failed to download preview (HTTP {resp.status})")


def model_supports_request_stitching(model_id: str) -> bool:
    return not model_id.strip().lower().startswith("eleven_v3")


def sanitize_voice_settings(model_id: str, settings: dict) -> tuple[dict, list[str]]:
    cleaned = dict(settings)
    warnings: list[str] = []
    lower = model_id.strip().lower()
    if lower.startswith("eleven_v4"):
        for unsupported in ("style", "speed", "use_speaker_boost"):
            if unsupported in cleaned:
                cleaned.pop(unsupported)
                warnings.append(
                    f"warning: {model_id} does not support voice_settings.{unsupported}; omitting it"
                )
    elif lower.startswith("eleven_v3"):
        for unsupported in ("style", "use_speaker_boost"):
            if unsupported in cleaned:
                cleaned.pop(unsupported)
                warnings.append(
                    f"warning: {model_id} does not support voice_settings.{unsupported}; omitting it"
                )
        stability = cleaned.get("stability")
        if isinstance(stability, (int, float)) and not any(
            abs(float(stability) - preset) <= 1e-9 for preset in V3_VALID_STABILITIES
        ):
            warnings.append(
                f"warning: {model_id} expects stability in {{0.0, 0.5, 1.0}} (Creative/Natural/Robust); got {stability}"
            )
    return cleaned, warnings


def request_tts(
    api_base: str,
    voice_id: str,
    output_format: str,
    payload: dict,
    key: str,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> tuple[dict, str | None]:
    url = (
        f"{api_base.rstrip('/')}/v1/text-to-speech/"
        f"{urllib.parse.quote(voice_id, safe='')}/with-timestamps?"
        f"output_format={urllib.parse.quote(output_format, safe='')}"
    )
    data, headers = _request_json("POST", url, key, payload=payload, transport=transport, sleep_fn=sleep_fn)
    request_id = headers.get("request-id") or headers.get("request_id")
    return data, request_id


def alignment_arrays(response: dict) -> tuple[dict, dict | None]:
    def validate(block, label: str):
        if not isinstance(block, dict):
            raise ValueError(f"response is missing {label}")
        chars = block.get("characters")
        starts = block.get("character_start_times_seconds")
        ends = block.get("character_end_times_seconds")
        if not all(isinstance(item, list) for item in (chars, starts, ends)):
            raise ValueError(f"{label} arrays are incomplete")
        if not (len(chars) == len(starts) == len(ends)) or not chars:
            raise ValueError(f"{label} arrays have unequal or empty lengths")
        previous = -1.0
        for start, end in zip(starts, ends):
            if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
                raise ValueError(f"{label} has non-numeric times")
            if start < 0 or end < start - 1e-6 or start < previous - 1e-3:
                raise ValueError(f"{label} times are not monotonic")
            previous = max(previous, end)
        return {
            "characters": chars,
            "character_start_times_seconds": starts,
            "character_end_times_seconds": ends,
        }

    primary = validate(response.get("alignment"), "alignment")
    normalized = response.get("normalized_alignment")
    normalized_valid = validate(normalized, "normalized_alignment") if normalized is not None else None
    return primary, normalized_valid


def audio_duration_ms(audio_bytes: bytes, suffix: str) -> int | None:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return None
    with tempfile.NamedTemporaryFile(suffix=suffix) as handle:
        handle.write(audio_bytes)
        handle.flush()
        result = subprocess.run(
            [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", handle.name],
            capture_output=True, text=True, timeout=30,
        )
    if result.returncode != 0:
        return None
    try:
        seconds = float(result.stdout.strip())
    except ValueError:
        return None
    return round(seconds * 1000) if seconds > 0 else None


def scan_roots(plan_dir: Path) -> list[Path]:
    resolved = plan_dir.resolve()
    roots = [resolved]
    if resolved.parent.name == ".mimesis":
        roots.append(resolved.parent.parent / "videos")
    elif resolved.name == "video" and resolved.parent.parent.name == ".lesson":
        roots.append(resolved.parent.parent.parent / "videos")
    deduped: list[Path] = []
    for root in roots:
        if root.exists() and root not in deduped:
            deduped.append(root)
    return deduped


SKIP_DIRS = {"node_modules", ".git", ".cache", "__pycache__"}
SKIP_SUFFIXES = {
    ".mp3", ".wav", ".mp4", ".mov", ".webm", ".m4a", ".aac", ".ogg", ".flac",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip", ".gz", ".woff", ".woff2",
}


def scan_for_key(root_dir: Path, key: str) -> list[str]:
    hits: list[str] = []
    needle = key.encode("utf-8")
    for root in scan_roots(root_dir):
        for current, dirnames, filenames in os.walk(root, topdown=True):
            dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
            current_path = Path(current)
            for filename in filenames:
                path = current_path / filename
                if path.suffix.lower() in SKIP_SUFFIXES:
                    continue
                try:
                    if path.stat().st_size > 2_000_000:
                        continue
                    if needle in path.read_bytes():
                        hits.append(str(path.relative_to(root)))
                except OSError:
                    continue
    return hits


def save_plan(plan_path: Path, plan: dict) -> None:
    temp_path = plan_path.with_suffix(".json.tmp")
    temp_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temp_path, plan_path)


def encode_audio(output_format: str, audio_bytes: bytes) -> tuple[str, bytes]:
    if output_format.startswith("pcm"):
        match = re.search(r"(\d+)", output_format)
        rate = int(match.group(1)) if match else 16000
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(rate)
            handle.writeframes(audio_bytes)
        return "wav", buffer.getvalue()
    if output_format.startswith("mp3"):
        return "mp3", audio_bytes
    if output_format.startswith("wav"):
        return "wav", audio_bytes
    if output_format.startswith("opus"):
        return "ogg", audio_bytes
    return "bin", audio_bytes


def _cue_count(text: str, cue: str) -> int:
    result = cue_occurrences(text, cue)
    if isinstance(result, (list, tuple, set)):
        return len(result)
    return int(result or 0)


def _resolve_cue_ms(alignment_doc: dict, cue: str, occurrence: int, line_id: str) -> int:
    try:
        value = cue_ms_from_alignment(alignment_doc, cue, occurrence)
    except ValueError as exc:
        raise ValueError(f"{line_id}: cannot resolve cue {cue!r}: {exc}") from None
    if value is None:
        raise ValueError(f"{line_id}: cue {cue!r} (occurrence {occurrence}) not found in alignment")
    return int(value)


def _line_cues_spec(line: dict) -> tuple[str | None, int, list[dict]]:
    raw_cue = line.get("cue")
    cue = raw_cue.strip() if isinstance(raw_cue, str) and raw_cue.strip() else None
    occurrence = line.get("cueOccurrence", 1) if isinstance(line.get("cueOccurrence", 1), int) else 1
    raw_cues = line.get("cues")
    cues = raw_cues if isinstance(raw_cues, list) and raw_cues else []
    return cue, occurrence, cues


def _compute_line_cues(line: dict, alignment_doc: dict, measured_ms: int, line_id: str) -> tuple[int | None, list[int] | None]:
    cue, occurrence, cues = _line_cues_spec(line)
    cue_ms: int | None = None
    cue_ms_list: list[int] | None = None

    if cue is not None:
        cue_ms = _resolve_cue_ms(alignment_doc, cue, occurrence, line_id)
        if cue_ms < 0 or cue_ms > measured_ms:
            raise ValueError(f"{line_id}: cue time {cue_ms} ms lies outside measured audio {measured_ms} ms")

    if cues:
        cue_ms_list = []
        for idx, item in enumerate(cues):
            if not isinstance(item, dict) or not isinstance(item.get("word"), str) or not item["word"].strip():
                raise ValueError(f"{line_id}: cues[{idx}].word must be a non-empty string")
            occ = item.get("occurrence", 1)
            ms = _resolve_cue_ms(alignment_doc, item["word"], occ, line_id)
            if ms < 0 or ms > measured_ms:
                raise ValueError(f"{line_id}: cues[{idx}] time {ms} ms lies outside measured audio {measured_ms} ms")
            cue_ms_list.append(ms)

    return cue_ms, cue_ms_list


def line_is_current(line: dict, narration: dict, plan_dir: Path, config_hash: str) -> bool:
    record = line.get("narration")
    if not isinstance(record, dict):
        return False
    tts_text = line.get("ttsText", line.get("text", ""))
    audio_rel = record.get("audioFile")
    align_rel = record.get("alignmentFile")
    if not isinstance(audio_rel, str) or not audio_rel:
        return False
    if not isinstance(align_rel, str) or not align_rel:
        return False
    audio_path = plan_dir / audio_rel
    align_path = plan_dir / align_rel
    if not audio_path.is_file() or not align_path.is_file():
        return False
    measured_ms = record.get("measuredMs")
    if not isinstance(measured_ms, int) or measured_ms <= 0:
        return False
    try:
        audio_bytes = audio_path.read_bytes()
        alignment_doc = json.loads(align_path.read_text(encoding="utf-8"))
        if not isinstance(alignment_doc, dict) or not isinstance(alignment_doc.get("alignment"), dict):
            return False
        expected_cue, expected_cue_list = _compute_line_cues(line, alignment_doc, measured_ms, line.get("id", "?"))
    except (OSError, json.JSONDecodeError, ValueError):
        return False
    if not audio_bytes:
        return False
    if expected_cue is None:
        if record.get("cueMs") is not None:
            return False
    elif record.get("cueMs") != expected_cue:
        return False
    if expected_cue_list is None:
        if record.get("cueMsList") is not None:
            return False
    elif record.get("cueMsList") != expected_cue_list:
        return False
    return (
        record.get("textSha256") == sha256_text(tts_text)
        and record.get("voiceConfigHash") == config_hash
        and record.get("audioSha256") == hashlib.sha256(audio_bytes).hexdigest()
    )


def _prepare(plan_path: Path, env_file: Path, voice_override: str | None):
    plan_path = plan_path.resolve()
    plan_dir = plan_path.parent
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    narration = plan.get("narration")
    if not isinstance(narration, dict) or narration.get("provider") != "elevenlabs":
        raise ValueError("plan narration.provider must be 'elevenlabs'")
    env_path = env_file.resolve()
    if path_is_inside(env_path, plan_dir) or path_is_inside(env_path, plan_dir / "video" / "public"):
        raise ValueError("env file must stay outside the run folder and Remotion public folder")
    key = read_env_key(env_path, plan_dir)
    if voice_override:
        narration["voiceId"] = voice_override
    voice_id = narration.get("voiceId")
    if not isinstance(voice_id, str) or not voice_id.strip():
        raise ValueError("set narration.voiceId or pass --voice-id before generating audio")
    for name in ("modelId", "outputFormat", "normalization"):
        if not isinstance(narration.get(name), str) or not narration[name]:
            raise ValueError(f"narration.{name} must be set before generating audio")
    if not isinstance(narration.get("settings"), dict):
        raise ValueError("narration.settings must be an object")
    narration["envFile"] = str(env_path)
    return plan_path, plan_dir, plan, narration, env_path, key, voice_id


def _build_entries(plan: dict) -> list[dict]:
    entries: list[dict] = []
    group_id = 0
    prev_chapter = None
    for scene_index, scene in enumerate(plan.get("scenes", [])):
        chapter = scene.get("chapter")
        if scene_index > 0 and (chapter != prev_chapter or bool(scene.get("reset"))):
            group_id += 1
        prev_chapter = chapter
        for line in scene.get("lines", []):
            entries.append({
                "group": group_id,
                "sceneId": scene.get("id"),
                "chapter": chapter,
                "line": line,
            })
    return entries


def _request_id_is_fresh(rec: dict, now_ts: float | None = None) -> bool:
    """ElevenLabs stitching request IDs expire after ~30 minutes; gate at 25 minutes."""
    generated_at = rec.get("generatedAt")
    if not isinstance(generated_at, str) or not generated_at.strip():
        return False
    raw = generated_at.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError:
        return False
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    now = time.time() if now_ts is None else now_ts
    age = now - parsed.timestamp()
    return -60.0 <= age <= REQUEST_ID_MAX_AGE_SECONDS


def _stitching_context(
    entries: list[dict],
    index: int,
    model_id: str,
    stitching_mode: str,
    regenerating_ids: set[str],
    now_ts: float | None = None,
) -> dict:
    mode = (stitching_mode or "auto").strip().lower()
    if mode == "off":
        return {}

    current = entries[index]
    group = current["group"]
    use_ids = mode == "auto" and model_supports_request_stitching(model_id)
    context: dict = {}

    # Backward context (up to 3 preceding lines in the same continuity group)
    if index > 0 and entries[index - 1]["group"] == group:
        prev_ids: list[str] = []
        if use_ids:
            for j in range(index - 1, max(-1, index - 4), -1):
                if entries[j]["group"] != group:
                    break
                rec = entries[j]["line"].get("narration")
                req_id = rec.get("requestId") if isinstance(rec, dict) else None
                if isinstance(req_id, str) and req_id.strip() and _request_id_is_fresh(rec, now_ts=now_ts):
                    prev_ids.append(req_id.strip())
                else:
                    break
            prev_ids.reverse()
        if prev_ids:
            context["previous_request_ids"] = prev_ids[-3:]
        else:
            prev_line = entries[index - 1]["line"]
            prev_raw = prev_line.get("ttsText", prev_line.get("text", ""))
            prev_clean = strip_tts_tags(prev_raw)[-100:].strip()
            if prev_clean:
                context["previous_text"] = prev_clean

    # Forward lookahead context (next line in the same continuity group)
    if index + 1 < len(entries) and entries[index + 1]["group"] == group:
        next_ids: list[str] = []
        if use_ids:
            for j in range(index + 1, min(len(entries), index + 4)):
                if entries[j]["group"] != group:
                    break
                next_line = entries[j]["line"]
                if next_line.get("id") in regenerating_ids:
                    break
                rec = next_line.get("narration")
                req_id = rec.get("requestId") if isinstance(rec, dict) else None
                if isinstance(req_id, str) and req_id.strip() and _request_id_is_fresh(rec, now_ts=now_ts):
                    next_ids.append(req_id.strip())
                else:
                    break
        if next_ids:
            context["next_request_ids"] = next_ids[:3]
        else:
            next_line = entries[index + 1]["line"]
            next_raw = next_line.get("ttsText", next_line.get("text", ""))
            next_clean = strip_tts_tags(next_raw)[:200].strip()
            if next_clean:
                context["next_text"] = next_clean

    return context


def _request_payload(
    narration: dict,
    text_value: str,
    stitch_context: dict | None = None,
    warn_stream=None,
) -> dict:
    stream = warn_stream if warn_stream is not None else sys.stderr
    model_id = narration["modelId"]
    cleaned_settings, warnings = sanitize_voice_settings(model_id, narration["settings"])
    for warning in warnings:
        print(warning, file=stream)

    payload: dict = {
        "text": text_value,
        "model_id": model_id,
        "voice_settings": cleaned_settings,
        "apply_text_normalization": narration["normalization"],
    }
    language_code = narration.get("languageCode")
    if isinstance(language_code, str) and language_code.strip():
        if model_id.strip().lower().startswith("eleven_multilingual_v2"):
            print(
                f"warning: {model_id} does not support language_code; omitting languageCode={language_code.strip()!r}",
                file=stream,
            )
        else:
            payload["language_code"] = language_code.strip()
    dictionary = narration.get("pronunciationDictionary")
    if dictionary:
        payload["pronunciation_dictionary_locators"] = [{
            "pronunciation_dictionary_id": dictionary["id"],
            "version_id": dictionary["versionId"],
        }]
    audio_effects = narration.get("audioEffects")
    if isinstance(audio_effects, dict) and audio_effects:
        fmt = str(narration.get("outputFormat") or "").lower()
        if fmt.startswith(("pcm", "ulaw", "alaw")):
            has_stereo = bool(audio_effects.get("environment_id")) or bool(audio_effects.get("pan"))
            if has_stereo:
                raise ValueError(
                    f"narration.audioEffects reverb/pan produces stereo audio and is incompatible with {fmt!r}; "
                    "use mp3_*, wav_*, or opus_*"
                )
            print(
                f"warning: narration.audioEffects with mono format {fmt!r} may be rejected by ElevenLabs; prefer mp3_* or wav_*",
                file=stream,
            )
        payload["audio_effects"] = dict(audio_effects)
    if stitch_context:
        payload.update(stitch_context)
    return payload


def _decode_audio(response: dict, line_id: str) -> tuple[bytes, dict, dict | None]:
    audio_b64 = response.get("audio_base64")
    if not isinstance(audio_b64, str) or not audio_b64:
        raise ValueError(f"{line_id}: response is missing audio_base64")
    try:
        audio_bytes = base64.b64decode(audio_b64, validate=True)
    except Exception:
        raise ValueError(f"{line_id}: audio_base64 is invalid") from None
    if not audio_bytes:
        raise ValueError(f"{line_id}: decoded audio is empty")
    alignment, normalized_alignment = alignment_arrays(response)
    return audio_bytes, alignment, normalized_alignment


def generate(
    plan_path: Path,
    env_file: Path,
    line_ids: list[str],
    voice_override: str | None,
    api_base: str,
    force: bool = False,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> list[str]:
    plan_path, plan_dir, plan, narration, env_path, key, voice_id = _prepare(plan_path, env_file, voice_override)
    config_hash = voice_config_hash(narration)
    entries = _build_entries(plan)
    lines_in_order = [entry["line"] for entry in entries]

    wanted: set[str] | None = None
    if line_ids:
        wanted = set(line_ids)
        known = {line.get("id") for line in lines_in_order}
        missing = wanted - known
        if missing:
            raise ValueError(f"unknown line IDs: {sorted(missing)}")

    # Pre-identify which line IDs will be freshly regenerated in this run so forward
    # stitching never attaches stale next_request_ids for lines about to be overwritten.
    regenerating_ids: set[str] = set()
    for entry in entries:
        line = entry["line"]
        lid = line["id"]
        if wanted is not None:
            if lid in wanted:
                regenerating_ids.add(lid)
        elif force or not line_is_current(line, narration, plan_dir, config_hash):
            regenerating_ids.add(lid)

    output_format = narration["outputFormat"]
    model_id = narration["modelId"]
    stitching_mode = narration.get("stitching") or "auto"
    narration_dir = plan_dir / "narration"
    narration_dir.mkdir(exist_ok=True)
    summary: list[str] = []

    for index, entry in enumerate(entries):
        line = entry["line"]
        line_id = line["id"]
        if wanted is not None and line_id not in wanted:
            continue
        if line_id not in regenerating_ids:
            summary.append(f"{line_id}: current, skipped")
            continue

        tts_text = line.get("ttsText", line["text"])
        cue, occurrence, cues = _line_cues_spec(line)
        if cue is not None and _cue_count(tts_text, cue) < occurrence:
            raise ValueError(f"{line_id}: cue {cue!r} (occurrence {occurrence}) does not occur as whole words in ttsText")
        for idx, item in enumerate(cues):
            word = item.get("word", "") if isinstance(item, dict) else ""
            occ = item.get("occurrence", 1) if isinstance(item, dict) else 1
            if not word or _cue_count(tts_text, word) < occ:
                raise ValueError(f"{line_id}: cues[{idx}] {word!r} (occurrence {occ}) does not occur in ttsText")

        stitch_ctx = _stitching_context(entries, index, model_id, stitching_mode, regenerating_ids)
        payload = _request_payload(narration, tts_text, stitch_ctx)
        response, request_id = request_tts(
            api_base, voice_id, output_format, payload, key, transport=transport, sleep_fn=sleep_fn
        )
        audio_bytes, alignment, normalized_alignment = _decode_audio(response, line_id)
        extension, stored_audio = encode_audio(output_format, audio_bytes)

        audio_rel = f"narration/{line_id}.{extension}"
        alignment_rel = f"narration/{line_id}.alignment.json"
        (plan_dir / audio_rel).write_bytes(stored_audio)
        alignment_doc = {"alignment": alignment}
        if normalized_alignment is not None:
            alignment_doc["normalized_alignment"] = normalized_alignment
        (plan_dir / alignment_rel).write_text(json.dumps(alignment_doc, indent=2) + "\n", encoding="utf-8")

        alignment_end_ms = round(max(alignment["character_end_times_seconds"]) * 1000)
        probed_ms = audio_duration_ms(stored_audio, f".{extension}") or 0
        measured_ms = max(probed_ms, alignment_end_ms)
        if measured_ms <= 0:
            raise ValueError(f"{line_id}: measured audio duration is not positive")

        cue_ms, cue_ms_list = _compute_line_cues(line, alignment_doc, measured_ms, line_id)
        record: dict = {
            "audioFile": audio_rel,
            "alignmentFile": alignment_rel,
            "measuredMs": measured_ms,
            "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "textSha256": sha256_text(tts_text),
            "voiceConfigHash": config_hash,
            "audioSha256": hashlib.sha256(stored_audio).hexdigest(),
        }
        if cue_ms is not None:
            record["cueMs"] = cue_ms
        if cue_ms_list is not None:
            record["cueMsList"] = cue_ms_list
        if request_id:
            record["requestId"] = request_id

        line["narration"] = record
        regenerating_ids.discard(line_id)
        plan["narration"] = narration
        plan.setdefault("timing", {})["mode"] = "estimated"
        save_plan(plan_path, plan)

        cue_note = f", cue {cue_ms} ms" if cue_ms is not None else ""
        if cue_ms_list is not None:
            cue_note += f", cues {cue_ms_list} ms"
        summary.append(f"{line_id}: {measured_ms} ms{cue_note} -> {audio_rel}")

    plan["narration"] = narration
    all_current = all(
        line_is_current(candidate, narration, plan_dir, config_hash) for candidate in lines_in_order
    )
    plan.setdefault("timing", {})["mode"] = "locked" if all_current else "estimated"
    save_plan(plan_path, plan)

    hits = scan_for_key(plan_dir, key)
    if hits:
        raise RuntimeError(f"API key literal found in run files: {', '.join(hits)}. Address the leak before delivery")
    return summary


def generate_sample(
    plan_path: Path | None,
    env_file: Path,
    sample_text: str,
    voice_override: str | None,
    output_file: Path,
    api_base: str,
    model_id: str = DEFAULT_MODEL_ID,
    stability: float = DEFAULT_STABILITY,
    similarity: float = DEFAULT_SIMILARITY,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> str:
    if not sample_text.strip():
        raise ValueError("--sample-text cannot be empty")
    if plan_path is not None:
        plan_path, plan_dir, _plan, narration, _env_path, key, voice_id = _prepare(plan_path, env_file, voice_override)
        fmt = narration["outputFormat"]
        base_dir = plan_dir
    else:
        if not voice_override or not voice_override.strip():
            raise ValueError("--voice-id is required for standalone --sample-text without plan.json")
        key = read_env_key(env_file)
        voice_id = voice_override.strip()
        fmt = output_format
        narration = {
            "modelId": model_id,
            "outputFormat": fmt,
            "settings": {"stability": stability, "similarity_boost": similarity},
            "normalization": "auto",
            "pronunciationDictionary": None,
        }
        base_dir = Path.cwd()

    payload = _request_payload(narration, sample_text.strip(), None)
    response, _ = request_tts(api_base, voice_id, fmt, payload, key, transport=transport, sleep_fn=sleep_fn)
    audio_bytes, alignment, _ = _decode_audio(response, "sample")
    extension, stored_audio = encode_audio(fmt, audio_bytes)
    target = output_file if output_file.is_absolute() else base_dir / output_file
    if target.suffix.lower() != f".{extension}":
        target = target.with_suffix(f".{extension}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(stored_audio)
    alignment_end = round(max(alignment["character_end_times_seconds"]) * 1000)
    probed = audio_duration_ms(stored_audio, f".{extension}") or 0
    measured = max(probed, alignment_end)
    return f"sample: {measured} ms -> {target}"


def list_voices(
    env_file: Path,
    api_base: str,
    page_size: int = 50,
    voice_type: str | None = None,
    search: str | None = None,
    include_legacy: bool = False,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> list[dict]:
    key = read_env_key(env_file)
    params: dict[str, str] = {"page_size": str(max(1, min(100, page_size)))}
    if voice_type:
        params["voice_type"] = voice_type
    if search:
        params["search"] = search
    if include_legacy:
        params["include_total_count"] = "true"
    url = f"{api_base.rstrip('/')}/v2/voices?{urllib.parse.urlencode(params)}"
    data, _ = _request_json("GET", url, key, transport=transport, sleep_fn=sleep_fn)
    voices = data.get("voices", [])
    results: list[dict] = []
    for item in voices:
        if not isinstance(item, dict):
            continue
        if not include_legacy and item.get("is_legacy"):
            continue
        results.append({
            "voice_id": item.get("voice_id", ""),
            "name": item.get("name", ""),
            "category": item.get("category", ""),
            "labels": item.get("labels") or {},
            "preview_url": item.get("preview_url") or "",
        })
    return results


def search_voices(
    env_file: Path,
    api_base: str,
    page_size: int = 10,
    use_case: str | None = "conversational",
    category: str | None = None,
    search: str | None = None,
    language: str | None = "en",
    sort: str | None = "usage_character_count_1y",
    gender: str | None = None,
    accent: str | None = None,
    descriptive: str | None = None,
    featured: bool = False,
    download_previews: Path | None = None,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> list[dict]:
    key = read_env_key(env_file)
    params: dict[str, str] = {"page_size": str(max(1, min(100, page_size)))}
    if language:
        params["language"] = language
    if sort:
        params["sort"] = sort
    if use_case and use_case.lower() != "any":
        params["use_cases"] = use_case
    if category:
        params["category"] = category
    if search:
        params["search"] = search
    if gender:
        params["gender"] = gender
    if accent:
        params["accent"] = accent
    if descriptive:
        params["descriptives"] = descriptive
    if featured:
        params["featured"] = "true"

    url = f"{api_base.rstrip('/')}/v1/shared-voices?{urllib.parse.urlencode(params)}"
    data, _ = _request_json("GET", url, key, transport=transport, sleep_fn=sleep_fn)
    voices = data.get("voices", [])

    if download_previews is not None:
        download_previews.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []
    for idx, item in enumerate(voices, 1):
        if not isinstance(item, dict):
            continue
        vid = item.get("voice_id", "")
        name = item.get("name", "")
        preview_url = item.get("preview_url") or ""
        saved_preview = ""
        if download_previews is not None and preview_url:
            safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", name.lower()).strip("-") or f"voice-{idx}"
            out_path = download_previews / f"{idx:02d}-{safe_slug}-{vid[:8]}.mp3"
            try:
                audio_bytes = _download_bytes(preview_url, transport=transport)
                out_path.write_bytes(audio_bytes)
                saved_preview = str(out_path)
            except RuntimeError as exc:
                saved_preview = f"(download failed: {exc})"
        results.append({
            "voice_id": vid,
            "public_owner_id": item.get("public_owner_id", ""),
            "name": name,
            "category": item.get("category", ""),
            "use_case": item.get("use_case", ""),
            "descriptive": item.get("descriptive", ""),
            "accent": item.get("accent", ""),
            "gender": item.get("gender", ""),
            "age": item.get("age", ""),
            "preview_url": preview_url,
            "preview_file": saved_preview,
        })
    return results


def add_shared_voice(
    env_file: Path,
    api_base: str,
    public_owner_id: str,
    voice_id: str,
    name: str,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> str:
    if not name or not name.strip():
        raise ValueError("--name is required with --add-voice")
    key = read_env_key(env_file)
    url = (
        f"{api_base.rstrip('/')}/v1/voices/add/"
        f"{urllib.parse.quote(public_owner_id, safe='')}/"
        f"{urllib.parse.quote(voice_id, safe='')}"
    )
    data, _ = _request_json(
        "POST", url, key, payload={"new_name": name.strip()}, transport=transport, sleep_fn=sleep_fn
    )
    saved_id = data.get("voice_id") or voice_id
    return f"added voice: {saved_id} ({name.strip()})"


def design_voice(
    env_file: Path,
    api_base: str,
    prompt: str,
    out_dir: Path,
    preview_text: str = DEFAULT_DESIGN_TEXT,
    design_model: str = DEFAULT_DESIGN_MODEL,
    guidance_scale: float = 4.5,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> list[dict]:
    if not prompt or len(prompt.strip()) < 20:
        raise ValueError("--design-voice prompt must describe the desired voice (at least 20 characters)")
    if not preview_text or len(preview_text.strip()) < 100:
        raise ValueError("--design-text must be at least 100 characters for Voice Design previews")
    key = read_env_key(env_file)
    lower_model = design_model.strip().lower()
    scale = float(guidance_scale)
    if lower_model == "eleven_ttv_v4":
        scale = max(2.5, min(7.5, scale))

    # Do NOT send loudness for eleven_ttv_v4 (unsupported by v4 Voice Design).
    payload: dict = {
        "voice_description": prompt.strip(),
        "text": preview_text.strip(),
        "model_id": design_model,
        "guidance_scale": scale,
    }
    url = (
        f"{api_base.rstrip('/')}/v1/text-to-voice/design?"
        f"output_format={urllib.parse.quote(output_format, safe='')}"
    )
    data, _ = _request_json("POST", url, key, payload=payload, transport=transport, sleep_fn=sleep_fn)
    previews = data.get("previews")
    if not isinstance(previews, list) or not previews:
        raise ValueError("Voice Design response returned no previews")

    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []
    for idx, preview in enumerate(previews, 1):
        if not isinstance(preview, dict):
            continue
        gen_id = preview.get("generated_voice_id", "")
        b64 = preview.get("audio_base_64") or preview.get("audio_base64") or ""
        if not b64:
            raise ValueError(f"Voice Design preview {idx} is missing audio_base_64")
        raw_audio = base64.b64decode(b64, validate=True)
        ext, stored = encode_audio(output_format, raw_audio)
        out_path = out_dir / f"preview-{idx}.{ext}"
        out_path.write_bytes(stored)
        dur_secs = preview.get("duration_secs")
        if isinstance(dur_secs, (int, float)) and dur_secs > 0:
            duration_ms = round(dur_secs * 1000)
        else:
            duration_ms = audio_duration_ms(stored, f".{ext}") or 0
        results.append({
            "index": idx,
            "generated_voice_id": gen_id,
            "duration_ms": duration_ms,
            "path": str(out_path),
        })
    return results


def save_designed_voice(
    env_file: Path,
    api_base: str,
    generated_voice_id: str,
    name: str,
    description: str | None = None,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> str:
    if not name or not name.strip():
        raise ValueError("--name is required with --save-designed-voice")
    key = read_env_key(env_file)
    desc = (description or f"Custom presenter voice: {name.strip()}").strip()
    payload = {
        "voice_name": name.strip(),
        "voice_description": desc,
        "generated_voice_id": generated_voice_id.strip(),
    }
    url = f"{api_base.rstrip('/')}/v1/text-to-voice"
    data, _ = _request_json("POST", url, key, payload=payload, transport=transport, sleep_fn=sleep_fn)
    voice_id = data.get("voice_id")
    if not voice_id:
        raise ValueError("ElevenLabs did not return a permanent voice_id")
    return f"saved designed voice: {voice_id} ({name.strip()})"


def list_audio_effects(
    env_file: Path,
    api_base: str,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> dict:
    key = read_env_key(env_file)
    url = f"{api_base.rstrip('/')}/v1/audio-effects/catalog"
    data, _ = _request_json("GET", url, key, transport=transport, sleep_fn=sleep_fn)
    return data if isinstance(data, dict) else {}


def _sfx_payload(
    prompt: str,
    model_id: str = DEFAULT_SFX_MODEL,
    duration_seconds: float | None = None,
    prompt_influence: float | None = None,
    loop: bool | None = None,
) -> dict:
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("SFX prompt cannot be empty")
    payload: dict = {"text": prompt.strip(), "model_id": model_id}
    if duration_seconds is not None:
        dur = float(duration_seconds)
        if dur < 0.5 or dur > 30.0:
            raise ValueError(f"duration_seconds must be between 0.5 and 30.0; got {dur}")
        payload["duration_seconds"] = dur
    if prompt_influence is not None:
        inf = float(prompt_influence)
        if inf < 0.0 or inf > 1.0:
            raise ValueError(f"prompt_influence must be between 0.0 and 1.0; got {inf}")
        payload["prompt_influence"] = inf
    if loop is not None:
        payload["loop"] = bool(loop)
    return payload


def request_sfx(
    api_base: str,
    output_format: str,
    payload: dict,
    key: str,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> bytes:
    url = (
        f"{api_base.rstrip('/')}/v1/sound-generation?"
        f"output_format={urllib.parse.quote(output_format, safe='')}"
    )
    audio_bytes, _ = _request_audio_bytes("POST", url, key, payload=payload, transport=transport, sleep_fn=sleep_fn)
    return audio_bytes


def generate_sfx_prompt(
    env_file: Path,
    api_base: str,
    prompt: str,
    output_file: Path,
    duration_seconds: float | None = None,
    prompt_influence: float | None = DEFAULT_SFX_INFLUENCE,
    loop: bool = False,
    model_id: str = DEFAULT_SFX_MODEL,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> str:
    key = read_env_key(env_file)
    payload = _sfx_payload(
        prompt,
        model_id=model_id,
        duration_seconds=duration_seconds,
        prompt_influence=prompt_influence,
        loop=loop if loop else None,
    )
    raw_audio = request_sfx(api_base, output_format, payload, key, transport=transport, sleep_fn=sleep_fn)
    ext, stored = encode_audio(output_format, raw_audio)
    target = output_file if output_file.is_absolute() else Path.cwd() / output_file
    if target.suffix.lower() != f".{ext}":
        target = target.with_suffix(f".{ext}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(stored)
    probed = audio_duration_ms(stored, f".{ext}")
    dur_note = f"{probed} ms" if probed else f"{len(stored)} bytes"
    return f"sfx: {dur_note} -> {target}"


def generate_plan_sfx(
    plan_path: Path,
    env_file: Path,
    api_base: str,
    force: bool = False,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
    model_id: str = DEFAULT_SFX_MODEL,
    transport: Transport = _urllib_transport,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> list[str]:
    plan_path = plan_path.resolve()
    plan_dir = plan_path.parent
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    sound_design = plan.get("soundDesign")
    if not isinstance(sound_design, dict) or sound_design.get("mode") != "minimal":
        raise ValueError("plan soundDesign.mode must be 'minimal' to run --generate-sfx")

    env_path = env_file.resolve()
    key = read_env_key(env_path, plan_dir)
    narration = plan.get("narration") if isinstance(plan.get("narration"), dict) else {}
    fmt = narration.get("outputFormat") or output_format
    ext, _ = encode_audio(fmt, b"")

    def _safe_target(rel_path: str) -> Path:
        if Path(rel_path).is_absolute():
            raise ValueError(f"soundDesign file path must be relative to the run folder: {rel_path}")
        candidate = (plan_dir / rel_path).resolve()
        if not path_is_inside(candidate, plan_dir):
            raise ValueError(f"soundDesign file path escapes the run folder: {rel_path}")
        return candidate

    summary: list[str] = []
    plan_dirty = False

    room_tone = sound_design.get("roomTone")
    if isinstance(room_tone, dict) and room_tone.get("prompt"):
        rel = room_tone.get("file") or f"sfx/room-tone.{ext}"
        if room_tone.get("file") != rel:
            room_tone["file"] = rel
            plan_dirty = True
        target = _safe_target(rel)
        if not force and target.is_file() and target.stat().st_size > 0:
            summary.append(f"roomTone: exists, skipped -> {rel}")
        else:
            payload = _sfx_payload(
                room_tone["prompt"],
                model_id=room_tone.get("modelId") or model_id,
                duration_seconds=room_tone.get("durationSeconds"),
                prompt_influence=room_tone.get("promptInfluence"),
                loop=room_tone.get("loop", True),
            )
            raw_audio = request_sfx(api_base, fmt, payload, key, transport=transport, sleep_fn=sleep_fn)
            _, stored = encode_audio(fmt, raw_audio)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(stored)
            probed = audio_duration_ms(stored, f".{ext}")
            dur_note = f"{probed} ms" if probed else f"{len(stored)} bytes"
            summary.append(f"roomTone: {dur_note} -> {rel}")

    kit = sound_design.get("kit")
    if isinstance(kit, list):
        for idx, item in enumerate(kit):
            if not isinstance(item, dict):
                continue
            item_id = item.get("id")
            prompt = item.get("prompt")
            if not isinstance(item_id, str) or not item_id.strip():
                raise ValueError(f"soundDesign.kit[{idx}].id must be a non-empty string")
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError(f"soundDesign.kit[{idx}].prompt must be a non-empty string")
            rel = item.get("file") or f"sfx/{item_id.strip()}.{ext}"
            if item.get("file") != rel:
                item["file"] = rel
                plan_dirty = True
            target = _safe_target(rel)
            if not force and target.is_file() and target.stat().st_size > 0:
                summary.append(f"{item_id}: exists, skipped -> {rel}")
                continue
            payload = _sfx_payload(
                prompt,
                model_id=item.get("modelId") or model_id,
                duration_seconds=item.get("durationSeconds"),
                prompt_influence=item.get("promptInfluence"),
                loop=item.get("loop"),
            )
            raw_audio = request_sfx(api_base, fmt, payload, key, transport=transport, sleep_fn=sleep_fn)
            _, stored = encode_audio(fmt, raw_audio)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(stored)
            probed = audio_duration_ms(stored, f".{ext}")
            dur_note = f"{probed} ms" if probed else f"{len(stored)} bytes"
            summary.append(f"{item_id}: {dur_note} -> {rel}")

    if not summary:
        raise ValueError("soundDesign has neither roomTone nor kit entries to generate")
    if plan_dirty:
        save_plan(plan_path, plan)

    hits = scan_for_key(plan_dir, key)
    if hits:
        raise RuntimeError(f"API key literal found in run files: {', '.join(hits)}. Address the leak before delivery")
    return summary


def sync_cues(plan_path: Path) -> list[str]:
    plan_path = plan_path.resolve()
    plan_dir = plan_path.parent
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    changed: list[str] = []
    for scene in plan.get("scenes", []):
        for line in scene.get("lines", []):
            record = line.get("narration")
            if not isinstance(record, dict):
                continue
            line_id = line.get("id", "?")
            align_rel = record.get("alignmentFile")
            if not isinstance(align_rel, str) or not align_rel:
                raise ValueError(f"{line_id}: narration.alignmentFile is missing")
            align_path = plan_dir / align_rel
            if not align_path.is_file():
                raise ValueError(f"{line_id}: alignment file not found: {align_rel}")
            measured_ms = record.get("measuredMs")
            if not isinstance(measured_ms, int) or measured_ms <= 0:
                raise ValueError(f"{line_id}: narration.measuredMs must be positive")
            try:
                doc = json.loads(align_path.read_text(encoding="utf-8"))
                if not isinstance(doc, dict) or not isinstance(doc.get("alignment"), dict):
                    raise ValueError("alignment object is missing")
                expected_cue, expected_list = _compute_line_cues(line, doc, measured_ms, line_id)
            except (OSError, json.JSONDecodeError, ValueError) as exc:
                raise ValueError(f"{line_id}: cannot sync cue: {exc}") from None

            if expected_cue is None:
                if "cueMs" in record:
                    old = record.pop("cueMs")
                    changed.append(f"{line_id}: cueMs {old} -> removed")
            elif record.get("cueMs") != expected_cue:
                old = record.get("cueMs")
                record["cueMs"] = expected_cue
                changed.append(f"{line_id}: cueMs {old} -> {expected_cue}")

            if expected_list is None:
                if "cueMsList" in record:
                    old = record.pop("cueMsList")
                    changed.append(f"{line_id}: cueMsList {old} -> removed")
            elif record.get("cueMsList") != expected_list:
                old = record.get("cueMsList")
                record["cueMsList"] = expected_list
                changed.append(f"{line_id}: cueMsList {old} -> {expected_list}")

    if changed:
        save_plan(plan_path, plan)
    return changed


def self_test() -> None:
    secret_key = "test-secret-key-999"

    def make_alignment(text: str) -> dict:
        chars = list(text)
        starts = [round(idx * 0.08, 3) for idx in range(len(chars))]
        ends = [round((idx + 1) * 0.08, 3) for idx in range(len(chars))]
        return {
            "characters": chars,
            "character_start_times_seconds": starts,
            "character_end_times_seconds": ends,
        }

    recorded: list[tuple[str, str, dict | None]] = []
    req_counter = [0]
    fail_once_429 = [False]

    def fake_transport(
        method: str, url: str, headers: dict[str, str], body: bytes | None, _timeout: int
    ) -> HttpResponse:
        if url.startswith("https://preview.example/"):
            return HttpResponse(200, {"content-type": "audio/mpeg"}, b"ID3preview-audio")
        if headers.get("xi-api-key") != secret_key:
            err = json.dumps({"detail": {"status": "unauthorized", "message": f"bad key {secret_key}"}}).encode("utf-8")
            return HttpResponse(401, {"content-type": "application/json"}, err)
        payload = json.loads(body.decode("utf-8")) if body else None
        recorded.append((method, url, payload))

        if fail_once_429[0]:
            fail_once_429[0] = False
            return HttpResponse(429, {"retry-after": "1"}, b'{"detail":"rate limited"}')

        if method == "GET" and "/v2/voices" in url:
            data = {
                "voices": [
                    {
                        "voice_id": "v-legacy", "name": "Old Adam", "category": "premade",
                        "labels": {"accent": "american"}, "preview_url": "https://preview.example/old.mp3",
                        "is_legacy": True,
                    },
                    {
                        "voice_id": "v-warm", "name": "Maya Warm", "category": "professional",
                        "labels": {"accent": "american", "use_case": "conversational"},
                        "preview_url": "https://preview.example/maya.mp3", "is_legacy": False,
                    },
                ]
            }
            return HttpResponse(200, {}, json.dumps(data).encode("utf-8"))

        if method == "GET" and "/v1/shared-voices" in url:
            data = {
                "voices": [
                    {
                        "voice_id": "sv-1", "public_owner_id": "owner-1", "name": "Leo Host",
                        "category": "high_quality", "use_case": "conversational",
                        "descriptive": "warm", "accent": "american", "gender": "male", "age": "young",
                        "preview_url": "https://preview.example/leo.mp3",
                    }
                ]
            }
            return HttpResponse(200, {}, json.dumps(data).encode("utf-8"))

        if method == "POST" and "/v1/voices/add/" in url:
            return HttpResponse(200, {}, json.dumps({"voice_id": "added-sv-1"}).encode("utf-8"))

        if method == "POST" and "/v1/text-to-voice/design" in url:
            assert "loudness" not in (payload or {}), "loudness must not be sent for eleven_ttv_v4"
            previews = [
                {
                    "generated_voice_id": f"gen-{i}",
                    "audio_base_64": base64.b64encode(f"ID3design-{i}".encode("ascii")).decode("ascii"),
                    "duration_secs": 3.5,
                }
                for i in (1, 2, 3)
            ]
            return HttpResponse(200, {}, json.dumps({"previews": previews}).encode("utf-8"))

        if method == "POST" and url.endswith("/v1/text-to-voice"):
            return HttpResponse(200, {}, json.dumps({"voice_id": "perm-voice-1"}).encode("utf-8"))

        if method == "GET" and "/v1/audio-effects/catalog" in url:
            catalog = {
                "filter_presets": [{"filter_preset_id": "old_radio", "name": "Old Radio"}],
                "environments": [{"environment_id": "small_room", "name": "Small Room"}],
                "background_noises": [{"background_noise_id": "cafe", "name": "Cafe"}],
            }
            return HttpResponse(200, {}, json.dumps(catalog).encode("utf-8"))

        if method == "POST" and "/v1/sound-generation" in url:
            assert payload is not None and payload.get("model_id") in (
                DEFAULT_SFX_MODEL, "eleven_text_to_sound_v2"
            ), payload
            return HttpResponse(200, {"content-type": "audio/mpeg"}, b"ID3fake-sfx-audio")

        if method == "POST" and "/with-timestamps" in url:
            assert payload is not None
            if payload.get("text") == "TRIGGER_ERROR":
                err = json.dumps({
                    "detail": {"status": "invalid_param", "message": f"bad param with {secret_key}"}
                }).encode("utf-8")
                return HttpResponse(422, {"content-type": "application/json"}, err)
            if payload.get("text") == "TRIGGER_402":
                err = json.dumps({
                    "detail": {"status": "paid_plan_required", "message": "Voice Library requires paid plan"}
                }).encode("utf-8")
                return HttpResponse(402, {"content-type": "application/json"}, err)
            req_counter[0] += 1
            raw_text = payload["text"]
            spoken = strip_tts_tags(raw_text)
            body_out = {
                "audio_base64": base64.b64encode(b"ID3fake-audio").decode("ascii"),
                "alignment": make_alignment(raw_text),
                "normalized_alignment": make_alignment(spoken),
            }
            return HttpResponse(
                200,
                {"content-type": "application/json", "request-id": f"req-{req_counter[0]}"},
                json.dumps(body_out).encode("utf-8"),
            )

        return HttpResponse(404, {}, b'{"detail":"not found"}')

    sleeps: list[float] = []
    no_sleep = lambda s: sleeps.append(s)

    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        run = root / "run"
        run.mkdir()
        env_file = root / "secret.env"
        env_file.write_text(f"ELEVENLABS_API_KEY={secret_key}\n", encoding="utf-8")
        base_url = "https://mock.elevenlabs.local"

        # 1. Voice discovery, search + preview download, add, design, save
        listed = list_voices(env_file, base_url, transport=fake_transport, sleep_fn=no_sleep)
        assert [v["voice_id"] for v in listed] == ["v-warm"], listed
        listed_all = list_voices(env_file, base_url, include_legacy=True, transport=fake_transport, sleep_fn=no_sleep)
        assert len(listed_all) == 2

        preview_dir = root / "previews"
        found = search_voices(
            env_file, base_url, download_previews=preview_dir, transport=fake_transport, sleep_fn=no_sleep
        )
        assert len(found) == 1 and Path(found[0]["preview_file"]).is_file(), found
        added = add_shared_voice(env_file, base_url, "owner-1", "sv-1", "Leo Host", transport=fake_transport, sleep_fn=no_sleep)
        assert "added-sv-1" in added

        design_dir = root / "designed"
        designed = design_voice(
            env_file, base_url, "Warm, articulate educator with crisp studio clarity.", design_dir,
            transport=fake_transport, sleep_fn=no_sleep,
        )
        assert len(designed) == 3 and all(Path(d["path"]).is_file() for d in designed)
        saved_msg = save_designed_voice(
            env_file, base_url, "gen-2", "Series Host", transport=fake_transport, sleep_fn=no_sleep
        )
        assert "perm-voice-1" in saved_msg

        # 1b. Audio effects catalog discovery
        catalog = list_audio_effects(env_file, base_url, transport=fake_transport, sleep_fn=no_sleep)
        assert catalog["environments"][0]["environment_id"] == "small_room", catalog

        # 2. Standalone --sample-text without plan.json + Retry-After on 429
        fail_once_429[0] = True
        sample_out = root / "standalone.mp3"
        sample_msg = generate_sample(
            None, env_file, "Hello — this is a warm test.", "v-warm", sample_out, base_url,
            transport=fake_transport, sleep_fn=no_sleep,
        )
        assert sample_out.is_file() and "sample:" in sample_msg and sleeps == [1.0]

        # 3. Voice settings guard (v4 strips style/speed/use_speaker_boost, keeps clone_strength; v3 strips style/use_speaker_boost & warns on stability)
        v4_clean, v4_warns = sanitize_voice_settings(
            "eleven_v4",
            {"stability": 0.4, "similarity_boost": 0.75, "clone_strength": 0.2, "style": 0.2, "speed": 1.1, "use_speaker_boost": True},
        )
        assert v4_clean == {"stability": 0.4, "similarity_boost": 0.75, "clone_strength": 0.2} and len(v4_warns) == 3
        v3_clean, v3_warns = sanitize_voice_settings("eleven_v3", {"stability": 0.4, "style": 0.1, "use_speaker_boost": True})
        assert v3_clean == {"stability": 0.4} and len(v3_warns) == 3

        # 3b. languageCode forwarded on eleven_v4, omitted + warned on eleven_multilingual_v2
        lang_buf = io.StringIO()
        v4_lang = _request_payload(
            {
                "modelId": "eleven_v4", "outputFormat": "mp3_44100_128",
                "settings": {"stability": 0.4}, "normalization": "auto", "languageCode": "es",
            },
            "Hola mundo.", None, warn_stream=lang_buf,
        )
        assert v4_lang.get("language_code") == "es" and lang_buf.getvalue() == "", v4_lang
        v2_lang = _request_payload(
            {
                "modelId": "eleven_multilingual_v2", "outputFormat": "mp3_44100_128",
                "settings": {"stability": 0.5}, "normalization": "auto", "languageCode": "es",
            },
            "Hola mundo.", None, warn_stream=lang_buf,
        )
        assert "language_code" not in v2_lang and "does not support language_code" in lang_buf.getvalue(), v2_lang

        # 4. Sanitized HTTPError detail redacts key literal + 402 free-plan fallback hint
        try:
            request_tts(base_url, "v-warm", DEFAULT_OUTPUT_FORMAT, {"text": "TRIGGER_ERROR"}, secret_key, transport=fake_transport, sleep_fn=no_sleep)
        except RuntimeError as exc:
            err_msg = str(exc)
            assert "422" in err_msg and "invalid_param" in err_msg and secret_key not in err_msg, err_msg
        else:
            raise AssertionError("expected RuntimeError on 422")

        try:
            request_tts(base_url, "v-warm", DEFAULT_OUTPUT_FORMAT, {"text": "TRIGGER_402"}, secret_key, transport=fake_transport, sleep_fn=no_sleep)
        except RuntimeError as exc:
            err_msg = str(exc)
            assert "402" in err_msg and "JBFqnCBsd6RMkjVDRZzb" in err_msg and "EXAVITQu4vr4xnSDxMaL" in err_msg, err_msg
        else:
            raise AssertionError("expected RuntimeError on 402")

        # 4b. audioEffects passthrough and mono-format guard
        fx_payload = _request_payload(
            {
                "modelId": "eleven_v4",
                "outputFormat": "mp3_44100_128",
                "settings": {"stability": 0.40, "similarity_boost": 0.75},
                "normalization": "auto",
                "audioEffects": {"environment_id": "small_room", "send_level": 0.25},
            },
            "Hello room.",
            None,
        )
        assert fx_payload.get("audio_effects") == {"environment_id": "small_room", "send_level": 0.25}, fx_payload
        try:
            _request_payload(
                {
                    "modelId": "eleven_v4",
                    "outputFormat": "pcm_16000",
                    "settings": {"stability": 0.40},
                    "normalization": "auto",
                    "audioEffects": {"environment_id": "small_room", "pan": -0.2},
                },
                "Hello mono.",
                None,
            )
        except ValueError as exc:
            assert "stereo" in str(exc) and "pcm_16000" in str(exc)
        else:
            raise AssertionError("expected ValueError for stereo audioEffects on pcm_16000")

        # 4c. Standalone --sfx-prompt (eleven_text_to_sound_v3)
        sfx_single = root / "tap.mp3"
        sfx_msg = generate_sfx_prompt(
            env_file, base_url, "Soft muted wooden tap, dry close mic", sfx_single,
            duration_seconds=0.5, prompt_influence=0.8, loop=False,
            transport=fake_transport, sleep_fn=no_sleep,
        )
        assert sfx_single.is_file() and "sfx:" in sfx_msg
        assert recorded[-1][2] == {
            "text": "Soft muted wooden tap, dry close mic",
            "model_id": "eleven_text_to_sound_v3",
            "duration_seconds": 0.5,
            "prompt_influence": 0.8,
        }, recorded[-1][2]

        # 5. Full plan generation: audio tags, multi-cues, null cue, stitching, skipped requestId retention, scene.reset boundary
        plan = {
            "version": 3,
            "meta": {
                "slug": "narrate", "title": "Narrate", "compositionId": "Narrate",
                "effort": "low", "fps": 30, "width": 1920, "height": 1080, "planningWpm": 150,
            },
            "presentation": {"chrome": "none", "captionsMode": "sidecar"},
            "narration": {
                "provider": "elevenlabs",
                "envFile": str(env_file),
                "voiceId": None,
                "modelId": "eleven_v4",
                "outputFormat": "mp3_44100_128",
                "settings": {"stability": 0.40, "similarity_boost": 0.75, "speed": 1.05},
                "normalization": "auto",
                "stitching": "auto",
                "pronunciationDictionary": None,
            },
            "timing": {"mode": "estimated"},
            "claims": [], "ledger": [], "sources": [],
            "insights": [{"id": "I01", "text": "Alpha beta gamma.", "status": "core"}],
            "promises": [],
            "continuity": [{"id": "anchor", "label": "Anchor", "symbols": [], "visualToken": "a"}],
            "chapters": [{"id": "CH01", "title": "One", "question": "Q?", "mainIdea": "I.", "insightIds": ["I01"], "checkLineIds": []}],
            "captions": None,
            "scenes": [
                {
                    "id": "S01", "title": "One", "purpose": "Test.", "chapter": "CH01",
                    "enter": {"anchor": "a"}, "exit": {"anchor": "b"}, "reset": False, "tailMs": 0, "transitionIn": None,
                    "lines": [
                        {
                            "id": "S01-L01", "text": "Alpha beta gamma.", "ttsText": "[warmly] Alpha beta gamma.",
                            "kind": "narrative", "evidence": [], "onScreen": "", "onScreenEvidence": [],
                            "cue": "beta", "cueOccurrence": 1,
                            "cues": [{"word": "Alpha", "occurrence": 1}, {"word": "gamma", "occurrence": 1}],
                            "visual": "Show.", "anchors": ["anchor"], "stateChange": "", "invariant": "",
                            "role": "hook", "leadInMs": 100, "holdAfterMs": 200, "narration": None,
                        },
                        {
                            "id": "S01-L02", "text": "Delta epsilon zeta.",
                            "kind": "narrative", "evidence": [], "onScreen": "", "onScreenEvidence": [],
                            "cue": None,
                            "visual": "Hold.", "anchors": [], "stateChange": "", "invariant": "",
                            "role": "recap", "leadInMs": 100, "holdAfterMs": 200, "narration": None,
                        },
                    ],
                },
                {
                    "id": "S02", "title": "Reset", "purpose": "Fresh mood.", "chapter": "CH01",
                    "enter": {"anchor": "c"}, "exit": {"anchor": "c"}, "reset": True, "tailMs": 0,
                    "transitionIn": {"kind": "cut", "meaning": "Reset.", "carrier": None, "ms": 0, "audioOverlapMs": 0},
                    "lines": [
                        {
                            "id": "S02-L01", "text": "Fresh start here.",
                            "kind": "narrative", "evidence": [], "onScreen": "", "onScreenEvidence": [],
                            "cue": "Fresh", "cueOccurrence": 1,
                            "visual": "New.", "anchors": [], "stateChange": "", "invariant": "",
                            "role": "claim", "leadInMs": 100, "holdAfterMs": 200, "narration": None,
                        },
                    ],
                },
            ],
        }
        plan_path = run / "plan.json"
        plan_path.write_text(json.dumps(plan), encoding="utf-8")

        recorded.clear()
        stderr_buf = io.StringIO()
        with contextlib.redirect_stderr(stderr_buf):
            partial = generate(plan_path, env_file, ["S01-L01"], "v-warm", base_url, transport=fake_transport, sleep_fn=no_sleep)
        assert len(partial) == 1 and "speed" in stderr_buf.getvalue()
        l1_payload = recorded[-1][2]
        assert l1_payload is not None
        assert "speed" not in l1_payload["voice_settings"]
        assert l1_payload.get("next_text") == "Delta epsilon zeta.", l1_payload

        updated = json.loads(plan_path.read_text(encoding="utf-8"))
        assert updated["timing"]["mode"] == "estimated"
        l1_rec = updated["scenes"][0]["lines"][0]["narration"]
        assert l1_rec["requestId"].startswith("req-") and l1_rec.get("generatedAt") and len(l1_rec["cueMsList"]) == 2

        # Resume: S01-L01 is skipped, its saved requestId MUST be passed to S01-L02; S02-L01 has reset=True so NO stitching!
        recorded.clear()
        with contextlib.redirect_stderr(stderr_buf):
            resumed = generate(plan_path, env_file, [], None, base_url, transport=fake_transport, sleep_fn=no_sleep)
        assert any("skipped" in s for s in resumed) and len(recorded) == 2
        l2_payload = recorded[0][2]
        s2_payload = recorded[1][2]
        assert l2_payload is not None and l2_payload.get("previous_request_ids") == [l1_rec["requestId"]], l2_payload
        assert "next_text" not in l2_payload and "next_request_ids" not in l2_payload, l2_payload
        assert s2_payload is not None and "previous_request_ids" not in s2_payload and "previous_text" not in s2_payload, s2_payload

        updated = json.loads(plan_path.read_text(encoding="utf-8"))
        assert updated["timing"]["mode"] == "locked"
        assert "cueMs" not in updated["scenes"][0]["lines"][1]["narration"]

        # Single-line regen of S01-L01 should receive next_request_ids from S01-L02 when fresh!
        l2_req = updated["scenes"][0]["lines"][1]["narration"]["requestId"]
        recorded.clear()
        with contextlib.redirect_stderr(stderr_buf):
            generate(plan_path, env_file, ["S01-L01"], None, base_url, transport=fake_transport, sleep_fn=no_sleep)
        assert recorded[-1][2].get("next_request_ids") == [l2_req], recorded[-1][2]

        # Expired (>25 min) or missing generatedAt falls back to previous_text / next_text instead of stale requestIds
        stale_plan = json.loads(plan_path.read_text(encoding="utf-8"))
        stale_plan["scenes"][0]["lines"][0]["narration"]["generatedAt"] = "2020-01-01T00:00:00Z"
        plan_path.write_text(json.dumps(stale_plan), encoding="utf-8")
        recorded.clear()
        with contextlib.redirect_stderr(stderr_buf):
            generate(plan_path, env_file, ["S01-L02"], None, base_url, transport=fake_transport, sleep_fn=no_sleep)
        stale_payload = recorded[-1][2]
        assert "previous_request_ids" not in stale_payload and stale_payload.get("previous_text") == "Alpha beta gamma.", stale_payload
        missing_ts_plan = json.loads(plan_path.read_text(encoding="utf-8"))
        missing_ts_plan["scenes"][0]["lines"][1]["narration"].pop("generatedAt", None)
        plan_path.write_text(json.dumps(missing_ts_plan), encoding="utf-8")
        recorded.clear()
        with contextlib.redirect_stderr(stderr_buf):
            generate(plan_path, env_file, ["S01-L01"], None, base_url, transport=fake_transport, sleep_fn=no_sleep)
        missing_ts_payload = recorded[-1][2]
        assert "next_request_ids" not in missing_ts_payload and missing_ts_payload.get("next_text") == "Delta epsilon zeta.", missing_ts_payload

        # eleven_v3 guard: uses previous_text / next_text, NEVER previous_request_ids
        updated = json.loads(plan_path.read_text(encoding="utf-8"))
        updated["narration"]["modelId"] = "eleven_v3"
        updated["narration"]["settings"] = {"stability": 0.5, "similarity_boost": 0.75}
        plan_path.write_text(json.dumps(updated), encoding="utf-8")
        recorded.clear()
        with contextlib.redirect_stderr(stderr_buf):
            generate(plan_path, env_file, ["S01-L02"], None, base_url, transport=fake_transport, sleep_fn=no_sleep)
        v3_payload = recorded[-1][2]
        assert "previous_request_ids" not in v3_payload and v3_payload.get("previous_text") == "Alpha beta gamma.", v3_payload

        # --sync-cues updates cueMs and cueMsList cleanly
        updated = json.loads(plan_path.read_text(encoding="utf-8"))
        updated["scenes"][0]["lines"][0]["narration"]["cueMs"] = 0
        updated["scenes"][0]["lines"][0]["narration"]["cueMsList"] = [0, 0]
        plan_path.write_text(json.dumps(updated), encoding="utf-8")
        synced = sync_cues(plan_path)
        assert len(synced) == 2, synced

        # --generate-sfx on plan.json (roomTone loop + kit items, per-asset modelId override, skip existing, --force overwrite)
        updated = json.loads(plan_path.read_text(encoding="utf-8"))
        updated["soundDesign"] = {
            "mode": "minimal",
            "roomTone": {
                "prompt": "Subtle warm quiet podcast studio room tone, steady soft air",
                "modelId": "eleven_text_to_sound_v2",
                "durationSeconds": 10.0,
                "promptInfluence": 0.6,
                "loop": True,
                "volumeDb": -22,
            },
            "kit": [
                {
                    "id": "tap",
                    "prompt": "Soft muted wooden tap, dry close mic",
                    "durationSeconds": 0.5,
                    "promptInfluence": 0.8,
                    "volumeDb": -18,
                    "timing": "cue",
                }
            ],
        }
        plan_path.write_text(json.dumps(updated), encoding="utf-8")
        recorded.clear()
        sfx_summary = generate_plan_sfx(plan_path, env_file, base_url, transport=fake_transport, sleep_fn=no_sleep)
        assert len(sfx_summary) == 2 and (run / "sfx" / "room-tone.mp3").is_file() and (run / "sfx" / "tap.mp3").is_file()
        assert "/v1/sound-generation" in recorded[0][1] and recorded[0][2].get("model_id") == "eleven_text_to_sound_v2"
        assert recorded[0][2].get("loop") is True and recorded[1][2].get("model_id") == DEFAULT_SFX_MODEL and recorded[1][2].get("duration_seconds") == 0.5
        updated_sfx = json.loads(plan_path.read_text(encoding="utf-8"))
        assert updated_sfx["soundDesign"]["roomTone"]["file"] == "sfx/room-tone.mp3"
        assert updated_sfx["soundDesign"]["kit"][0]["file"] == "sfx/tap.mp3"
        sfx_skip = generate_plan_sfx(plan_path, env_file, base_url, transport=fake_transport, sleep_fn=no_sleep)
        assert all("skipped" in line for line in sfx_skip), sfx_skip
        sfx_force = generate_plan_sfx(plan_path, env_file, base_url, force=True, transport=fake_transport, sleep_fn=no_sleep)
        assert not any("skipped" in line for line in sfx_force), sfx_force

        # encode_audio opus -> ogg
        assert encode_audio("opus_48000_64", b"OggS")[0] == "ogg"

        # Key leak scanner catches literal key in run folder
        leak_file = run / "leak.txt"
        leak_file.write_text(f"oops {secret_key}\n", encoding="utf-8")
        assert scan_for_key(run, secret_key) == ["leak.txt"]
        leak_file.unlink()
        assert scan_for_key(run, secret_key) == []


def _print_voices_table(voices: list[dict], shared: bool = False) -> None:
    if not voices:
        print("No matching voices found.")
        return
    for v in voices:
        if shared:
            meta = ", ".join(x for x in (v["category"], v["use_case"], v["descriptive"], v["accent"], v["gender"], v["age"]) if x)
            extra = f" | preview_file={v['preview_file']}" if v.get("preview_file") else ""
            print(f"{v['voice_id']} | owner={v['public_owner_id']} | {v['name']} | {meta} | preview={v['preview_url']}{extra}")
        else:
            labels = ", ".join(f"{k}={val}" for k, val in sorted((v.get("labels") or {}).items()))
            print(f"{v['voice_id']} | {v['name']} | {v['category']} | {labels} | preview={v['preview_url']}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if args.sync_cues:
        if not args.plan:
            print("FAIL: plan is required with --sync-cues", file=sys.stderr)
            return 2
        try:
            changed = sync_cues(Path(args.plan))
        except (OSError, ValueError) as exc:
            print(f"FAIL: {exc}", file=sys.stderr)
            return 2
        for item in changed:
            print(item)
        print(f"Synced {len(changed)} cue field(s).")
        return 0

    if not args.env_file:
        print("FAIL: --env-file is required unless --self-test or --sync-cues is used", file=sys.stderr)
        return 2
    env_path = Path(args.env_file)

    try:
        if args.list_voices:
            voices = list_voices(
                env_path, args.api_base,
                page_size=args.page_size or 50,
                voice_type=args.voice_type,
                search=args.search,
                include_legacy=args.include_legacy,
            )
            _print_voices_table(voices, shared=False)
            return 0

        if args.search_voices:
            voices = search_voices(
                env_path, args.api_base,
                page_size=args.page_size or 10,
                use_case=args.use_case,
                category=args.category,
                search=args.search,
                language=args.language,
                sort=args.sort,
                gender=args.gender,
                accent=args.accent,
                descriptive=args.descriptive,
                featured=args.featured,
                download_previews=Path(args.download_previews) if args.download_previews else None,
            )
            _print_voices_table(voices, shared=True)
            return 0

        if args.add_voice:
            print(add_shared_voice(env_path, args.api_base, args.add_voice[0], args.add_voice[1], args.name or ""))
            return 0

        if args.design_voice is not None:
            previews = design_voice(
                env_path, args.api_base, args.design_voice, Path(args.design_out),
                preview_text=args.design_text,
                design_model=args.design_model,
                guidance_scale=args.guidance_scale,
                output_format=args.output_format,
            )
            for item in previews:
                print(f"preview-{item['index']}: generated_voice_id={item['generated_voice_id']} | {item['duration_ms']} ms -> {item['path']}")
            return 0

        if args.save_designed_voice:
            print(save_designed_voice(
                env_path, args.api_base, args.save_designed_voice, args.name or "", args.description
            ))
            return 0

        if args.list_audio_effects:
            catalog = list_audio_effects(env_path, args.api_base)
            for section, id_key in (
                ("filter_presets", "filter_preset_id"),
                ("environments", "environment_id"),
                ("background_noises", "background_noise_id"),
            ):
                items = catalog.get(section) or []
                print(f"[{section}]")
                for item in items:
                    if isinstance(item, dict):
                        eid = item.get(id_key) or item.get("id") or ""
                        name = item.get("name") or ""
                        print(f"  {eid} | {name}")
            return 0

        if args.sfx_prompt is not None:
            print(generate_sfx_prompt(
                env_path,
                args.api_base,
                args.sfx_prompt,
                Path(args.sfx_out),
                duration_seconds=args.sfx_duration,
                prompt_influence=args.sfx_influence,
                loop=args.sfx_loop,
                model_id=args.sfx_model,
                output_format=args.output_format,
            ))
            return 0

        if args.generate_sfx:
            if not args.plan:
                print("FAIL: plan.json is required with --generate-sfx", file=sys.stderr)
                return 2
            sfx_items = generate_plan_sfx(
                Path(args.plan), env_path, args.api_base,
                force=args.force, output_format=args.output_format, model_id=args.sfx_model,
            )
            for item in sfx_items:
                print(item)
            print(f"Processed {len(sfx_items)} sound asset(s). Copy sfx/ into video/public/sfx/ before render.")
            return 0

        if args.sample_text is not None:
            print(generate_sample(
                Path(args.plan) if args.plan else None,
                env_path,
                args.sample_text,
                args.voice_id,
                Path(args.sample_out),
                args.api_base,
                model_id=args.model_id,
                stability=args.stability,
                similarity=args.similarity,
                output_format=args.output_format,
            ))
            return 0

        if not args.plan:
            print("FAIL: plan.json is required for narration generation", file=sys.stderr)
            return 2

        summary = generate(
            Path(args.plan), env_path, args.line, args.voice_id, args.api_base, args.force
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    except RuntimeError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    for item in summary:
        print(item)
    print(f"Processed {len(summary)} line(s). Run check_plan.py --stage lock --write-captions next.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
