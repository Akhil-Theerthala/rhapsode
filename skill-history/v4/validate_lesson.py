#!/usr/bin/env python3
"""Deterministic validator v4 for standalone HTML lessons.

Checks HTML self-containment, WCAG 2.2 sRGB contrast (>= 4.5:1) in light and dark
mode, static-first accessible SVGs with arrowheads, geometry checks (viewBox
clipping, text collisions, circle-covered arrowheads, pixel-coordinate caption
leaks), step pacing, .innerText read-time traps (comment-stripped), closed POE
prediction loops, Haladyna MC option count & answer-key balance, Roediger-Karpicke
overt recall inputs, ISO 24495-1 plain language, strict ASD-STE100 single-action
atomicity, gerund-opener ban, warning limits, heading-to-step count parity,
acronym expansion, and inline JS syntax.
Uses Python standard library only (plus optional `node --check` if available).
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

GENERIC_HEADINGS = {
    "introduction", "intro", "overview", "background", "general information",
    "details", "more information", "considerations", "conclusion", "summary",
    "recap", "wrap-up", "wrap up", "getting started", "basics", "fundamentals",
    "key concepts",
}

SOURCE_LEAK_PATTERNS = [
    r"\bas shown in slide\b", r"\bon slide\s+\d+\b", r"\bslide\s+\d+\b",
    r"\bfrom the slides\b", r"\bthe transcript\b", r"\bin the transcript\b",
    r"\bthe lecturer\b", r"\bthe speaker mentioned\b", r"\bprof\.\s+mehta\b",
    r"\bsee textbook\b", r"\bcheck the attached\b", r"\bopen the pdf\b",
    r"\blab\s+3\s+is\s+due\b", r"\bhdmi\s+dongle\b",
    r"\bthe brief (?:states|says|mentions|notes)\b", r"\bin the brief\b",
    r"\bthe source (?:file|doc|document|notes)\b",
    r"\bself-contained and match\b",
]

AI_SLOP_PATTERNS = [
    r"\bdelve\b", r"\bcrucial\b", r"\bpivotal\b", r"\btapestry\b",
    r"\bunderscore[sd]?\b", r"\bfoster(?:s|ed|ing)?\b", r"\bshowcase[sd]?\b",
    r"\blandscape\b", r"\bvibrant\b", r"\brealm\b", r"\btestament\b",
    r"\bboast[sd]?\b", r"\bserves? as\b", r"\bstands? as\b",
    r"\bleverage[sd]?\b", r"\butilize[sd]?\b", r"\bin today'?s\b",
    r"\bit is important to note\b", r"\bneedless to say\b",
    r"\bgame[- ]changer\b", r"\bfascinating\b", r"\bseamless(?:ly)?\b",
]

ANALOGY_PATTERNS = [
    r"\bthink of (?:it|this|them) like\b",
    r"\bjust like (?:a|an|water|traffic|a highway|a pipe)\b",
    r"\bimagine a (?:water|highway|traffic|river|pipe|sponge)\b",
    r"\blike water (?:flowing|in a pipe)\b",
    r"\bsimilar to a (?:highway|traffic jam|plumbing)\b",
    r"\bmolecular scissors\b",
]

PASSIVE_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being|should be|must be|can be|will be)\s+"
    r"(?:[a-z]+ly\s+)?([a-z]+(?:ed|en|wn|lt|pt|nt|st))\b",
    re.IGNORECASE,
)

PASSIVE_EXCEPTIONS = {
    "based", "closed", "connected", "consistent", "different", "equal",
    "fast", "fixed", "high", "important", "known", "least", "left", "less",
    "lost", "most", "next", "open", "past", "present", "ready", "required",
    "right", "saturated", "stable", "stuck", "true", "uncommitted", "valid",
    "wrong",
}

STE_WEAK_MODALS_RE = re.compile(
    r"\b(?:should|might|could|would|try to|consider|simply|easily|quickly|just|please|kindly)\b",
    re.IGNORECASE,
)

TRAILING_CONDITION_RE = re.compile(
    r"\b(?:before you|before [a-z]+ing|when [a-z]+|unless [a-z]+|if [a-z]+)\b",
    re.IGNORECASE,
)

CONDITION_STARTERS = (
    "if ", "when ", "before ", "after ", "while ", "unless ", "until ",
    "warning:", "caution:", "note:", "do not ", "never ",
)

IMPERATIVE_VERBS = {
    "add", "adjust", "align", "apply", "ask", "audit", "avoid", "block", "build",
    "calculate", "cap", "change", "check", "choose", "clamp", "clear", "close",
    "collect", "compare", "compute", "confirm", "connect", "contact", "continue",
    "convert", "copy", "count", "create", "cut", "decrease", "define", "delete",
    "demote", "disable", "discharge", "disconnect", "divide", "do", "document",
    "drain", "draw", "drop", "edit", "enable", "enforce", "enter", "escalate",
    "estimate", "evaluate", "examine", "explain", "file", "find", "fix", "follow",
    "freeze", "get", "give", "grind", "halt", "hold", "identify", "increase",
    "inspect", "install", "isolate", "issue", "keep", "label", "limit", "list",
    "load", "lock", "log", "lower", "make", "map", "mark", "match", "measure",
    "merge", "monitor", "move", "multiply", "name", "negotiate", "never", "note",
    "notify", "observe", "obtain", "open", "order", "pause", "pay", "perform",
    "pick", "place", "plot", "polish", "predict", "prepare", "press", "prevent",
    "print", "probe", "pull", "push", "put", "raise", "read", "recalculate",
    "recalibrate", "recheck", "record", "reduce", "reject", "release", "remove",
    "repair", "repeat", "replace", "report", "request", "require", "reset",
    "resolve", "restart", "restore", "restrict", "resume", "retire", "retry",
    "return", "review", "round", "route", "run", "save", "scan", "schedule",
    "select", "send", "separate", "set", "shift", "show", "shut", "skip", "solve",
    "sort", "split", "start", "state", "step", "stop", "store", "subtract",
    "switch", "take", "test", "tighten", "trace", "track", "trigger", "trim",
    "truncate", "turn", "unplug", "update", "use", "validate", "verify", "wait",
    "watch", "write", "zero",
}

NUMBER_WORDS = {
    "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "2": 2, "3": 3, "4": 4, "5": 5,
    "6": 6, "7": 7, "8": 8, "9": 9, "10": 10,
}

# Domain acronyms that must be expanded at least once if used >= 2 times (exact case).
ACRONYM_EXPANSIONS = {
    "RAAS": r"renin[\s-]+angiotensin[\s-]+aldosterone",
    "PWM": r"pulse[\s-]+width\s+modulation",
    "P&L": r"profit\s+(?:and|&)\s+loss",
    "ROC": r"receiver\s+operating\s+characteristic",
    "ESR": r"equivalent\s+series\s+resistance",
    "CCM": r"continuous\s+conduction\s+mode",
    "DCM": r"discontinuous\s+conduction\s+mode",
    "GFR": r"glomerular\s+filtration\s+rate",
    "MAP": r"mean\s+arterial\s+pressure",
    "SVR": r"systemic\s+vascular\s+resistance",
    "CCC": r"cash\s+conversion\s+cycle",
    "DIO": r"days\s+inventory\s+outstanding",
    "DSO": r"days\s+sales\s+outstanding",
    "DPO": r"days\s+payable\s+outstanding",
    "RPC": r"remote\s+procedure\s+call",
    "ECG": r"electrocardiogram",
    "NSAID": r"nonsteroidal\s+anti[\s-]+inflammatory",
    "AC": r"alternating\s+current",
    "DC": r"direct\s+current",
    "IV": r"intravenous",
    "MOSFET": r"metal[\s-]+oxide[\s-]+semiconductor",
    "CT": r"computed\s+tomography",
    "SD": r"standard\s+deviation",
    "AR": r"accounts\s+receivable",
    "COGS": r"cost\s+of\s+goods\s+sold",
    "OpEx": r"operating\s+expense",
    "DBP": r"diastolic\s+blood\s+pressure",
    "SBP": r"systolic\s+blood\s+pressure",
    "QRS": r"qrs\s+complex|ventricular\s+depolarization",
}

GERUND_OPENER_RE = re.compile(
    r"\b(?:before|when|after|while)\s+([a-z]{3,}ing)\b",
    re.IGNORECASE,
)

PIXEL_LEAK_RE = re.compile(r"\bx\s*=\s*\d+\s*[<>]=?\s*\d+\b", re.IGNORECASE)

COMPOUND_STE_ACTION_RE = re.compile(
    r"(?:,\s*or|\band)\s+"
    r"(apply|adjust|calculate|check|compare|compute|confirm|connect|discharge|disconnect|"
    r"escalate|freeze|give|hold|inspect|install|isolate|match|measure|monitor|negotiate|"
    r"notify|obtain|order|probe|recalculate|record|remove|repeat|replace|require|reset|"
    r"restart|restore|stop|switch|test|verify)\s+"
    r"(?:the|a|an|for|if|all|any|your|both|every|each|whether|dehydration|inventory|confirmed|"
    r"baseline|output|input|current|voltage|pressure|potassium|scanner|hardware|logs|nodes)\b",
    re.IGNORECASE,
)


def parse_hex_color(val: str) -> tuple[int, int, int] | None:
    s = val.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", s)
    if not m:
        return None
    h = m.group(1)
    if len(h) == 3:
        return (int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16))
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def ch(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def wcag_contrast(hex1: str, hex2: str) -> float | None:
    c1, c2 = parse_hex_color(hex1), parse_hex_color(hex2)
    if not c1 or not c2:
        return None
    l1, l2 = relative_luminance(c1), relative_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def extract_theme_vars(css_text: str) -> tuple[dict[str, str], dict[str, str]]:
    """Extract --fb-* CSS variables from light body{} and dark @media body{}."""
    # Strip CSS comments first
    clean = re.sub(r"/\*.*?\*/", "", css_text, flags=re.DOTALL)
    dark_chunks: list[str] = []
    light_parts: list[str] = []
    idx = 0
    for m in re.finditer(r"@media\s*\([^)]*prefers-color-scheme\s*:\s*dark[^)]*\)\s*\{", clean, re.IGNORECASE):
        light_parts.append(clean[idx:m.start()])
        depth = 1
        pos = m.end()
        while pos < len(clean) and depth > 0:
            if clean[pos] == "{":
                depth += 1
            elif clean[pos] == "}":
                depth -= 1
            pos += 1
        dark_chunks.append(clean[m.end():pos - 1])
        idx = pos
    light_parts.append(clean[idx:])
    light_css = "\n".join(light_parts)
    dark_css = "\n".join(dark_chunks)

    def vars_from(src: str) -> dict[str, str]:
        out: dict[str, str] = {}
        for bm in re.finditer(r"(?:^|[}\s,])body\s*\{([^}]*)\}", src, re.DOTALL | re.IGNORECASE):
            for vm in re.finditer(r"(--fb-[a-z0-9-]+)\s*:\s*([^;}\n]+)", bm.group(1), re.IGNORECASE):
                out[vm.group(1).lower()] = vm.group(2).strip()
        return out

    light_vars = vars_from(light_css)
    dark_vars = dict(light_vars)
    dark_vars.update(vars_from(dark_css))
    return light_vars, dark_vars


def clean_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str) -> list[str]:
    text = clean_ws(text)
    if not text:
        return []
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
    tokens = re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", sentence)
    return len(tokens)


def is_passive(sentence: str) -> bool:
    for m in PASSIVE_RE.finditer(sentence):
        if m.group(1).lower() not in PASSIVE_EXCEPTIONS:
            return True
    return False


def has_trailing_condition(sentence: str) -> str | None:
    """Detect condition clauses placed after the main imperative verb in STE."""
    s = re.sub(r"^(?:WARNING|CAUTION|NOTE)\s*:\s*", "", sentence.strip(), flags=re.IGNORECASE)
    # Only flag if the condition occurs after word 3 (not at the start)
    words = s.split()
    if len(words) <= 4:
        return None
    tail = " ".join(words[3:])
    m = TRAILING_CONDITION_RE.search(tail)
    if m:
        return m.group(0)
    return None


@dataclass
class Block:
    tag: str
    register: str
    ste_type: str
    block_role: str
    step_id: str = ""
    text: str = ""
    list_items: list[str] = field(default_factory=list)


@dataclass
class SvgInfo:
    has_viewbox: bool = False
    viewbox: tuple[float, float, float, float] | None = None
    has_title: bool = False
    has_desc: bool = False
    has_role_img: bool = False
    has_aria_labelledby: bool = False
    is_decorative_icon: bool = False
    shape_count: int = 0
    connector_count: int = 0
    has_marker_or_arrow: bool = False
    text_count: int = 0
    hardcoded_white_text: int = 0
    small_font_texts: list[str] = field(default_factory=list)
    title_text: str = ""
    desc_text: str = ""
    arrow_endpoints: list[tuple[float, float]] = field(default_factory=list)
    circles: list[tuple[float, float, float]] = field(default_factory=list)
    text_nodes: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class QuizInfo:
    qtype: str
    options: list[str] = field(default_factory=list)
    feedbacks: list[str] = field(default_factory=list)
    correct_keys: list[str] = field(default_factory=list)
    has_input: bool = False


class LessonHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.styles: list[str] = []
        self.scripts: list[str] = []
        self.external_urls: list[str] = []
        self.headings: list[tuple[str, str, str]] = []  # (tag, text, step_id)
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
        self.has_prediction_echo = False
        self.prediction_input_ids: list[str] = []
        self.button_texts: list[str] = []
        self.all_ol_items: list[str] = []

        self._cur_step_id = ""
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
        self._in_svg_text = False
        self._cur_svg_text: dict[str, Any] | None = None
        self._in_ol_depth = 0
        self._in_li = False
        self._li_buf: list[str] = []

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

        ctx: dict[str, Any] = {"tag": t, "started_block": False, "started_quiz": False, "started_step": False}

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
                if self._active_quiz is not None:
                    self._active_quiz.has_input = True
                    if self._active_quiz.qtype == "prediction" and ad.get("id"):
                        self.prediction_input_ids.append(ad["id"])
        elif t == "ol":
            self._in_ol_depth += 1
        elif t == "li":
            self._in_li = True
            self._li_buf = []

        if "data-prediction-echo" in ad or "prediction-echo" in cls:
            self.has_prediction_echo = True

        # Step detection: only block-level lesson step containers (never simulator buttons)
        if t in ("section", "article", "div", "main") and (
            "data-step-type" in ad
            or ("data-step" in ad and t != "div")
            or ("data-step" in ad and re.search(r"\b(?:lesson-step|step-panel|step-card|step)\b", cls))
            or re.search(r"\b(?:lesson-step|step-panel|step)\b", cls)
        ):
            step_id = ad.get("data-step", f"step-{len(self.steps) + 1}")
            step_kind = ad.get("data-step-type", "")
            self.steps.append({"id": step_id, "kind": step_kind, "cls": cls})
            self._cur_step_id = step_id
            ctx["started_step"] = True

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
                step_id=self._cur_step_id,
            )
            self.blocks.append(blk)
            self._active_blocks.append(blk)
            ctx["started_block"] = True

        quiz_type = (
            ad.get("data-quiz", "").lower()
            or ad.get("data-check", "").lower()
            or ad.get("data-question", "").lower()
            or ad.get("data-qid", "").lower()
            or ad.get("data-recall", "").lower()
        )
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
                if ad.get("data-correct", "").lower() == "true" or ad.get("data-ok", "").lower() == "true":
                    opt_key = ad.get("data-option", "").strip().lower()
                    if not opt_key:
                        idx_k = len(self._active_quiz.options)
                        opt_key = chr(ord("a") + min(idx_k, 5))
                    self._active_quiz.correct_keys.append(opt_key)
                fb_attr = ad.get("data-feedback", "") or ad.get("data-explain", "") or ad.get("data-why", "") or ad.get("data-msg", "")
                if fb_attr.strip():
                    self._active_quiz.feedbacks.append(clean_ws(fb_attr))
            if (
                "data-feedback" in ad
                and not ("data-option" in ad or "data-choice" in ad or "data-correct" in ad or "data-ok" in ad)
            ) or ste_type == "feedback" or re.search(r"\b(?:quiz-feedback|feedback-box|feedback|model-answer|ste-feedback)\b", cls):
                self._in_quiz_feedback = True
                self._quiz_fb_buf = []

        if t == "svg":
            self._in_svg = True
            aria_hidden = ad.get("aria-hidden", "").lower() == "true"
            w_num = re.match(r"^(\d+(?:\.\d+)?)", ad.get("width", ""))
            is_small_icon = aria_hidden or (w_num is not None and float(w_num.group(1)) <= 36)
            vb_str = ad.get("viewbox", "").strip()
            vb_tuple: tuple[float, float, float, float] | None = None
            vb_nums = re.findall(r"-?\d+(?:\.\d+)?", vb_str)
            if len(vb_nums) == 4:
                vb_tuple = (float(vb_nums[0]), float(vb_nums[1]), float(vb_nums[2]), float(vb_nums[3]))
            self._cur_svg = SvgInfo(
                has_viewbox=bool(vb_str),
                viewbox=vb_tuple,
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
            elif t == "marker":
                self._cur_svg.has_marker_or_arrow = True
            elif t == "polygon":
                self._cur_svg.shape_count += 1
            elif t in ("rect", "circle", "ellipse"):
                if ad.get("width", "") not in ("100%",):
                    self._cur_svg.shape_count += 1
                if t == "circle":
                    try:
                        cx = float(ad.get("cx", ""))
                        cy = float(ad.get("cy", ""))
                        cr = float(ad.get("r", ""))
                        if cr >= 4.0:
                            self._cur_svg.circles.append((cx, cy, cr))
                    except ValueError:
                        pass
            elif t in ("line", "polyline", "path"):
                if ad.get("marker-end") or ad.get("marker-start"):
                    self._cur_svg.has_marker_or_arrow = True
                if t == "line" and ad.get("marker-end"):
                    try:
                        x2 = float(ad.get("x2", ""))
                        y2 = float(ad.get("y2", ""))
                        self._cur_svg.arrow_endpoints.append((x2, y2))
                    except ValueError:
                        pass
                elif t == "path" and ad.get("marker-end"):
                    d_str = ad.get("d", "")
                    m_end = re.search(r"[ML]\s*(-?\d+(?:\.\d+)?)[,\s]+(-?\d+(?:\.\d+)?)\s*$", d_str.strip())
                    if m_end:
                        self._cur_svg.arrow_endpoints.append((float(m_end.group(1)), float(m_end.group(2))))
                self._cur_svg.connector_count += 1
            elif t == "text":
                self._cur_svg.text_count += 1
                fill = ad.get("fill", "").strip().lower()
                if fill in ("#fff", "#ffffff", "white", "#e6f2f2", "#eef", "#f8fafc"):
                    self._cur_svg.hardcoded_white_text += 1
                try:
                    tx = float(ad.get("x", ""))
                    ty = float(ad.get("y", ""))
                    fs_m = re.search(r"(\d+(?:\.\d+)?)", ad.get("font-size", "") or "12")
                    tfs = float(fs_m.group(1)) if fs_m else 12.0
                    self._cur_svg_text = {
                        "x": tx,
                        "y": ty,
                        "fs": tfs,
                        "anchor": ad.get("text-anchor", "start").strip().lower(),
                        "rotated": "rotate" in ad.get("transform", "").lower(),
                        "text": "",
                    }
                    self._in_svg_text = True
                except ValueError:
                    self._cur_svg_text = None
                    self._in_svg_text = False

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
                self.headings.append((t, htxt, self._cur_step_id))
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
            self._in_svg_text = False
            self._cur_svg_text = None
        elif t == "text" and self._in_svg and self._in_svg_text:
            if self._cur_svg is not None and self._cur_svg_text is not None:
                self._cur_svg_text["text"] = clean_ws(self._cur_svg_text["text"])
                if self._cur_svg_text["text"]:
                    self._cur_svg.text_nodes.append(self._cur_svg_text)
            self._in_svg_text = False
            self._cur_svg_text = None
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

        for i in range(len(self._tag_stack) - 1, -1, -1):
            if self._tag_stack[i]["tag"] == t:
                popped = self._tag_stack.pop(i)
                if popped["started_block"] and self._active_blocks:
                    self._active_blocks.pop()
                if popped["started_quiz"]:
                    self._active_quiz = None
                if popped["started_step"]:
                    self._cur_step_id = ""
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
        if self._in_svg_text and self._cur_svg_text is not None:
            self._cur_svg_text["text"] += data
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
    found: list[str] = []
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
    check_trailing_cond: bool = False,
    atomic_li: bool = False,
    check_gerund_opener: bool = False,
    check_compound_cmd: bool = False,
) -> tuple[int, list[dict[str, Any]]]:
    total_sentences = 0
    violations: list[dict[str, Any]] = []
    for raw in items:
        sents = split_sentences(raw)
        if atomic_li and len(sents) > 1:
            violations.append({
                "block": label,
                "sentence": raw[:140],
                "words": count_words(raw),
                "issues": [f"multi_sentence_li={len(sents)} (max 1 instruction per <li>)"],
            })
        for sent in sents:
            if sent.endswith(":") and count_words(sent) <= 4:
                continue
            total_sentences += 1
            wc = count_words(sent)
            issues: list[str] = []
            if wc > max_words:
                issues.append(f"word_count={wc} (max {max_words})")
            if is_passive(sent):
                issues.append("passive_voice")
            if check_trailing_cond:
                tc = has_trailing_condition(sent)
                if tc:
                    issues.append(f"trailing_condition='{tc}'")
            if check_gerund_opener:
                mg = GERUND_OPENER_RE.search(sent)
                if mg:
                    issues.append(f"gerund_opener='{mg.group(0)}' (use finite verb 'Before you ...')")
            if atomic_li or check_compound_cmd:
                m_comp = COMPOUND_STE_ACTION_RE.search(sent)
                if m_comp:
                    issues.append(f"compound_action='{m_comp.group(0)}'")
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
                    re.search(rf"\b{v}\b", low[5:].strip()[:16])
                    for v in ("remove", "open", "set", "run", "check", "apply", "stop")
                ):
                    issues.append("command_inside_note")
            if issues:
                violations.append({"block": label, "sentence": sent, "words": wc, "issues": issues})
    return total_sentences, violations


def check_svg_geometry(svg: SvgInfo, idx: int) -> list[str]:
    """Check static SVG text clipping, text-text collisions, and circle-covered arrowheads."""
    errs: list[str] = []
    # 1. Arrowhead buried under a circle node
    for ax, ay in svg.arrow_endpoints:
        for cx, cy, cr in svg.circles:
            if math.hypot(cx - ax, cy - ay) <= cr * 0.7:
                errs.append(f"SVG#{idx}: <circle r={cr:.0f}> at ({cx:.0f},{cy:.0f}) covers arrow endpoint ({ax:.0f},{ay:.0f})")
                break

    # 2. Static text viewBox clipping & text-to-text collisions
    boxes: list[tuple[float, float, float, float, str]] = []
    for tn in svg.text_nodes:
        if tn["rotated"]:
            continue
        txt = tn["text"]
        if len(txt) < 2:
            continue
        fs = tn["fs"]
        w = len(txt) * fs * 0.54
        x, y = tn["x"], tn["y"]
        anc = tn["anchor"]
        if anc == "middle":
            left, right = x - w / 2.0, x + w / 2.0
        elif anc == "end":
            left, right = x - w, x
        else:
            left, right = x, x + w
        top, bot = y - fs * 0.85, y + fs * 0.15

        if svg.viewbox is not None:
            vx, vy, vw, vh = svg.viewbox
            if left < vx - 6 or right > vx + vw + 6 or top < vy - 6 or bot > vy + vh + 6:
                errs.append(f"SVG#{idx}: text '{txt[:24]}' clips viewBox {svg.viewbox}")
        boxes.append((left, top, right, bot, txt))

    for i in range(len(boxes)):
        l1, t1, r1, b1, s1 = boxes[i]
        for j in range(i + 1, len(boxes)):
            l2, t2, r2, b2, s2 = boxes[j]
            ox = min(r1, r2) - max(l1, l2)
            oy = min(b1, b2) - max(t1, t2)
            if ox > 8.0 and oy > 5.0:
                errs.append(f"SVG#{idx}: text overlap '{s1[:18]}' vs '{s2[:18]}'")
    return errs


def check_js_syntax(js_text: str) -> str | None:
    if not js_text.strip() or not shutil.which("node"):
        return None
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
        tf.write(js_text)
        tmp_path = tf.name
    try:
        res = subprocess.run(["node", "--check", tmp_path], capture_output=True, text=True, timeout=5)
        if res.returncode != 0:
            return clean_ws(res.stderr or res.stdout)[:160]
        return None
    except Exception:
        return None
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def validate_file(path: Path) -> dict[str, Any]:
    raw_html = path.read_text(encoding="utf-8")
    parser = LessonHTMLParser()
    parser.feed(raw_html)

    css_text = "\n".join(parser.styles)
    js_text = "\n".join(parser.scripts)
    body_text = clean_ws(" ".join(parser.body_text_parts))
    total_words = count_words(body_text)

    # 1. Standalone HTML, JS Syntax & Dark-Mode Contrast checks
    css_ext_urls = re.findall(
        r"@import\s+url\(['\"]?(https?://[^)'\"]+)|url\(['\"]?(https?://[^)'\"]+)",
        css_text,
        re.IGNORECASE,
    )
    for pair in css_ext_urls:
        u = pair[0] or pair[1]
        if u:
            parser.external_urls.append(f"css={u}")

    non_allowlisted_urls = [
        u for u in parser.external_urls
        if "gstatic.com/antigravity/web/dev/tailwindcss.min.js" not in u
    ]

    root_blocks = re.findall(r":root\s*\{([^}]*)\}", css_text, re.DOTALL | re.IGNORECASE)
    root_color_override = any(
        re.search(r"--(?:bg|fg|background|foreground|fb-|card|surface|text|accent|primary)\b", blk, re.IGNORECASE)
        for blk in root_blocks
    )
    has_dark_media = bool(re.search(r"prefers-color-scheme\s*:\s*dark", css_text, re.IGNORECASE))
    has_host_var_reads = bool(re.search(r"var\(\s*--(?:background|foreground)\s*,", css_text, re.IGNORECASE))

    # Detect hardcoded white text (#fff/#ffffff) on accent/teal/warn/ok fills in CSS
    css_white_on_accent = 0
    for rule_m in re.finditer(r"([^{]+)\{([^}]+)\}", css_text, re.DOTALL):
        body_css = rule_m.group(2)
        uses_accent_bg = re.search(
            r"background(?:-color)?\s*:\s*var\(\s*--fb-(?:accent|teal|primary|warn|ok|signal)\b",
            body_css,
            re.IGNORECASE,
        )
        hardcodes_white = re.search(r"(?:^|;|\s)color\s*:\s*(?:#fff(?:fff)?|white)\b", body_css, re.IGNORECASE)
        if uses_accent_bg and hardcodes_white:
            css_white_on_accent += 1
    svg_white_text_count = sum(s.hardcoded_white_text for s in parser.svgs)
    has_on_accent_token = bool(re.search(r"--fb-on-(?:accent|primary|warn|teal)", css_text, re.IGNORECASE))
    dark_contrast_bugs = css_white_on_accent + svg_white_text_count

    css_small_fonts = []
    for m in re.finditer(r"font-size\s*:\s*(\d+(?:\.\d+)?)\s*px", css_text, re.IGNORECASE):
        if float(m.group(1)) < 12:
            css_small_fonts.append(f"css font-size:{m.group(1)}px")
    all_small_fonts = parser.inline_small_fonts + css_small_fonts

    # Real WCAG 2.2 sRGB contrast verification on light & dark --fb-* token pairs
    light_vars, dark_vars = extract_theme_vars(css_text)
    wcag_failures: list[str] = []
    wcag_ratios: list[float] = []
    token_pairs = [
        ("--fb-bg", "--fb-fg"),
        ("--fb-accent", "--fb-on-accent"),
        ("--fb-warn", "--fb-on-warn"),
        ("--fb-ok", "--fb-on-ok"),
    ]
    for mode_name, vmap in (("light", light_vars), ("dark", dark_vars)):
        for bg_k, fg_k in token_pairs:
            if bg_k in vmap and fg_k in vmap:
                ratio = wcag_contrast(vmap[bg_k], vmap[fg_k])
                if ratio is not None:
                    wcag_ratios.append(ratio)
                    if ratio < 4.5:
                        wcag_failures.append(f"{mode_name} {fg_k} on {bg_k} = {ratio}:1 (<4.5:1)")
    has_placeholder_token = bool(re.search(r"#PICK_DOMAIN|REPLACE_WITH_DOMAIN", css_text, re.IGNORECASE))
    min_wcag_ratio = min(wcag_ratios) if wcag_ratios else None

    # Catch .innerText trap when .step panels use display:none (strip JS comments first!)
    js_no_comments = re.sub(r"//[^\n]*|/\*.*?\*/", "", js_text, flags=re.DOTALL)
    uses_innertext_on_hidden = bool(
        re.search(r"\.innerText\b", js_no_comments)
        and re.search(r"\.step\s*\{[^}]*display\s*:\s*none", css_text, re.DOTALL | re.IGNORECASE)
    )

    js_syntax_err = check_js_syntax(js_text)

    # 2. Structure, Containment, Count Parity & Acronym checks
    generic_headings = [
        h for _, h, _ in parser.headings
        if re.sub(r"^(?:step\s+\d+\s*[:.\-]\s*)", "", h.strip().lower()) in GENERIC_HEADINGS
    ]
    all_visible_and_fb = body_text + " " + " ".join(fb for q in parser.quizzes for fb in q.feedbacks)
    source_leaks = []
    for pat in SOURCE_LEAK_PATTERNS:
        for m in re.finditer(pat, all_visible_and_fb, re.IGNORECASE):
            source_leaks.append(m.group(0))

    slop_hits = []
    for pat in AI_SLOP_PATTERNS:
        for m in re.finditer(pat, all_visible_and_fb, re.IGNORECASE):
            slop_hits.append(m.group(0))

    em_dash_count = all_visible_and_fb.count("—")
    analogy_hits = []
    for pat in ANALOGY_PATTERNS:
        for m in re.finditer(pat, all_visible_and_fb, re.IGNORECASE):
            analogy_hits.append(m.group(0))

    long_paragraphs = [
        {"words": count_words(p), "preview": p[:90]}
        for p in parser.paragraphs
        if count_words(p) > 95
    ]

    # Check unexpanded domain acronyms used >= 2 times
    unexpanded_acronyms = []
    for acr, exp_pat in ACRONYM_EXPANSIONS.items():
        if acr == "P&L":
            uses = len(re.findall(r"\bP&L\b", body_text))
        else:
            uses = len(re.findall(rf"\b{re.escape(acr)}\b", body_text))
        if uses >= 2 and not re.search(exp_pat, body_text, re.IGNORECASE):
            unexpanded_acronyms.append(acr)

    # Check heading/prose step count vs actual <ol> step count in STE procedure/recovery blocks
    count_mismatches = []
    ste_proc_blocks = [b for b in parser.blocks if b.register == "ste" and b.ste_type in ("procedure", "recovery")]
    step_headings_by_step: dict[str, list[str]] = {}
    for _, htxt, sid in parser.headings:
        step_headings_by_step.setdefault(sid, []).append(htxt)
    for blk in ste_proc_blocks:
        if blk.list_items and blk.step_id in step_headings_by_step:
            actual_n = len(blk.list_items)
            for htxt in step_headings_by_step[blk.step_id]:
                m = re.search(
                    r"\b(two|three|four|five|six|seven|eight|nine|ten|\d+)[\s-]+(?:step|item|stage|guardrail)",
                    htxt,
                    re.IGNORECASE,
                )
                if m:
                    promised = NUMBER_WORDS.get(m.group(1).lower())
                    if promised and promised != actual_n:
                        count_mismatches.append(f"heading promises {promised} steps, <ol> has {actual_n} ({htxt})")

    oversized_ste_lists = [len(b.list_items) for b in ste_proc_blocks if len(b.list_items) > 8]

    step_count = len(parser.steps)
    has_step_counter = bool(re.search(r"step\s+\d+\s+of\s+\d+", raw_html, re.IGNORECASE))
    has_time_estimate = bool(re.search(r"\b\d+(?:\s*[-–to]+\s*\d+)?\s*min(?:ute)?s?\b", body_text, re.IGNORECASE))

    # 3. SVG checks (including arrowheads, static geometry & overlap/clipping)
    svg_count = len(parser.svgs)
    accessible_svgs = sum(
        1 for s in parser.svgs
        if s.has_viewbox and s.has_title and s.has_desc and s.text_count >= 2
    )
    svgs_with_arrows = sum(1 for s in parser.svgs if s.has_marker_or_arrow)
    connector_svgs = sum(1 for s in parser.svgs if s.connector_count >= 2)
    overcrowded_svgs = sum(1 for s in parser.svgs if s.shape_count > 24)
    svg_small_font_count = sum(len(s.small_font_texts) for s in parser.svgs)
    svg_geom_errors: list[str] = []
    for idx, s in enumerate(parser.svgs, start=1):
        svg_geom_errors.extend(check_svg_geometry(s, idx))
    pixel_leaks = PIXEL_LEAK_RE.findall(body_text)

    # 4. Quiz, Closed POE Prediction Loop & Retention checks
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
    recall_quizzes = [q for q in parser.quizzes if q.qtype == "recall"]
    recall_without_input = [i + 1 for i, q in enumerate(recall_quizzes) if not q.has_input]
    short_mc_options = [i + 1 for i, q in enumerate(mc_quizzes) if len(q.options) < 4]
    mc_correct_keys = [q.correct_keys[0] for q in mc_quizzes if q.correct_keys]
    mc_key_bias_msg = ""
    if len(mc_correct_keys) >= 3:
        top_key, top_cnt = Counter(mc_correct_keys).most_common(1)[0]
        if top_cnt / len(mc_correct_keys) > 0.7:
            mc_key_bias_msg = f"'{top_key}' used {top_cnt}/{len(mc_correct_keys)} times ({mc_correct_keys})"
    has_prediction_quiz = any(q.qtype == "prediction" for q in parser.quizzes)
    prediction_wired = parser.has_prediction_echo if has_prediction_quiz else True
    substantive_feedbacks = [f for f in all_feedbacks if count_words(f) >= 8]

    # 5. Dual-register STE checks (now checking trailing conditions in warnings/procedures!)
    ste_blocks = [b for b in parser.blocks if b.register == "ste"]
    plain_blocks = [b for b in parser.blocks if b.register == "plain"]

    ste_proc_total = 0
    ste_proc_violations: list[dict[str, Any]] = []
    ste_desc_total = 0
    ste_desc_violations: list[dict[str, Any]] = []

    for b in ste_blocks:
        items = b.list_items if b.list_items else [b.text]
        if b.ste_type in ("procedure", "recovery"):
            tot, viols = check_ste_sentences(
                items,
                max_words=20,
                procedural=True,
                label=f"ste:{b.ste_type}",
                check_trailing_cond=True,
                atomic_li=bool(b.list_items),
                check_gerund_opener=True,
            )
            ste_proc_total += tot
            ste_proc_violations.extend(viols)
        elif b.ste_type == "warning":
            tot, viols = check_ste_sentences(
                items,
                max_words=20,
                procedural=False,
                label="ste:warning",
                check_trailing_cond=True,
                check_gerund_opener=True,
                check_compound_cmd=True,
            )
            ste_desc_total += tot
            ste_desc_violations.extend(viols)
        else:
            tot, viols = check_ste_sentences(items, max_words=25, procedural=False, label=f"ste:{b.ste_type}")
            ste_desc_total += tot
            ste_desc_violations.extend(viols)

    if script_feedbacks:
        tot, viols = check_ste_sentences(script_feedbacks, max_words=25, procedural=False, label="ste:script-feedback")
        ste_desc_total += tot
        ste_desc_violations.extend(viols)

    untagged_ol_total = 0
    untagged_ol_violations: list[dict[str, Any]] = []
    if parser.all_ol_items:
        untagged_ol_total, untagged_ol_violations = check_ste_sentences(
            parser.all_ol_items, max_words=20, procedural=True, label="all-ol", check_trailing_cond=True
        )
    all_fb_total, all_fb_violations = check_ste_sentences(
        all_feedbacks, max_words=25, procedural=False, label="all-feedback"
    )
    all_fb_ste_rate = round((all_fb_total - len(all_fb_violations)) / all_fb_total, 3) if all_fb_total > 0 else 0.0
    untagged_ol_ste_rate = (
        round((untagged_ol_total - len(untagged_ol_violations)) / untagged_ol_total, 3) if untagged_ol_total > 0 else 0.0
    )

    ste_total_checked = ste_proc_total + ste_desc_total
    ste_total_violations = len(ste_proc_violations) + len(ste_desc_violations)
    ste_compliance_rate = (
        round((ste_total_checked - ste_total_violations) / ste_total_checked, 3) if ste_total_checked > 0 else 0.0
    )

    # 6. Deterministic Scoring v2 (100 points total across 6 bands)
    scores: dict[str, float] = {}
    issues: list[str] = []

    # Band A: Standalone HTML, JS Validity & Dark-Mode Contrast Safety (15 pts)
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
    if dark_contrast_bugs > 0:
        a -= min(4.0, 2.0 * dark_contrast_bugs)
        issues.append(
            f"Dark-mode contrast bug: {dark_contrast_bugs} white-text fill(s) on accent/warn elements "
            f"(css={css_white_on_accent}, svg={svg_white_text_count}); use --fb-on-accent / --fb-on-warn tokens"
        )
    if wcag_failures:
        a -= min(4.0, 2.0 * len(wcag_failures))
        issues.append(f"WCAG contrast < 4.5:1 on CSS tokens: {wcag_failures[:4]}")
    if has_placeholder_token:
        a -= 5.0
        issues.append("CRITICAL: Unfilled palette placeholder token left in CSS")
    if uses_innertext_on_hidden:
        a -= 2.0
        issues.append("JS uses .innerText on hidden .step DOM (under-counts reading time; sum .textContent across .step)")
    if js_syntax_err:
        a -= 5.0
        issues.append(f"CRITICAL: Inline JavaScript syntax error: {js_syntax_err}")
    scores["html_and_theme"] = max(0.0, a)

    # Band B: Step Structure, Pacing, Acronym Expansion & Containment (20 pts)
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
    if unexpanded_acronyms:
        b -= min(4.0, 2.0 * len(unexpanded_acronyms))
        issues.append(f"Unexpanded domain acronym(s) on first use: {unexpanded_acronyms}")
    if count_mismatches:
        b -= 3.0
        issues.append(f"Heading vs <ol> step-count mismatch: {count_mismatches}")
    scores["structure_and_containment"] = max(0.0, b)

    # Band C: Visual / SVG Craft & Directionality (15 pts)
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
            issues.append(f"Only {accessible_svgs}/{svg_count} SVGs have viewBox, <title>, <desc>, and >= 2 static text labels")
        if connector_svgs > 0 and svgs_with_arrows == 0:
            c -= 4.0
            issues.append(f"0/{svg_count} SVGs define directional <marker> arrowheads on flow/loop connectors")
        if overcrowded_svgs > 0:
            c -= 3.0
            issues.append(f"{overcrowded_svgs} SVG(s) exceed shape density budget (> 24 shapes)")
        if svg_small_font_count > 0:
            c -= 3.0
            issues.append(f"{svg_small_font_count} SVG <text> label(s) use font-size < 12px")
        if svg_geom_errors:
            c -= min(4.0, 2.0 * len(svg_geom_errors))
            issues.append(f"SVG static geometry issue(s): {svg_geom_errors[:4]}")
        if pixel_leaks:
            c -= 1.5
            issues.append(f"Learner-facing prose/caption leaks SVG pixel coordinates: {pixel_leaks[:3]}")
    scores["visuals_and_svg"] = max(0.0, round(c, 1))

    # Band D: Retention, Closed POE Prediction, Haladyna MC Balance & Overt Recall (15 pts)
    d = 15.0
    if len(mc_quizzes) < 2:
        d -= 5.0
        issues.append(f"Expected >= 2 applied multiple-choice checkpoints, found {len(mc_quizzes)}")
    if short_mc_options:
        d -= 1.5
        issues.append(f"MC checkpoint(s) have < 4 options (use 4 balanced options a/b/c/d): quiz #{short_mc_options}")
    if mc_key_bias_msg:
        d -= 2.0
        issues.append(f"Haladyna MC answer-key bias ({mc_key_bias_msg}); rotate correct keys across a/b/c/d")
    if not has_recall:
        d -= 4.0
        issues.append("No active free-recall or core prediction prompt detected")
    if recall_without_input:
        d -= 2.0
        issues.append(f"Free-recall prompt(s) missing overt <textarea>/<input> before reveal: recall #{recall_without_input}")
    if has_prediction_quiz and not prediction_wired:
        d -= 3.0
        issues.append("Unclosed prediction loop: Step 1 prediction input is unwired or never echoed later (add data-prediction-echo)")
    if len(substantive_feedbacks) < 2:
        d -= 4.0
        issues.append(f"Expected substantive explanatory feedback (>= 8 words) on checks, found {len(substantive_feedbacks)}")
    if imbalanced_mc:
        d -= 2.0 * min(2, len(imbalanced_mc))
        issues.append(f"MC option length imbalance (> 8 word spread): {imbalanced_mc}")
    scores["retention_and_checks"] = max(0.0, round(d, 1))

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
        issues.append(f"Cliché analogy detected (prefer real causes): {analogy_hits[:3]}")
    scores["iso_plain_language"] = max(0.0, round(e, 1))

    # Band F: ASD-STE100 Register Discipline (20 pts)
    f = 20.0
    if not ste_blocks:
        f = 4.0 if (untagged_ol_total > 0 and not untagged_ol_violations) else 0.0
        issues.append("No explicit data-register='ste' blocks found (procedures, recovery scripts, definitions, feedback)")
    else:
        has_proc_block = any(blk.ste_type in ("procedure", "recovery") for blk in ste_blocks)
        has_def_block = any(blk.ste_type in ("definition", "feedback", "answer") for blk in ste_blocks)
        has_warn_block = any(blk.ste_type == "warning" for blk in ste_blocks)
        if not has_proc_block:
            f -= 5.0
            issues.append("Missing data-ste-type='procedure' or 'recovery' STE block")
        if not has_def_block:
            f -= 4.0
            issues.append("Missing data-ste-type='definition' or 'feedback' STE block")
        if not has_warn_block:
            f -= 2.0
            issues.append("Missing pre-procedure hazard block (data-ste-type='warning')")
        if not plain_blocks:
            f -= 2.0
            issues.append("No explicit data-register='plain' narrative blocks found alongside STE blocks")
        if oversized_ste_lists:
            f -= 2.0
            issues.append(f"Ungrouped STE procedure exceeds 8 items ({oversized_ste_lists}); group into <= 7-step phases")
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
        "validator_version": 4,
        "total_score": total_score,
        "max_score": 100.0,
        "passed": total_score >= 95.0 and len(critical_failures) == 0,
        "critical_failure_count": len(critical_failures),
        "scores": scores,
        "metrics": {
            "total_words": total_words,
            "step_count": step_count,
            "svg_count": svg_count,
            "accessible_svgs": accessible_svgs,
            "svgs_with_arrows": svgs_with_arrows,
            "svg_geom_error_count": len(svg_geom_errors),
            "pixel_leak_count": len(pixel_leaks),
            "dark_contrast_bugs": dark_contrast_bugs,
            "wcag_failure_count": len(wcag_failures),
            "min_wcag_ratio": min_wcag_ratio,
            "palette_accent_light": light_vars.get("--fb-accent", ""),
            "palette_accent_dark": dark_vars.get("--fb-accent", ""),
            "has_on_accent_token": has_on_accent_token,
            "uses_innertext_on_hidden": uses_innertext_on_hidden,
            "js_syntax_ok": js_syntax_err is None,
            "mc_quiz_count": len(mc_quizzes),
            "mc_correct_keys": mc_correct_keys,
            "mc_key_bias": bool(mc_key_bias_msg),
            "short_mc_count": len(short_mc_options),
            "recall_without_input_count": len(recall_without_input),
            "has_recall": has_recall,
            "prediction_wired": prediction_wired,
            "substantive_feedback_count": len(substantive_feedbacks),
            "generic_heading_count": len(generic_headings),
            "unexpanded_acronyms": unexpanded_acronyms,
            "count_mismatches": count_mismatches,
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
    bad_html = """<!DOCTYPE html><html><head>
    <link rel="stylesheet" href="https://example.com/bad.css">
    <style>:root { --bg: #fff; } .btn { background: var(--fb-accent); color: #ffffff; } p { font-size: 10px; }</style>
    </head><body>
    <h2>Introduction</h2>
    <p>In today's crucial landscape, RAAS and RAAS act like molecular scissors in Slide 4 — think of it like water in a pipe.</p>
    </body></html>"""

    good_html = """<!DOCTYPE html><html lang="en"><head><style>
    body { --fb-bg: #fff; --fb-fg: #111; --fb-accent: #14532d; --fb-on-accent: #ffffff; background: var(--background, var(--fb-bg)); color: var(--foreground, var(--fb-fg)); font-size: 16px; }
    @media (prefers-color-scheme: dark) { body { --fb-bg: #111; --fb-fg: #eee; --fb-accent: #4ade80; --fb-on-accent: #0c1410; } }
    .nav-btn.primary { background: var(--fb-accent); color: var(--fb-on-accent); }
    </style></head><body>
    <header><span>Step 1 of 4</span> <span>6 min</span></header>
    <section data-step="1" data-step-type="intro">
      <h1>Why voltage drops when a switch opens</h1>
      <div data-register="plain"><p>A buck converter lowers voltage without wasting power as heat.</p></div>
      <div class="checkpoint" data-quiz="prediction"><textarea id="pred-box" placeholder="Predict"></textarea></div>
    </section>
    <section data-step="2" data-step-type="content">
      <h2>The inductor resists sudden current change</h2>
      <div data-register="plain"><p>Current flows through the coil and builds a magnetic field.</p></div>
      <div data-prediction-echo="true"></div>
      <div data-register="ste" data-ste-type="definition"><p>An inductor stores energy in a magnetic field when current flows through its coil.</p></div>
      <svg viewBox="0 0 400 180" role="img" aria-labelledby="s1-t s1-d">
        <title id="s1-t">Inductor current path</title>
        <desc id="s1-d">Shows current entering the inductor coil while the switch stays closed.</desc>
        <defs><marker id="a1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--fb-accent)"/></marker></defs>
        <rect x="20" y="40" width="100" height="50"></rect>
        <line x1="120" y1="65" x2="180" y2="65" stroke="var(--fb-accent)" marker-end="url(#a1)"/>
        <text x="30" y="70" font-size="14">Switch</text>
        <text x="200" y="70" font-size="14">Inductor</text>
      </svg>
      <div class="checkpoint" data-quiz="mc">
        <button data-option="a" data-correct="true" data-feedback="Correct. The magnetic field pushes current forward when the switch opens.">Current continues forward through the coil</button>
        <button data-option="b" data-correct="false" data-feedback="Incorrect. Current cannot drop to zero instantaneously in an ideal inductor.">Current stops immediately inside the coil</button>
        <button data-option="c" data-correct="false" data-feedback="Incorrect. Opening the switch disconnects the battery path instead of reversing polarity.">Current reverses backward into the battery</button>
        <button data-option="d" data-correct="false" data-feedback="Incorrect. The coil ramps current smoothly down rather than doubling peak current.">Current doubles instantly across the load</button>
      </div>
    </section>
    <section data-step="3" data-step-type="content">
      <h2>Run this three-step recovery procedure</h2>
      <div data-block="worked-example" data-register="plain"><p>With 12 V input and 25 percent duty cycle, output equals 3 V.</p></div>
      <svg viewBox="0 0 400 180" role="img" aria-labelledby="s2-t s2-d">
        <title id="s2-t">Duty cycle waveform</title>
        <desc id="s2-d">Shows switch pulse width and steady output voltage.</desc>
        <defs><marker id="a2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--fb-accent)"/></marker></defs>
        <rect x="20" y="40" width="100" height="50"></rect>
        <line x1="120" y1="65" x2="180" y2="65" stroke="var(--fb-accent)" marker-end="url(#a2)"/>
        <text x="30" y="70" font-size="14">25% ON</text>
        <text x="200" y="70" font-size="14">3 V Out</text>
      </svg>
      <div data-register="ste" data-ste-type="warning"><p>CAUTION: Before resistance tests, discharge the capacitor below 1 V. Stored charge can damage the meter.</p></div>
      <div data-register="ste" data-ste-type="recovery"><ol>
        <li>Measure the output voltage across the load capacitor.</li>
        <li>If output voltage drops below target, inspect the flyback diode.</li>
        <li>Replace any diode that shows an open circuit.</li>
      </ol></div>
      <div class="checkpoint" data-quiz="mc">
        <button data-option="a" data-correct="false" data-feedback="Incorrect. Output scales linearly with duty cycle, not inversely.">Output voltage drops to three volts</button>
        <button data-option="b" data-correct="false" data-feedback="Incorrect. Twelve volts at fifty percent yields six volts, not nine volts.">Output voltage rises to nine volts</button>
        <button data-option="c" data-correct="true" data-feedback="Correct. Output equals input times duty cycle, so 12 times 0.5 equals 6 V.">Output voltage rises to six volts</button>
        <button data-option="d" data-correct="false" data-feedback="Incorrect. Output stays below input voltage in a step-down buck converter.">Output voltage rises to twelve volts</button>
      </div>
      <div class="checkpoint" data-quiz="recall"><textarea id="rec1"></textarea><button>Reveal</button></div>
    </section>
    <section data-step="4" data-step-type="summary">
      <h2>What you can now diagnose and fix</h2>
      <span data-complete="true">Done</span>
    </section>
    <nav><button>Back</button><button class="nav-btn primary">Continue</button></nav>
    <script>/* never use innerText */ const p = document.getElementById('pred-box'); void p;</script>
    </body></html>"""

    v4_traps_html = """<!DOCTYPE html><html lang="en"><head><style>
    body { --fb-bg: #fff; --fb-fg: #111; --fb-accent: #7dd3fc; --fb-on-accent: #ffffff; background: var(--background, var(--fb-bg)); color: var(--foreground, var(--fb-fg)); }
    @media (prefers-color-scheme: dark) { body { --fb-bg: #111; --fb-fg: #eee; --fb-accent: #7dd3fc; --fb-on-accent: #ffffff; } }
    .step { display: none; }
    </style></head><body>
    <section data-step="1" data-step-type="intro">
      <h1>Test AC, AC, DBP, DBP voltage (x = 410 &gt; 404)</h1>
      <div data-register="ste" data-ste-type="warning"><p>CAUTION: Before approving orders, turn power off and discharge the capacitor immediately.</p></div>
      <div data-register="ste" data-ste-type="recovery"><ol>
        <li>Hold the dose and check for dehydration.</li>
        <li>If voltage rises, stop. If voltage drops, wait.</li>
      </ol></div>
      <div class="checkpoint" data-quiz="mc"><button data-option="a" data-correct="false">A</button><button data-option="b" data-correct="true">B</button><button data-option="c" data-correct="false">C</button></div>
      <div class="checkpoint" data-quiz="mc"><button data-option="a" data-correct="false">A</button><button data-option="b" data-correct="true">B</button><button data-option="c" data-correct="false">C</button><button data-option="d" data-correct="false">D</button></div>
      <div class="checkpoint" data-quiz="mc"><button data-option="a" data-correct="false">A</button><button data-option="b" data-correct="true">B</button><button data-option="c" data-correct="false">C</button><button data-option="d" data-correct="false">D</button></div>
      <div class="checkpoint" data-quiz="recall"><button>Show answer</button></div>
      <svg viewBox="0 0 200 100" role="img" aria-labelledby="t d">
        <title id="t">T</title><desc id="d">D</desc>
        <defs><marker id="m" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z"/></marker></defs>
        <line x1="20" y1="50" x2="100" y2="50" marker-end="url(#m)"/>
        <circle cx="100" cy="50" r="8"/>
        <text x="190" y="30" font-size="14">Clipped Right Edge Label</text>
        <text x="40" y="80" font-size="14">Overlap A</text>
        <text x="42" y="80" font-size="14">Overlap B</text>
      </svg>
      <button data-step="2">Sim Button</button>
    </section>
    <script>const w = document.body.innerText.split(' ').length; void w;</script>
    </body></html>"""

    with tempfile.TemporaryDirectory() as td:
        p_bad = Path(td) / "bad.html"
        p_good = Path(td) / "good.html"
        p_v4 = Path(td) / "v4traps.html"
        p_bad.write_text(bad_html, encoding="utf-8")
        p_good.write_text(good_html, encoding="utf-8")
        p_v4.write_text(v4_traps_html, encoding="utf-8")
        r_bad = validate_file(p_bad)
        r_good = validate_file(p_good)
        r_v4 = validate_file(p_v4)
        assert not r_bad["passed"], f"Bad HTML should fail: {r_bad}"
        assert r_bad["metrics"]["dark_contrast_bugs"] >= 1, "Should catch white on accent CSS"
        assert "RAAS" in r_bad["metrics"]["unexpanded_acronyms"], "Should catch unexpanded RAAS"
        assert r_v4["metrics"]["step_count"] == 1, f"Button data-step should not inflate step_count: {r_v4['metrics']['step_count']}"
        assert r_v4["metrics"]["wcag_failure_count"] >= 2, f"Should catch WCAG < 4.5:1: {r_v4['issues']}"
        assert r_v4["metrics"]["uses_innertext_on_hidden"], "Should catch .innerText on hidden .step"
        assert r_v4["metrics"]["svg_geom_error_count"] >= 3, f"Should catch circle-over-arrow, clip, overlap: {r_v4['issues']}"
        assert r_v4["metrics"]["pixel_leak_count"] >= 1, "Should catch x = 410 > 404 caption leak"
        assert r_v4["metrics"]["mc_key_bias"], "Should catch 3/3 Option B bias"
        assert r_v4["metrics"]["short_mc_count"] == 1, "Should catch 3-option MC"
        assert r_v4["metrics"]["recall_without_input_count"] == 1, "Should catch recall without textarea"
        assert "AC" in r_v4["metrics"]["unexpanded_acronyms"] and "DBP" in r_v4["metrics"]["unexpanded_acronyms"]
        assert r_v4["metrics"]["ste_violation_count"] >= 3, f"Should catch gerund opener, compound warning, and multi-sentence <li>: {r_v4['ste_violations_sample']}"
        assert not r_good["metrics"]["uses_innertext_on_hidden"], "Comment mentioning innerText must not trigger false positive"
        assert r_good["passed"], f"Good HTML should pass: {r_good}"
        assert r_good["total_score"] == 100.0, f"Expected 100.0 on good HTML, got {r_good['total_score']}: {r_good['issues']}"
    print("validate_lesson.py v4 self-test passed.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate standalone HTML lessons (v4).")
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
