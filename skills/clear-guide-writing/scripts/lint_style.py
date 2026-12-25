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
  python3 lint_style.py script-prose.md --register spoken --no-directives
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
    r"\bboast(?:s|ed|ing)?\b",
    r"\bseamlessly\b",
    r"\bever-evolving\b",
    r"\bgame-chang(?:er|ing)\b",
    r"\bit(?:\s+is|['’]s)\s+important\s+to\s+note(?:\s+that)?\b",
    r"\bit(?:\s+is|['’]s)\s+worth\s+noting(?:\s+that)?\b",
    r"\bit\s+should\s+be\s+noted(?:\s+that)?\b",
    r"\bneedless\s+to\s+say\b",
    r"\bat\s+the\s+end\s+of\s+the\s+day\b",
    r"\bin\s+today['’]s\s+(?:fast-paced|modern|digital)\s+(?:world|era|landscape)\b",
    r"\bembark\s+on\s+a\s+journey\b",
    r"\b(?:serves?|served|stands?|stood)\s+as\s+a\s+(?:testament|reminder|beacon)\b",
)

# Tier 1-Spoken: formal written transitions that break spoken presenter cadence.
# Hard error in `spoken`, advisory (--pedantic) in written registers.
TIER1_SPOKEN_PATTERNS: tuple[str, ...] = (
    r"\bfurthermore\b",
    r"\bmoreover\b",
    r"\badditionally\b",
    r"\bin\s+conclusion\b",
    r"\bto\s+summarize\b",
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
    r"\bin\s+order\s+to\b",
    r"\bnorth\s+star\b",
    r"\bserves\s+as\b",
    r"\bstands\s+as\b",
)

TIER1_SLOP_RE = re.compile("|".join(TIER1_SLOP_PATTERNS), re.I)
TIER1_SPOKEN_RE = re.compile("|".join(TIER1_SPOKEN_PATTERNS), re.I)
TIER2_ADVISORY_RE = re.compile("|".join(TIER2_ADVISORY_PATTERNS), re.I)

# Bare vague sentence-initial pronouns:
# Flags "It ...", "They ...", bare singular demonstratives ("This is...", "That's wrong.",
# "This converges..."), and bare plural demonstratives ("These are..."), while allowing
# explicit Williams determiner phrases ("This matrix...", "These runs...", "These means...",
# "This must-pass test...").
BARE_PRONOUN_RE = re.compile(r"^(?:It|They)\b", re.I)
_SINGULAR_DEM_RE = re.compile(
    r"^(?:This|That)(?:['’]s\b|\s+(?:"
    r"is|was|be|been|has|had|"
    r"can|cannot|could|will|would|shall|should|may|might|must|does|did|"
    r"can['’]t|won['’]t|doesn['’]t|didn['’]t|isn['’]t|wasn['’]t|hasn['’]t|"
    r"shouldn['’]t|wouldn['’]t|couldn['’]t|"
    r"means|makes|shows|causes|gives|lets|allows|prevents|breaks|fails|"
    r"runs|works|returns|happens|occurs|creates|produces|ensures|forces|"
    r"keeps|holds|requires|triggers|guarantees|implies|yields|"
    r"converges|diverges|reduces|increases|depends|avoids|eliminates|"
    r"preserves|violates|exceeds|differs|scales|grows|shrinks|takes|costs|"
    r"also|only|never|always|still|just|often|usually|quickly|easily"
    r")\b(?!-)|[,:;—])",
    re.I,
)
_PLURAL_DEM_RE = re.compile(
    r"^(?:These|Those)(?:\s+(?:"
    r"are|were|be|been|have|had|"
    r"can|cannot|could|will|would|shall|should|may|might|must|do|did|"
    r"can['’]t|won['’]t|don['’]t|didn['’]t|aren['’]t|weren['’]t|haven['’]t|"
    r"shouldn['’]t|wouldn['’]t|couldn['’]t|"
    r"also|only|never|always|still|just|often|usually|quickly|easily"
    r")\b(?!-)|[,:;—])",
    re.I,
)

# Spoken TTS / caption hazards (mirroring mimesis check_plan.py):
# Matches expressive bracketed audio stage directions (e.g. [pause], [warmly, softly],
# [short pause]) while exempting array indices (array[i]), numeric intervals ([0, 1]),
# and ALL-CAPS ML tokens ([CLS], [SEP], [MASK], [PAD], [UNK], [BOS], [EOS]).
_AUDIO_TAG_BODY = r"\[(?=[A-Za-z])(?=[^\[\]]*[a-z])[A-Za-z][A-Za-z\s,-]{1,35}\]"
TTS_TAG_RE = re.compile(rf"(?:^|(?<=[\s\u2014\u2013(\"'“‘])){_AUDIO_TAG_BODY}")
DISPLAY_AUDIO_TAG_RE = TTS_TAG_RE
SSML_BREAK_RE = re.compile(r"<break\b[^>]*>", re.IGNORECASE)

# Slash allowlist for written registers (`spec`, `step`, `guide`). Disabled in `spoken`.
ALLOWED_SLASH_LITERALS = {
    "i/o", "tcp/ip", "udp/ip", "http/1.0", "http/1.1", "http/2", "http/3",
    "ci/cd", "a/b", "r/w", "read/write", "o/s", "os/2", "24/7", "0/1", "pl/sql",
}
ALLOWED_SLASH_RATIO_RE = re.compile(
    r"^(?:"
    r"\d+(?:\.\d+)?/\d+(?:\.\d+)?|"
    r"\d+/[A-Za-z]|"
    r"[A-Za-z]/\d+|"
    r"\d{4}/\d{2}/\d{2}"
    r")$"
)
ALLOWED_SLASH_BIGO_RE = re.compile(
    r"^[OΘΩ]\([A-Za-z0-9_^*+-]+/[A-Za-z0-9_^*+-]+\)$"
)
ALLOWED_SLASH_UNIT_RE = re.compile(
    r"^(?:[kKMGTP]?i?[Bb]|[kKMGTP]?FLOPs?|[kKMGTP]?OPS|"
    r"bits?|bytes?|tokens?|ops?|reqs?|frames?|px|"
    r"samples?|items?|queries|events?|calls?|steps?|iters?|epochs?|cycles?|"
    r"m|km|cm|mm|kg|g|mol|J|W|Hz|ms|us|ns|s|min|h|hr)/"
    r"(?:s|ms|us|ns|min|h|hr|sec|token|step|epoch|req|op|frame|sample|byte|bit|batch|core|gpu|"
    r"m\^?[23]|m[²³]|s\^?[23]|s[²³])$"
)

# Markdown syntax helpers
FRONT_MATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
ORDERED_RE = re.compile(r"^\d+\.\s+")
BULLET_RE = re.compile(r"^[-*]\s+")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*)$")
TABLE_SEP_RE = re.compile(r"^\|?[\s:|-]+\|?$")
DISPLAY_MATH_DOLLAR_RE = re.compile(r"(?<!\\)\$\$(?:[^$]|\\\$)+?\$\$", re.S)
# Pandoc-style inline math boundaries:
# - Opening `$` cannot be followed by whitespace, nor by a standalone currency token
#   like `$5`, `$5.50`, `$1,000` followed by prose/punctuation (rather than a math op).
# - Closing `$` cannot be preceded by whitespace and cannot be followed by a digit.
INLINE_MATH_DOLLAR_RE = re.compile(
    r"(?<!\\)\$(?!\s)"
    r"(?!\d+(?:,\d{3})*(?:\.\d+)?(?:[KMB]\b)?"
    r"(?:\s+(?![+\-*/=<>^_\\|&~±×÷≤≥≠≈∈∉⊂⊃∪∩])|,(?!\s*\d)|[;:)\]\!?]|$|\.(?!\d)))"
    r"(?:[^$\n]|\\\$)+?(?<!\s)\$(?!\d)"
)
LATEX_PAREN_MATH_RE = re.compile(r"\\\(.*?\\\)", re.S)
LATEX_BRACKET_MATH_RE = re.compile(r"\\\[.*?\\\]", re.S)

# Valid HTML tag matcher (never matches bare inequalities like `x < y and y > z`)
_HTML_TAG_RE = re.compile(
    r"<!--.*?-->|"
    r"</[A-Za-z][A-Za-z0-9:-]*\s*>|"
    r"(?<![A-Za-z0-9_])<[A-Za-z][A-Za-z0-9:-]*"
    r"(?:\s+[A-Za-z_:][A-Za-z0-9:._-]*(?:\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s\"'=<>`]+)))+"
    r"(?:\s+[A-Za-z_:][A-Za-z0-9:._-]*(?:\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s\"'=<>`]+))?)*\s*/?>|"
    r"(?<![A-Za-z0-9_])<[A-Za-z][A-Za-z0-9:-]*\s*/?>",
    re.S,
)

# Abbreviation & numeric protection for sentence splitting
_DOT_SENTINEL = "\uE000"
_ABBREV_MULTI_RE = re.compile(r"\b(?:e\.g|i\.e|w\.r\.t|Ph\.D|U\.S|U\.K)\.", re.I)
_ABBREV_ALWAYS_RE = re.compile(
    r"\b(?:vs|Figs?|Eqs?|Sec|Ch|Ref|Dr|Prof|Mr|Mrs|Ms|cf|Vol|"
    r"Thm|Lem|Def|Prop|Cor|Alg|Tab|App|approx)\.",
    re.I,
)
_ABBREV_NUM_RE = re.compile(r"\b(?:No|pp?)\.(?=\s+\d)")
_ABBREV_LOWER_FOLLOW_RE = re.compile(r"\b(?i:etc|et\s+al)\.(?=\s+[a-z(,;])")
_INITIAL_RE = re.compile(r"\b([A-Z])\.(?=\s+[A-Z])")
_DECIMAL_RE = re.compile(r"(\d)\.(\d)")
_ELLIPSIS_RE = re.compile(r"\.\.\.")
_SENT_SPLIT_RE = re.compile(
    r"(?:(?<=[.!?])|(?<=[.!?][\"'”’\)\]])|(?<=[.!?][\"'”’\)\]][\"'”’\)\]]))\s+"
)
_TERMINAL_PUNCT_RE = re.compile(r"(?<!\.\.)[.!?][\"'”’\)\]]*$")
_TRAILING_ABBREV_RE = re.compile(
    r"\b(?:e\.g|i\.e|w\.r\.t|Ph\.D|U\.S|U\.K|vs|Figs?|Eqs?|Sec|Ch|Ref|Dr|Prof|Mr|Mrs|Ms|cf|Vol|"
    r"Thm|Lem|Def|Prop|Cor|Alg|Tab|App|approx|No|pp?)\.$",
    re.I,
)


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


def _strip_emphasis(text: str) -> str:
    """Strip Markdown bold/italic markers while preserving multiplication and snake_case."""
    s = re.sub(r"\*\*(?!\s)([^*]+?)(?<!\s)\*\*", r"\1", text)
    s = re.sub(r"(?<!\*)\*(?!\s)([^*]+?)(?<!\s)\*(?!\*)", r"\1", s)
    s = re.sub(r"(?<!\w)__(?!\s)([^_]+?)(?<!\s)__(?!\w)", r"\1", s)
    s = re.sub(r"(?<!\w)_(?!\s)([^_]+?)(?<!\s)_(?!\w)", r"\1", s)
    return s


def _mask_non_prose(text: str, *, for_word_count: bool, strip_html_tags: bool = True) -> str:
    """Replace code, LaTeX math, URLs, emphasis, and valid HTML tags."""
    code_tok = " CODE " if for_word_count else " "
    math_tok = " MATH " if for_word_count else " "
    url_tok = " URL " if for_word_count else " "

    # Multi-backtick inline code spans (e.g. ``foo `bar/baz` qux``) before single-backtick
    s = re.sub(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)", code_tok, text)
    s = DISPLAY_MATH_DOLLAR_RE.sub(math_tok, s)
    s = LATEX_BRACKET_MATH_RE.sub(math_tok, s)
    s = LATEX_PAREN_MATH_RE.sub(math_tok, s)
    s = INLINE_MATH_DOLLAR_RE.sub(math_tok, s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"https?://[^\s<>()]+", url_tok, s)
    s = _strip_emphasis(s)
    if strip_html_tags:
        s = _HTML_TAG_RE.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def words(text: str, *, strip_html_tags: bool = True) -> list[str]:
    clean = _mask_non_prose(text, for_word_count=True, strip_html_tags=strip_html_tags)
    return re.findall(r"[^\W_]+(?:(?:['’\-][^\W_]+)|(?:\.\d+))*", clean)


def sentences(text: str, *, strip_html_tags: bool = True) -> list[str]:
    """Abbreviation- and decimal-safe sentence splitter."""
    clean = _mask_non_prose(text, for_word_count=True, strip_html_tags=strip_html_tags)
    if not clean:
        return []
    protected = _ELLIPSIS_RE.sub(_DOT_SENTINEL * 3, clean)
    protected = _DECIMAL_RE.sub(rf"\1{_DOT_SENTINEL}\2", protected)
    protected = _ABBREV_MULTI_RE.sub(lambda m: m.group(0).replace(".", _DOT_SENTINEL), protected)
    protected = _ABBREV_ALWAYS_RE.sub(lambda m: m.group(0).replace(".", _DOT_SENTINEL), protected)
    protected = _ABBREV_NUM_RE.sub(lambda m: m.group(0).replace(".", _DOT_SENTINEL), protected)
    protected = _ABBREV_LOWER_FOLLOW_RE.sub(lambda m: m.group(0).replace(".", _DOT_SENTINEL), protected)
    protected = _INITIAL_RE.sub(rf"\1{_DOT_SENTINEL}", protected)
    parts = _SENT_SPLIT_RE.split(protected)
    return [p.replace(_DOT_SENTINEL, ".").strip() for p in parts if p.strip()]


def _ends_sentence(line: str) -> bool:
    stripped = line.strip()
    if not stripped or not _TERMINAL_PUNCT_RE.search(stripped):
        return False
    core = stripped.rstrip("\"'”’)]")
    if _TRAILING_ABBREV_RE.search(core):
        return False
    return True


def _strip_spoken_tags(text: str) -> str:
    cleaned = SSML_BREAK_RE.sub(" ", text)
    cleaned = TTS_TAG_RE.sub(" ", cleaned)
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _clean_slash_token(raw: str) -> str:
    token = raw.strip(".,:;!?\"'“”‘’[]")
    while token.startswith("(") and token.endswith(")"):
        token = token[1:-1]
    if token.startswith("(") and ")" not in token:
        token = token[1:]
    if token.endswith(")") and "(" not in token:
        token = token[:-1]
    return token


def _is_allowed_written_slash(token: str) -> bool:
    if re.search(r"\s", token):
        return False
    if ALLOWED_SLASH_BIGO_RE.match(token):
        return True
    base = re.sub(r"['’]s$", "", token, flags=re.I)
    lower = base.lower()
    if lower in ALLOWED_SLASH_LITERALS:
        return True
    if ALLOWED_SLASH_RATIO_RE.match(base):
        return True
    if ALLOWED_SLASH_UNIT_RE.match(base):
        return True
    # Allow hyphenated compounds of allowlisted slash acronyms/terms (e.g. I/O-bound, TCP/IP-based)
    if "-" in lower:
        head = lower.split("-", 1)[0]
        if head in ALLOWED_SLASH_LITERALS:
            return True
    return False


def _is_vague_start(sent: str) -> bool:
    return bool(
        BARE_PRONOUN_RE.match(sent)
        or _SINGULAR_DEM_RE.match(sent)
        or _PLURAL_DEM_RE.match(sent)
    )


def unquote_yaml_value(raw: str) -> str:
    value = raw.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


# ---------------------------------------------------------------------------
# Core paragraph / block linting engine
# ---------------------------------------------------------------------------


def _lint_lexical_only(
    text: str,
    register: str,
    line_no: int,
    *,
    from_html: bool = False,
) -> tuple[list[LintIssue], list[LintIssue]]:
    """Run Tier-1 slop, spoken transitions, and Tier-2 advisories (for headings & short table labels)."""
    reg = canonical_register(register, "guide")
    errors: list[LintIssue] = []
    advisories: list[LintIssue] = []

    raw_stripped = text.strip()
    if not raw_stripped:
        return errors, advisories

    plain = _mask_non_prose(raw_stripped, for_word_count=False, strip_html_tags=not from_html)

    for hit in TIER1_SLOP_RE.finditer(plain):
        errors.append(
            LintIssue(
                line=line_no,
                register=reg,
                severity="error",
                rule="tier1-slop",
                message=f"Replace editorial slop '{hit.group(0)}' with plain language.",
            )
        )

    for hit in TIER1_SPOKEN_RE.finditer(plain):
        sev = "error" if reg == "spoken" else "advisory"
        issue = LintIssue(
            line=line_no,
            register=reg,
            severity=sev,
            rule="tier1-spoken-transition" if reg == "spoken" else "tier2-advisory",
            message=f"Replace formal transition '{hit.group(0)}' with direct phrasing.",
        )
        if sev == "error":
            errors.append(issue)
        else:
            advisories.append(issue)

    for hit in TIER2_ADVISORY_RE.finditer(plain):
        advisories.append(
            LintIssue(
                line=line_no,
                register=reg,
                severity="advisory",
                rule="tier2-advisory",
                message=f"Check context for excess style word '{hit.group(0)}'; prefer a plain term unless technical.",
            )
        )

    return errors, advisories


def _lint_paragraph(
    text: str,
    register: str,
    line_no: int,
    *,
    is_tts: bool = False,
    model_id: str | None = None,
    check_paragraph_len: bool = True,
    from_html: bool = False,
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

    strip_html = not from_html

    # 1. Spoken-only TTS / SSML / display-tag checks (run before HTML tag stripping)
    if reg == "spoken":
        raw_unquoted = re.sub(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)", r"\2", raw_stripped)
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
        body_for_checks = _strip_spoken_tags(raw_unquoted) if is_tts else SSML_BREAK_RE.sub(" ", raw_unquoted)
        plain = _mask_non_prose(body_for_checks, for_word_count=False, strip_html_tags=strip_html)
        sent_source = body_for_checks
    else:
        plain = _mask_non_prose(raw_stripped, for_word_count=False, strip_html_tags=strip_html)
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

    for match in re.finditer(r"[^\s\u2014\u2013/]+(?:\s*/\s*[^\s\u2014\u2013/]+)+", plain):
        token = _clean_slash_token(match.group(0))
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
    sents = sentences(sent_source, strip_html_tags=strip_html)
    for sent in sents:
        n = len(words(sent, strip_html_tags=strip_html))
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
                if len(words(b, strip_html_tags=strip_html)) < 10:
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
    """Lint plain prose or spoken beats under an explicit register (no directives)."""
    reg = canonical_register(register, "guide")
    errors: list[LintIssue] = []
    advisories: list[LintIssue] = []
    normalized = text.replace("\r\n", "\n")

    if reg == "spoken":
        buf: list[str] = []
        buf_line = line_offset

        def flush_spoken() -> None:
            nonlocal buf
            if not buf:
                return
            joined = " ".join(buf)
            e, a = _lint_paragraph(
                joined,
                "spoken",
                buf_line,
                is_tts=is_tts,
                model_id=model_id,
                check_paragraph_len=False,
            )
            errors.extend(e)
            advisories.extend(a)
            buf = []

        for idx, raw in enumerate(normalized.splitlines()):
            s = raw.strip()
            line_no = line_offset + idx
            if not s:
                flush_spoken()
                continue
            if not buf:
                buf_line = line_no
            buf.append(s)
            if _ends_sentence(s):
                flush_spoken()
        flush_spoken()
        return errors, advisories

    blocks = re.split(r"\n\s*\n", normalized)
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


def _extract_yaml_lede(fm_text: str) -> tuple[int, str] | None:
    """Extract single-line or multiline block-scalar `lede:` from YAML frontmatter."""
    fm_lines = fm_text.splitlines()
    for idx, raw in enumerate(fm_lines):
        m = re.match(r"^lede:\s*(.*)$", raw)
        if not m:
            continue
        line_no = idx + 2  # line 1 is opening `---`
        val = m.group(1).strip()
        if val in (">", ">-", "|", "|-", ""):
            block_parts: list[str] = []
            for nxt in fm_lines[idx + 1 :]:
                if nxt.strip() == "":
                    if block_parts:
                        block_parts.append("")
                elif nxt[0].isspace():
                    block_parts.append(nxt.strip())
                else:
                    break
            joined = " ".join(p for p in block_parts if p).strip()
            return (line_no, joined) if joined else None
        return (line_no, unquote_yaml_value(val))
    return None


def _split_md_table_cells(row: str) -> list[str]:
    trimmed = row.strip()
    if trimmed.startswith("|"):
        trimmed = trimmed[1:]
    if trimmed.endswith("|") and not trimmed.endswith(r"\|"):
        trimmed = trimmed[:-1]
    parts = re.split(r"(?<!\\)\|", trimmed)
    return [p.replace(r"\|", "|").strip() for p in parts]


def lint_markdown(
    text: str,
    default_register: str = "guide",
    *,
    respect_directives: bool = True,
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
        lede_info = _extract_yaml_lede(fm.group(1))
        if lede_info is not None:
            lede_line, lede_text = lede_info
            lede_reg = "guide" if respect_directives else default_reg
            e, a = _lint_paragraph(lede_text, lede_reg, lede_line, check_paragraph_len=False)
            errors.extend(e)
            for item in a:
                rule = "lede-length" if item.rule == "sentence-length-guide" else item.rule
                advisories.append(
                    LintIssue(
                        line=lede_line,
                        register=lede_reg,
                        severity="advisory",
                        rule=rule,
                        message=item.message,
                        snippet=item.snippet,
                    )
                )
        start = text[: fm.end()].count("\n")

    in_code = False
    # Stack of active `:::` callouts: list of [kind, checkpoint_part]
    callout_stack: list[list[str | None]] = []

    para_lines: list[str] = []
    para_reg: str | None = None
    para_line = 0
    in_list_item = False

    def active_callout_reg() -> str:
        if not respect_directives or not callout_stack:
            return default_reg
        kind, cp_part = callout_stack[-1]
        if kind == "checkpoint":
            return "spec" if cp_part == "a" else "guide"
        return canonical_register(kind, default_reg)

    def flush() -> None:
        nonlocal para_lines, para_reg, in_list_item
        if not para_lines or para_reg is None:
            para_lines = []
            para_reg = None
            in_list_item = False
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
        in_list_item = False

    for idx in range(start, len(lines)):
        raw = lines[idx]
        s = re.sub(r"^(?:>\s*)+", "", raw.strip())
        line_no = idx + 1

        if s.startswith("```") or s.startswith("~~~"):
            flush()
            in_code = not in_code
            continue
        if in_code:
            continue

        if s.startswith(":::"):
            flush()
            if respect_directives:
                m = re.match(r"^:::\s*([a-zA-Z-]+)", s)
                if m:
                    callout_stack.append([m.group(1).lower(), None])
                elif callout_stack:
                    callout_stack.pop()
            continue

        if s.startswith("---"):
            flush()
            if callout_stack:
                callout_stack[-1][1] = None
            continue

        if not s or s.startswith("[["):
            flush()
            continue

        heading_m = HEADING_RE.match(s)
        if heading_m:
            flush()
            heading_text = re.sub(r"\s+#+\s*$", "", heading_m.group(1)).strip()
            e, a = _lint_lexical_only(heading_text, active_callout_reg(), line_no)
            errors.extend(e)
            advisories.extend(a)
            continue

        if s.startswith("|"):
            flush()
            if "-" in s and TABLE_SEP_RE.match(s):
                continue
            next_s = lines[idx + 1].strip() if idx + 1 < len(lines) else ""
            is_header_row = bool("-" in next_s and TABLE_SEP_RE.match(next_s))
            cell_reg = active_callout_reg()
            for cell in _split_md_table_cells(s):
                if not cell:
                    continue
                if is_header_row or len(words(cell)) < 4:
                    e, a = _lint_lexical_only(cell, cell_reg, line_no)
                else:
                    e, a = _lint_paragraph(cell, cell_reg, line_no, check_paragraph_len=False)
                errors.extend(e)
                advisories.extend(a)
            continue

        if respect_directives and callout_stack and callout_stack[-1][0] == "checkpoint":
            if s.startswith("Q:"):
                callout_stack[-1][1] = "q"
            elif s.startswith("A:"):
                callout_stack[-1][1] = "a"
            elif callout_stack[-1][1] is None:
                callout_stack[-1][1] = "a"

        is_ordered = bool(ORDERED_RE.match(s))
        is_bullet = bool(BULLET_RE.match(s))

        base_reg = active_callout_reg()
        if in_list_item and not is_ordered and not is_bullet and para_reg is not None:
            # Wrapped continuation line of the current list item preserves its register
            reg = para_reg
        else:
            reg = base_reg
            if is_ordered and reg in ("spec", "step"):
                reg = "step"

        if para_lines and (para_reg != reg or is_ordered or is_bullet):
            flush()
        if not para_lines:
            para_line = line_no
            para_reg = reg
            in_list_item = is_ordered or is_bullet

        cleaned = ORDERED_RE.sub("", s)
        cleaned = BULLET_RE.sub("", cleaned)
        cleaned = re.sub(r"^[QA]:\s*", "", cleaned)
        para_lines.append(cleaned)

        # In `spoken`, flush only at terminal sentence punctuation so wrapped beats join cleanly
        if reg == "spoken" and not in_list_item and _ends_sentence(cleaned):
            flush()

    flush()
    return errors, advisories


_HTML_SKIP_TAGS = {
    "script", "style", "template", "noscript", "svg", "canvas", "pre", "head", "title",
}
_HTML_INLINE_CODE_TAGS = {"code", "kbd", "samp", "var"}
_HTML_INLINE_MATH_TAGS = {"math"}
_HTML_HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
_HTML_NON_PROSE_UI_TAGS = {
    "button", "label", "option", "input", "select", "textarea",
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

    def __init__(self, default_register: str = "guide", *, respect_directives: bool = True) -> None:
        super().__init__(convert_charrefs=True)
        self.default_register = canonical_register(default_register, "guide")
        self.respect_directives = respect_directives
        # Each block: (line, register, text, kind) where kind in {"prose", "heading", "th", "td"}
        self.blocks: list[tuple[int, str, str, str]] = []

        # Stack entries: (tag, register, skip_kind, has_explicit_reg, block_kind)
        # skip_kind: None | "skip" | "code" | "math" | "ui"
        self._stack: list[tuple[str, str, str | None, bool, str]] = []
        self._buf: list[str] = []
        self._buf_line = 1
        self._buf_reg = self.default_register
        self._buf_kind = "prose"

    def _current_reg(self) -> str:
        return self._stack[-1][1] if self._stack else self.default_register

    def _current_kind(self) -> str:
        return self._stack[-1][4] if self._stack else "prose"

    def _active_skip(self) -> str | None:
        for _, _, skip_kind, _, _ in reversed(self._stack):
            if skip_kind is not None:
                return skip_kind
        return None

    def _nearest_list_is_ordered_step(self) -> bool:
        """Return True only if the nearest enclosing list is an <ol> in spec/step without an intervening explicit data-register."""
        for tag, reg, _, has_explicit, _ in reversed(self._stack):
            if tag == "ol":
                return reg in ("spec", "step")
            if tag == "ul":
                return False
            if has_explicit:
                return False
        return False

    def _flush(self) -> None:
        if not self._buf:
            return
        text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        if text:
            self.blocks.append((self._buf_line, self._buf_reg, text, self._buf_kind))
        self._buf = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        classes = set(attr_map.get("class", "").split())
        explicit_reg = attr_map.get("data-register", "").strip()
        lint_flag = attr_map.get("data-lint", "").strip().lower()

        if tag == "br":
            if self._active_skip() is None and self._buf:
                self._buf.append(" ")
            return

        parent_reg = self._current_reg()
        parent_kind = self._current_kind()
        has_explicit = bool(explicit_reg) and self.respect_directives

        if not self.respect_directives:
            reg = self.default_register
        elif explicit_reg:
            reg = canonical_register(explicit_reg, parent_reg)
        else:
            reg = parent_reg

        # Prevent <ol data-register="step"> from bleeding `step` onto nested <ul> blocks
        if tag == "ul" and not has_explicit and self.respect_directives and reg == "step":
            reg = "spec"

        if tag == "li" and not has_explicit and self.respect_directives and self._nearest_list_is_ordered_step():
            reg = "step"

        # Determine block kind (headings & table cells are linted deliberately)
        if tag in _HTML_HEADING_TAGS and not has_explicit:
            block_kind = "heading"
        elif tag == "th" and not has_explicit:
            block_kind = "th"
        elif tag == "td" and not has_explicit:
            block_kind = "td"
        elif tag in _HTML_BLOCK_TAGS or has_explicit:
            block_kind = "prose"
        else:
            block_kind = parent_kind

        # Flush on block boundaries OR inline register changes (e.g. <span data-register="spec">)
        if tag in _HTML_BLOCK_TAGS or reg != parent_reg or block_kind != parent_kind:
            self._flush()

        # Determine skip mode
        skip_kind: str | None = None
        if tag in _HTML_SKIP_TAGS or lint_flag == "ignore":
            skip_kind = "skip"
        elif tag in _HTML_INLINE_CODE_TAGS:
            skip_kind = "code"
            if self._active_skip() is None:
                self._append_token(" CODE ")
        elif (
            tag in _HTML_INLINE_MATH_TAGS
            or ("katex" in classes)
            or ("MathJax" in classes)
            or ("math" in classes)
        ):
            skip_kind = "math"
            if self._active_skip() is None:
                self._append_token(" MATH ")
        elif tag in _HTML_NON_PROSE_UI_TAGS and not has_explicit:
            skip_kind = "ui"

        if tag not in _HTML_VOID_TAGS:
            self._stack.append((tag, reg, skip_kind, has_explicit, block_kind))

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        match_idx: int | None = None
        for idx in range(len(self._stack) - 1, -1, -1):
            if self._stack[idx][0] == tag:
                match_idx = idx
                break

        if match_idx is None:
            if tag in _HTML_BLOCK_TAGS:
                self._flush()
            return

        closing_reg = self._stack[match_idx][1]
        closing_kind = self._stack[match_idx][4]
        parent_reg = self._stack[match_idx - 1][1] if match_idx > 0 else self.default_register
        parent_kind = self._stack[match_idx - 1][4] if match_idx > 0 else "prose"

        if tag in _HTML_BLOCK_TAGS or closing_reg != parent_reg or closing_kind != parent_kind:
            self._flush()

        del self._stack[match_idx:]

    def _append_token(self, chunk: str) -> None:
        if not self._buf and chunk.strip():
            self._buf_line = self.getpos()[0]
            self._buf_reg = self._current_reg()
            self._buf_kind = self._current_kind()
        self._buf.append(chunk)

    def handle_data(self, data: str) -> None:
        if self._active_skip() is not None or not data:
            return
        self._append_token(data)

    def close(self) -> None:
        self._flush()
        super().close()


def lint_html(
    html: str,
    default_register: str = "guide",
    *,
    respect_directives: bool = True,
) -> tuple[list[LintIssue], list[LintIssue]]:
    """Lint an HTML document by extracting data-register blocks."""
    parser = _RegisterHTMLParser(
        default_register=default_register,
        respect_directives=respect_directives,
    )
    parser.feed(html)
    parser.close()

    errors: list[LintIssue] = []
    advisories: list[LintIssue] = []
    for line_no, reg, block_text, kind in parser.blocks:
        if kind in ("heading", "th"):
            e, a = _lint_lexical_only(block_text, reg, line_no, from_html=True)
        elif kind == "td":
            if len(words(block_text, strip_html_tags=False)) < 4:
                e, a = _lint_lexical_only(block_text, reg, line_no, from_html=True)
            else:
                e, a = _lint_paragraph(
                    block_text,
                    reg,
                    line_no,
                    check_paragraph_len=False,
                    from_html=True,
                )
        else:
            e, a = _lint_paragraph(
                block_text,
                reg,
                line_no,
                check_paragraph_len=(reg != "spoken"),
                from_html=True,
            )
        errors.extend(e)
        advisories.extend(a)
    return errors, advisories


def lint_file(
    path: Path,
    register: str = "auto",
    *,
    no_directives: bool = False,
) -> tuple[list[LintIssue], list[LintIssue]]:
    """Dispatch HTML vs Markdown/text files using auto or explicit register."""
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    default_reg = "guide" if register == "auto" else canonical_register(register, "guide")
    respect_directives = (register == "auto") and (not no_directives)

    if suffix in (".html", ".htm"):
        return lint_html(text, default_register=default_reg, respect_directives=respect_directives)
    if no_directives:
        return lint_text(text, register=default_reg)
    return lint_markdown(text, default_register=default_reg, respect_directives=respect_directives)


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
    """Verify all 3 registers, HTML/Markdown extraction, zero-FP terms, regression fixes, and JSON output."""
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

    # 2. Tier-1 slop hard errors everywhere (incl. verb utilize, NOT noun utilization, and contracted/bold forms)
    slop_samples = [
        ("We delve into gradient descent.", "guide"),
        ("We **delve into** gradient descent.", "guide"),
        ("It is **important** to note that caches expire.", "spec"),
        ("It's important to note that caches expire.", "spoken"),
        ("In today’s fast-paced world, latency matters.", "spoken"),
        ("This architecture utilizes sparse matrices.", "spec"),
        ("The rich tapestry of neural layers.", "guide"),
        ("That result serves as a testament to scale.", "spec"),
        ("The kernel boasted strong throughput.", "guide"),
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
        "Why? Because half the row vanished. Feed the [CLS] token and [MASK] token into BERT."
    )
    e_s, w_s = check_spoken_prose(good_spoken, "S01-L01", is_tts=False)
    assert not e_s and not w_s, f"Unexpected spoken issues: {e_s}, {w_s}"

    bad_spoken = "Furthermore, check TCP/IP; [whispers] <break time='1s'/> raw tags."
    e_s, _ = check_spoken_prose(bad_spoken, "S01-L02", is_tts=False)
    assert len(e_s) == 5, f"Expected 5 spoken errors (no bogus slash from <break/>), got {e_s}"

    # Punctuation-adjacent and comma audio tags in spoken display text
    for bad_tag in ("Wait—[pause] watch.", '"[warmly]" Hello.', "[warmly, softly] listen."):
        e_tag, _ = check_spoken_prose(bad_tag, "S01-TAG", is_tts=False)
        assert e_tag, f"Expected display-audio-tag error on {bad_tag!r}"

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

    # 6. Markdown fences (canonical + legacy aliases + checkpoint)
    sample_md = """---
title: Softmax
lede: Naive softmax overflows fast.
---
# Numerical Stability of Softmax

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

    # 7. Regression: Inequalities (< and >) NEVER deleted by HTML tag stripper
    ineq_html = '<p data-register="spec">When x &lt; y we delve into input/output; and y &gt; z holds.</p>'
    e_ih, _ = lint_html(ineq_html)
    assert {"tier1-slop", "slash", "semicolon"} <= {i.rule for i in e_ih}, f"HTML inequality erased errors: {e_ih}"

    ineq_md = "When a < b we delve into foo/bar; and b > c holds."
    e_im, _ = lint_text(ineq_md, register="spec")
    assert {"tier1-slop", "slash", "semicolon"} <= {i.rule for i in e_im}, f"MD inequality erased errors: {e_im}"

    # 8. Regression: Currency pairs ($5...$10) vs digit-leading inline math ($1 + x/y$)
    currency_text = "GPU tier ($5) lets us delve into foo/bar; budget tier ($10) scales."
    e_cur, _ = lint_text(currency_text, register="spec")
    assert {"tier1-slop", "slash", "semicolon"} <= {i.rule for i in e_cur}, f"Currency swallowed prose: {e_cur}"

    math_text = "When $0 < x$ and $1 / 2$ hold, compute $1 + x/y$."
    e_math, _ = lint_text(math_text, register="spec")
    assert not e_math, f"Valid inline math false-failed: {e_math}"

    # 9. Regression: Inline <span data-register="spec"> inside <p data-register="guide">
    inline_fn_html = '<p data-register="guide">Intro <span data-register="spec">This fails; input/output—now.</span></p>'
    e_ifn, _ = lint_html(inline_fn_html)
    assert {"vague-subject-spec", "semicolon", "slash", "dash"} <= {i.rule for i in e_ifn}, (
        f"Inline spec span dropped: {e_ifn}"
    )

    inline_fp_html = (
        '<p data-register="guide"><span data-register="spec">Exact rule.</span> '
        "Warm guide prose with ; and — and input/output.</p>"
    )
    e_ifp, _ = lint_html(inline_fp_html)
    assert not e_ifp, f"Inline spec span bled onto enclosing guide <p>: {e_ifp}"

    # 10. Regression: <ol data-register="step"> does NOT bleed onto nested <ul>
    nested_ul_guide = (
        '<ol data-register="step"><li>Short step.'
        '<div data-register="guide"><ul>'
        "<li>This nested guide note deliberately exceeds twenty words and includes a semicolon; "
        "it must stay in guide register cleanly.</li>"
        "</ul></div></li></ol>"
    )
    e_nug, _ = lint_html(nested_ul_guide)
    assert not e_nug, f"Outer <ol data-register=step> bled into inner guide <ul>: {e_nug}"

    nested_ul_spec = (
        '<ol data-register="step"><li>Short step.'
        "<ul><li>This nested bullet note contains twenty two words so it exceeds the twenty word step cap "
        "while passing the spec limit cleanly.</li></ul></li></ol>"
    )
    e_nus, _ = lint_html(nested_ul_spec)
    assert not e_nus, f"Outer <ol data-register=step> bled step cap into nested <ul>: {e_nus}"

    # 11. Regression: Wrapped multi-line :::step and :::spoken items
    wrapped_md = """
:::step
1. Subtract the maximum logit from every single element in the input vector
   before calling the exponential function to prevent overflow in sixty-four-bit arithmetic.
:::

:::spoken
Give softmax one huge score above seven hundred and ten and sixty-four-bit floating-point arithmetic blows
straight up to infinity while every downstream gradient across the entire neural network collapses into unusable numbers.
:::
"""
    e_wrap, a_wrap = lint_markdown(wrapped_md)
    assert any(i.rule == "sentence-length-step" for i in e_wrap), f"Wrapped :::step evaded cap: {e_wrap}"
    assert any(i.rule == "sentence-length-spoken" for i in a_wrap), f"Wrapped :::spoken evaded cap: {a_wrap}"

    # 12. Regression: Emphasis stripping (**I/O**, *read/write*), expanded allowlist, spaced slash
    allow_spec = (
        "Check **I/O**, *read/write*, **10 KB/s**, 5 MB/s, 9.8 m/s^2, O(N/2), and I/O-bound workloads. "
        "Use ``foo `bar/baz` qux`` cleanly."
    )
    e_allow, _ = lint_text(allow_spec, register="spec")
    assert not e_allow, f"Allowlisted slash/emphasis false-failed: {e_allow}"

    spaced_slash = "Use input / output cleanly."
    e_ss_spec, _ = lint_text(spaced_slash, register="spec")
    e_ss_spoken, _ = lint_text(spaced_slash, register="spoken")
    assert any(i.rule == "slash" for i in e_ss_spec), f"Spaced slash missed in spec: {e_ss_spec}"
    assert any(i.rule == "slash" for i in e_ss_spoken), f"Spaced slash missed in spoken: {e_ss_spoken}"

    # 13. Regression: vague-subject-spec plural nouns vs contractions & blockquotes
    plural_ok = (
        "These runs finish in 5s. These means converge. These values scale. "
        "These returns follow a Gaussian. This must-pass test verifies state."
    )
    e_pl, _ = lint_text(plural_ok, register="spec")
    assert not e_pl, f"Plural noun/hyphen compound false-failed vague-subject-spec: {e_pl}"

    bad_vague = "That's wrong. This's broken. This converges fast."
    e_bv, _ = lint_text(bad_vague, register="spec")
    assert len([i for i in e_bv if i.rule == "vague-subject-spec"]) == 3, (
        f"Expected 3 vague-subject-spec errors, got: {e_bv}"
    )

    bq_md = ":::spec\n> _It_ fails silently.\n:::\n"
    e_bq, _ = lint_markdown(bq_md)
    assert any(i.rule == "vague-subject-spec" for i in e_bq), f"Blockquote/_It_ missed: {e_bq}"

    # 14. Regression: HTML <br>, headings, table cells (prose vs short labels)
    br_html = '<div data-register="spec">First sentence.<br>Second sentence.<br>It fails;<br>delve</div>'
    e_br, _ = lint_html(br_html)
    assert {"vague-subject-spec", "semicolon", "tier1-slop"} <= {i.rule for i in e_br}, (
        f"<br> glued words/sentences: {e_br}"
    )

    heading_table_html = (
        '<section data-register="spec">'
        "<h2>Delving into the Vibrant Tapestry</h2>"
        "<table><tr><th>Input / Output</th><td>—</td>"
        "<td>We delve into this; input/output—broken.</td></tr></table>"
        "</section>"
    )
    e_ht, _ = lint_html(heading_table_html)
    ht_rules = [i.rule for i in e_ht]
    assert ht_rules.count("tier1-slop") >= 4, f"Heading/table Tier-1 slop missed: {e_ht}"
    assert "semicolon" in ht_rules and "slash" in ht_rules, f"Prose <td> spec errors missed: {e_ht}"

    clean_table_html = (
        '<section data-register="spec">'
        "<h2>Input / Output — Overview</h2>"
        "<table><tr><th>Read / Write</th><td>—</td><td>N/A</td></tr></table>"
        "</section>"
    )
    e_ct, _ = lint_html(clean_table_html)
    assert not e_ct, f"Short table labels/headings false-failed: {e_ct}"

    # 15. Regression: CS/math abbreviations & sentence splitting
    abbrev_spec = (
        "See Thm. 1, Lem. 2, Def. 3, Prop. 4, Cor. 5, approx. 5ms w.r.t. x, i.e. e.g. Fig. 6."
    )
    assert len(sentences(abbrev_spec)) == 1, f"CS/math abbrevs shattered sentence: {sentences(abbrev_spec)}"
    e_ab, _ = lint_text(abbrev_spec, register="spec")
    assert not e_ab, f"CS/math abbrevs false-failed spec: {e_ab}"

    split_no_p = "The answer is no. Start over. Let the probability be p. Compute the log."
    assert len(sentences(split_no_p)) == 4, f"Sentence-final no./p. merged: {sentences(split_no_p)}"
    assert len(sentences("We support Python, Rust, etc. Next we benchmark.")) == 2
    assert len(sentences("Python, Rust, etc. are supported here.")) == 1
    assert sentences('"Watch this." Then we run.') == ['"Watch this."', "Then we run."]
    assert words("naïve résumé 3.14 v0.3.0") == ["naïve", "résumé", "3.14", "v0.3.0"]

    # 16. Regression: --register spoken with :::guide & <div data-register="guide"> in stdin + --pedantic JSON
    hijack_stdin = ":::guide\nWe use input/output; bad.\n<div data-register=\"guide\">Also foo/bar; bad.</div>\n"
    e_hk_md, _ = lint_markdown(hijack_stdin, default_register="spoken", respect_directives=False)
    assert len([i for i in e_hk_md if i.rule == "slash"]) == 2, f"spoken flipped to guide on :::guide: {e_hk_md}"
    assert len([i for i in e_hk_md if i.rule == "semicolon"]) == 2, f"spoken missed semicolons: {e_hk_md}"

    # CLI test for --register spoken on stdin + --pedantic --format json + --no-directives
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

        # Verify --pedantic JSON returns Tier-2 advisories cleanly
        adv_file = Path(tmp) / "adv.md"
        adv_file.write_text("The loss landscape has one pivotal basin.\n", encoding="utf-8")
        import io
        from contextlib import redirect_stdout

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main([str(adv_file), "--pedantic", "--format", "json"])
        assert rc == 0, f"Expected exit 0 for Tier-2 advisory file, got {rc}"
        adv_json = json.loads(buf.getvalue())
        assert adv_json["errorCount"] == 0 and adv_json["advisoryCount"] >= 2, f"Missing Tier-2 JSON advisories: {adv_json}"

        # Verify --register spoken via stdin does NOT flip on :::guide or <div data-register="guide">
        saved_stdin = sys.stdin
        try:
            sys.stdin = io.StringIO(hijack_stdin)
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc2 = main(["--register", "spoken", "--format", "json", "-"])
            assert rc2 == 1, f"Expected exit 1 on spoken stdin hijack test, got {rc2}"
            hk_json = json.loads(buf2.getvalue())
            assert hk_json["errorCount"] >= 4, f"Spoken stdin flipped to guide: {hk_json}"

            sys.stdin = io.StringIO(":::guide\nWe use input/output; bad.\n")
            buf3 = io.StringIO()
            with redirect_stdout(buf3):
                rc3 = main(["--register", "spoken", "--no-directives", "--stdin", "--json"])
            assert rc3 == 1, f"Expected exit 1 on --no-directives --stdin --json, got {rc3}"
            nd_json = json.loads(buf3.getvalue())
            assert nd_json["errorCount"] >= 2, f"--no-directives missed spoken errors: {nd_json}"
        finally:
            sys.stdin = saved_stdin

    print("lint_style.py self-test: PASS (16/16 suites)")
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
    ap.add_argument(
        "--no-directives",
        action="store_true",
        help="Ignore :::fences, YAML frontmatter, and HTML data-register directives; lint as plain prose",
    )
    ap.add_argument("--stdin", action="store_true", help="Read input from stdin (equivalent to passing '-')")
    ap.add_argument("--pedantic", action="store_true", help="Include advisory notices in output")
    ap.add_argument("--format", choices=("text", "json"), default="text", help="Output format (default: text)")
    ap.add_argument("--json", action="store_true", dest="json_flag", help="Shorthand for --format json")
    ap.add_argument("--self-test", action="store_true", help="Run built-in verification suite and exit")
    args = ap.parse_args(argv)

    if args.self_test:
        return _run_self_test()

    out_format = "json" if args.json_flag else args.format
    use_stdin = args.stdin or args.paths == ["-"]

    results: list[tuple[str, list[LintIssue], list[LintIssue]]] = []
    if use_stdin:
        raw_stdin = sys.stdin.read()
        reg = "guide" if args.register == "auto" else args.register
        respect_directives = (args.register == "auto") and (not args.no_directives)
        if args.no_directives:
            e, a = lint_text(raw_stdin, register=reg)
        elif respect_directives and ("<html" in raw_stdin.lower() or "data-register=" in raw_stdin):
            e, a = lint_html(raw_stdin, default_register=reg, respect_directives=True)
        else:
            e, a = lint_markdown(raw_stdin, default_register=reg, respect_directives=respect_directives)
        results.append(("<stdin>", e, a))
    else:
        paths = collect_paths(args.paths)
        if not paths:
            print("No Markdown or HTML files found.", file=sys.stderr)
            return 2
        for path in paths:
            e, a = lint_file(path, register=args.register, no_directives=args.no_directives)
            results.append((str(path), e, a))

    total_errors = sum(len(e) for _, e, _ in results)
    total_advisories = sum(len(a) for _, _, a in results)

    if out_format == "json":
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
