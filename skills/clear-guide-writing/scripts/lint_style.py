#!/usr/bin/env python3
"""Deterministic three-register style linter for HTML, Markdown, and spoken prose.

Registers
  spec   : definitions, invariants, preconditions, rules, and checkpoint answers.
           ASD-STE100 STE-lite: max 25 words/sentence, max 6 sentences/paragraph,
           no semicolons/em dashes/prose slashes, no bare vague subjects. Hard errors.
  step   : ordered procedural instructions. Max 20 words/sentence. Hard errors.
  guide  : ISO 24495-1 plain-language narrative, framing, and checkpoint questions.
           Tier-1 slop is a hard error; length, punctuation, and Tier-2 checks are advisory.
  spoken : presenter-voice video scripts and TTS lines. Em dashes, contractions, and
           conversational starts are allowed; semicolons, ALL slashes, raw SSML,
           display [audio tags], Tier-1 slop, and stiff essay transitions are hard errors.

Usage
  python3 lint_style.py lesson.html --pedantic
  python3 lint_style.py path/to/dir --register auto --format json
  python3 lint_style.py script-prose.md --register spoken
  python3 lint_style.py --register spec - < definitions.txt
  python3 lint_style.py --self-test

Exit codes: 0 = zero hard errors, 1 = hard errors found, 2 = invalid usage / no inputs.
Uses only the Python 3.9+ standard library.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import glob
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import tempfile

# ---------------------------------------------------------------------------
# Public constants (imported by check_suite.py and peer parity checks)
# ---------------------------------------------------------------------------

REGISTERS = {"spec", "step", "guide", "spoken"}
REGISTER_ALIASES = {
    "strict": "spec",
    "procedure": "step",
    "narrative": "guide",
    "explainer": "guide",
    "script": "spec",
    "worst": "spec",
    "can-do": "spec",
}

SPEC_LIMIT = 25
STEP_LIMIT = 20
GUIDE_LIMIT = 25
SPOKEN_WARN_LIMIT = 30
MAX_PARAGRAPH_SENTENCES = 6

# Tier 1: pure editorial AI-slop / deadweight with zero technical collisions.
# NOTE: verb util[sz](e|es|ed|ing) intentionally exempts noun "utilization"
# (e.g. CPU utilization, cache utilization).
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
    r"\bit is important to note(?:\s+that)?\b",
    r"\bit is worth noting(?:\s+that)?\b",
    r"\bit should be noted(?:\s+that)?\b",
    r"\bneedless to say\b",
    r"\bat the end of the day\b",
    r"\bin today['’]s (?:fast-paced|modern|digital) (?:world|era|landscape)\b",
    r"\bembark on a journey\b",
    r"\b(?:serves|stands) as a (?:testament|reminder|beacon)\b",
)

# Tier 1-Spoken: formal written transitions that break spoken presenter cadence.
# Hard error in `spoken`, advisory (--pedantic) in written registers.
TIER1_SPOKEN_PATTERNS: tuple[str, ...] = (
    r"\bfurthermore\b",
    r"\bmoreover\b",
    r"\badditionally\b",
    r"\bin conclusion\b",
    r"\bto summarize\b",
)

# Tier 2: Kobak et al. (2025) excess style words & plain-language advisories
# that have legitimate CS/ML/math/engineering meanings. Always advisory only.
TIER2_ADVISORY_PATTERNS: tuple[str, ...] = (
    r"\bunderscor(?:e|es|ed|ing)\b",
    r"\blandscape\b",
    r"\bscaffolding\b",
    r"\bparadigm\b",
    r"\bratchet\b",
    r"\bflywheel\b",
    r"\benhanc(?:e|es|ed|ing)\b",
    r"\bleverag(?:e|es|ed|ing)\b",
    r"\bpivotal\b",
    r"\bcrucial\b",
    r"\bfoster(?:s|ed|ing)?\b",
    r"\bshowcas(?:e|es|ed|ing)\b",
    r"\bintricate\b",
    r"\bcomprehensive\b",
    r"\bmeticulous(?:ly)?\b",
    r"\brealm\b",
    r"\bnuanced\b",
    r"\bnotably\b",
    r"\bin order to\b",
    r"\bnorth star\b",
    r"\bserves as\b",
    r"\bstands as\b",
)

TIER1_SLOP_RE = re.compile("|".join(TIER1_SLOP_PATTERNS), re.I)
TIER1_SPOKEN_RE = re.compile("|".join(TIER1_SPOKEN_PATTERNS), re.I)
TIER2_ADVISORY_RE = re.compile("|".join(TIER2_ADVISORY_PATTERNS), re.I)

# Bare vague sentence-initial pronouns:
# Flags "It ...", "They ...", and bare demonstratives ("This is...", "That fails..."),
# while allowing explicit Williams determiner phrases ("This matrix...", "These weights...").
BARE_PRONOUN_RE = re.compile(r"^(?:It|They)\b", re.I)
BARE_DEMONSTRATIVE_RE = re.compile(
    r"^(?:This|That|These|Those)(?:\s+(?:"
    r"is|are|was|were|be|been|has|have|had|"
    r"can|could|will|would|shall|should|may|might|must|do|does|did|"
    r"means|makes|shows|causes|gives|lets|allows|prevents|breaks|fails|"
    r"runs|works|returns|happens|occurs|creates|produces|ensures|forces|"
    r"keeps|holds|requires|triggers|guarantees|implies|yields|"
    r"also|only|never|always|still|just|often|usually|quickly|easily"
    r")\b|[,:;—])",
    re.I,
)

# Spoken TTS / caption hazards (mirroring mimesis check_plan.py)
TTS_TAG_RE = re.compile(r"\[[^\[\]]*\]")
DISPLAY_AUDIO_TAG_RE = re.compile(r"(?:^|(?<=\s))\[[A-Za-z][A-Za-z\s-]{1,30}\]")
SSML_BREAK_RE = re.compile(r"<break\b[^>]*>", re.IGNORECASE)

# Slash allowlist for written registers (`spec`, `step`, `guide`). Disabled in `spoken`.
ALLOWED_SLASH_LITERALS = {
    "i/o", "tcp/ip", "udp/ip", "http/1.0", "http/1.1", "http/2", "http/3",
    "ci/cd", "a/b", "r/w", "o/s", "os/2", "24/7", "0/1", "pl/sql",
}
ALLOWED_SLASH_RATIO_RE = re.compile(r"^\d+/\d+$")
ALLOWED_SLASH_UNIT_RE = re.compile(
    r"^(?:[kMGTP]?i?[Bb]|bits?|bytes?|tokens?|ops?|req|frames?|px|"
    r"m|km|cm|mm|kg|g|mol|J|W|Hz)/"
    r"(?:s|ms|us|ns|min|h|hr|token|step|epoch|sec|m\^?2|m\^?3)$"
)

# Markdown syntax helpers
FRONT_MATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
ORDERED_RE = re.compile(r"^\d+\.\s+")
BULLET_RE = re.compile(r"^[-*]\s+")
FRONT_KEY_RE = re.compile(
    r"^(id|kind|num|part|title|question|source|minutes|nav_title|order):\s*"
)
DISPLAY_MATH_DOLLAR_RE = re.compile(r"(?<!\\)\$\$(?:[^$]|\\\$)+?\$\$", re.S)
INLINE_MATH_DOLLAR_RE = re.compile(
    r"(?<!\\)\$(?!\s)(?!\d+(?:[.,]\d+)?\s)(?:[^$\n]|\\\$)+?(?<!\s)\$"
)
LATEX_PAREN_MATH_RE = re.compile(r"\\\(.*?\\\)", re.S)
LATEX_BRACKET_MATH_RE = re.compile(r"\\\[.*?\\\]", re.S)

# Abbreviation & numeric protection for sentence splitting
_DOT_SENTINEL = "\uE000"
_ABBREV_RE = re.compile(
    r"\b(?:e\.g|i\.e|vs|etc|Figs?|Eqs?|Sec|Ch|Ref|Dr|Prof|Mr|Mrs|Ms|et\s+al|cf|No|Vol|pp?)\.",
    re.I,
)
_INITIAL_RE = re.compile(r"\b([A-Z])\.(?=\s+[A-Z])")
_DECIMAL_RE = re.compile(r"(\d)\.(\d)")
_ELLIPSIS_RE = re.compile(r"\.\.\.")
_SENT_SPLIT_RE = re.compile(r"(?<=[.!?])(?:[\"'”’\)\]]+)?\s+")


@dataclass(frozen=True)
class LintIssue:
    line: int
    register: str
    severity: str  # "error" | "advisory"
    rule: str
    message: str
    snippet: str = ""

    def to_dict(self) -> dict[str, object]:
        out: dict[str, object] = {
            "line": self.line,
            "register": self.register,
            "severity": self.severity,
            "rule": self.rule,
            "message": self.message,
        }
        if self.snippet:
            out["snippet"] = self.snippet
        return out


# ---------------------------------------------------------------------------
# Normalization, masking, tokenization, and sentence splitting
# ---------------------------------------------------------------------------


def canonical_register(raw: str | None, fallback: str = "guide") -> str:
    if not raw:
        return fallback
    key = raw.strip().lower()
    if key in REGISTERS:
        return key
    if key in REGISTER_ALIASES:
        return REGISTER_ALIASES[key]
    return fallback


def _mask_non_prose(text: str, *, for_word_count: bool) -> str:
    """Replace code, LaTeX math, and URLs with placeholders or spaces."""
    code_tok = " CODE " if for_word_count else " "
    math_tok = " MATH " if for_word_count else " "
    url_tok = " URL " if for_word_count else " "

    s = re.sub(r"`[^`]+`", code_tok, text)
    s = DISPLAY_MATH_DOLLAR_RE.sub(math_tok, s)
    s = LATEX_BRACKET_MATH_RE.sub(math_tok, s)
    s = LATEX_PAREN_MATH_RE.sub(math_tok, s)
    s = INLINE_MATH_DOLLAR_RE.sub(math_tok, s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"https?://[^\s<>()]+", url_tok, s)
    if for_word_count:
        s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
        s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-]*", _mask_non_prose(text, for_word_count=True))


def sentences(text: str) -> list[str]:
    """Abbreviation- and decimal-safe sentence splitter."""
    clean = _mask_non_prose(text, for_word_count=True)
    if not clean:
        return []
    protected = _ELLIPSIS_RE.sub(_DOT_SENTINEL * 3, clean)
    protected = _DECIMAL_RE.sub(rf"\1{_DOT_SENTINEL}\2", protected)
    protected = _ABBREV_RE.sub(lambda m: m.group(0).replace(".", _DOT_SENTINEL), protected)
    protected = _INITIAL_RE.sub(rf"\1{_DOT_SENTINEL}", protected)
    parts = _SENT_SPLIT_RE.split(protected)
    return [p.replace(_DOT_SENTINEL, ".").strip() for p in parts if p.strip()]


def _strip_spoken_tags(text: str) -> str:
    cleaned = SSML_BREAK_RE.sub(" ", text)
    cleaned = TTS_TAG_RE.sub(" ", cleaned)
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _is_allowed_written_slash(token: str) -> bool:
    if token.lower() in ALLOWED_SLASH_LITERALS:
        return True
    if ALLOWED_SLASH_RATIO_RE.match(token):
        return True
    if ALLOWED_SLASH_UNIT_RE.match(token):
        return True
    return False


def _is_vague_start(sent: str) -> bool:
    return bool(BARE_PRONOUN_RE.match(sent) or BARE_DEMONSTRATIVE_RE.match(sent))


def unquote_yaml_value(raw: str) -> str:
    value = raw.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


# ---------------------------------------------------------------------------
# Core paragraph / block linting engine
# ---------------------------------------------------------------------------


def _lint_paragraph(
    text: str,
    register: str,
    line_no: int,
    *,
    is_tts: bool = False,
    model_id: str | None = None,
    check_paragraph_len: bool = True,
) -> tuple[list[LintIssue], list[LintIssue]]:
    reg = canonical_register(register, "guide")
    errors: list[LintIssue] = []
    advisories: list[LintIssue] = []

    def emit(severity: str, rule: str, msg: str, snippet: str = "") -> None:
        issue = LintIssue(
            line=line_no,
            register=reg,
            severity=severity,
            rule=rule,
            message=msg,
            snippet=snippet[:110],
        )
        if severity == "error":
            errors.append(issue)
        else:
            advisories.append(issue)

    raw_stripped = text.strip()
    if not raw_stripped:
        return errors, advisories

    # 1. Spoken-only TTS / SSML / display-tag checks (run before HTML tag stripping)
    if reg == "spoken":
        raw_unquoted = re.sub(r"`([^`]*)`", r"\1", raw_stripped)
        lower = raw_unquoted.lower()
        if "<speak" in lower:
            emit("error", "tts-ssml-speak", "Raw <speak> SSML is not allowed.")
        if "<break" in lower:
            if not is_tts:
                emit("error", "tts-ssml-break", "Raw <break> SSML is not allowed in display text.")
            elif isinstance(model_id, str) and (
                model_id.startswith("eleven_v4") or model_id.startswith("eleven_v3")
            ):
                emit(
                    "error",
                    "tts-ssml-break",
                    f"<break> SSML is unsupported on {model_id}; use [pause] or punctuation.",
                )
        if not is_tts and DISPLAY_AUDIO_TAG_RE.search(raw_unquoted):
            emit(
                "error",
                "display-audio-tag",
                "Bracketed [audio tags] belong in ttsText, not display text.",
            )
        body_for_checks = _strip_spoken_tags(raw_unquoted) if is_tts else raw_unquoted
        plain = _mask_non_prose(body_for_checks, for_word_count=False)
        sent_source = body_for_checks
    else:
        plain = _mask_non_prose(raw_stripped, for_word_count=False)
        sent_source = raw_stripped

    # 2. Punctuation checks
    if ";" in plain:
        sev = "error" if reg in ("spec", "step", "spoken") else "advisory"
        msg = (
            "Replace the semicolon with a period, comma, or em dash."
            if reg == "spoken"
            else "Use a period or comma instead of a semicolon in prose."
        )
        emit(sev, "semicolon", msg)

    if reg != "spoken" and ("\u2014" in plain or " \u2013 " in plain):
        sev = "error" if reg in ("spec", "step") else "advisory"
        emit(sev, "dash", "Use a period or comma instead of an em or spaced en dash in prose.")

    for match in re.finditer(r"\S+/\S+", plain):
        token = match.group(0).strip(".,:;!?()\"'“”‘’[]")
        if not token or "/" not in token:
            continue
        if reg == "spoken":
            emit("error", "slash", f"Replace slash token '{token}' with spoken words.")
        elif not _is_allowed_written_slash(token):
            sev = "error" if reg in ("spec", "step") else "advisory"
            emit(sev, "slash", f"Replace the slash in '{token}' with 'and', 'or', or a period.")

    # 3. Curated two-tier lexical checks
    for hit in TIER1_SLOP_RE.finditer(plain):
        emit(
            "error",
            "tier1-slop",
            f"Replace editorial slop '{hit.group(0)}' with plain language.",
        )

    for hit in TIER1_SPOKEN_RE.finditer(plain):
        sev = "error" if reg == "spoken" else "advisory"
        emit(
            sev,
            "tier1-spoken-transition" if reg == "spoken" else "tier2-advisory",
            f"Replace formal transition '{hit.group(0)}' with direct phrasing.",
        )

    for hit in TIER2_ADVISORY_RE.finditer(plain):
        emit(
            "advisory",
            "tier2-advisory",
            f"Check context for excess style word '{hit.group(0)}'; prefer a plain term unless technical.",
        )

    # 4. Sentence-level checks
    sents = sentences(sent_source)
    for sent in sents:
        n = len(words(sent))
        if reg == "step" and n > STEP_LIMIT:
            emit("error", "sentence-length-step", f"{n} words (max {STEP_LIMIT}, step).", sent)
        elif reg == "spec" and n > SPEC_LIMIT:
            emit("error", "sentence-length-spec", f"{n} words (max {SPEC_LIMIT}, spec).", sent)
        elif reg == "guide" and n > GUIDE_LIMIT:
            emit("advisory", "sentence-length-guide", f"{n} words (target {GUIDE_LIMIT}, guide).", sent)
        elif reg == "spoken" and not is_tts and n > SPOKEN_WARN_LIMIT:
            emit(
                "advisory",
                "sentence-length-spoken",
                f"{n} words (soft target <= {SPOKEN_WARN_LIMIT}, spoken).",
                sent,
            )

        if reg in ("spec", "guide") and _is_vague_start(sent):
            first = sent.split()[0]
            if reg == "spec":
                emit("error", "vague-subject-spec", f"Name the subject instead of bare '{first}'.", sent)
            else:
                emit("advisory", "vague-subject-guide", f"Check the referent of bare '{first}'.", sent)

    # 5. Paragraph-level checks
    if check_paragraph_len and reg in ("spec", "guide") and len(sents) > MAX_PARAGRAPH_SENTENCES:
        sev = "error" if reg == "spec" else "advisory"
        emit(
            sev,
            f"paragraph-length-{reg}",
            f"{len(sents)} sentences in one paragraph (max {MAX_PARAGRAPH_SENTENCES}, {reg}).",
        )

    if reg in ("spec", "guide"):
        for a, b in zip(sents, sents[1:]):
            if a.rstrip().endswith("?") and re.match(r"^(Because|Only|It|That|This)\b", b, re.I):
                if len(words(b)) < 10:
                    sev = "error" if reg == "spec" else "advisory"
                    emit(
                        sev,
                        "question-fragment",
                        f"Question followed by short fragment: {a[:50]} || {b[:50]}",
                    )

    return errors, advisories


# ---------------------------------------------------------------------------
# Public API: plain text, Markdown, HTML, file, and Mimesis adapter
# ---------------------------------------------------------------------------


def lint_text(
    text: str,
    register: str = "guide",
    *,
    is_tts: bool = False,
    model_id: str | None = None,
    line_offset: int = 1,
) -> tuple[list[LintIssue], list[LintIssue]]:
    """Lint plain prose or a single spoken line under an explicit register."""
    reg = canonical_register(register, "guide")
    errors: list[LintIssue] = []
    advisories: list[LintIssue] = []
    if reg == "spoken":
        e, a = _lint_paragraph(
            text,
            "spoken",
            line_offset,
            is_tts=is_tts,
            model_id=model_id,
            check_paragraph_len=False,
        )
        return e, a

    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n"))
    cursor_line = line_offset
    for block in blocks:
        stripped = block.strip()
        if stripped:
            e, a = _lint_paragraph(stripped, reg, cursor_line)
            errors.extend(e)
            advisories.extend(a)
        cursor_line += block.count("\n") + 2
    return errors, advisories


def check_spoken_prose(
    text: str,
    where: str,
    *,
    is_tts: bool = False,
    model_id: str | None = None,
) -> tuple[list[str], list[str]]:
    """Drop-in adapter matching mimesis/scripts/check_plan.py::spoken_prose_errors."""
    errs, advs = lint_text(text, register="spoken", is_tts=is_tts, model_id=model_id, line_offset=1)
    err_strs = [f"{where}: {item.message}" for item in errs]
    warn_strs = [
        f"{where}: {item.message}" + (f" {item.snippet}" if item.snippet else "")
        for item in advs
    ]
    return err_strs, warn_strs


def lint_markdown(
    text: str,
    default_register: str = "guide",
    *,
    force_register: bool = False,
) -> tuple[list[LintIssue], list[LintIssue]]:
    """Lint a Markdown document with canonical :::spec|step|guide|spoken and legacy fences."""
    default_reg = canonical_register(default_register, "guide")
    errors: list[LintIssue] = []
    advisories: list[LintIssue] = []

    text = text.replace("\r\n", "\n")
    lines = text.splitlines()
    start = 0
    fm = FRONT_MATTER_RE.match(text)
    if fm:
        for raw in fm.group(1).splitlines():
            m = re.match(r"^lede:\s*(.+)$", raw.strip())
            if m:
                lede = unquote_yaml_value(m.group(1))
                e, a = _lint_paragraph(lede, "guide", 1, check_paragraph_len=False)
                errors.extend(e)
                for item in a:
                    rule = "lede-length" if item.rule == "sentence-length-guide" else item.rule
                    advisories.append(
                        LintIssue(
                            line=1,
                            register="guide",
                            severity="advisory",
                            rule=rule,
                            message=item.message,
                            snippet=item.snippet,
                        )
                    )
        start = text[: fm.end()].count("\n")

    in_code = False
    in_callout = False
    callout_kind: str | None = None
    checkpoint_part: str | None = None

    para_lines: list[str] = []
    para_reg: str | None = None
    para_line = 0

    def flush() -> None:
        nonlocal para_lines, para_reg
        if not para_lines or para_reg is None:
            para_lines = []
            para_reg = None
            return
        joined = " ".join(para_lines)
        e, a = _lint_paragraph(
            joined,
            para_reg,
            para_line,
            check_paragraph_len=(para_reg != "spoken"),
        )
        errors.extend(e)
        advisories.extend(a)
        para_lines = []
        para_reg = None

    for idx in range(start, len(lines)):
        raw = lines[idx]
        s = raw.strip()
        line_no = idx + 1

        if s.startswith("```") or s.startswith("~~~"):
            flush()
            in_code = not in_code
            continue
        if in_code:
            continue

        if s.startswith(":::"):
            flush()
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
            flush()
            checkpoint_part = None
            continue

        if not s or s.startswith(("#", "|", "[[")) or FRONT_KEY_RE.match(s):
            flush()
            continue

        if in_callout and callout_kind == "checkpoint":
            if s.startswith("Q:"):
                checkpoint_part = "q"
            elif s.startswith("A:"):
                checkpoint_part = "a"
            elif checkpoint_part is None:
                checkpoint_part = "a"

        is_ordered = bool(ORDERED_RE.match(s))
        is_bullet = bool(BULLET_RE.match(s))

        if force_register:
            reg = default_reg
        elif in_callout:
            if callout_kind == "checkpoint":
                reg = "spec" if checkpoint_part == "a" else "guide"
            else:
                reg = canonical_register(callout_kind, default_reg)
            if is_ordered and reg in ("spec", "step"):
                reg = "step"
        else:
            reg = default_reg
            if is_ordered and reg in ("spec", "step"):
                reg = "step"

        if para_lines and (para_reg != reg or is_ordered or is_bullet):
            flush()
        if not para_lines:
            para_line = line_no
            para_reg = reg

        cleaned = ORDERED_RE.sub("", s)
        cleaned = BULLET_RE.sub("", cleaned)
        cleaned = re.sub(r"^[QA]:\s*", "", cleaned)
        para_lines.append(cleaned)

        if is_ordered or is_bullet or reg == "spoken":
            flush()

    flush()
    return errors, advisories


_HTML_SKIP_TAGS = {
    "script", "style", "template", "noscript", "svg", "canvas", "pre", "head", "title",
}
_HTML_INLINE_CODE_TAGS = {"code", "kbd", "samp", "var"}
_HTML_INLINE_MATH_TAGS = {"math"}
_HTML_NON_PROSE_UI_TAGS = {
    "h1", "h2", "h3", "h4", "h5", "h6",
    "button", "label", "option", "input", "select", "textarea", "td", "th",
}
_HTML_BLOCK_TAGS = {
    "p", "li", "div", "section", "article", "aside", "blockquote", "figcaption",
    "dd", "dt", "details", "summary", "header", "footer", "main", "nav",
    "h1", "h2", "h3", "h4", "h5", "h6", "hr", "tr", "td", "th", "ol", "ul",
}
_HTML_VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
    "param", "source", "track", "wbr",
}


class _RegisterHTMLParser(HTMLParser):
    """Extract prose blocks with register inheritance from HTML data-register attributes."""

    def __init__(self, default_register: str = "guide", *, force_register: bool = False) -> None:
        super().__init__(convert_charrefs=True)
        self.default_register = canonical_register(default_register, "guide")
        self.force_register = force_register
        self.blocks: list[tuple[int, str, str]] = []  # (line, register, text)

        # Stack entries: (tag, register, skip_kind, in_ordered_step)
        # skip_kind: None | "skip" | "code" | "math" | "ui"
        self._stack: list[tuple[str, str, str | None, bool]] = []
        self._buf: list[str] = []
        self._buf_line = 1
        self._buf_reg = self.default_register

    def _current_reg(self) -> str:
        return self._stack[-1][1] if self._stack else self.default_register

    def _active_skip(self) -> str | None:
        for _, _, skip_kind, _ in reversed(self._stack):
            if skip_kind is not None:
                return skip_kind
        return None

    def _in_ordered_step(self) -> bool:
        for _, _, _, is_ol_step in reversed(self._stack):
            if is_ol_step:
                return True
        return False

    def _flush(self) -> None:
        if not self._buf:
            return
        text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        if text:
            self.blocks.append((self._buf_line, self._buf_reg, text))
        self._buf = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        classes = set(attr_map.get("class", "").split())
        explicit_reg = attr_map.get("data-register", "").strip()
        lint_flag = attr_map.get("data-lint", "").strip().lower()

        if tag in _HTML_BLOCK_TAGS:
            self._flush()

        parent_reg = self._current_reg()
        if self.force_register:
            reg = self.default_register
        elif explicit_reg:
            reg = canonical_register(explicit_reg, parent_reg)
        else:
            reg = parent_reg

        # Determine skip mode
        skip_kind: str | None = None
        if tag in _HTML_SKIP_TAGS or lint_flag == "ignore":
            skip_kind = "skip"
        elif tag in _HTML_INLINE_CODE_TAGS:
            skip_kind = "code"
            if self._active_skip() is None:
                self._append_token(" CODE ")
        elif tag in _HTML_INLINE_MATH_TAGS or ("katex" in classes) or ("MathJax" in classes):
            skip_kind = "math"
            if self._active_skip() is None:
                self._append_token(" MATH ")
        elif tag in _HTML_NON_PROSE_UI_TAGS and not explicit_reg:
            skip_kind = "ui"

        is_ol_step = (tag == "ol" and reg in ("spec", "step"))
        if tag == "li" and not explicit_reg and self._in_ordered_step() and not self.force_register:
            reg = "step"

        if tag not in _HTML_VOID_TAGS:
            self._stack.append((tag, reg, skip_kind, is_ol_step))

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in _HTML_BLOCK_TAGS:
            self._flush()
        # Unwind stack to the most recent matching tag
        for idx in range(len(self._stack) - 1, -1, -1):
            if self._stack[idx][0] == tag:
                del self._stack[idx:]
                break

    def _append_token(self, chunk: str) -> None:
        if not self._buf and chunk.strip():
            self._buf_line = self.getpos()[0]
            self._buf_reg = self._current_reg()
        self._buf.append(chunk)

    def handle_data(self, data: str) -> None:
        if self._active_skip() is not None:
            return
        if not data:
            return
        self._append_token(data)

    def close(self) -> None:
        self._flush()
        super().close()


def lint_html(
    html: str,
    default_register: str = "guide",
    *,
    force_register: bool = False,
) -> tuple[list[LintIssue], list[LintIssue]]:
    """Lint an HTML document by extracting data-register blocks."""
    parser = _RegisterHTMLParser(default_register=default_register, force_register=force_register)
    parser.feed(html)
    parser.close()

    errors: list[LintIssue] = []
    advisories: list[LintIssue] = []
    for line_no, reg, block_text in parser.blocks:
        e, a = _lint_paragraph(
            block_text,
            reg,
            line_no,
            check_paragraph_len=(reg != "spoken"),
        )
        errors.extend(e)
        advisories.extend(a)
    return errors, advisories


def lint_file(path: Path, register: str = "auto") -> tuple[list[LintIssue], list[LintIssue]]:
    """Dispatch HTML vs Markdown/text files using auto or explicit register."""
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    if register == "auto":
        default_reg = "guide"
        force_reg = False
    else:
        default_reg = canonical_register(register, "guide")
        force_reg = False

    if suffix in (".html", ".htm"):
        return lint_html(text, default_register=default_reg, force_register=force_reg)
    return lint_markdown(text, default_register=default_reg, force_register=force_reg)


# ---------------------------------------------------------------------------
# CLI & built-in self-test
# ---------------------------------------------------------------------------


def collect_paths(args: list[str]) -> list[Path]:
    if not args:
        return sorted(Path("source").glob("*.md"))
    out: list[Path] = []
    for raw in args:
        p = Path(raw)
        if p.is_dir():
            files = list(p.glob("*.md")) + list(p.glob("*.html")) + list(p.glob("*.htm"))
            out.extend(sorted(files))
        elif any(ch in raw for ch in "*?["):
            out.extend(Path(x) for x in sorted(glob.glob(raw)))
        else:
            out.append(p)
    return [p for p in out if p.exists() and p.is_file()]


def _run_self_test() -> int:
    """Verify all 3 registers, HTML/Markdown extraction, zero-FP terms, and JSON output."""
    # 1. Zero-FP technical vocabulary across spec & guide
    tech_spec = (
        "Monitor CPU utilization and cache utilization before resizing the pool. "
        "This loss landscape contains saddle points. "
        "Prefix private attributes with a leading underscore in Python. "
        "Remove any high-leverage point that distorts the regression slope.\n\n"
        "Compute the pivotal quantity from the sample mean. "
        "Apply instructional scaffolding and a functional paradigm for clarity. "
        "The Signal Double Ratchet rotates keys after every message. "
        "Contrast enhancement improves edge visibility across I/O channels at 10 GB/s over HTTP/2.\n"
    )
    e, a = lint_text(tech_spec, register="spec")
    assert not e, f"Unexpected hard errors on technical prose: {e}"
    assert any(item.rule == "tier2-advisory" for item in a), "Expected Tier-2 advisories on excess words"

    # 2. Tier-1 slop hard errors everywhere (incl. verb utilize, NOT noun utilization)
    slop_samples = [
        ("We delve into gradient descent.", "guide"),
        ("This architecture utilizes sparse matrices.", "spec"),
        ("It is important to note that caches expire.", "spoken"),
        ("The rich tapestry of neural layers.", "guide"),
        ("That result serves as a testament to scale.", "spec"),
    ]
    for sample, reg in slop_samples:
        e, _ = lint_text(sample, register=reg)
        assert any(i.rule == "tier1-slop" for i in e), f"Expected tier1-slop for {sample!r} ({reg}), got {e}"

    # 3. SPEC vs STEP word limits, bare pronoun vs determiner, punctuation, math masking
    good_spec = (
        "The softmax function maps $z \\in \\mathbb{R}^K$ to probabilities summing to 1. "
        "This shifted vector prevents overflow for $O(n/k)$ costs like $5 and $10. "
        "See Fig. 2, e.g. Eq. 3, for the 13/15 test split."
    )
    e, _ = lint_text(good_spec, register="spec")
    assert not e, f"Unexpected error on valid spec with math/abbrevs/determiner: {e}"

    bad_spec = (
        "This fails silently when inputs exceed limits; check logs—and retry input/output paths."
    )
    e, _ = lint_text(bad_spec, register="spec")
    rules = {i.rule for i in e}
    assert {"vague-subject-spec", "semicolon", "dash", "slash"} <= rules, f"Missing spec rules: {rules}"

    long_step = " ".join(["word"] * 21) + "."
    e, _ = lint_text(long_step, register="step")
    assert any(i.rule == "sentence-length-step" for i in e), "Expected >20w step hard error"

    seven_sent_spec = " ".join(f"Step {k} finishes cleanly." for k in range(1, 8))
    e, _ = lint_text(seven_sent_spec, register="spec")
    assert any(i.rule == "paragraph-length-spec" for i in e), "Expected >6 sentence spec hard error"

    # 4. SPOKEN register rules & Mimesis check_spoken_prose adapter
    good_spoken = (
        "Here's the catch—divide infinity by infinity, and your training run turns into NaN. "
        "Why? Because half the row vanished."
    )
    e_s, w_s = check_spoken_prose(good_spoken, "S01-L01", is_tts=False)
    assert not e_s and not w_s, f"Unexpected spoken issues: {e_s}, {w_s}"

    bad_spoken = "Furthermore, check TCP/IP; [whispers] <break time='1s'/> raw tags."
    e_s, _ = check_spoken_prose(bad_spoken, "S01-L02", is_tts=False)
    assert len(e_s) >= 5, f"Expected spoken errors (transition, slash, semicolon, tag, break), got {e_s}"

    e_tts, _ = check_spoken_prose("[warmly] Pause here.", "S01-L03", is_tts=True, model_id="eleven_v4")
    assert not e_tts, f"Audio tags in ttsText should pass: {e_tts}"
    e_tts_break, _ = check_spoken_prose(
        "Wait <break time='1s'/> now.", "S01-L04", is_tts=True, model_id="eleven_v4"
    )
    assert e_tts_break, "Expected <break> hard error on eleven_v4 ttsText"

    # 5. HTML data-register extraction + ignore + code/math masking + aliases
    sample_html = """<!doctype html>
<html>
<head><title>Delving into Softmax</title><style>.x { color: red; }</style></head>
<body>
  <nav data-lint="ignore"><p>We delve into UI chrome; ignored!</p></nav>
  <section data-register="guide">
    <p>Naive softmax overflows 64-bit floats once <code>exp(z)</code> passes 709.78.</p>
    <ol>
      <li>This conceptual list item in guide prose can easily run past twenty words without triggering a procedural step hard failure.</li>
    </ol>
  </section>
  <section data-register="strict">
    <p>Subtract <math><mi>m</mi></math> from every logit before exponentiating.</p>
    <ol>
      <li>Find the maximum logit across the vector.</li>
      <li>This procedural step intentionally contains more than twenty words so the HTML parser verifies exact step length enforcement inside nested ordered lists within strict blocks.</li>
    </ol>
  </section>
  <aside data-register="spoken">
    <p>Watch this—it drops to zero without a single flash.</p>
  </aside>
  <script>const msg = "delve; foo/bar";</script>
</body>
</html>
"""
    e_html, _ = lint_html(sample_html)
    assert len(e_html) == 1 and e_html[0].rule == "sentence-length-step", (
        f"Expected exactly 1 HTML step error, got: {e_html}"
    )

    # 6. Markdown fences (canonical + legacy aliases + checkpoint) + CLI JSON output
    sample_md = """---
title: Softmax
lede: Naive softmax overflows fast.
---
# Heading with delve ignored

Regular guide prose with a conceptual list:

1. A conceptual guide list item can comfortably exceed twenty words without failing as a procedural step error.

:::script
The maximum shift prevents floating-point overflow.
:::

:::checkpoint
Q: Why does naive softmax overflow?
A: Raw exponents exceed the 64-bit limit of 709.78.
:::

:::step
1. Subtract the largest entry first.
:::

:::spoken
That shift cancels out—so every probability stays exact.
:::
"""
    e_md, _ = lint_markdown(sample_md)
    assert not e_md, f"Expected 0 errors on valid canonical+legacy Markdown, got: {e_md}"

    # Verify JSON formatting via temporary file
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "lesson.html"
        p.write_text(sample_html, encoding="utf-8")
        fe, fa = lint_file(p, register="auto")
        payload = json.dumps(
            {
                "files": [{"path": str(p), "errors": [i.to_dict() for i in fe], "advisories": [i.to_dict() for i in fa]}],
                "errorCount": len(fe),
                "advisoryCount": len(fa),
            }
        )
        parsed = json.loads(payload)
        assert parsed["errorCount"] == 1

    print("lint_style.py self-test: PASS (6/6 suites)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Three-register style linter for HTML, Markdown, and spoken prose.")
    ap.add_argument(
        "paths",
        nargs="*",
        help="HTML/Markdown files, directories, globs, or '-' for stdin (default: source/*.md)",
    )
    ap.add_argument(
        "--register",
        choices=("auto", "spec", "step", "guide", "spoken"),
        default="auto",
        help="Register mode (default: auto-detect from data-register / :::fences, fallback guide)",
    )
    ap.add_argument("--pedantic", action="store_true", help="Include advisory notices in output")
    ap.add_argument("--format", choices=("text", "json"), default="text", help="Output format (default: text)")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite and exit")
    args = ap.parse_args(argv)

    if args.self_test:
        return _run_self_test()

    results: list[tuple[str, list[LintIssue], list[LintIssue]]] = []
    if args.paths == ["-"]:
        raw_stdin = sys.stdin.read()
        reg = "guide" if args.register == "auto" else args.register
        if "<html" in raw_stdin.lower() or "data-register=" in raw_stdin:
            e, a = lint_html(raw_stdin, default_register=reg)
        else:
            e, a = lint_markdown(raw_stdin, default_register=reg)
        results.append(("<stdin>", e, a))
    else:
        paths = collect_paths(args.paths)
        if not paths:
            print("No Markdown or HTML files found.", file=sys.stderr)
            return 2
        for path in paths:
            e, a = lint_file(path, register=args.register)
            results.append((str(path), e, a))

    total_errors = sum(len(e) for _, e, _ in results)
    total_advisories = sum(len(a) for _, _, a in results)

    if args.format == "json":
        payload = {
            "files": [
                {
                    "path": name,
                    "errors": [i.to_dict() for i in e],
                    "advisories": [i.to_dict() for i in (a if args.pedantic else [])],
                }
                for name, e, a in results
            ],
            "errorCount": total_errors,
            "advisoryCount": total_advisories if args.pedantic else 0,
        }
        print(json.dumps(payload, indent=2))
    else:
        for name, e, a in results:
            shown_adv = a if args.pedantic else []
            if e or shown_adv:
                print(f"\n{name}")
                for item in sorted(e, key=lambda x: (x.line, x.rule)):
                    suffix = f" | {item.snippet}" if item.snippet else ""
                    print(f"  line {item.line:>3}  ERROR  [{item.register}] {item.rule}: {item.message}{suffix}")
                for item in sorted(shown_adv, key=lambda x: (x.line, x.rule)):
                    suffix = f" | {item.snippet}" if item.snippet else ""
                    print(f"  line {item.line:>3}  note   [{item.register}] {item.rule}: {item.message}{suffix}")
        if args.pedantic:
            print(f"\n{len(results)} file(s): {total_errors} error(s), {total_advisories} advisory notice(s).")
        else:
            print(f"\n{len(results)} file(s): {total_errors} error(s).")

    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
