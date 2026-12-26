#!/usr/bin/env python3
"""Deterministic three-register style linter for HTML, Markdown, and spoken prose.

Registers
  spec   : definitions, invariants, preconditions, rules, and checkpoint answers.
           ASD-STE100 STE-lite: max 25 words/sentence, max 6 sentences/paragraph,
           no semicolons/em dashes/prose slashes. Hard errors. Vague subject
           pronouns and isolated style words are advisory.
  step   : ordered procedural instructions. Max 20 words/sentence. Hard errors.
  guide  : ISO 24495-1 plain-language narrative, framing, and checkpoint questions.
           Multiword Tier-1 boilerplate is a hard error; length, punctuation,
           vague subject pronouns, and vocabulary checks are advisory.
  spoken : presenter-voice video scripts and TTS lines. Em dashes, contractions, and
           conversational starts are allowed; semicolons, ALL slashes, raw SSML,
           display [audio tags], multiword Tier-1 boilerplate, and stiff essay
           transitions are hard errors. Isolated and excess style words are advisory.

Usage
  python3 lint_style.py lesson.html --pedantic
  python3 lint_style.py path/to/dir --register auto --format json
  python3 lint_style.py script-prose.md --register spoken --no-directives
  python3 lint_style.py --register spec - < definitions.txt
  python3 lint_style.py --changed --spine spine.json
  python3 lint_style.py --explain tier1-slop
  python3 lint_style.py docs/ --suggest --summary
  python3 lint_style.py --self-test

Exit codes: 0 = zero hard errors, 1 = hard errors found, 2 = invalid usage / no inputs.
Uses only the Python 3.9+ standard library.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import glob
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata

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
VALID_REGISTER_VALUES = set(REGISTERS) | set(REGISTER_ALIASES)
VALID_DIRECTIVE_KINDS = VALID_REGISTER_VALUES | {"checkpoint"}

SPEC_LIMIT = 25
STEP_LIMIT = 20
GUIDE_LIMIT = 25
SPOKEN_WARN_LIMIT = 30
MAX_PARAGRAPH_SENTENCES = 6

# Tier 1: multiword editorial boilerplate / deadweight with zero technical collisions.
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

# Isolated style words: advisory in every register. These often appear in
# legitimate technical or factual contexts, so they prompt review instead of
# failing hard. NOTE: verb util[sz](e|es|ed|ing) intentionally exempts noun
# "utilization" (e.g. CPU utilization, cache utilization).
TIER1_WORD_ADVISORY_PATTERNS: tuple[str, ...] = (
    r"\bdelv(?:e|es|ed|ing)\b",
    r"\btapestr(?:y|ies)\b",
    r"\btestament\b",
    r"\butili[sz](?:e|es|ed|ing)\b",
    r"\bvibrant\b",
    r"\bboast(?:s|ed|ing)?\b",
    r"\bseamlessly\b",
    r"\bever-evolving\b",
    r"\bgame-chang(?:er|ing)\b",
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
TIER1_WORD_ADVISORY_RE = re.compile("|".join(TIER1_WORD_ADVISORY_PATTERNS), re.I)
TIER1_SPOKEN_RE = re.compile("|".join(TIER1_SPOKEN_PATTERNS), re.I)
TIER2_ADVISORY_RE = re.compile("|".join(TIER2_ADVISORY_PATTERNS), re.I)

# Plain replacements for --suggest, parallel to TIER1_SLOP_PATTERNS.
TIER1_SLOP_PLAIN: tuple[str, ...] = (
    "explain (or: describe, show)",
    "note",
    "note",
    "note",
    "delete",
    "delete",
    "state the actual condition",
    "start",
    "state the fact",
)

# Base forms for isolated style-word suggestions (inflections resolved by suffix strip).
TIER2_PLAIN = {
    "delve": "discuss",
    "tapestry": "a concrete description",
    "testament": "evidence",
    "utilize": "use",
    "vibrant": "a concrete detail",
    "boast": "state the fact",
    "seamlessly": "delete",
    "ever-evolving": "changing",
    "game-changer": "a major improvement",
    "underscore": "emphasize",
    "landscape": "field",
    "scaffolding": "structure",
    "paradigm": "model",
    "ratchet": "tighten",
    "flywheel": "feedback loop",
    "enhance": "improve",
    "leverage": "use",
    "pivotal": "key",
    "crucial": "important",
    "foster": "support",
    "showcase": "show",
    "intricate": "detailed",
    "comprehensive": "complete",
    "meticulous": "careful",
    "realm": "area",
    "nuanced": "subtle",
    "notably": "in particular",
    "in order to": "to",
    "north star": "goal",
    "serves as": "is",
    "stands as": "is",
}

TRANSITION_PLAIN = {
    "furthermore": "also",
    "moreover": "also",
    "additionally": "also",
    "in conclusion": "to wrap up",
    "to summarize": "in short",
}


def _isolated_word_hits(plain: str) -> list[re.Match[str]]:
    """Return isolated style-word matches outside hard Tier-1 boilerplate spans."""
    hard_spans = [hit.span() for hit in TIER1_SLOP_RE.finditer(plain)]
    return [
        hit
        for hit in TIER1_WORD_ADVISORY_RE.finditer(plain)
        if not any(hit.start() < end and start < hit.end() for start, end in hard_spans)
    ]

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


# ---------------------------------------------------------------------------
# Optional spine glossary (--spine PATH): validation + terminology advisory
# ---------------------------------------------------------------------------

GLOSSARY_ENTRY_KEYS = {"conceptId", "preferred", "aliases", "spoken", "definition"}
_GLOSSARY: list[dict] = []
_SPINE_CONTEXT: dict[str, str | None] = {"depth": None, "entry_profile": None}


def load_spine(path: Path) -> tuple[list[str], list[dict], dict[str, str | None]]:
    """Validate and load the optional glossary plus learner context from a version 1 spine.

    Older spines without depth, entry_profile, or glossary stay valid. Facts,
    models, and learner settings remain the spine owner's (Episteme) concern.
    """
    context: dict[str, str | None] = {"depth": None, "entry_profile": None}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"cannot read JSON ({exc})"], [], context
    if not isinstance(data, dict):
        return ["root must be a JSON object"], [], context
    for key in ("depth", "entry_profile"):
        val = data.get(key)
        if isinstance(val, str) and val.strip():
            context[key] = val.strip()
    glossary = data.get("glossary")
    if glossary is None:
        return [], [], context
    errs: list[str] = []
    entries: list[dict] = []
    if not isinstance(glossary, list):
        return ["glossary: must be a list"], entries, context
    concepts = data.get("concepts")
    known = (
        {c["id"] for c in concepts if isinstance(c, dict) and isinstance(c.get("id"), str)}
        if isinstance(concepts, list)
        else None
    )
    names: dict[str, tuple[int, str]] = {}
    for i, item in enumerate(glossary):
        w = f"glossary[{i}]"
        if not isinstance(item, dict):
            errs.append(f"{w}: must be an object")
            continue
        for key in item:
            if key not in GLOSSARY_ENTRY_KEYS:
                errs.append(f"{w}.{key}: unexpected key")
        cid = item.get("conceptId")
        if not isinstance(cid, str) or not cid.strip():
            errs.append(f"{w}.conceptId: non-empty string required")
        elif known is not None and cid not in known:
            errs.append(f"{w}.conceptId: unknown concept {cid!r}")
        collected: list[tuple[str, str]] = []
        pref = item.get("preferred")
        if not isinstance(pref, str) or not pref.strip():
            errs.append(f"{w}.preferred: non-empty string required")
        else:
            collected.append(("preferred", pref))
        for key in ("spoken", "definition"):
            if key in item:
                val = item.get(key)
                if not isinstance(val, str) or not val.strip():
                    errs.append(f"{w}.{key}: non-empty string required")
        if "aliases" in item:
            aliases = item.get("aliases")
            if not isinstance(aliases, list):
                errs.append(f"{w}.aliases: must be a list of non-empty strings")
            else:
                for j, alias in enumerate(aliases):
                    if not isinstance(alias, str) or not alias.strip():
                        errs.append(f"{w}.aliases[{j}]: non-empty string required")
                    else:
                        collected.append((f"aliases[{j}]", alias))
        for field, name in collected:
            norm = unicodedata.normalize("NFKC", name).strip().casefold()
            prior = names.get(norm)
            if prior is not None and prior[0] != i:
                errs.append(
                    f"{w}.{field}: name {name!r} conflicts with "
                    f"glossary[{prior[0]}].{prior[1]} (case-insensitive)"
                )
            elif prior is None:
                names[norm] = (i, f"{field} {name!r}")
        entries.append(item)
    return errs, entries, context


def set_glossary(entries: list[dict] | None) -> None:
    """Set the active glossary for API callers (mirrors the CLI --spine option)."""
    _GLOSSARY[:] = entries or []


def _norm_glossary_name(name: str) -> str:
    """Normalize a glossary name for identity comparison (NFKC + casefold)."""
    return unicodedata.normalize("NFKC", name).strip().casefold()


def _terminology_advisories(plain: str, reg: str, line_no: int) -> list[LintIssue]:
    """Flag explicit glossary aliases in visible prose; code/URLs/math/UI/markup are already masked."""
    if not _GLOSSARY:
        return []
    out: list[LintIssue] = []
    for entry in _GLOSSARY:
        spoken = entry.get("spoken")
        suggested = spoken if reg == "spoken" and spoken else entry.get("preferred", "")
        if not suggested:
            continue
        # Whole-word spans of the target form: a candidate match inside one of these
        # spans is the target form itself, not a stray alias.
        target_spans = [
            m.span()
            for m in re.finditer(r"(?<!\w)" + re.escape(suggested) + r"(?!\w)", plain, re.I)
        ]
        terms: list[tuple[str, str]] = [("alias", a) for a in entry.get("aliases") or []]
        if reg == "spoken" and spoken:
            terms.append(("preferred", entry.get("preferred", "")))
        for kind, term in terms:
            if not term:
                continue
            if _norm_glossary_name(term) == _norm_glossary_name(suggested):
                continue
            matches = list(re.finditer(r"(?<!\w)" + re.escape(term) + r"(?!\w)", plain, re.I))
            if not any(
                not any(ts <= m.start() and m.end() <= te for ts, te in target_spans)
                for m in matches
            ):
                continue
            label = "spoken form" if reg == "spoken" and spoken else "preferred term"
            out.append(
                LintIssue(
                    line=line_no,
                    register=reg,
                    severity="advisory",
                    rule="terminology",
                    message=(
                        f"Use the {label} '{suggested}' for {entry.get('conceptId')} "
                        f"instead of {kind} '{term}'."
                    ),
                    snippet=term,
                )
            )
    return out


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

    for hit in _isolated_word_hits(plain):
        advisories.append(
            LintIssue(
                line=line_no,
                register=reg,
                severity="advisory",
                rule="tier2-advisory",
                message=f"Check context for isolated style word '{hit.group(0)}'; prefer a plain term.",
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

    advisories.extend(_terminology_advisories(plain, reg, line_no))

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

    for hit in _isolated_word_hits(plain):
        emit(
            "advisory",
            "tier2-advisory",
            f"Check context for isolated style word '{hit.group(0)}'; prefer a plain term.",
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

    # 3b. Glossary terminology review (visible prose only; masked spans are gone)
    advisories.extend(_terminology_advisories(plain, reg, line_no))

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
                emit("advisory", "vague-subject-spec", f"Name the subject instead of bare '{first}'.", sent)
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
    # Stack of active `:::` callouts: list of [kind, checkpoint_part, open_line]
    callout_stack: list[list[str | int | None]] = []

    para_lines: list[str] = []
    para_reg: str | None = None
    para_line = 0
    in_list_item = False

    def active_callout_reg() -> str:
        if not respect_directives or not callout_stack:
            return default_reg
        kind, cp_part, _ = callout_stack[-1]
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
                if s == ":::":
                    if callout_stack:
                        callout_stack.pop()
                    else:
                        errors.append(
                            LintIssue(
                                line=line_no,
                                register=active_callout_reg(),
                                severity="error",
                                rule="directive-stray",
                                message="Stray closing ':::' with no open directive.",
                                snippet=s[:110],
                            )
                        )
                else:
                    m = re.fullmatch(r":::\s*([A-Za-z][A-Za-z-]*)", s)
                    if m:
                        kind = m.group(1).lower()
                        if kind in VALID_DIRECTIVE_KINDS:
                            callout_stack.append([kind, None, line_no])
                        else:
                            errors.append(
                                LintIssue(
                                    line=line_no,
                                    register=active_callout_reg(),
                                    severity="error",
                                    rule="directive-unknown",
                                    message=(
                                        f"Unknown ::: directive '{kind}'. Use spec, step, guide, "
                                        "spoken, checkpoint, or a known alias."
                                    ),
                                    snippet=s[:110],
                                )
                            )
                            callout_stack.append([kind, None, line_no])
                    else:
                        errors.append(
                            LintIssue(
                                line=line_no,
                                register=active_callout_reg(),
                                severity="error",
                                rule="directive-malformed",
                                message=(
                                    f"Malformed ::: directive '{s}'. Use ':::spec', ':::step', "
                                    "':::guide', ':::spoken', ':::checkpoint', or a closing ':::'."
                                ),
                                snippet=s[:110],
                            )
                        )
                        prefix = re.match(r"^:::\s*([A-Za-z][A-Za-z-]*)", s)
                        if prefix:
                            callout_stack.append([prefix.group(1).lower(), None, line_no])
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
    if respect_directives:
        for kind, _, open_line in callout_stack:
            errors.append(
                LintIssue(
                    line=int(open_line or 1),
                    register=canonical_register(str(kind), default_reg),
                    severity="error",
                    rule="directive-unclosed",
                    message=f"Unclosed ::: directive '{kind}'; add a closing ':::'.",
                )
            )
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
        self.errors: list[LintIssue] = []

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

        if (
            self.respect_directives
            and "data-register" in attr_map
            and self._active_skip() is None
            and lint_flag != "ignore"
            and tag not in _HTML_SKIP_TAGS
        ):
            if explicit_reg.lower() not in VALID_REGISTER_VALUES:
                self.errors.append(
                    LintIssue(
                        line=self.getpos()[0],
                        register=self._current_reg(),
                        severity="error",
                        rule="data-register-invalid",
                        message=(
                            f"Invalid data-register value '{attr_map['data-register']}'. "
                            "Use spec, step, guide, spoken, or a known alias."
                        ),
                    )
                )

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

    errors: list[LintIssue] = list(parser.errors)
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


_CHANGED_SUFFIXES = (".md", ".html", ".htm")


def collect_git_changed(cwd: Path | None = None) -> list[Path] | None:
    """Return changed .md/.html/.htm files per git (staged, unstaged, untracked).

    Uses NUL-separated porcelain so paths with spaces survive. Deleted, ignored,
    and unchanged files are skipped. Returns None when git is unavailable or the
    directory is not a repository.
    """
    base = (cwd or Path.cwd()).resolve()
    try:
        proc = subprocess.run(
            ["git", "-c", "core.quotepath=off", "status", "--porcelain", "-z", "--untracked-files=all"],
            cwd=base,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    files: list[Path] = []
    tokens = proc.stdout.split("\0")
    i = 0
    while i < len(tokens):
        entry = tokens[i]
        if len(entry) > 3:
            status, raw_path = entry[:2], entry[3:]
            if "R" in status or "C" in status:  # rename/copy: destination is the next token
                i += 1
                if i < len(tokens):
                    raw_path = tokens[i]
            if "D" not in status and raw_path and raw_path.lower().endswith(_CHANGED_SUFFIXES):
                candidate = base / raw_path
                if candidate.is_file():
                    files.append(candidate)
        i += 1
    return files


# ---------------------------------------------------------------------------
# --explain RULE, --suggest, and --summary support
# ---------------------------------------------------------------------------

# rule id -> (severity line, why, action)
EXPLAIN_CATALOG: dict[str, tuple[str, str, str]] = {
    "tier1-slop": (
        "error in all registers",
        "Multiword editorial boilerplate such as 'delve into', 'it is important to note', "
        "'in today's fast-paced world', 'embark on a journey', or 'serves as a testament'.",
        "Replace the phrase with a plain verb (explain, show, note) or delete it; keep any fact it introduces.",
    ),
    "tier2-advisory": (
        "advisory in all registers",
        "Isolated style words (utilize, tapestry, vibrant, testament, boast, seamlessly, ever-evolving, "
        "game-changer) and excess style words (landscape, leverage, paradigm, pivotal, crucial, showcase, meticulous).",
        "Review in context. Keep the word when it is a precise technical term; otherwise replace it "
        "with a plain alternative (utilize -> use, leverage -> use).",
    ),
    "tier1-spoken-transition": (
        "error in spoken; advisory in spec, step, and guide",
        "Formal written transitions (furthermore, moreover, additionally, in conclusion, to summarize) "
        "that sound stiff when read aloud.",
        "Drop the transition or replace it with a spoken phrase such as 'also', 'so', or 'to wrap up'.",
    ),
    "semicolon": (
        "error in spec, step, and spoken; advisory in guide",
        "Semicolons join clauses that strict prose should separate.",
        "Replace the semicolon with a period, a comma, or (spoken) an em dash.",
    ),
    "dash": (
        "error in spec and step; advisory in guide; allowed in spoken",
        "Em dashes and spaced en dashes in written prose.",
        "Use a period or a comma instead.",
    ),
    "slash": (
        "error in spec, step, and spoken; advisory in guide",
        "Slash tokens such as 'input/output' that compress a relation into punctuation. "
        "Allowlisted tokens (I/O, TCP/IP, units like 10 GB/s) pass.",
        "Spell out the relation with 'and', 'or', or a period.",
    ),
    "sentence-length-step": (
        "error in step",
        "A procedural sentence longer than 20 words.",
        "Split the step into two steps or remove filler words.",
    ),
    "sentence-length-spec": (
        "error in spec",
        "A strict-text sentence longer than 25 words.",
        "Split the sentence or cut filler words.",
    ),
    "sentence-length-guide": (
        "advisory in guide",
        "A plain-language sentence longer than 25 words.",
        "Split the sentence or shorten it.",
    ),
    "sentence-length-spoken": (
        "advisory in spoken display text",
        "A spoken line longer than 30 words, which strains caption reading.",
        "Split the beat into shorter lines.",
    ),
    "paragraph-length-spec": (
        "error in spec",
        "A spec paragraph with more than 6 sentences.",
        "Split the paragraph or merge related sentences.",
    ),
    "paragraph-length-guide": (
        "advisory in guide",
        "A guide paragraph with more than 6 sentences.",
        "Split the paragraph.",
    ),
    "question-fragment": (
        "error in spec; advisory in guide",
        "A question immediately followed by a short fragment ('Why? Because...'), "
        "which reads as an incomplete sentence.",
        "Merge the fragment into a full sentence.",
    ),
    "vague-subject-spec": (
        "advisory in spec",
        "A sentence that starts with a bare 'It', 'They', or demonstrative ('This is...', "
        "\"That's wrong.\") without naming the referent.",
        "Name the subject ('This bound...', 'These runs...') or replace the pronoun.",
    ),
    "vague-subject-guide": (
        "advisory in guide",
        "A sentence that starts with a bare 'It', 'They', or demonstrative without a clear referent.",
        "Check what the pronoun refers to and name it.",
    ),
    "tts-ssml-speak": (
        "error in spoken",
        "Raw <speak> SSML tags leaked into text.",
        "Remove the SSML wrapper and keep plain text.",
    ),
    "tts-ssml-break": (
        "error in spoken",
        "Raw <break> SSML in display text, or <break> on ElevenLabs v3/v4 which do not support it.",
        "Use [pause] or punctuation instead of <break>.",
    ),
    "display-audio-tag": (
        "error in spoken display text",
        "Bracketed audio stage directions such as [pause] or [warmly, softly] in display text.",
        "Move the tag into ttsText.",
    ),
    "directive-unknown": (
        "error in Markdown",
        "A ::: fence with an unknown kind, such as :::bogus.",
        "Use spec, step, guide, spoken, checkpoint, or a known alias.",
    ),
    "directive-malformed": (
        "error in Markdown",
        "A ::: opener that does not match the ':::kind' form.",
        "Write the opener as :::spec, :::step, :::guide, or :::spoken.",
    ),
    "directive-stray": (
        "error in Markdown",
        "A closing ':::' with no open directive.",
        "Remove the stray closer or open a block before it.",
    ),
    "directive-unclosed": (
        "error in Markdown",
        "A ::: block that never closes.",
        "Add a closing ':::' line after the block.",
    ),
    "data-register-invalid": (
        "error in HTML",
        "A data-register attribute value that is not a known register or alias.",
        "Use spec, step, guide, spoken, or a known alias.",
    ),
    "lede-length": (
        "advisory in Markdown frontmatter",
        "A frontmatter lede longer than the 25-word guide target.",
        "Shorten the lede to one line of at most 25 words.",
    ),
    "terminology": (
        "advisory when --spine PATH is given",
        "Prose uses an explicit glossary alias instead of the spine's preferred term "
        "(or spoken form in spoken text).",
        "Replace the alias with the preferred term, or the spoken form for spoken text; "
        "keep intentional synonyms with a reason.",
    ),
}


def explain_rule(rule: str) -> str | None:
    """Return an actionable explanation for a rule ID, or None for unknown IDs."""
    entry = EXPLAIN_CATALOG.get(rule.strip().lower())
    if entry is None:
        return None
    severity, why, action = entry
    return f"{rule.strip().lower()}\n  severity: {severity}\n  why: {why}\n  action: {action}"


def _frag_of(msg: str) -> str:
    m = re.search(r"'([^']*)'", msg)
    return m.group(1) if m else ""


def _simple(
    issue: LintIssue,
    original: str,
    candidate: str,
    rationale: str,
    confidence: str = "high",
    span: str | None = None,
    preconditions: str | None = None,
) -> dict[str, str]:
    return {
        "span": span if span is not None else original,
        "rule": issue.rule,
        "original": original,
        "candidate": candidate,
        "rationale": rationale,
        "confidence": confidence,
        "preconditions": preconditions
        or "Check the edited sentence still reads correctly; keep technical terms and verified facts intact.",
    }


def _suggestion_for(issue: LintIssue) -> dict[str, str] | None:
    """Build a non-mutating rewrite candidate for one issue, or None when withheld."""
    rule = issue.rule
    frag = _frag_of(issue.message)
    if rule == "terminology":
        quoted = re.findall(r"'([^']*)'", issue.message)
        if len(quoted) >= 2:
            target, alias = quoted[-2], quoted[-1]
            return _simple(
                issue,
                alias,
                target,
                "Match the spine glossary naming.",
                span=alias,
                preconditions="Intentional synonyms are legitimate; keep the alias when it names the concept accurately.",
            )
    if rule == "semicolon":
        return _simple(issue, ";", "a period or comma", "Strict prose avoids semicolons.")
    if rule == "dash":
        return _simple(issue, "\u2014", "a period or comma", "Written prose uses periods or commas.")
    if rule == "slash":
        return _simple(
            issue, frag, frag.replace("/", " and "),
            "Spell the relation out in words.", confidence="medium",
        )
    if rule == "tier1-slop":
        cand = next(
            (p for pat, p in zip(TIER1_SLOP_PATTERNS, TIER1_SLOP_PLAIN) if re.fullmatch(pat, frag, re.I)),
            "plain phrasing",
        )
        return _simple(issue, frag, cand, "Boilerplate adds no technical meaning.", confidence="medium")
    if rule == "tier1-spoken-transition":
        return _simple(
            issue, frag, TRANSITION_PLAIN.get(frag.lower(), "delete"),
            "Stiff written transitions break spoken cadence.", confidence="medium",
        )
    if rule == "tier2-advisory":
        key = frag.lower()
        cand = TRANSITION_PLAIN.get(key) or TIER2_PLAIN.get(key)
        if cand is None:
            for suffix in ("ing", "ed", "es", "s"):
                if key.endswith(suffix) and key[: -len(suffix)] in TIER2_PLAIN:
                    cand = TIER2_PLAIN[key[: -len(suffix)]]
                    break
        return _simple(
            issue, frag, cand or "a plain term",
            "Prefer a plain term unless the word is technical.", confidence="low",
        )
    if rule in ("vague-subject-spec", "vague-subject-guide"):
        return _simple(
            issue, issue.snippet or frag, "", "Name the subject explicitly.",
            confidence="low",
            preconditions="The referent is context-dependent; rewrite by hand after checking meaning.",
        )
    if rule == "tts-ssml-speak":
        return _simple(issue, "<speak>", "plain text without SSML tags", "Remove the SSML wrapper.")
    if rule == "tts-ssml-break":
        return _simple(issue, "<break>", "[pause] or punctuation", "ElevenLabs v3/v4 do not support <break>.")
    if rule == "display-audio-tag":
        return _simple(issue, "[audio tag]", "move the tag into ttsText", "Bracketed stage directions belong in ttsText.")
    if rule == "directive-unknown":
        return _simple(issue, frag, "spec, step, guide, spoken, or checkpoint", "Use a known directive kind.")
    if rule == "directive-malformed":
        return _simple(issue, frag, ":::spec form", "Match the ':::kind' opener form.")
    if rule == "directive-stray":
        return _simple(issue, ":::", "remove the stray closer", "A closer needs an opener.")
    if rule == "directive-unclosed":
        return _simple(issue, ":::", "add a closing ':::'", "Close every open directive.")
    if rule == "data-register-invalid":
        return _simple(issue, frag, "spec (or step, guide, spoken)", "Use a known register value.")
    return None


def issue_to_dict(item: LintIssue, *, suggest: bool = False) -> dict[str, object]:
    out = item.to_dict()
    if suggest:
        s = _suggestion_for(item)
        if s:
            out["suggestion"] = s
    return out


def _rule_counts(results: list[tuple[str, list[LintIssue], list[LintIssue]]]) -> tuple[Counter, Counter]:
    errs: Counter = Counter()
    advs: Counter = Counter()
    for _, e, a in results:
        for i in e:
            errs[i.rule] += 1
        for i in a:
            advs[i.rule] += 1
    return errs, advs


def build_summary(results, total_errors: int, total_advisories: int) -> dict[str, object]:
    errs, advs = _rule_counts(results)
    order = lambda counter: dict(sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])))
    return {
        "fileCount": len(results),
        "errorCount": total_errors,
        "advisoryCount": total_advisories,
        "errors": order(errs),
        "advisories": order(advs),
    }


def print_summary(results, total_errors: int, total_advisories: int, *, pedantic: bool) -> None:
    errs, advs = _rule_counts(results)
    order = lambda counter: ", ".join(f"{r}={n}" for r, n in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])))
    head = f"Summary: {len(results)} file(s), {total_errors} error(s)"
    if pedantic:
        head += f", {total_advisories} advisory notice(s)"
    print(head)
    print("  errors: " + (order(errs) or "none"))
    if pedantic:
        print("  advisories: " + (order(advs) or "none"))


def _print_suggestion(item: LintIssue) -> None:
    s = _suggestion_for(item)
    if s:
        cand = s["candidate"] or "rewrite by hand"
        print(f"    -> suggest ({s['confidence']}): {cand}  [{s['rationale']}]")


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

    # 2. Tier-1 multiword boilerplate hard errors; isolated style words are advisory
    slop_samples = [
        ("We delve into gradient descent.", "guide"),
        ("We **delve into** gradient descent.", "guide"),
        ("It is **important** to note that caches expire.", "spec"),
        ("It's important to note that caches expire.", "spoken"),
        ("In today’s fast-paced world, latency matters.", "spoken"),
        ("That result serves as a testament to scale.", "spec"),
        ("It is worth noting that caches expire.", "spec"),
        ("It should be noted that caches expire.", "spec"),
        ("Needless to say, caches expire.", "spec"),
        ("At the end of the day, caches expire.", "spec"),
        ("We embark on a journey through sorting.", "guide"),
        ("The shift stands as a beacon for stability.", "spec"),
    ]
    for sample, reg in slop_samples:
        e, _ = lint_text(sample, register=reg)
        assert any(i.rule == "tier1-slop" for i in e), f"Expected tier1-slop for {sample!r} ({reg}), got {e}"
    for form in ("delve", "delves", "delved", "delving"):
        e, _ = lint_text(f"We {form} into the bound.", register="spec")
        assert any(i.rule == "tier1-slop" for i in e), f"Expected hard '{form} into', got {e}"

    isolated_samples = [
        ("We delve carefully through the proof.", "guide", "delve"),
        ("This architecture utilizes sparse matrices.", "spec", "utilizes"),
        ("The rich tapestry of neural layers.", "guide", "tapestry"),
        ("That result is a testament to scale.", "spec", "testament"),
        ("The kernel boasted strong throughput.", "guide", "boasted"),
        ("The vibrant display updates quickly.", "guide", "vibrant"),
        ("The solver works seamlessly.", "guide", "seamlessly"),
        ("The ever-evolving API changes.", "guide", "ever-evolving"),
        ("This tool is a game-changer.", "guide", "game-changer"),
    ]
    for sample, reg, word in isolated_samples:
        e, a = lint_text(sample, register=reg)
        assert not any(i.rule == "tier1-slop" for i in e), f"Isolated {word!r} hard-failed: {e}"
        assert any(
            i.rule == "tier2-advisory" and word in i.message.lower() for i in a
        ), f"Expected advisory for isolated {word!r}, got {a}"

    e_sp_adv, w_sp_adv = check_spoken_prose("We utilize this bound.", "S01-ADV", is_tts=False)
    assert not e_sp_adv and w_sp_adv, f"Spoken isolated word should be advisory: {e_sp_adv}, {w_sp_adv}"
    e_sp_hard, _ = check_spoken_prose("We delve into this bound.", "S01-HARD", is_tts=False)
    assert e_sp_hard, "Spoken 'delve into' should stay a hard error"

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
    e, a = lint_text(bad_spec, register="spec")
    rules = {i.rule for i in e}
    assert {"semicolon", "dash", "slash"} <= rules, f"Missing spec rules: {rules}"
    assert not any(i.rule == "vague-subject-spec" for i in e), f"Vague pronoun must be advisory: {e}"
    assert any(i.rule == "vague-subject-spec" for i in a), f"Missing vague-subject-spec advisory: {a}"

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
    e_ifn, a_ifn = lint_html(inline_fn_html)
    assert {"semicolon", "slash", "dash"} <= {i.rule for i in e_ifn}, (
        f"Inline spec span dropped: {e_ifn}"
    )
    assert any(i.rule == "vague-subject-spec" for i in a_ifn), (
        f"Inline spec span vague pronoun advisory dropped: {a_ifn}"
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
    e_bv, a_bv = lint_text(bad_vague, register="spec")
    assert not e_bv, f"Vague pronouns should not hard-fail spec: {e_bv}"
    assert len([i for i in a_bv if i.rule == "vague-subject-spec"]) == 3, (
        f"Expected 3 vague-subject-spec advisories, got: {a_bv}"
    )

    bq_md = ":::spec\n> _It_ fails silently.\n:::\n"
    e_bq, a_bq = lint_markdown(bq_md)
    assert not e_bq, f"Blockquote vague pronoun should be advisory: {e_bq}"
    assert any(i.rule == "vague-subject-spec" for i in a_bq), f"Blockquote/_It_ missed: {a_bq}"

    # 14. Regression: HTML <br>, headings, table cells (prose vs short labels)
    br_html = '<div data-register="spec">First sentence.<br>Second sentence.<br>It fails;<br>delve into</div>'
    e_br, a_br = lint_html(br_html)
    assert {"semicolon", "tier1-slop"} <= {i.rule for i in e_br}, (
        f"<br> glued words/sentences: {e_br}"
    )
    assert any(i.rule == "vague-subject-spec" for i in a_br), f"<br> vague pronoun advisory missed: {a_br}"

    heading_table_html = (
        '<section data-register="spec">'
        "<h2>Delving into the Vibrant Tapestry</h2>"
        "<table><tr><th>Input / Output</th><td>—</td>"
        "<td>We delve into this; input/output—broken.</td></tr></table>"
        "</section>"
    )
    e_ht, a_ht = lint_html(heading_table_html)
    ht_rules = [i.rule for i in e_ht]
    assert ht_rules.count("tier1-slop") == 2, f"Heading/table Tier-1 boilerplate missed: {e_ht}"
    assert {"semicolon", "slash", "dash"} <= set(ht_rules), f"Prose <td> spec errors missed: {e_ht}"
    assert len([i for i in a_ht if "isolated style word" in i.message]) == 2, (
        f"Heading isolated word advisories missed: {a_ht}"
    )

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

    # 17. Markdown ::: directive validation (unknown, malformed, unclosed, stray)
    e_unk, _ = lint_markdown(":::bogus\nPlain text.\n:::\n")
    unk = [i for i in e_unk if i.rule == "directive-unknown"]
    assert len(unk) == 1 and unk[0].severity == "error" and unk[0].line == 1, (
        f"Unknown directive not reported once on line 1: {e_unk}"
    )
    assert not any(i.rule in ("directive-stray", "directive-unclosed") for i in e_unk), (
        f"Unknown directive recovery unbalanced: {e_unk}"
    )

    e_mal, _ = lint_markdown("Intro.\n:::spec extra\nPlain text.\n:::\n")
    mal = [i for i in e_mal if i.rule == "directive-malformed"]
    assert len(mal) == 1 and mal[0].line == 2, f"Malformed directive line 2 missed: {e_mal}"
    assert not any(i.rule == "directive-stray" for i in e_mal), f"Malformed opener recovery failed: {e_mal}"

    e_mal2, _ = lint_markdown("::::\nPlain text.\n")
    assert any(i.rule == "directive-malformed" and i.line == 1 for i in e_mal2), (
        f"Malformed colon run missed: {e_mal2}"
    )

    e_unc, _ = lint_markdown("Intro.\n\n:::spec\nUse the bound.\n")
    unc = [i for i in e_unc if i.rule == "directive-unclosed"]
    assert len(unc) == 1 and unc[0].line == 3 and unc[0].severity == "error", (
        f"Unclosed directive line 3 missed: {e_unc}"
    )

    e_stray, _ = lint_markdown("Plain text.\n:::\n")
    stray = [i for i in e_stray if i.rule == "directive-stray"]
    assert len(stray) == 1 and stray[0].line == 2 and stray[0].severity == "error", (
        f"Stray closing directive line 2 missed: {e_stray}"
    )

    fenced_bad_md = "```markdown\n:::bogus\n:::\n```\n\nPlain text.\n"
    e_fence, _ = lint_markdown(fenced_bad_md)
    assert not e_fence, f"Fenced code directive false-failed: {e_fence}"

    e_ignored_dir, _ = lint_markdown(":::bogus\nPlain text.\n:::\n", respect_directives=False)
    assert not e_ignored_dir, f"Disabled directives should be ignored: {e_ignored_dir}"

    valid_alias_md = (
        ":::strict\nUse the bound.\n:::\n\n"
        ":::procedure\n1. Check the bound.\n:::\n\n"
        ":::narrative\nPlain guide text.\n:::\n\n"
        ":::explainer\nPlain guide text.\n:::\n\n"
        ":::worst\nUse the bound.\n:::\n\n"
        ":::can-do\nUse the bound.\n:::\n"
    )
    e_alias, _ = lint_markdown(valid_alias_md)
    assert not e_alias, f"Valid Markdown aliases false-failed: {e_alias}"

    with tempfile.TemporaryDirectory() as tmp:
        bad_dir = Path(tmp) / "bad-directive.md"
        bad_dir.write_text(":::bogus\nWe use input/output; bad.\n", encoding="utf-8")
        fe_dir, _ = lint_file(bad_dir, register="auto")
        assert any(i.rule == "directive-unknown" for i in fe_dir), f"Auto mode missed unknown directive: {fe_dir}"
        fe_spoken, _ = lint_file(bad_dir, register="spoken")
        assert not any(i.rule.startswith("directive-") for i in fe_spoken), (
            f"Explicit register should ignore directives: {fe_spoken}"
        )
        assert any(i.rule == "slash" for i in fe_spoken), f"Explicit spoken lint missed prose errors: {fe_spoken}"

    # 18. HTML data-register validation with source lines and ignored-HTML skipping
    bad_reg_html = """<!doctype html>
<html>
<body>
<section data-register="bogus"><p>Use the bound.</p></section>
<p data-register="">Empty value.</p>
<div data-register="spec guide">Extra token.</div>
<span data-register>No value.</span>
</body>
</html>
"""
    e_breg, _ = lint_html(bad_reg_html)
    breg = [i for i in e_breg if i.rule == "data-register-invalid"]
    assert [i.line for i in breg] == [4, 5, 6, 7], f"Invalid data-register lines wrong: {breg}"
    assert all(i.severity == "error" for i in breg), f"Invalid data-register must be hard: {breg}"

    valid_reg_html = (
        '<div data-register="SPEC"><p>Use the bound.</p></div>'
        '<div data-register="strict"><p>Use the bound.</p></div>'
        '<div data-register="procedure"><p>Use the bound.</p></div>'
        '<div data-register="narrative"><p>Use the bound.</p></div>'
        '<div data-register="explainer"><p>Use the bound.</p></div>'
        '<div data-register="script"><p>Use the bound.</p></div>'
        '<div data-register="worst"><p>Use the bound.</p></div>'
        '<div data-register="can-do"><p>Use the bound.</p></div>'
    )
    e_vreg, _ = lint_html(valid_reg_html)
    assert not e_vreg, f"Valid data-register values/aliases false-failed: {e_vreg}"

    ignored_reg_html = (
        '<nav data-lint="ignore"><p data-register="bogus">Ignored.</p></nav>'
        '<nav data-register="bogus" data-lint="ignore">Ignored.</nav>'
        '<pre><span data-register="bogus">Ignored.</span></pre>'
        '<section data-register="spec"><p data-lint="ignore" data-register="bogus">Ignored.</p></section>'
    )
    e_ireg, _ = lint_html(ignored_reg_html)
    assert not e_ireg, f"Ignored HTML data-register should be skipped: {e_ireg}"

    e_disabled_reg, _ = lint_html(
        '<p data-register="bogus">Use the bound.</p>', respect_directives=False
    )
    assert not e_disabled_reg, f"Disabled directives should ignore data-register: {e_disabled_reg}"

    # 19. CLI extensions: --explain, --suggest, --summary, --changed, --spine
    from contextlib import redirect_stderr

    for rule_id in EXPLAIN_CATALOG:
        assert explain_rule(rule_id), f"Missing --explain catalog entry: {rule_id}"
    assert "action" in explain_rule("TIER1-SLOP")
    assert "subject" in explain_rule("vague-subject-spec").lower()
    assert explain_rule("bogus-rule") is None

    sugg_src = "We delve into this; check foo/bar."
    e_sg, _ = lint_text(sugg_src, register="spec")
    s_slop = _suggestion_for(next(i for i in e_sg if i.rule == "tier1-slop"))
    assert s_slop and s_slop["span"] == "delve into" and "explain" in s_slop["candidate"], s_slop
    s_semi = _suggestion_for(next(i for i in e_sg if i.rule == "semicolon"))
    assert s_semi and s_semi["original"] == ";" and s_semi["candidate"], s_semi
    s_slash = _suggestion_for(next(i for i in e_sg if i.rule == "slash"))
    assert s_slash and "/" not in s_slash["candidate"] and "foo" in s_slash["candidate"], s_slash
    for s in (s_slop, s_semi, s_slash):
        assert set(s) == {"span", "rule", "original", "candidate", "rationale", "confidence", "preconditions"}
    assert _suggestion_for(LintIssue(1, "spec", "error", "sentence-length-spec", "too long", "")) is None

    with tempfile.TemporaryDirectory() as tmp:
        spine = {
            "version": 1, "slug": "demo", "depth": "medium", "entry_profile": "practitioner",
            "concepts": [{"id": "K01", "name": "Linear scan"}, {"id": "K02", "name": "Halving"}],
            "glossary": [{
                "conceptId": "K02", "preferred": "search interval",
                "aliases": ["search window"], "spoken": "active search interval",
                "definition": "Positions under consideration.",
            }],
        }
        sp = Path(tmp) / "spine.json"
        sp.write_text(json.dumps(spine), encoding="utf-8")
        errs, gloss, ctx = load_spine(sp)
        assert not errs and len(gloss) == 1, errs
        assert ctx["depth"] == "medium" and ctx["entry_profile"] == "practitioner", ctx
        set_glossary(gloss)
        try:
            e_w, a_w = lint_text("The search window narrows.", register="guide")
            term = [i for i in a_w if i.rule == "terminology"]
            assert not e_w and len(term) == 1, (e_w, a_w)
            assert "search interval" in term[0].message and "K02" in term[0].message, term[0].message
            assert "active search interval" not in term[0].message, term[0].message
            _, a_s2 = lint_text("The search window cuts in half.", register="spoken")
            term_s = [i for i in a_s2 if i.rule == "terminology"]
            assert term_s and "active search interval" in term_s[0].message, a_s2
            _, a_s3 = lint_text("The search interval shrinks and the search window closes.", register="spoken")
            term_s3 = [i for i in a_s3 if i.rule == "terminology"]
            assert len(term_s3) == 2 and "search window" in term_s3[0].snippet, a_s3
            _, a_t = lint_text("The search interval narrows.", register="guide")
            assert not any(i.rule == "terminology" for i in a_t), a_t
            _, a_c = lint_text("Use the `search window` variable name.", register="guide")
            assert not any(i.rule == "terminology" for i in a_c), a_c
            _, a_b = lint_text("Several search windows narrow.", register="guide")
            assert not any(i.rule == "terminology" for i in a_b), a_b
            _, a_md = lint_markdown("# The search window\n\nGuide text.\n")
            assert any(i.rule == "terminology" for i in a_md), a_md
            _, a_ht = lint_html('<p data-register="guide">The search window narrows.</p>')
            assert any(i.rule == "terminology" for i in a_ht), a_ht
            t_sugg = _suggestion_for(term[0])
            assert t_sugg and t_sugg["candidate"] == "search interval" and t_sugg["original"] == "search window"
        finally:
            set_glossary([])

        bad_cases = []
        b1 = json.loads(json.dumps(spine))
        b1["glossary"] = [dict(spine["glossary"][0], extra=1)]
        bad_cases.append(b1)
        b2 = json.loads(json.dumps(spine))
        b2["glossary"] = [dict(spine["glossary"][0], preferred="  ")]
        bad_cases.append(b2)
        b3 = json.loads(json.dumps(spine))
        b3["glossary"] = [dict(spine["glossary"][0], conceptId="K99")]
        bad_cases.append(b3)
        b4 = json.loads(json.dumps(spine))
        b4["glossary"] = list(spine["glossary"]) + [
            {"conceptId": "K01", "preferred": "probe", "aliases": ["SEARCH Window"]}
        ]
        bad_cases.append(b4)
        for idx, bad in enumerate(bad_cases):
            bp = Path(tmp) / f"bad{idx}.json"
            bp.write_text(json.dumps(bad), encoding="utf-8")
            berr, _, _ = load_spine(bp)
            assert berr, f"Expected validation errors on bad spine {idx}: {bad}"
        old_p = Path(tmp) / "old.json"
        old_p.write_text(json.dumps({"version": 1, "slug": "old"}), encoding="utf-8")
        oerr, ogloss, octx = load_spine(old_p)
        assert not oerr and ogloss == [] and octx["depth"] is None and octx["entry_profile"] is None

        lesson = Path(tmp) / "lesson.md"
        lesson.write_text("The search window narrows.\n", encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main([str(lesson), "--spine", str(sp), "--pedantic"])
        assert rc == 0 and "terminology" in buf.getvalue() and "search interval" in buf.getvalue(), buf.getvalue()
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            rc = main([str(lesson), "--spine", str(Path(tmp) / "bad0.json")])
        assert rc == 2, rc

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc = main(["--explain", "slash"])
        assert rc == 0 and "period" in buf2.getvalue(), buf2.getvalue()
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            rc = main(["--explain", "bogus-rule"])
        assert rc == 2, rc

        summ = Path(tmp) / "summary.md"
        summ.write_text("We delve into foo/bar.\n\nA rich tapestry.\n", encoding="utf-8")
        buf4 = io.StringIO()
        with redirect_stdout(buf4):
            rc = main([str(summ), "--summary", "--pedantic"])
        out4 = buf4.getvalue()
        assert rc == 1 and "Summary" in out4 and "tier1-slop" in out4 and "tier2-advisory" in out4, out4
        buf5 = io.StringIO()
        with redirect_stdout(buf5):
            rc = main([str(summ), "--summary"])
        assert rc == 1 and "Summary" in buf5.getvalue() and "advisories" not in buf5.getvalue(), buf5.getvalue()

        sugg = Path(tmp) / "sugg.md"
        sugg.write_text("We delve into this.\n", encoding="utf-8")
        buf6 = io.StringIO()
        with redirect_stdout(buf6):
            rc = main([str(sugg), "--suggest", "--format", "json"])
        payload = json.loads(buf6.getvalue())
        assert rc == 1
        err0 = payload["files"][0]["errors"][0]
        assert err0["rule"] == "tier1-slop"
        assert set(err0["suggestion"]) == {
            "span", "rule", "original", "candidate", "rationale", "confidence", "preconditions"
        }, err0
        buf7 = io.StringIO()
        with redirect_stdout(buf7):
            rc = main([str(sugg), "--suggest"])
        assert "suggest" in buf7.getvalue(), buf7.getvalue()

        # --changed via git: staged, unstaged, untracked, spaces, ignored, deleted, no changes
        try:
            import os
            repo = Path(tmp) / "repo"
            repo.mkdir()
            git = lambda *cmd: subprocess.run(["git", *cmd], cwd=repo, check=True, capture_output=True, text=True)
            git("init", "-q")
            git("config", "user.email", "t@example.com")
            git("config", "user.name", "T")
            (repo / "a.md").write_text("Untracked prose.\n", encoding="utf-8")
            (repo / "sp ace.md").write_text("Space name.\n", encoding="utf-8")
            (repo / "note.txt").write_text("skip me.\n", encoding="utf-8")
            (repo / ".gitignore").write_text("ignored.md\n", encoding="utf-8")
            (repo / "ignored.md").write_text("ignored.\n", encoding="utf-8")
            names = {p.name for p in collect_git_changed(repo)}
            assert names == {"a.md", "sp ace.md"}, names
            git("add", "-A")
            assert {p.name for p in collect_git_changed(repo)} == {"a.md", "sp ace.md"}
            git("commit", "-q", "-m", "base")
            assert collect_git_changed(repo) == []
            saved_cwd = os.getcwd()
            try:
                os.chdir(repo)
                errbuf = io.StringIO()
                with redirect_stdout(io.StringIO()), redirect_stderr(errbuf):
                    rc = main(["--changed"])
                assert rc == 0 and "No changed Markdown or HTML files" in errbuf.getvalue(), errbuf.getvalue()
                (repo / "a.md").write_text("We delve into foo/bar.\n", encoding="utf-8")
                (repo / "b.html").write_text("<p>New.</p>\n", encoding="utf-8")
                (repo / "c.md").write_text("temp.\n", encoding="utf-8")
                git("add", "c.md")
                git("rm", "-q", "c.md")
                assert {p.name for p in collect_git_changed(repo)} == {"a.md", "b.html"}
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    rc = main(["--changed"])
                assert rc == 1, "changed file with a hard error must exit 1"
            finally:
                os.chdir(saved_cwd)
        except (OSError, subprocess.CalledProcessError):
            pass  # git unavailable here; the direct unit paths above still cover --changed

    # 20. Regression: glossary target forms must not self-trigger advisories
    def _term_hits(reg: str, text: str) -> list[LintIssue]:
        _, adv = lint_text(text, register=reg)
        return [i for i in adv if i.rule == "terminology"]

    # Spoken form contains the preferred form: the contained span is the target, not an alias
    set_glossary(
        [{"conceptId": "K02", "preferred": "search interval",
          "aliases": ["search window"], "spoken": "active search interval"}]
    )
    try:
        assert not _term_hits("spoken", "The active search interval narrows."), "spoken form self-triggered"
        # Spoken form equals the preferred form (case-insensitively)
        set_glossary(
            [{"conceptId": "K02", "preferred": "search interval",
              "aliases": ["search window"], "spoken": "Search Interval"}]
        )
        assert not _term_hits("spoken", "The search interval narrows."), "equal spoken/preferred self-triggered"
        # Preferred form contains an alias
        set_glossary(
            [{"conceptId": "K02", "preferred": "sliding window",
              "aliases": ["window"], "spoken": ""}]
        )
        assert not _term_hits("guide", "The sliding window narrows."), "preferred containing alias self-triggered"
        # Alias contains the preferred form: longer span is NOT a target, so it still flags
        set_glossary(
            [{"conceptId": "K02", "preferred": "window",
              "aliases": ["search window"], "spoken": ""}]
        )
        longer = _term_hits("guide", "The search window narrows.")
        assert len(longer) == 1 and longer[0].snippet == "search window", longer
        # Both the spoken form and a standalone preferred form: only the standalone flags
        set_glossary(
            [{"conceptId": "K02", "preferred": "search interval",
              "aliases": ["search window"], "spoken": "active search interval"}]
        )
        both = _term_hits("spoken", "The active search interval and the search interval narrow.")
        assert len(both) == 1 and both[0].snippet == "search interval", both
    finally:
        set_glossary([])

    print("lint_style.py self-test: PASS (20/20 suites)")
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
    ap.add_argument("--explain", metavar="RULE", help="Print an actionable explanation of one rule ID and exit")
    ap.add_argument("--suggest", action="store_true", help="Attach non-mutating rewrite candidates to diagnostics")
    ap.add_argument("--summary", action="store_true", help="Print terse counts grouped by severity and rule")
    ap.add_argument(
        "--changed",
        action="store_true",
        help="Lint Markdown/HTML files changed in git (staged, unstaged, untracked)",
    )
    ap.add_argument(
        "--spine",
        metavar="PATH",
        help="Load spine.json for learner context and glossary terminology review",
    )
    args = ap.parse_args(argv)

    if args.self_test:
        return _run_self_test()

    if args.explain:
        text = explain_rule(args.explain)
        if text is None:
            print(
                f"Unknown rule '{args.explain}'. Known rules: {', '.join(sorted(EXPLAIN_CATALOG))}.",
                file=sys.stderr,
            )
            return 2
        print(text)
        return 0

    if args.changed and (args.paths or args.stdin):
        ap.error("--changed selects git-changed files; do not combine it with paths or --stdin")

    if args.spine:
        spine_errs, glossary, context = load_spine(Path(args.spine))
        if spine_errs:
            for err in spine_errs:
                print(f"--spine: {err}", file=sys.stderr)
            return 2
        _SPINE_CONTEXT.clear()
        _SPINE_CONTEXT.update(context)
        _GLOSSARY[:] = glossary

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
        if args.changed:
            paths = collect_git_changed()
            if paths is None:
                print("--changed: git status failed; run inside a git repository.", file=sys.stderr)
                return 2
            if not paths:
                print("No changed Markdown or HTML files.", file=sys.stderr)
                return 0
        else:
            paths = collect_paths(args.paths)
        if not paths:
            print("No Markdown or HTML files found.", file=sys.stderr)
            return 2
        for path in paths:
            try:
                e, a = lint_file(path, register=args.register, no_directives=args.no_directives)
            except (OSError, UnicodeDecodeError) as exc:
                print(f"cannot read {path}: {exc}", file=sys.stderr)
                return 2
            results.append((str(path), e, a))

    total_errors = sum(len(e) for _, e, _ in results)
    total_advisories = sum(len(a) for _, _, a in results)

    if out_format == "json":
        payload: dict[str, object] = {
            "files": [
                {
                    "path": name,
                    "errors": [issue_to_dict(i, suggest=args.suggest) for i in e],
                    "advisories": [issue_to_dict(i, suggest=args.suggest) for i in (a if args.pedantic else [])],
                }
                for name, e, a in results
            ],
            "errorCount": total_errors,
            "advisoryCount": total_advisories if args.pedantic else 0,
        }
        if args.summary:
            payload["summary"] = build_summary(results, total_errors, total_advisories)
        print(json.dumps(payload, indent=2))
    elif args.summary:
        print_summary(results, total_errors, total_advisories, pedantic=args.pedantic)
    else:
        for name, e, a in results:
            shown_adv = a if args.pedantic else []
            if e or shown_adv:
                print(f"\n{name}")
                for item in sorted(e, key=lambda x: (x.line, x.rule)):
                    suffix = f" | {item.snippet}" if item.snippet else ""
                    print(f"  line {item.line:>3}  ERROR  [{item.register}] {item.rule}: {item.message}{suffix}")
                    if args.suggest:
                        _print_suggestion(item)
                for item in sorted(shown_adv, key=lambda x: (x.line, x.rule)):
                    suffix = f" | {item.snippet}" if item.snippet else ""
                    print(f"  line {item.line:>3}  note   [{item.register}] {item.rule}: {item.message}{suffix}")
                    if args.suggest:
                        _print_suggestion(item)
        if args.pedantic:
            print(f"\n{len(results)} file(s): {total_errors} error(s), {total_advisories} advisory notice(s).")
        else:
            print(f"\n{len(results)} file(s): {total_errors} error(s).")

    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
