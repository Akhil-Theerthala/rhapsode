#!/usr/bin/env python3
"""Generate ElevenLabs narration for a Mimesis plan without exposing the API key.

The script reads the user-named .env file in its own process, calls
ElevenLabs with timestamps, writes audio and alignment files, updates
plan.json with measured timing and hashes, and scans the run folder for the
literal key. The agent only sees line IDs, paths, durations, and errors.

Usage:
  python3 narrate.py plan.json --env-file /path/to/.env
  python3 narrate.py plan.json --env-file /path/to/.env --line S01-L02
  python3 narrate.py plan.json --env-file /path/to/.env --voice-id voice-id
  python3 narrate.py plan.json --env-file /path/to/.env --force
  python3 narrate.py plan.json --env-file /path/to/.env --sample-text "Test phrase" --sample-out voice-sample.mp3
  python3 narrate.py --self-test
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from check_plan import (
    cue_occurrences,
    normalize,
    path_is_inside,
    sha256_text,
    voice_config_hash,
    word_tokens,
)

ENV_LINE = re.compile(r"^\s*(?:export\s+)?ELEVENLABS_API_KEY\s*=\s*(.*?)\s*$")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", nargs="?", help="Path to plan.json")
    parser.add_argument("--env-file", help="User-named .env file containing ELEVENLABS_API_KEY")
    parser.add_argument("--line", action="append", default=[], help="Line ID to generate; repeat for more")
    parser.add_argument("--voice-id", help="Voice ID to use and record in the plan")
    parser.add_argument("--force", action="store_true", help="Regenerate lines even when current audio exists")
    parser.add_argument("--sample-text", help="Generate one voice sample without changing plan lines")
    parser.add_argument("--sample-out", default="voice-sample.mp3", help="Output path for --sample-text")
    parser.add_argument("--api-base", default="https://api.elevenlabs.io", help=argparse.SUPPRESS)
    parser.add_argument("--self-test", action="store_true", help="Run a local fake-API self-test")
    return parser.parse_args(argv)


def read_env_key(env_path: Path, plan_dir: Path) -> str:
    resolved = env_path.resolve()
    if not resolved.is_file():
        raise ValueError("env file does not exist or is not a regular file")
    if resolved.stat().st_size > 65536:
        raise ValueError("env file exceeds the 64 KB limit")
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


def request_tts(api_base: str, voice_id: str, output_format: str, payload: dict, key: str) -> tuple[dict, str | None]:
    url = (
        f"{api_base.rstrip('/')}/v1/text-to-speech/"
        f"{urllib.parse.quote(voice_id, safe='')}/with-timestamps?"
        f"output_format={urllib.parse.quote(output_format, safe='')}"
    )
    body = json.dumps(payload).encode("utf-8")
    headers = {"xi-api-key": key, "Content-Type": "application/json", "Accept": "application/json"}
    retryable = {429, 500, 503}
    for attempt in range(3):
        request = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                data = json.loads(response.read().decode("utf-8"))
                request_id = response.headers.get("request-id") or response.headers.get("request_id")
                return data, request_id
        except urllib.error.HTTPError as exc:
            if exc.code in retryable and attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(
                f"ElevenLabs returned HTTP {exc.code}; fix the request or credentials before retrying"
            ) from None
        except (urllib.error.URLError, TimeoutError):
            if attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError("ElevenLabs request failed after retries") from None
    raise RuntimeError("ElevenLabs request failed")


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
            if start < 0 or end < start or start < previous - 1e-6:
                raise ValueError(f"{label} times are not monotonic")
            previous = end
        return {"characters": chars, "character_start_times_seconds": starts, "character_end_times_seconds": ends}

    primary = validate(response.get("alignment"), "alignment")
    normalized = response.get("normalized_alignment")
    normalized_valid = validate(normalized, "normalized_alignment") if normalized is not None else None
    return primary, normalized_valid


def cue_ms_from_alignment(alignment: dict, cue: str, occurrence: int) -> int:
    characters = alignment["characters"]
    aligned = "".join(characters)
    spans = [(match.group(0), match.start(), match.end()) for match in re.finditer(r"\w+(?:['’-]\w+)*", aligned, re.UNICODE)]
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
    if char_end > len(alignment["character_end_times_seconds"]):
        raise ValueError("cue alignment index exceeds the timestamp array")
    return round(alignment["character_end_times_seconds"][char_end - 1] * 1000)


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
    roots = [plan_dir]
    if plan_dir.parent.name == ".mimesis":
        workspace = plan_dir.parent.parent
        roots.append(workspace / "videos")
    return [root for root in roots if root.exists()]

SKIP_DIRS = {"node_modules", ".git", ".cache", "__pycache__"}
SKIP_SUFFIXES = {
    ".mp3", ".wav", ".mp4", ".mov", ".webm", ".m4a", ".aac", ".ogg", ".flac",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip", ".gz", ".woff", ".woff2",
}


def scan_for_key(plan_dir: Path, key: str) -> list[str]:
    hits: list[str] = []
    needle = key.encode("utf-8")
    for root in scan_roots(plan_dir):
        for path in root.rglob("*"):
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if not path.is_file() or path.suffix.lower() in SKIP_SUFFIXES:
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


def line_is_current(line: dict, narration: dict, plan_dir: Path, config_hash: str) -> bool:
    record = line.get("narration")
    if not isinstance(record, dict):
        return False
    tts_text = line.get("ttsText", line.get("text", ""))
    audio_rel = record.get("audioFile")
    if not isinstance(audio_rel, str) or not audio_rel:
        return False
    audio_path = plan_dir / audio_rel
    if not audio_path.is_file():
        return False
    try:
        audio_bytes = audio_path.read_bytes()
    except OSError:
        return False
    if not audio_bytes:
        return False
    return (
        record.get("textSha256") == sha256_text(tts_text)
        and record.get("voiceConfigHash") == config_hash
        and record.get("audioSha256") == hashlib.sha256(audio_bytes).hexdigest()
        and isinstance(record.get("measuredMs"), int)
        and record["measuredMs"] > 0
        and isinstance(record.get("cueMs"), int)
        and 0 <= record["cueMs"] <= record["measuredMs"]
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


def _request_payload(narration: dict, text_value: str, previous_ids: list[str]) -> dict:
    payload = {
        "text": text_value,
        "model_id": narration["modelId"],
        "voice_settings": narration["settings"],
        "apply_text_normalization": narration["normalization"],
    }
    dictionary = narration.get("pronunciationDictionary")
    if dictionary:
        payload["pronunciation_dictionary_locators"] = [{
            "pronunciation_dictionary_id": dictionary["id"],
            "version_id": dictionary["versionId"],
        }]
    if previous_ids:
        payload["previous_request_ids"] = previous_ids[-3:]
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
) -> list[str]:
    plan_path, plan_dir, plan, narration, env_path, key, voice_id = _prepare(plan_path, env_file, voice_override)
    config_hash = voice_config_hash(narration)

    lines_in_order: list[dict] = []
    for scene in plan.get("scenes", []):
        for line in scene.get("lines", []):
            lines_in_order.append(line)
    selected = lines_in_order
    if line_ids:
        wanted = set(line_ids)
        known = {line.get("id") for line in lines_in_order}
        missing = wanted - known
        if missing:
            raise ValueError(f"unknown line IDs: {sorted(missing)}")
        selected = [line for line in lines_in_order if line.get("id") in wanted]

    output_format = narration["outputFormat"]
    extension = "mp3" if output_format.startswith("mp3") else "wav" if output_format.startswith("pcm") else "bin"
    narration_dir = plan_dir / "narration"
    narration_dir.mkdir(exist_ok=True)
    previous_request_ids: list[str] = []
    summary: list[str] = []

    for line in selected:
        line_id = line["id"]
        if not force and not line_ids and line_is_current(line, narration, plan_dir, config_hash):
            summary.append(f"{line_id}: current, skipped")
            continue
        tts_text = line.get("ttsText", line["text"])
        cue = line.get("cue", "")
        occurrence = line.get("cueOccurrence", 1)
        if not cue_occurrences(tts_text, cue):
            raise ValueError(f"{line_id}: cue {cue!r} does not occur as whole words in ttsText")
        payload = _request_payload(narration, tts_text, previous_request_ids)
        response, request_id = request_tts(api_base, voice_id, output_format, payload, key)
        audio_bytes, alignment, normalized_alignment = _decode_audio(response, line_id)

        audio_rel = f"narration/{line_id}.{extension}"
        alignment_rel = f"narration/{line_id}.alignment.json"
        (plan_dir / audio_rel).write_bytes(audio_bytes)
        alignment_doc = {"alignment": alignment}
        if normalized_alignment is not None:
            alignment_doc["normalized_alignment"] = normalized_alignment
        (plan_dir / alignment_rel).write_text(json.dumps(alignment_doc, indent=2) + "\n", encoding="utf-8")

        alignment_end_ms = round(max(alignment["character_end_times_seconds"]) * 1000)
        probed_ms = audio_duration_ms(audio_bytes, f".{extension}") or 0
        measured_ms = max(probed_ms, alignment_end_ms)
        if measured_ms <= 0:
            raise ValueError(f"{line_id}: measured audio duration is not positive")
        cue_ms = cue_ms_from_alignment(alignment, cue, occurrence)
        if cue_ms < 0 or cue_ms > measured_ms:
            raise ValueError(f"{line_id}: cue time {cue_ms} ms lies outside measured audio {measured_ms} ms")

        line["narration"] = {
            "audioFile": audio_rel,
            "alignmentFile": alignment_rel,
            "measuredMs": measured_ms,
            "cueMs": cue_ms,
            "textSha256": sha256_text(tts_text),
            "voiceConfigHash": config_hash,
            "audioSha256": hashlib.sha256(audio_bytes).hexdigest(),
        }
        if request_id:
            previous_request_ids.append(request_id)
        else:
            previous_request_ids = []
        plan["narration"] = narration
        all_current = all(
            line_is_current(candidate, narration, plan_dir, config_hash) for candidate in lines_in_order
        )
        plan.setdefault("timing", {})["mode"] = "locked" if all_current else "estimated"
        save_plan(plan_path, plan)
        summary.append(f"{line_id}: {measured_ms} ms, cue {cue_ms} ms -> {audio_rel}")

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
    plan_path: Path,
    env_file: Path,
    sample_text: str,
    voice_override: str | None,
    output_file: Path,
    api_base: str,
) -> str:
    plan_path, plan_dir, plan, narration, env_path, key, voice_id = _prepare(plan_path, env_file, voice_override)
    if not sample_text.strip():
        raise ValueError("--sample-text cannot be empty")
    output_format = narration["outputFormat"]
    extension = "mp3" if output_format.startswith("mp3") else "wav" if output_format.startswith("pcm") else "bin"
    payload = _request_payload(narration, sample_text.strip(), [])
    response, _ = request_tts(api_base, voice_id, output_format, payload, key)
    audio_bytes, alignment, _ = _decode_audio(response, "sample")
    target = output_file if output_file.is_absolute() else plan_dir / output_file
    if target.suffix.lower() not in (".mp3", ".wav", ".bin"):
        target = target.with_suffix(f".{extension}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(audio_bytes)
    alignment_end = round(max(alignment["character_end_times_seconds"]) * 1000)
    probed = audio_duration_ms(audio_bytes, f".{extension}") or 0
    measured = max(probed, alignment_end)
    return f"sample: {measured} ms -> {target}"


def self_test() -> None:
    text = "Alpha beta gamma."
    chars = list(text)
    starts = [round(index * 0.2, 3) for index in range(len(chars))]
    ends = [round((index + 1) * 0.2, 3) for index in range(len(chars))]
    body = {
        "audio_base64": base64.b64encode(b"ID3fake-audio").decode("ascii"),
        "alignment": {
            "characters": chars,
            "character_start_times_seconds": starts,
            "character_end_times_seconds": ends,
        },
        "normalized_alignment": {
            "characters": chars,
            "character_start_times_seconds": starts,
            "character_end_times_seconds": ends,
        },
    }

    payloads: list[dict] = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.headers.get("xi-api-key") != "test-secret-key":
                self.send_response(401)
                self.end_headers()
                return
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            payloads.append(payload)
            if payload.get("text") != text:
                self.send_response(400)
                self.end_headers()
                return
            data = json.dumps(body).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("request-id", "req-test")
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *_args):
            return

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            run = root / "run"
            run.mkdir()
            env_file = root / "secret.env"
            env_file.write_text("ELEVENLABS_API_KEY=test-secret-key\n", encoding="utf-8")
            plan = {
                "version": 2,
                "meta": {
                    "slug": "narrate", "title": "Narrate", "compositionId": "Narrate",
                    "effort": "low", "fps": 30, "width": 1280, "height": 720, "planningWpm": 140,
                },
                "narration": {
                    "provider": "elevenlabs",
                    "envFile": str(env_file),
                    "voiceId": None,
                    "modelId": "eleven_v4",
                    "outputFormat": "mp3_44100_128",
                    "settings": {"stability": 0.55, "similarity_boost": 0.75},
                    "normalization": "auto",
                    "pronunciationDictionary": None,
                },
                "timing": {"mode": "estimated"},
                "claims": [], "ledger": [], "sources": [],
                "insights": [{"id": "I01", "text": "Alpha beta gamma.", "status": "core"}],
                "promises": [],
                "continuity": [{"id": "anchor", "label": "Anchor", "symbols": [], "visualToken": "a"}],
                "chapters": [{
                    "id": "CH01", "title": "One", "question": "Q?", "mainIdea": "I.",
                    "insightIds": ["I01"], "checkLineIds": ["S01-L01"],
                }],
                "captions": None,
                "scenes": [{
                    "id": "S01", "title": "One", "purpose": "Test.", "chapter": "CH01",
                    "enter": {"anchor": "a"}, "exit": {"anchor": "b"}, "tailMs": 0, "transitionIn": None,
                    "lines": [
                        {
                            "id": "S01-L01", "text": text, "kind": "narrative", "evidence": [],
                            "onScreen": "", "onScreenEvidence": [], "cue": "beta", "cueOccurrence": 1,
                            "visual": "Show.", "anchors": ["anchor"], "stateChange": "a to b",
                            "invariant": "Stay.", "role": "check", "leadInMs": 100, "holdAfterMs": 3000,
                            "narration": None,
                        },
                        {
                            "id": "S01-L02", "text": text, "kind": "narrative", "evidence": [],
                            "onScreen": "", "onScreenEvidence": [], "cue": "gamma", "cueOccurrence": 1,
                            "visual": "Hold.", "anchors": ["anchor"], "stateChange": "b stays b",
                            "invariant": "Stay.", "role": "recap", "leadInMs": 100, "holdAfterMs": 500,
                            "narration": None,
                        },
                    ],
                }],
            }
            plan_path = run / "plan.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            output = io.StringIO()
            errors = io.StringIO()
            base_url = f"http://127.0.0.1:{server.server_port}"
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                partial = generate(plan_path, env_file, ["S01-L01"], "voice-test", base_url)
            updated = json.loads(plan_path.read_text(encoding="utf-8"))
            assert updated["timing"]["mode"] == "estimated", updated["timing"]
            assert updated["scenes"][0]["lines"][0]["narration"] is not None
            assert updated["scenes"][0]["lines"][1]["narration"] is None
            assert len(partial) == 1
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                second = generate(plan_path, env_file, [], None, base_url)
            assert any("skipped" in item for item in second) and any("ms, cue" in item for item in second), second
            updated = json.loads(plan_path.read_text(encoding="utf-8"))
            assert updated["timing"]["mode"] == "locked"
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                forced = generate(plan_path, env_file, [], None, base_url, force=True)
            assert len(forced) == 2, forced
            assert payloads[-1].get("previous_request_ids") == ["req-test"], payloads[-1]
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                skipped = generate(plan_path, env_file, [], None, base_url)
            assert skipped and all("skipped" in item for item in skipped), skipped
            line = updated["scenes"][0]["lines"][0]
            assert updated["narration"]["voiceId"] == "voice-test"
            assert line["narration"]["cueMs"] == 2000, line["narration"]
            assert line["narration"]["measuredMs"] == 3400, line["narration"]
            assert line["narration"]["textSha256"] == sha256_text(text)
            assert line["narration"]["voiceConfigHash"] == voice_config_hash(updated["narration"])
            response, request_id = request_tts(
                base_url, "voice-test", "mp3_44100_128", {"text": text}, "test-secret-key"
            )
            assert request_id == "req-test"
            sample = generate_sample(
                plan_path, env_file, text, None, run / "sample.mp3", base_url
            )
            assert (run / "sample.mp3").is_file() and "sample:" in sample
            assert "test-secret-key" not in (output.getvalue() + errors.getvalue() + json.dumps(updated) + "".join(partial + second + forced + skipped))
    finally:
        server.shutdown()


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if not args.plan or not args.env_file:
        print("FAIL: plan and --env-file are required unless --self-test is used", file=sys.stderr)
        return 2
    try:
        if args.sample_text:
            print(generate_sample(
                Path(args.plan), Path(args.env_file), args.sample_text, args.voice_id,
                Path(args.sample_out), args.api_base,
            ))
            return 0
        summary = generate(
            Path(args.plan), Path(args.env_file), args.line, args.voice_id, args.api_base, args.force
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    except RuntimeError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    for item in summary:
        print(item)
    print(f"Processed {len(summary)} line(s). Run check_plan.py --stage lock after captions exist.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
