#!/usr/bin/env python3
"""Deterministic validator for standalone HTML lessons.

Checks HTML self-containment, theme safety, SVG accessibility and readability,
step-by-step pacing, ISO 24495-1 plain-language signals, ASD-STE100 rules on
tagged procedural/definitional/recovery/feedback blocks, and retention checks.
Uses Python standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

GENERIC_HEADINGS = {
    "introduction",
    "intro",
    "overview",
    "background",
    "general information",
    "details",
    "more information",
    "considerations",
    "conclusion",
    "summary",
    "recap",
    "wrap-up",
    "wrap up",
    "getting started",
    "basics",
    "fundamentals",
    "key concepts",
}

SOURCE_LEAK_PATTERNS = [
    r"\bas shown in slide\b",
    r"\bon slide\s+\d+\b",
    r"\bslide\s+\d+\b",
    r"\bfrom the slides\b",
    r"\bthe transcript\b",
    r"\bin the transcript\b",
    r"\bthe lecturer\b",
    r"\bthe speaker mentioned\b",
    r"\bprof\.\s+mehta\b",
    r"\bsee textbook\b",
    r"\bcheck the attached\b",
    r"\bopen the pdf\b",
    r"\blab\s+3\s+is\s+due\b",
    r"\bhdmi\s+dongle\b",
    r"\bthe brief (?:states|says|mentions|notes)\b",
    r"\bin the brief\b",
    r"\bthe source (?:file|doc|document|notes)\b",
]

AI_SLOP_PATTERNS = [
    r"\bdelve\b",
    r"\bcrucial\b",
    r"\bpivotal\b",
    r"\btapestry\b",
    r"\bunderscore[sd]?\b",
    r"\bfoster(?:s|ed|ing)?\b",
    r"\bshowcase[sd]?\b",
    r"\blandscape\b",
    r"\bvibrant\b",
    r"\brealm\b",
    r"\btestament\b",
    r"\bboast[sd]?\b",
    r"\bserves? as\b",
    r"\bstands? as\b",
    r"\bleverage[sd]?\b",
    r"\butilize[sd]?\b",
    r"\bin today'?s\b",
    r"\bit is important to note\b",
    r"\bneedless to say\b",
    r"\bgame[- ]changer\b",
    r"\bfascinating\b",
    r"\bseamless(?:ly)?\b",
]

ANALOGY_PATTERNS = [
    r"\bthink of (?:it|this|them) like\b",
    r"\bjust like (?:a|an|water|traffic|a highway|a pipe)\b",
    r"\bimagine a (?:water|highway|traffic|river|pipe|sponge)\b",
    r"\blike water (?:flowing|in a pipe)\b",
    r"\bsimilar to a (?:highway|traffic jam|plumbing)\b",
]

PASSIVE_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being|should be|must be|can be|will be)\s+"
    r"(?:[a-z]+ly\s+)?([a-z]+(?:ed|en|wn|lt|pt|nt|st))\b",
    re.IGNORECASE,
)

# Common false-positive adjectives ending in -ed/-en/-st that follow 'is/are'.
PASSIVE_EXCEPTIONS = {
    "based",
    "closed",
    "connected",
    "consistent",
    "different",
    "equal",
    "fast",
    "fixed",
    "high",
    "important",
    "known",
    "least",
    "left",
    "less",
    "lost",
    "most",
    "next",
    "open",
    "past",
    "present",
    "ready",
    "required",
    "right",
    "saturated",
    "stable",
    "stuck",
    "true",
    "uncommitted",
    "valid",
    "wrong",
}

STE_WEAK_MODALS_RE = re.compile(
    r"\b(?:should|might|could|would|try to|consider|simply|easily|quickly|just|please|kindly)\b",
    re.IGNORECASE,
)

CONDITION_STARTERS = (
    "if ",
    "when ",
    "before ",
    "after ",
    "while ",
    "unless ",
    "until ",
    "warning:",
    "caution:",
    "note:",
    "do not ",
    "never ",
)

IMPERATIVE_VERBS = {
    "add", "adjust", "align", "apply", "ask", "audit", "avoid", "block", "build",
    "calculate", "cap", "change", "check", "choose", "clamp", "clear", "close",
    "collect", "compare", "compute", "confirm", "connect", "contact", "continue",
    "convert", "copy", "count", "create", "cut", "decrease", "define", "delete",
    "demote", "disable", "disconnect", "divide", "do", "document", "drain",
    "draw", "drop", "edit", "enable", "enforce", "enter", "escalate", "estimate",
    "evaluate", "examine", "explain", "file", "find", "fix", "follow", "freeze",
    "get", "give", "grind", "halt", "hold", "identify", "increase", "inspect",
    "install", "isolate", "issue", "keep", "label", "limit", "list", "load",
    "lock", "log", "lower", "make", "map", "mark", "match", "measure", "merge",
    "monitor", "move", "multiply", "name", "negotiate", "never", "note", "notify",
    "observe", "open", "order", "pause", "pay", "perform", "pick", "place",
    "plot", "polish", "predict", "prepare", "press", "prevent", "print", "probe",
    "pull", "push", "put", "raise", "read", "recalculate", "recalibrate",
    "recheck", "record", "reduce", "reject", "release", "remove", "repair",
    "repeat", "replace", "report", "request", "require", "reset", "resolve",
    "restart", "restore", "restrict", "resume", "retire", "retry", "return",
    "review", "round", "route", "run", "save", "scan", "schedule", "select",
    "send", "separate", "set", "shift", "show", "shut", "skip", "solve", "sort",
    "split", "start", "state", "step", "stop", "store", "subtract", "switch",
    "take", "test", "tighten", "trace", "track", "trigger", "trim", "truncate",
    "turn", "unplug", "update", "use", "validate", "verify", "wait", "watch",
    "write", "zero",
}


def clean_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str) -> list[str]:
    text = clean_ws(text)
    if not text:
        return []
    # Protect common decimals/abbreviations like 4.5 V or Dr. or Fig.
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", text)
    protected = re.sub(r"\b(Dr|Mr|Ms|Prof|Fig|Eq|Sec|No|St|vs|e\.g|i\.e)\.", r"\1<DOT>", protected)
    raw = re.split(r"(?<=[.!?])\s+", protected)
    out = []
    for s in raw:
        s = s.replace("<DOT>", ".").strip()
        if s and len(re.findall(r"[A-Za-z0-9]+", s)) >= 2:
            out.append(s)
    return out


def count_words(sentence: str) -> int:
    # Count word tokens (including hyphenated compounds as 1 word, numbers with units as tokens)
    tokens = re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", sentence)
    return len(tokens)


def is_passive(sentence: str) -> bool:
    for m in PASSIVE_RE.finditer(sentence):
        participle = m.group(1).lower()
        if participle not in PASSIVE_EXCEPTIONS:
            return True
    return False


@dataclass
class Block:
    tag: str
    register: str
    ste_type: str
    block_role: str
    text: str = ""
    list_items: list[str] = field(default_factory=list)


@dataclass
class SvgInfo:
    has_viewbox: bool = False
    has_title: bool = False
    has_desc: bool = False
    has_role_img: bool = False
    has_aria_labelledby: bool = False
    is_decorative_icon: bool = False
    shape_count: int = 0
    text_count: int = 0
    small_font_texts: list[str] = field(default_factory=list)
    title_text: str = ""
    desc_text: str = ""


@dataclass
class QuizInfo:
    qtype: str  # "mc" or "recall" or "prediction"
    options: list[str] = field(default_factory=list)
    feedbacks: list[str] = field(default_factory=list)


class LessonHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.styles: list[str] = []
        self.scripts: list[str] = []
        self.external_urls: list[str] = []
        self.headings: list[tuple[str, str]] = []
        self.paragraphs: list[str] = []
        self.steps: list[dict[str, Any]] = []
        self.blocks: list[Block] = []
        self.svgs: list[SvgInfo] = []
        self.quizzes: list[QuizInfo] = []
        self.body_text_parts: list[str] = []
        self.inline_small_fonts: list[str] = []
        self.has_worked_example = False
        self.has_recovery_script = False
        self.has_back_button = False
        self.has_next_button = False
        self.has_completion_tick = False
        self.has_recall_input = False
        self.button_texts: list[str] = []
        self.all_ol_items: list[str] = []

        self._in_style = False
        self._in_script = False
        self._in_heading: str | None = None
        self._heading_buf: list[str] = []
        self._in_p = False
        self._p_buf: list[str] = []
        self._in_button = False
        self._btn_buf: list[str] = []
        self._in_svg = False
        self._cur_svg: SvgInfo | None = None
        self._in_svg_title = False
        self._in_svg_desc = False
        self._in_ol_depth = 0
        self._in_li = False
        self._li_buf: list[str] = []

        # Stack of open elements tracking register/block/quiz contexts
        self._tag_stack: list[dict[str, Any]] = []
        self._active_blocks: list[Block] = []
        self._active_quiz: QuizInfo | None = None
        self._in_quiz_option = False
        self._quiz_opt_buf: list[str] = []
        self._in_quiz_feedback = False
        self._quiz_fb_buf: list[str] = []

    def _check_external_url(self, attr_name: str, val: str | None) -> None:
        if not val:
            return
        v = val.strip()
        if re.match(r"^https?://", v, re.IGNORECASE):
            # Ignore XML namespaces (xmlns) and harmless link references if not loaded assets
            if attr_name in ("src", "href") and "w3.org" not in v.lower():
                self.external_urls.append(f"{attr_name}={v}")

    def _check_inline_font_size(self, tag: str, attrs_dict: dict[str, str]) -> None:
        fs = attrs_dict.get("font-size", "")
        style = attrs_dict.get("style", "")
        for src in (fs, style):
            for m in re.finditer(r"(?:font-size\s*:\s*|^)(\d+(?:\.\d+)?)\s*px?\b", src, re.IGNORECASE):
                val = float(m.group(1))
                if val < 12:
                    msg = f"<{tag}> font-size {val}px"
                    self.inline_small_fonts.append(msg)
                    if self._in_svg and self._cur_svg is not None and tag == "text":
                        self._cur_svg.small_font_texts.append(msg)
        # Bare numeric SVG font-size="10"
        if tag in ("text", "tspan") and fs and re.fullmatch(r"\d+(?:\.\d+)?", fs.strip()):
            val = float(fs.strip())
            if val < 12:
                msg = f"<{tag}> font-size={val}"
                self.inline_small_fonts.append(msg)
                if self._in_svg and self._cur_svg is not None:
                    self._cur_svg.small_font_texts.append(msg)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        ad = {k.lower(): (v or "") for k, v in attrs}
        cls = ad.get("class", "")
        role = ad.get("role", "")

        if t in ("script", "img", "iframe", "source", "audio", "video"):
            self._check_external_url("src", ad.get("src"))
        if t == "link":
            self._check_external_url("href", ad.get("href"))

        self._check_inline_font_size(t, ad)

        ctx: dict[str, Any] = {"tag": t, "started_block": False, "started_quiz": False}

        if t == "style":
            self._in_style = True
        elif t == "script":
            self._in_script = True
        elif t in ("h1", "h2", "h3", "h4"):
            self._in_heading = t
            self._heading_buf = []
        elif t == "p":
            self._in_p = True
            self._p_buf = []
        elif t == "button":
            self._in_button = True
            self._btn_buf = []
        elif t in ("textarea", "input"):
            itype = ad.get("type", "text").lower()
            if t == "textarea" or itype in ("text", "search"):
                self.has_recall_input = True
        elif t == "ol":
            self._in_ol_depth += 1
        elif t == "li":
            self._in_li = True
            self._li_buf = []

        # Step detection
        if "data-step" in ad or re.search(r"\b(?:lesson-step|step-panel|step-card|step)\b", cls):
            step_id = ad.get("data-step", f"step-{len(self.steps) + 1}")
            step_kind = ad.get("data-step-type", "")
            self.steps.append({"id": step_id, "kind": step_kind, "cls": cls})

        # Semantic roles
        block_role = ad.get("data-block", "").lower()
        ste_type = ad.get("data-ste-type", "").lower()
        register = ad.get("data-register", "").lower()

        if block_role == "worked-example" or "worked-example" in cls:
            self.has_worked_example = True
        if ste_type in ("recovery", "procedure") or block_role in ("recovery", "procedure") or "recovery" in cls:
            self.has_recovery_script = True
        if "data-complete" in ad or "complete-tick" in cls or "finished-tick" in cls:
            self.has_completion_tick = True

        if register in ("ste", "plain") or ste_type:
            blk = Block(
                tag=t,
                register=register or "ste",
                ste_type=ste_type or block_role or "general",
                block_role=block_role,
            )
            self.blocks.append(blk)
            self._active_blocks.append(blk)
            ctx["started_block"] = True

        # Quiz detection
        quiz_type = ad.get("data-quiz", "").lower() or ad.get("data-check", "").lower() or ad.get("data-question", "").lower() or ad.get("data-qid", "").lower() or ad.get("data-recall", "").lower()
        if quiz_type or re.search(r"\b(?:checkpoint|quiz-card|quiz-box|quiz-block|question-box|quiz|recall-box|prediction-box)\b", cls):
            if self._active_quiz is None:
                qt = "mc"
                if "data-recall" in ad or "recall" in cls or quiz_type in ("recall", "prediction") or quiz_type.startswith("r"):
                    qt = "recall" if "predict" not in cls and quiz_type != "prediction" else "prediction"
                q = QuizInfo(qtype=qt)
                self.quizzes.append(q)
                self._active_quiz = q
                ctx["started_quiz"] = True

        if self._active_quiz is not None:
            if (
                "data-option" in ad
                or "data-choice" in ad
                or "data-correct" in ad
                or "data-ok" in ad
                or re.search(r"\b(?:quiz-option|option-btn|opt-btn|choice-btn|mc-option)\b", cls)
            ):
                self._in_quiz_option = True
                self._quiz_opt_buf = []
                fb_attr = ad.get("data-feedback", "") or ad.get("data-explain", "") or ad.get("data-why", "") or ad.get("data-msg", "")
                if fb_attr.strip():
                    self._active_quiz.feedbacks.append(clean_ws(fb_attr))
            if (
                "data-feedback" in ad
                and not ("data-option" in ad or "data-choice" in ad or "data-correct" in ad or "data-ok" in ad)
            ) or ste_type == "feedback" or re.search(r"\b(?:quiz-feedback|feedback-box|feedback|model-answer|ste-feedback)\b", cls):
                self._in_quiz_feedback = True
                self._quiz_fb_buf = []

        # SVG tracking
        if t == "svg":
            self._in_svg = True
            aria_hidden = ad.get("aria-hidden", "").lower() == "true"
            w_num = re.match(r"^(\d+(?:\.\d+)?)", ad.get("width", ""))
            is_small_icon = aria_hidden or (w_num is not None and float(w_num.group(1)) <= 36)
            self._cur_svg = SvgInfo(
                has_viewbox=("viewbox" in ad and bool(ad["viewbox"].strip())),
                has_role_img=(role == "img"),
                has_aria_labelledby=bool(ad.get("aria-labelledby", "").strip()),
                is_decorative_icon=is_small_icon,
            )
            if not is_small_icon:
                self.svgs.append(self._cur_svg)
        elif self._in_svg and self._cur_svg is not None:
            if t == "title":
                self._cur_svg.has_title = True
                self._in_svg_title = True
            elif t == "desc":
                self._cur_svg.has_desc = True
                self._in_svg_desc = True
            elif t in ("rect", "circle", "ellipse", "polygon"):
                # Don't count full-canvas background rects as nodes
                w = ad.get("width", "")
                if w not in ("100%",):
                    self._cur_svg.shape_count += 1
            elif t == "text":
                self._cur_svg.text_count += 1

        self._tag_stack.append(ctx)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "style":
            self._in_style = False
        elif t == "script":
            self._in_script = False
        elif t == self._in_heading:
            htxt = clean_ws("".join(self._heading_buf))
            if htxt:
                self.headings.append((t, htxt))
            self._in_heading = None
            self._heading_buf = []
        elif t == "p" and self._in_p:
            ptxt = clean_ws("".join(self._p_buf))
            if ptxt:
                self.paragraphs.append(ptxt)
            self._in_p = False
            self._p_buf = []
        elif t == "button" and self._in_button:
            btxt = clean_ws("".join(self._btn_buf))
            if btxt:
                self.button_texts.append(btxt)
                low = btxt.lower()
                if "back" in low or "prev" in low:
                    self.has_back_button = True
                if "continue" in low or "next" in low:
                    self.has_next_button = True
            self._in_button = False
            self._btn_buf = []
        elif t == "li" and self._in_li:
            ltxt = clean_ws("".join(self._li_buf))
            if ltxt:
                if self._in_ol_depth > 0:
                    self.all_ol_items.append(ltxt)
                if self._active_blocks:
                    self._active_blocks[-1].list_items.append(ltxt)
            self._in_li = False
            self._li_buf = []
        elif t == "ol" and self._in_ol_depth > 0:
            self._in_ol_depth -= 1
        elif t == "svg":
            self._in_svg = False
            self._cur_svg = None
        elif t == "title" and self._in_svg_title:
            self._in_svg_title = False
        elif t == "desc" and self._in_svg_desc:
            self._in_svg_desc = False

        if self._in_quiz_option and t in ("button", "label", "li", "div"):
            otxt = clean_ws("".join(self._quiz_opt_buf))
            if otxt and self._active_quiz is not None:
                self._active_quiz.options.append(otxt)
            self._in_quiz_option = False
            self._quiz_opt_buf = []

        if self._in_quiz_feedback and t in ("div", "p", "section", "aside"):
            ftxt = clean_ws("".join(self._quiz_fb_buf))
            if ftxt and self._active_quiz is not None:
                self._active_quiz.feedbacks.append(ftxt)
            self._in_quiz_feedback = False
            self._quiz_fb_buf = []

        # Pop matching stack entry
        for i in range(len(self._tag_stack) - 1, -1, -1):
            if self._tag_stack[i]["tag"] == t:
                popped = self._tag_stack.pop(i)
                if popped["started_block"] and self._active_blocks:
                    self._active_blocks.pop()
                if popped["started_quiz"]:
                    self._active_quiz = None
                break

    def handle_data(self, data: str) -> None:
        if self._in_style:
            self.styles.append(data)
            return
        if self._in_script:
            self.scripts.append(data)
            return
        if self._in_svg_title and self._cur_svg is not None:
            self._cur_svg.title_text += data
            return
        if self._in_svg_desc and self._cur_svg is not None:
            self._cur_svg.desc_text += data
            return
        if self._in_svg:
            return

        self.body_text_parts.append(data)
        if self._in_heading:
            self._heading_buf.append(data)
        if self._in_p:
            self._p_buf.append(data)
        if self._in_button:
            self._btn_buf.append(data)
        if self._in_li:
            self._li_buf.append(data)
        if self._in_quiz_option:
            self._quiz_opt_buf.append(data)
        if self._in_quiz_feedback:
            self._quiz_fb_buf.append(data)
        if self._active_blocks:
            self._active_blocks[-1].text += data


def extract_script_feedback_strings(script_text: str) -> list[str]:
    """Extract feedback/explanation strings defined in JS quiz objects."""
    found: list[str] = []
    # Match keys like feedback: "...", explain: "...", why: "...", answer: "...", modelAnswer: "..."
    for m in re.finditer(
        r"""(?:feedback|explain|explanation|rationale|why|modelAnswer|model_answer|correctText|wrongText)\s*:\s*(["'`])((?:\\.|(?!\1).)+)\1""",
        script_text,
        re.IGNORECASE | re.DOTALL,
    ):
        txt = clean_ws(m.group(2).replace("\\n", " ").replace("\\'", "'").replace('\\"', '"'))
        if len(txt.split()) >= 4:
            found.append(txt)
    return found


def check_ste_sentences(
    items: list[str],
    max_words: int,
    procedural: bool,
    label: str,
) -> tuple[int, list[dict[str, Any]]]:
    total_sentences = 0
    violations: list[dict[str, Any]] = []
    for raw in items:
        for sent in split_sentences(raw):
            # Ignore pure short headings/labels without verb context if <= 3 words and ending with :
            if sent.endswith(":") and count_words(sent) <= 4:
                continue
            total_sentences += 1
            wc = count_words(sent)
            issues: list[str] = []
            if wc > max_words:
                issues.append(f"word_count={wc} (max {max_words})")
            if is_passive(sent):
                issues.append("passive_voice")
            if procedural:
                m_weak = STE_WEAK_MODALS_RE.search(sent)
                if m_weak:
                    issues.append(f"weak_word='{m_weak.group(0)}'")
                low = sent.lower().lstrip("0123456789.) -")
                starts_cond = any(low.startswith(c) for c in CONDITION_STARTERS)
                first_word = re.match(r"([a-z]+)", low)
                fw = first_word.group(1) if first_word else ""
                if not starts_cond and fw not in IMPERATIVE_VERBS:
                    issues.append(f"non_imperative_start='{fw}'")
                if low.startswith("note:") and any(
                    re.search(rf"\b{v}\b", low[5:].strip()[:16]) for v in ("remove", "open", "set", "run", "check", "apply", "stop")
                ):
                    issues.append("command_inside_note")
            if issues:
                violations.append({"block": label, "sentence": sent, "words": wc, "issues": issues})
    return total_sentences, violations


def validate_file(path: Path) -> dict[str, Any]:
    raw_html = path.read_text(encoding="utf-8")
    parser = LessonHTMLParser()
    parser.feed(raw_html)

    css_text = "\n".join(parser.styles)
    js_text = "\n".join(parser.scripts)
    body_text = clean_ws(" ".join(parser.body_text_parts))
    total_words = count_words(body_text)

    # 1. Standalone HTML & Theme checks
    css_ext_urls = re.findall(r"@import\s+url\(['\"]?(https?://[^)'\"]+)|url\(['\"]?(https?://[^)'\"]+)", css_text, re.IGNORECASE)
    for pair in css_ext_urls:
        u = pair[0] or pair[1]
        if u:
            parser.external_urls.append(f"css={u}")

    # Allow only gstatic tailwind if explicitly used; flag everything else (or flag all external URLs)
    non_allowlisted_urls = [
        u for u in parser.external_urls
        if "gstatic.com/antigravity/web/dev/tailwindcss.min.js" not in u
    ]

    # Check :root color token overrides
    root_blocks = re.findall(r":root\s*\{([^}]*)\}", css_text, re.DOTALL | re.IGNORECASE)
    root_color_override = any(
        re.search(r"--(?:bg|fg|background|foreground|fb-|card|surface|text|accent|primary)\b", blk, re.IGNORECASE)
        for blk in root_blocks
    )
    has_dark_media = bool(re.search(r"prefers-color-scheme\s*:\s*dark", css_text, re.IGNORECASE))
    has_host_var_reads = bool(re.search(r"var\(\s*--(?:background|foreground)\s*,", css_text, re.IGNORECASE))

    # Small CSS font sizes
    css_small_fonts = []
    for m in re.finditer(r"font-size\s*:\s*(\d+(?:\.\d+)?)\s*px", css_text, re.IGNORECASE):
        if float(m.group(1)) < 12:
            css_small_fonts.append(f"css font-size:{m.group(1)}px")
    all_small_fonts = parser.inline_small_fonts + css_small_fonts

    # 2. Structure & ISO 24495-1 checks
    generic_headings = [
        h for _, h in parser.headings
        if re.sub(r"^(?:step\s+\d+\s*[:.\-]\s*)", "", h.strip().lower()) in GENERIC_HEADINGS
    ]
    all_visible_and_fb = body_text + " " + " ".join(fb for q in parser.quizzes for fb in q.feedbacks)
    source_leaks = []
    for pat in SOURCE_LEAK_PATTERNS:
        for m in re.finditer(pat, all_visible_and_fb, re.IGNORECASE):
            source_leaks.append(m.group(0))

    slop_hits = []
    for pat in AI_SLOP_PATTERNS:
        for m in re.finditer(pat, body_text, re.IGNORECASE):
            slop_hits.append(m.group(0))

    em_dash_count = body_text.count("—")
    analogy_hits = []
    for pat in ANALOGY_PATTERNS:
        for m in re.finditer(pat, body_text, re.IGNORECASE):
            analogy_hits.append(m.group(0))

    long_paragraphs = [
        {"words": count_words(p), "preview": p[:90]}
        for p in parser.paragraphs
        if count_words(p) > 95
    ]

    # Step count & pacing
    step_count = len(parser.steps)
    has_step_counter = bool(re.search(r"step\s+\d+\s+of\s+\d+", raw_html, re.IGNORECASE))
    has_time_estimate = bool(re.search(r"\b\d+(?:\s*[-–to]+\s*\d+)?\s*min(?:ute)?s?\b", body_text, re.IGNORECASE))

    # 3. SVG checks
    svg_count = len(parser.svgs)
    accessible_svgs = sum(
        1 for s in parser.svgs
        if s.has_viewbox and s.has_title and s.has_desc and s.text_count >= 2
    )
    overcrowded_svgs = sum(1 for s in parser.svgs if s.shape_count > 24)
    svg_small_font_count = sum(len(s.small_font_texts) for s in parser.svgs)

    # 4. Quiz & Retention checks
    script_feedbacks = extract_script_feedback_strings(js_text)
    dom_feedbacks = [fb for q in parser.quizzes for fb in q.feedbacks]
    all_feedbacks = dom_feedbacks + script_feedbacks
    mc_quizzes = [q for q in parser.quizzes if len(q.options) >= 2]
    imbalanced_mc = []
    for idx, q in enumerate(mc_quizzes):
        wcs = [count_words(o) for o in q.options]
        if wcs and (max(wcs) - min(wcs)) > 8:
            imbalanced_mc.append({"quiz_index": idx + 1, "min_words": min(wcs), "max_words": max(wcs)})

    has_recall = parser.has_recall_input or any(q.qtype in ("recall", "prediction") for q in parser.quizzes)
    substantive_feedbacks = [f for f in all_feedbacks if count_words(f) >= 8]

    # 5. Dual-register STE checks
    ste_blocks = [b for b in parser.blocks if b.register == "ste"]
    plain_blocks = [b for b in parser.blocks if b.register == "plain"]

    ste_proc_total = 0
    ste_proc_violations: list[dict[str, Any]] = []
    ste_desc_total = 0
    ste_desc_violations: list[dict[str, Any]] = []

    for b in ste_blocks:
        items = b.list_items if b.list_items else [b.text]
        if b.ste_type in ("procedure", "recovery"):
            tot, viols = check_ste_sentences(items, max_words=20, procedural=True, label=f"ste:{b.ste_type}")
            ste_proc_total += tot
            ste_proc_violations.extend(viols)
        else:
            tot, viols = check_ste_sentences(items, max_words=25, procedural=False, label=f"ste:{b.ste_type}")
            ste_desc_total += tot
            ste_desc_violations.extend(viols)

    # Also check JS quiz feedback strings under STE descriptive rules (<= 25 words, active)
    if script_feedbacks:
        tot, viols = check_ste_sentences(script_feedbacks, max_words=25, procedural=False, label="ste:script-feedback")
        ste_desc_total += tot
        ste_desc_violations.extend(viols)

    # Tag-independent fallback check for untagged <ol> items & quiz feedback (so Gen 0 gets measured fairly too!)
    untagged_ol_total = 0
    untagged_ol_violations: list[dict[str, Any]] = []
    if parser.all_ol_items:
        untagged_ol_total, untagged_ol_violations = check_ste_sentences(
            parser.all_ol_items, max_words=20, procedural=True, label="all-ol"
        )
    all_fb_total, all_fb_violations = check_ste_sentences(
        all_feedbacks, max_words=25, procedural=False, label="all-feedback"
    )
    all_fb_ste_rate = (
        round((all_fb_total - len(all_fb_violations)) / all_fb_total, 3)
        if all_fb_total > 0
        else 0.0
    )
    untagged_ol_ste_rate = (
        round((untagged_ol_total - len(untagged_ol_violations)) / untagged_ol_total, 3)
        if untagged_ol_total > 0
        else 0.0
    )

    # Compute compliance rates
    ste_total_checked = ste_proc_total + ste_desc_total
    ste_total_violations = len(ste_proc_violations) + len(ste_desc_violations)
    ste_compliance_rate = (
        round((ste_total_checked - ste_total_violations) / ste_total_checked, 3)
        if ste_total_checked > 0
        else 0.0
    )

    # 6. Deterministic Scoring (100 points total across 6 clear bands)
    scores: dict[str, float] = {}
    issues: list[str] = []

    # Band A: Standalone HTML & Theme Safety (15 pts)
    a = 15.0
    if non_allowlisted_urls:
        a -= 6.0
        issues.append(f"CRITICAL: External URLs found: {non_allowlisted_urls[:3]}")
    if root_color_override:
        a -= 4.0
        issues.append("CRITICAL: Color fallback variables declared on :root instead of body")
    if not has_dark_media or not has_host_var_reads:
        a -= 3.0
        issues.append("Theme parity incomplete: need prefers-color-scheme: dark AND var(--background/--foreground, var(--fb-*))")
    if all_small_fonts:
        a -= 4.0
        issues.append(f"CRITICAL: Font sizes < 12px found ({len(all_small_fonts)}): {all_small_fonts[:4]}")
    scores["html_and_theme"] = max(0.0, a)

    # Band B: Step Structure, Pacing & Self-Containment (20 pts)
    b = 20.0
    if step_count < 4:
        b -= 7.0
        issues.append(f"Expected >= 4 discrete lesson steps (Intro + Content + Summary), found {step_count}")
    if not (parser.has_back_button and parser.has_next_button):
        b -= 4.0
        issues.append("Missing Back and Continue/Next step navigation buttons")
    if not has_step_counter or not has_time_estimate:
        b -= 3.0
        issues.append("Missing visible step position ('Step X of Y') or estimated reading minutes")
    if source_leaks:
        b -= 6.0
        issues.append(f"CRITICAL: External source leak references found: {sorted(set(source_leaks))}")
    if not parser.has_worked_example and not re.search(r"\bworked example\b", body_text, re.IGNORECASE):
        b -= 3.0
        issues.append("No explicit worked example block detected (add data-block='worked-example')")
    if not parser.has_recovery_script and not re.search(r"\b(?:recovery|troubleshoot)", body_text, re.IGNORECASE):
        b -= 3.0
        issues.append("No explicit recovery/troubleshooting procedure block detected")
    scores["structure_and_containment"] = max(0.0, b)

    # Band C: Visual / SVG Quality (15 pts)
    c = 15.0
    if svg_count == 0:
        c = 0.0
        issues.append("No inline <svg> diagrams found")
    else:
        if svg_count < 2:
            c -= 3.0
            issues.append("Only 1 inline SVG found; multi-step lessons benefit from >= 2 explanatory visuals")
        if accessible_svgs < svg_count:
            c -= 6.0
            issues.append(f"Only {accessible_svgs}/{svg_count} SVGs have viewBox, <title>, <desc>, and >= 2 text labels")
        if overcrowded_svgs > 0:
            c -= 3.0
            issues.append(f"{overcrowded_svgs} SVG(s) exceed shape density budget (> 24 shapes)")
        if svg_small_font_count > 0:
            c -= 3.0
            issues.append(f"{svg_small_font_count} SVG <text> label(s) use font-size < 12px")
    scores["visuals_and_svg"] = max(0.0, c)

    # Band D: Retention, Checkpoints & Explanatory Feedback (15 pts)
    d = 15.0
    if len(mc_quizzes) < 2:
        d -= 5.0
        issues.append(f"Expected >= 2 applied multiple-choice checkpoints, found {len(mc_quizzes)}")
    if not has_recall:
        d -= 4.0
        issues.append("No active free-recall or core prediction prompt detected")
    if len(substantive_feedbacks) < 2:
        d -= 4.0
        issues.append(f"Expected substantive explanatory feedback (>= 8 words) on checks, found {len(substantive_feedbacks)}")
    if imbalanced_mc:
        d -= 2.0 * min(2, len(imbalanced_mc))
        issues.append(f"MC option length imbalance (> 8 word spread): {imbalanced_mc}")
    scores["retention_and_checks"] = max(0.0, d)

    # Band E: ISO 24495-1 Plain Language & Unslop Discipline (15 pts)
    e = 15.0
    if generic_headings:
        e -= min(5.0, 2.0 * len(generic_headings))
        issues.append(f"Generic non-point-stating headings (ISO 24495-1 §5.2): {generic_headings}")
    if slop_hits:
        e -= min(5.0, 1.5 * len(slop_hits))
        issues.append(f"AI slop / inflated phrasing detected ({len(slop_hits)}): {sorted(set(slop_hits))[:6]}")
    if em_dash_count > 0:
        e -= min(3.0, 0.5 * em_dash_count)
        issues.append(f"Found {em_dash_count} em dash(es) '—'; use periods or commas")
    if long_paragraphs:
        e -= min(3.0, 1.0 * len(long_paragraphs))
        issues.append(f"{len(long_paragraphs)} paragraph(s) exceed 95 words (wall of text)")
    if analogy_hits:
        e -= min(2.0, 1.0 * len(analogy_hits))
        issues.append(f"Possible cliché analogy detected (prefer real causes): {analogy_hits[:3]}")
    scores["iso_plain_language"] = max(0.0, round(e, 1))

    # Band F: ASD-STE100 Register Discipline (20 pts)
    f = 20.0
    if not ste_blocks:
        f = 4.0 if (untagged_ol_total > 0 and not untagged_ol_violations) else 0.0
        issues.append("No explicit data-register='ste' blocks found (procedures, recovery scripts, definitions, feedback)")
    else:
        has_proc_block = any(blk.ste_type in ("procedure", "recovery") for blk in ste_blocks)
        has_def_block = any(blk.ste_type in ("definition", "feedback", "answer") for blk in ste_blocks)
        if not has_proc_block:
            f -= 5.0
            issues.append("Missing data-ste-type='procedure' or 'recovery' STE block")
        if not has_def_block:
            f -= 4.0
            issues.append("Missing data-ste-type='definition' or 'feedback' STE block")
        if not plain_blocks:
            f -= 2.0
            issues.append("No explicit data-register='plain' narrative blocks found alongside STE blocks")
        if ste_total_checked > 0:
            penalty = round((1.0 - ste_compliance_rate) * 14.0, 1)
            f -= penalty
            if ste_total_violations > 0:
                issues.append(
                    f"STE rule violations: {ste_total_violations}/{ste_total_checked} sentences "
                    f"(compliance {ste_compliance_rate * 100:.1f}%)"
                )
    scores["ste_discipline"] = max(0.0, round(f, 1))

    total_score = round(sum(scores.values()), 1)
    critical_failures = [x for x in issues if x.startswith("CRITICAL:")]

    return {
        "file": str(path),
        "total_score": total_score,
        "max_score": 100.0,
        "passed": total_score >= 85.0 and len(critical_failures) == 0,
        "critical_failure_count": len(critical_failures),
        "scores": scores,
        "metrics": {
            "total_words": total_words,
            "step_count": step_count,
            "svg_count": svg_count,
            "accessible_svgs": accessible_svgs,
            "mc_quiz_count": len(mc_quizzes),
            "has_recall": has_recall,
            "substantive_feedback_count": len(substantive_feedbacks),
            "generic_heading_count": len(generic_headings),
            "source_leak_count": len(source_leaks),
            "slop_hit_count": len(slop_hits),
            "em_dash_count": em_dash_count,
            "analogy_hit_count": len(analogy_hits),
            "long_paragraph_count": len(long_paragraphs),
            "external_url_count": len(non_allowlisted_urls),
            "root_color_override": root_color_override,
            "small_font_count": len(all_small_fonts),
            "plain_block_count": len(plain_blocks),
            "ste_block_count": len(ste_blocks),
            "ste_sentences_checked": ste_total_checked,
            "ste_violation_count": ste_total_violations,
            "ste_compliance_rate": ste_compliance_rate,
            "untagged_ol_checked": untagged_ol_total,
            "untagged_ol_violations": len(untagged_ol_violations),
            "ol_ste_compliance_rate": untagged_ol_ste_rate,
            "all_feedback_sentences_checked": all_fb_total,
            "all_feedback_ste_violations": len(all_fb_violations),
            "all_feedback_ste_compliance_rate": all_fb_ste_rate,
        },
        "issues": issues,
        "ste_violations_sample": (ste_proc_violations + ste_desc_violations)[:10],
    }


def _self_test() -> None:
    """Assert-based self-check verifying validator catches bad HTML and passes good HTML."""
    import tempfile

    bad_html = """<!DOCTYPE html><html><head>
    <link rel="stylesheet" href="https://example.com/bad.css">
    <style>:root { --bg: #fff; } p { font-size: 10px; }</style>
    </head><body>
    <h2>Introduction</h2>
    <p>In today's crucial landscape, we delve into Slide 4 as the lecturer mentioned — think of it like water in a pipe.</p>
    </body></html>"""

    good_html = """<!DOCTYPE html><html lang="en"><head><style>
    body { --fb-bg: #fff; --fb-fg: #111; background: var(--background, var(--fb-bg)); color: var(--foreground, var(--fb-fg)); font-size: 16px; }
    @media (prefers-color-scheme: dark) { body { --fb-bg: #111; --fb-fg: #eee; } }
    </style></head><body>
    <header><span>Step 1 of 4</span> <span>6 min</span></header>
    <section data-step="1" data-step-type="intro">
      <h1>Why voltage drops when a switch opens</h1>
      <div data-register="plain"><p>A buck converter lowers voltage without wasting power as heat.</p></div>
      <div class="checkpoint" data-quiz="prediction"><textarea placeholder="Predict what happens"></textarea></div>
    </section>
    <section data-step="2" data-step-type="content">
      <h2>The inductor resists sudden current change</h2>
      <div data-register="plain"><p>Current flows through the coil and builds a magnetic field.</p></div>
      <div data-register="ste" data-ste-type="definition"><p>An inductor stores energy in a magnetic field when current flows through its coil.</p></div>
      <svg viewBox="0 0 400 180" role="img" aria-labelledby="s1-t s1-d">
        <title id="s1-t">Inductor current path</title>
        <desc id="s1-d">Shows current entering the inductor coil while the switch stays closed.</desc>
        <rect x="20" y="40" width="100" height="50"></rect>
        <text x="30" y="70" font-size="14">Switch</text>
        <text x="200" y="70" font-size="14">Inductor</text>
      </svg>
      <div class="checkpoint" data-quiz="mc">
        <button data-option="a" data-feedback="Correct. The magnetic field pushes current forward when the switch opens.">Current continues forward through the coil</button>
        <button data-option="b" data-feedback="Incorrect. Current cannot drop to zero instantaneously in an ideal inductor.">Current stops immediately inside the coil</button>
      </div>
    </section>
    <section data-step="3" data-step-type="content">
      <h2>Duty cycle sets output voltage directly</h2>
      <div data-block="worked-example" data-register="plain"><p>With 12 V input and 25 percent duty cycle, output equals 3 V.</p></div>
      <svg viewBox="0 0 400 180" role="img" aria-labelledby="s2-t s2-d">
        <title id="s2-t">Duty cycle waveform</title>
        <desc id="s2-d">Shows switch pulse width and steady output voltage.</desc>
        <rect x="20" y="40" width="100" height="50"></rect>
        <text x="30" y="70" font-size="14">25% ON</text>
        <text x="200" y="70" font-size="14">3 V Out</text>
      </svg>
      <div data-register="ste" data-ste-type="recovery"><ol>
        <li>Measure the output voltage across the load capacitor.</li>
        <li>If output voltage drops below target, inspect the flyback diode.</li>
        <li>Replace any diode that shows an open circuit.</li>
      </ol></div>
      <div class="checkpoint" data-quiz="mc">
        <button data-option="a" data-feedback="Correct. Output equals input times duty cycle, so 12 times 0.5 equals 6 V.">Output voltage rises to six volts</button>
        <button data-option="b" data-feedback="Incorrect. Output scales linearly with duty cycle, not inversely.">Output voltage drops to three volts</button>
      </div>
    </section>
    <section data-step="4" data-step-type="summary">
      <h2>What you can now diagnose and fix</h2>
      <span data-complete="true">Done</span>
    </section>
    <nav><button>Back</button><button>Continue</button></nav>
    </body></html>"""

    with tempfile.TemporaryDirectory() as td:
        p_bad = Path(td) / "bad.html"
        p_good = Path(td) / "good.html"
        p_bad.write_text(bad_html, encoding="utf-8")
        p_good.write_text(good_html, encoding="utf-8")
        r_bad = validate_file(p_bad)
        r_good = validate_file(p_good)
        assert not r_bad["passed"], f"Bad HTML should fail: {r_bad}"
        assert r_bad["critical_failure_count"] >= 3, f"Expected >=3 critical failures: {r_bad['issues']}"
        assert r_good["passed"], f"Good HTML should pass: {r_good}"
        assert r_good["total_score"] >= 95.0, f"Expected >=95 on good HTML, got {r_good['total_score']}: {r_good['issues']}"
    print("validate_lesson.py self-test passed.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate standalone HTML lessons.")
    ap.add_argument("files", nargs="*", help="HTML files to validate")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    ap.add_argument("--self-test", action="store_true", help="Run internal self-test")
    args = ap.parse_args()

    if args.self_test:
        _self_test()
        return 0

    if not args.files:
        ap.error("Provide one or more HTML files, or run --self-test.")

    results = [validate_file(Path(f)) for f in args.files]
    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2))
    else:
        for r in results:
            status = "PASS" if r["passed"] else "FAIL"
            print(f"[{status}] {r['file']} — {r['total_score']}/{r['max_score']} (critical: {r['critical_failure_count']})")
            print("  Bands:", ", ".join(f"{k}={v}" for k, v in r["scores"].items()))
            if r["issues"]:
                print("  Issues:")
                for iss in r["issues"]:
                    print(f"    - {iss}")
            if r["ste_violations_sample"]:
                print("  STE sentence violations (sample):")
                for v in r["ste_violations_sample"][:5]:
                    print(f"    - [{v['block']}] ({v['words']}w) {v['issues']}: {v['sentence']}")

    return 0 if all(r["passed"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
