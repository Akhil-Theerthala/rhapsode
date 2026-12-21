#!/usr/bin/env python3
"""Lint explanatory Markdown for the two-mode house style.

Modes
  guide  : narrative scenes, checkpoint questions and ordinary prose.
           Sentence length, pronoun, punctuation and filler checks are advisory.
  strict : recovery scripts, worst-case moves, can-do lists and checkpoint answers.
           Descriptive sentences max 25 words. All checks are hard errors.
  step   : ordered list items and procedures. Sentences max 20 words.
           All checks are hard errors.

Usage
  python3 lint_style.py                 # checks ./source/*.md for errors
  python3 lint_style.py --pedantic      # also show advisory notices for guide prose
  python3 lint_style.py path/to/file.md [more files or globs]

Hard errors apply only to strict and step blocks: sentence length caps, vague
sentence-initial pronouns, punctuation and filler words. Guide voice is checked
as advisory notices for human judgement: sentence length, sentence-initial
pronouns, punctuation, filler words, lede length, long paragraphs and
question-fragment patterns.

Exit code is 1 when errors are found, 0 otherwise. Uses only the standard library.
"""
from __future__ import annotations

import argparse
import glob
import re
import sys
from pathlib import Path

STRICT_BLOCKS = {"script", "worst", "can-do"}
GUIDE_LIMIT = 25
STRICT_LIMIT = 25
STEP_LIMIT = 20
MAX_PARAGRAPH_SENTENCES = 6

VAGUE_START_RE = re.compile(r"^(This|That|It|These|Those|They)\b", re.I)
AI_WORDS = [
    "additionally", "crucial", "delve", "enhance", "foster", "landscape",
    "pivotal", "showcase", "testament", "underscore", "vibrant", "utilize",
    "utilise", "leverage", "scaffolding", "paradigm", "ratchet", "north star",
    "flywheel", "in order to", "it is important to note", "serves as",
    "stands as",
]
AI_RE = re.compile(r"\b(" + "|".join(re.escape(w) for w in AI_WORDS) + r")\b", re.I)
FRONT_MATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
ORDERED_RE = re.compile(r"^\d+\.\s+")
BULLET_RE = re.compile(r"^[-*]\s+")
FRONT_KEY_RE = re.compile(
    r"^(id|kind|num|part|title|question|source|minutes|nav_title|order):\s*"
)


def strip_inline(text: str) -> str:
    """Replace non-prose tokens with single placeholders the word counter can see."""
    s = re.sub(r"`[^`]+`", " CODE ", text)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)

    def url_repl(match: re.Match) -> str:
        return " URL "

    s = re.sub(r"https?://[^\s<>()]+", url_repl, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return s


def plain_prose(text: str) -> str:
    """Strip code, URLs and HTML tags but keep punctuation for punctuation checks."""
    s = re.sub(r"`[^`]+`", " ", text)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"https?://[^\s<>()]+", " ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return s


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", strip_inline(text))


def sentences(text: str) -> list[str]:
    clean = strip_inline(text).strip()
    if not clean:
        return []
    parts = re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"')\]])\s+", clean)
    return [p.strip() for p in parts if p.strip()]


def unquote_yaml_value(raw: str) -> str:
    value = raw.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def punctuation_issues(plain: str) -> list[tuple[str, str]]:
    issues: list[tuple[str, str]] = []
    if ";" in plain:
        issues.append(("semicolon", "Use a period or comma instead of a semicolon in prose."))
    if "\u2014" in plain or " \u2013 " in plain:
        issues.append(("dash", "Use a period or comma instead of an em or en dash in prose."))
    for m in re.finditer(r"\S*/\S*", plain):
        token = m.group(0).strip(".,:;!?()\"'")
        if not token or "/" not in token:
            continue
        issues.append(("slash", f"Replace the slash in '{token}' with 'and', 'or', or a period."))
    return issues


def lint_file(path: Path):
    errors: list[tuple[int, str, str]] = []
    warnings: list[tuple[int, str, str]] = []
    text = path.read_text(encoding="utf-8")

    def err(line: int, rule: str, msg: str) -> None:
        errors.append((line, rule, msg))

    def warn(line: int, rule: str, msg: str) -> None:
        warnings.append((line, rule, msg))

    lines = text.splitlines()
    start = 0
    fm = FRONT_MATTER_RE.match(text)
    if fm:
        for raw in fm.group(1).splitlines():
            m = re.match(r"^lede:\s*(.+)$", raw.strip())
            if m:
                lede = unquote_yaml_value(m.group(1))
                for sent in sentences(lede):
                    n = len(words(sent))
                    if n > GUIDE_LIMIT:
                        warn(1, "lede-length", f"{n} words (target {GUIDE_LIMIT}, guide voice): {sent[:105]}")
        start = text[: fm.end()].count("\n")

    in_code = False
    in_callout = False
    callout_kind: str | None = None
    checkpoint_part: str | None = None

    paragraph: list[str] = []
    paragraph_mode: str | None = None
    paragraph_line = 0

    def flush_paragraph() -> None:
        nonlocal paragraph, paragraph_mode
        if not paragraph:
            paragraph_mode = None
            return
        count = len(paragraph)
        if count > MAX_PARAGRAPH_SENTENCES and paragraph_mode == "guide":
            msg = f"{count} sentences in one paragraph (guideline: {MAX_PARAGRAPH_SENTENCES})."
            warn(paragraph_line, "paragraph-length-guide", msg)
        if paragraph_mode == "guide":
            for a, b in zip(paragraph, paragraph[1:]):
                if a.rstrip().endswith("?") and re.match(r"^(Because|Only|It|That|This)\b", b, re.I):
                    if len(words(b)) < 10:
                        warn(
                            paragraph_line,
                            "question-fragment",
                            f"Question is followed by a short fragment: {a[:50]} || {b[:55]}",
                        )
        paragraph = []
        paragraph_mode = None

    def add_sentence(line_no: int, mode: str, sent: str) -> None:
        clean_sent = sent.strip()
        if not clean_sent:
            return
        n = len(words(clean_sent))
        limit = STEP_LIMIT if mode == "step" else GUIDE_LIMIT
        if n > limit:
            if mode in ("strict", "step"):
                err(line_no, f"sentence-length-{mode}", f"{n} words (max {limit}, {mode}): {clean_sent[:115]}")
            else:
                warn(line_no, "sentence-length-guide", f"{n} words (target {limit}, guide voice): {clean_sent[:105]}")
        if VAGUE_START_RE.match(clean_sent):
            if mode == "strict":
                err(line_no, "vague-subject-strict", f"Start with the noun, not '{clean_sent.split()[0]}': {clean_sent[:100]}")
            else:
                warn(line_no, "vague-subject-guide", f"Check the referent of '{clean_sent.split()[0]}': {clean_sent[:95]}")
        paragraph.append(clean_sent)

    for i in range(start, len(lines)):
        raw = lines[i]
        s = raw.strip()
        line_no = i + 1

        if s.startswith("```"):
            flush_paragraph()
            in_code = not in_code
            continue
        if in_code:
            continue

        if s.startswith(":::"):
            flush_paragraph()
            if not in_callout:
                m = re.match(r"^:::\s*([a-zA-Z-]+)", s)
                callout_kind = m.group(1).lower() if m else None
                in_callout = True
                checkpoint_part = None
            else:
                in_callout = False
                callout_kind = None
                checkpoint_part = None
            continue

        if s.startswith("---"):
            flush_paragraph()
            checkpoint_part = None
            continue

        if (
            not s
            or s.startswith(("#", "|", "[["))
            or FRONT_KEY_RE.match(s)
        ):
            flush_paragraph()
            continue

        if in_callout and callout_kind == "checkpoint":
            if s.startswith("Q:"):
                checkpoint_part = "q"
            elif s.startswith("A:"):
                checkpoint_part = "a"
            elif checkpoint_part is None:
                checkpoint_part = "a"

        is_ordered = bool(ORDERED_RE.match(s))
        if is_ordered:
            mode = "step"
        elif in_callout and callout_kind in STRICT_BLOCKS:
            mode = "strict"
        elif in_callout and callout_kind == "checkpoint" and checkpoint_part == "a":
            mode = "strict"
        else:
            mode = "guide"

        hard_mode = mode in ("strict", "step")

        def emit(rule: str, msg: str, hard=hard_mode) -> None:
            if hard:
                err(line_no, rule, msg)
            else:
                warn(line_no, rule, msg)

        if paragraph and paragraph_mode != mode:
            flush_paragraph()
        if not paragraph:
            paragraph_line = line_no
            paragraph_mode = mode

        line = ORDERED_RE.sub("", s)
        line = BULLET_RE.sub("", line)
        line = re.sub(r"^[QA]:\s*", "", line)
        plain = plain_prose(line)
        for rule, msg in punctuation_issues(plain):
            emit(rule, msg)
        for hit in AI_RE.finditer(plain):
            emit("filler-word", f"Replace '{hit.group(0)}' with a plain verb or noun.")

        for sent in sentences(line):
            add_sentence(line_no, mode, sent)

        # Each bullet or numbered item is its own paragraph.
        if BULLET_RE.match(s) or is_ordered:
            flush_paragraph()

    flush_paragraph()
    return errors, warnings


def collect_paths(args: list[str]) -> list[Path]:
    if not args:
        return sorted(Path("source").glob("*.md"))
    out: list[Path] = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            out.extend(sorted(p.glob("*.md")))
        elif any(ch in a for ch in "*?["):
            out.extend(Path(x) for x in sorted(glob.glob(a)))
        else:
            out.append(p)
    return [p for p in out if p.exists()]


def main() -> int:
    ap = argparse.ArgumentParser(description="Two-mode style linter for Markdown guides.")
    ap.add_argument("paths", nargs="*", help="Markdown files, directories, or globs (default: source/*.md)")
    ap.add_argument("--pedantic", action="store_true", help="show advisory notices for guide prose")
    args = ap.parse_args()

    paths = collect_paths(args.paths)
    if not paths:
        print("No Markdown files found.", file=sys.stderr)
        return 2

    total_errors = 0
    total_warnings = 0
    for path in paths:
        errors, warnings = lint_file(path)
        total_errors += len(errors)
        total_warnings += len(warnings)
        show_warnings = warnings if args.pedantic else []
        if errors or show_warnings:
            print(f"\n{path}")
            for line, rule, msg in sorted(errors):
                print(f"  line {line:>3}  ERROR  {rule}: {msg}")
            for line, rule, msg in sorted(show_warnings):
                print(f"  line {line:>3}  note   {rule}: {msg}")

    if args.pedantic:
        print(f"\n{len(paths)} file(s): {total_errors} error(s), {total_warnings} advisory notice(s).")
    else:
        print(f"\n{len(paths)} file(s): {total_errors} error(s).")
    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
