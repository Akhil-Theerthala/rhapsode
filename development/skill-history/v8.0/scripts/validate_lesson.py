#!/usr/bin/env python3
"""Deterministic validator v7 for standalone interactive HTML lessons.

Completely decoupled from personal wizard templates: validates Distill.pub /
Ciechanowski navigable standalone HTML lessons across three depth levels
(`low`, `medium`, `high`) with bounded source-centered prerequisite gap bridging,
WCAG 2.2 sRGB light/dark contrast (>= 4.5:1), static-first accessible SVGs with
5-layer painter's order (circle/rect-covered arrows & text, edge-pill node
overlaps, pre-seeded path/polyline coordinates, raw LaTeX checks), HiDPI canvas
DPR scaling, wired scroll-spy TOC, Haladyna 4-option MC balance, overt recall
inputs, unspoiled POE echoes, ISO 24495-1 plain language, strict ASD-STE100
single-action finite-verb procedures & complete-sentence definitions, document-order
acronym expansion (including SVGs), and JS syntax (`node --check`). Uses Python
standard library only.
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
    r"\bthe lecturer\b", r"\bthe speaker mentioned\b",
    r"\bsee textbook\b", r"\bcheck the attached\b", r"\bopen the pdf\b",
    r"\bthe brief (?:states|says|mentions|notes)\b", r"\bin the brief\b",
    r"\bthe source (?:file|doc|document|notes|packet)\b",
    r"\breferences/[a-z-]+\.md\b",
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
    "based", "bounded", "closed", "connected", "consistent", "constrained",
    "derived", "different", "equal", "fast", "fixed", "frozen", "high",
    "important", "known", "least", "left", "less", "locked", "lost", "most",
    "next", "open", "past", "present", "ready", "required", "right", "saturated",
    "sorted", "stable", "stuck", "true", "uncommitted", "valid", "wrong",
}

STE_WEAK_MODALS_RE = re.compile(
    r"\b(?:should|might|could|would|try to|consider|simply|easily|quickly|just|please|kindly)\b",
    re.IGNORECASE,
)

TRAILING_CONDITION_RE = re.compile(
    r"\b(?:before you|before [a-z]+ing|when [a-z]+|unless [a-z]+|if [a-z]+)\b",
    re.IGNORECASE,
)

GERUND_OPENER_RE = re.compile(
    r"\b(?:before|when|after|while)\s+([a-z]{3,}ing)\b",
    re.IGNORECASE,
)

PIXEL_LEAK_RE = re.compile(r"\bx\s*=\s*\d+\s*[<>]=?\s*\d+\b", re.IGNORECASE)

CONDITION_STARTERS = (
    "if ", "when ", "before ", "after ", "while ", "unless ", "until ",
    "warning:", "caution:", "note:", "do not ", "never ",
)

IMPERATIVE_VERBS = {
    "abort", "add", "adjust", "align", "allocate", "analyze", "apply", "ask",
    "assert", "assign", "audit", "avoid", "back", "block", "build", "calculate",
    "calibrate", "cap", "capture", "change", "check", "choose", "clamp", "clean",
    "clear", "close", "collect", "compare", "compile", "compute", "confirm",
    "connect", "constrain", "contact", "continue", "convert", "copy", "count",
    "create", "cut", "decrease", "define", "delete", "demote", "disable",
    "discharge", "disconnect", "divide", "do", "document", "drain", "draw",
    "drop", "edit", "enable", "enforce", "enter", "escalate", "estimate",
    "evaluate", "examine", "execute", "explain", "extract", "file", "filter",
    "find", "fix", "follow", "freeze", "get", "give", "grind", "halt", "hold",
    "identify", "increase", "initialize", "insert", "inspect", "install",
    "isolate", "issue", "keep", "label", "limit", "list", "load", "lock", "log",
    "lower", "make", "map", "mark", "match", "measure", "merge", "monitor",
    "move", "multiply", "name", "negotiate", "never", "note", "notify",
    "observe", "obtain", "open", "order", "parse", "pause", "pay", "perform",
    "pick", "place", "plot", "polish", "pop", "predict", "prepare", "press",
    "prevent", "print", "probe", "profile", "pull", "push", "put", "query",
    "raise", "read", "recalculate", "recalibrate", "recheck", "record", "reduce",
    "reject", "release", "remove", "rename", "repair", "repeat", "replace",
    "report", "request", "require", "reset", "resolve", "restart", "restore",
    "restrict", "resume", "retire", "retry", "return", "review", "round",
    "route", "run", "sample", "save", "scan", "schedule", "select", "send",
    "separate", "set", "shift", "show", "shut", "skip", "solve", "sort", "split",
    "start", "state", "step", "stop", "store", "subtract", "switch", "tag",
    "take", "test", "tighten", "trace", "track", "traverse", "trigger", "trim",
    "truncate", "turn", "unplug", "update", "use", "validate", "verify", "wait",
    "watch", "wrap", "write", "zero",
}

NUMBER_WORDS = {
    "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "2": 2, "3": 3, "4": 4, "5": 5,
    "6": 6, "7": 7, "8": 8, "9": 9, "10": 10,
}

# Domain acronyms that must be expanded on first visible use when used >= 2 times (exact case).
ACRONYM_EXPANSIONS = {
    "RAAS": r"renin[\s-]+angiotensin[\s-]+aldosterone",
    "PWM": r"pulse[\s-]+width\s+modulation",
    "P&L": r"profit\s+(?:and|&)\s+loss",
    "ROC": r"receiver\s+operating\s+characteristic",
    "ESR": r"equivalent\s+series\s+resistance",
    "CCM": r"continuous\s+conduction\s+mode",
    "DCM": r"discontinuous\s+conduction\s+mode",
    "RPC": r"remote\s+procedure\s+call",
    "ECG": r"electrocardiogram",
    "AC": r"alternating\s+current",
    "DC": r"direct\s+current",
    "IV": r"intravenous",
    "LLM": r"large\s+language\s+model",
    "MLP": r"multi[\s-]*layer\s+perceptron",
    "SLUE": r"span[\s-]+level\s+uncertainty\s+estimation",
    "DETR": r"detection\s+transformer",
    "MoB": r"mixture\s+of\s+beta",
    "NLL": r"negative\s+log[\s-]+likelihood",
    "IoU": r"intersection\s+over\s+union",
    "AUROC": r"area\s+under\s+(?:the\s+)?(?:roc|receiver)",
    "ECE": r"expected\s+calibration\s+error",
    "MVCC": r"multi[\s-]*version\s+concurrency\s+control",
    "SSI": r"serializable\s+snapshot\s+isolation",
    "2PL": r"two[\s-]+phase\s+locking",
    "SSA": r"static\s+single\s+assignment",
    "CFG": r"control[\s-]+flow\s+graph",
    "IR": r"intermediate\s+representation",
    "R1CS": r"rank[\s-]+1\s+constraint\s+system",
    "QAP": r"quadratic\s+arithmetic\s+program",
    "UQ": r"uncertainty\s+quantification",
    "DFS": r"depth[\s-]+first\s+search",
    "CPU": r"central\s+processing\s+unit",
    "RAM": r"random[\s-]+access\s+memory",
    "SLRU": r"simple\s+least\s+recently\s+used",
    "OLTP": r"online\s+transaction\s+processing",
    "GVN": r"global\s+value\s+numbering",
    "RPO": r"reverse\s+post[\s-]*order",
    "DAG": r"directed\s+acyclic\s+graph",
    "BOS": r"beginning\s+of\s+sequence",
    "SIREAD": r"snapshot\s+isolation\s+read",
    "QK": r"query[\s-]+key",
    "OV": r"(?:output[\s-]+value|value[\s-]+output)",
}

FINITE_DEF_VERB_SG_RE = re.compile(
    r"\b(?:is|was|has|can|will|must|does|"
    r"acts|adds|allows|applies|assigns|binds|blocks|bounds|builds|"
    r"calculates|captures|carries|causes|checks|combines|compares|computes|connects|"
    r"contains|controls|converts|copies|counts|creates|defines|describes|"
    r"detects|determines|divides|dominates|enables|encodes|enforces|ensures|"
    r"equals|estimates|evaluates|executes|exists|extends|factors|finds|fixes|"
    r"forces|forms|generates|gives|groups|grows|guarantees|guards|holds|identifies|"
    r"implements|includes|increases|indicates|inserts|keeps|labels|lies|limits|"
    r"links|lists|locates|locks|makes|maps|marks|matches|means|measures|merges|"
    r"models|modifies|moves|multiplies|occurs|operates|orders|outputs|"
    r"overrides|pairs|passes|performs|places|points|predicts|prevents|produces|"
    r"projects|proves|provides|pulls|pushes|raises|ranks|reaches|reads|records|"
    r"reduces|references|reflects|rejects|relates|removes|renames|replaces|"
    r"represents|requires|resolves|restricts|returns|routes|runs|satisfies|"
    r"scales|scans|scores|selects|separates|sets|shifts|shows|signals|solves|"
    r"sorts|splits|starts|states|stays|stops|stores|sums|supplies|"
    r"supports|switches|takes|tests|tracks|transforms|translates|triggers|"
    r"turns|updates|uses|validates|verifies|writes|yields)\b",
    re.IGNORECASE,
)

FINITE_DEF_VERB_PL_RE = re.compile(
    r"\b(?:are|were|have|can|will|must|do|act|add|allow|apply|assign|bind|block|"
    r"build|calculate|capture|cause|combine|compare|compute|connect|contain|control|"
    r"convert|copy|create|define|describe|detect|determine|divide|dominate|enable|"
    r"encode|enforce|ensure|equal|estimate|evaluate|execute|exist|extend|factor|"
    r"find|fix|force|form|generate|give|grow|guarantee|hold|identify|implement|include|"
    r"increase|indicate|insert|keep|lie|locate|make|mean|measure|merge|model|modify|"
    r"multiply|occur|operate|output|override|perform|predict|prevent|produce|"
    r"project|prove|provide|raise|reach|reduce|reference|reflect|reject|relate|"
    r"remove|rename|replace|represent|require|resolve|restrict|return|satisfy|"
    r"select|separate|show|solve|stay|supply|support|take|transform|translate|"
    r"trigger|validate|verify|yield)\b",
    re.IGNORECASE,
)

COMPOUND_STE_ACTION_RE = re.compile(
    r"(?:,\s*or|\band)\s+"
    r"(abort|apply|adjust|calculate|check|compare|compute|confirm|connect|discharge|disconnect|"
    r"escalate|freeze|give|hold|inspect|install|isolate|log|match|measure|monitor|negotiate|"
    r"notify|obtain|order|probe|recalculate|record|remove|rename|repeat|replace|require|reset|"
    r"restart|restore|retry|stop|switch|test|verify)\s+"
    r"(?:the|a|an|for|if|all|any|your|both|every|each|whether|baseline|output|input|current|"
    r"voltage|pressure|potassium|scanner|hardware|logs|nodes|transactions?|spans?|variables?|blocks?|constraints?)\b",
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
    s = re.sub(r"^(?:WARNING|CAUTION|NOTE)\s*:\s*", "", sentence.strip(), flags=re.IGNORECASE)
    words = s.split()
    if len(words) <= 4:
        return None
    tail = " ".join(words[3:])
    m = TRAILING_CONDITION_RE.search(tail)
    return m.group(0) if m else None


@dataclass
class Block:
    tag: str
    register: str
    ste_type: str
    block_role: str
    section_id: str = ""
    local_heading: str = ""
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
    draw_counter: int = 0
    empty_paths: int = 0
    arrow_endpoints: list[tuple[float, float, int]] = field(default_factory=list)
    circles: list[tuple[float, float, float, int, bool]] = field(default_factory=list)
    rects: list[tuple[float, float, float, float, int, bool]] = field(default_factory=list)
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
        self.headings: list[tuple[str, str, str]] = []
        self.paragraphs: list[str] = []
        self.sections: list[dict[str, Any]] = []
        self.blocks: list[Block] = []
        self.svgs: list[SvgInfo] = []
        self.canvas_count: int = 0
        self.quizzes: list[QuizInfo] = []
        self.body_text_parts: list[str] = []
        self.visible_with_svg_parts: list[str] = []
        self.inline_small_fonts: list[str] = []
        self.declared_depth: str = ""
        self.toc_anchor_links: list[str] = []
        self.prereq_bridges: list[str] = []
        self.has_worked_example = False
        self.has_recovery_script = False
        self.has_recall_input = False
        self.has_prediction_echo = False
        self.prediction_input_ids: list[str] = []
        self.all_ol_items: list[str] = []

        self._cur_section_id = ""
        self._last_heading = ""
        self._in_style = False
        self._in_script = False
        self._in_head_title = False
        self._in_nav = False
        self._in_heading: str | None = None
        self._heading_buf: list[str] = []
        self._in_p = False
        self._p_buf: list[str] = []
        self._in_svg = False
        self._in_svg_defs = False
        self._cur_svg: SvgInfo | None = None
        self._svg_tx_stack: list[tuple[float, float]] = [(0.0, 0.0)]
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

        if ad.get("data-depth", "").lower() in ("low", "medium", "high") and not self.declared_depth:
            self.declared_depth = ad["data-depth"].lower()

        if "data-bridge-unlocks" in ad or ad.get("data-block", "").lower() in ("prereq-bridge", "prerequisite-bridge", "gap-bridge"):
            self.prereq_bridges.append(ad.get("data-bridge-unlocks", "bridge"))

        ctx: dict[str, Any] = {
            "tag": t, "started_block": False, "started_quiz": False,
            "started_sec": False, "started_nav": False, "pushed_svg_tx": False,
        }

        if t == "style":
            self._in_style = True
        elif t == "script":
            self._in_script = True
        elif t == "title" and not self._in_svg:
            self._in_head_title = True
        elif t == "nav":
            self._in_nav = True
            ctx["started_nav"] = True
        elif t == "a" and self._in_nav:
            href = ad.get("href", "").strip()
            if href.startswith("#") and len(href) > 1:
                self.toc_anchor_links.append(href)
        elif t in ("h1", "h2", "h3", "h4"):
            self._in_heading = t
            self._heading_buf = []
        elif t == "p":
            self._in_p = True
            self._p_buf = []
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
        elif t == "canvas":
            self.canvas_count += 1
        elif t == "li":
            self._in_li = True
            self._li_buf = []

        if "data-prediction-echo" in ad or "prediction-echo" in cls:
            self.has_prediction_echo = True

        # Section detection (supports standalone navigable <section> or legacy data-step containers)
        if t == "section" or (
            t in ("article", "div") and (
                "data-section" in ad or "data-step-type" in ad
                or ("data-step" in ad and re.search(r"\b(?:lesson-step|step-panel|step)\b", cls))
            )
        ):
            sec_id = ad.get("id") or ad.get("data-section") or ad.get("data-step") or f"sec-{len(self.sections) + 1}"
            self.sections.append({"id": sec_id, "tag": t, "cls": cls})
            self._cur_section_id = sec_id
            ctx["started_sec"] = True

        block_role = ad.get("data-block", "").lower()
        ste_type = ad.get("data-ste-type", "").lower()
        register = ad.get("data-register", "").lower()

        if block_role == "worked-example" or "worked-example" in cls:
            self.has_worked_example = True
        if ste_type in ("recovery", "procedure") or block_role in ("recovery", "procedure") or "recovery" in cls:
            self.has_recovery_script = True

        if register in ("ste", "plain") or ste_type:
            blk = Block(
                tag=t,
                register=register or "ste",
                ste_type=ste_type or block_role or "general",
                block_role=block_role,
                section_id=self._cur_section_id,
                local_heading=self._last_heading,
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
                or re.search(r"\b(?:quiz-option|option-btn|opt-btn|choice-btn|mc-option|mc-btn)\b", cls)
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
            self._svg_tx_stack = [(0.0, 0.0)]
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
            tr_str = ad.get("transform", "")
            tx_cur, ty_cur = self._svg_tx_stack[-1]
            if tr_str:
                m_tr = re.search(r"translate\(\s*(-?\d+(?:\.\d+)?)(?:[,\s]+(-?\d+(?:\.\d+)?))?\s*\)", tr_str)
                if m_tr:
                    dx = float(m_tr.group(1))
                    dy = float(m_tr.group(2)) if m_tr.group(2) is not None else 0.0
                    self._svg_tx_stack.append((tx_cur + dx, ty_cur + dy))
                    ctx["pushed_svg_tx"] = True
                    tx_cur, ty_cur = self._svg_tx_stack[-1]
            if t == "title":
                self._cur_svg.has_title = True
                self._in_svg_title = True
            elif t == "desc":
                self._cur_svg.has_desc = True
                self._in_svg_desc = True
            elif t == "defs":
                self._in_svg_defs = True
            elif t == "marker":
                self._cur_svg.has_marker_or_arrow = True
            elif t == "polygon":
                self._cur_svg.shape_count += 1
            elif t in ("rect", "circle", "ellipse"):
                self._cur_svg.draw_counter += 1
                didx = self._cur_svg.draw_counter
                fill_val = ad.get("fill", "").strip().lower()
                try:
                    op_val = float(ad.get("opacity", "1") or "1")
                except ValueError:
                    op_val = 1.0
                is_opaque = (fill_val not in ("none", "transparent")) and op_val >= 0.5
                if ad.get("width", "") not in ("100%",):
                    self._cur_svg.shape_count += 1
                if t == "circle":
                    try:
                        cx = float(ad.get("cx", "")) + tx_cur
                        cy = float(ad.get("cy", "")) + ty_cur
                        cr = float(ad.get("r", ""))
                        if cr >= 4.0:
                            self._cur_svg.circles.append((cx, cy, cr, didx, is_opaque))
                    except ValueError:
                        pass
                elif t == "rect":
                    try:
                        rx = float(ad.get("x", "0") or "0") + tx_cur
                        ry = float(ad.get("y", "0") or "0") + ty_cur
                        rw = float(ad.get("width", ""))
                        rh = float(ad.get("height", ""))
                        vb = self._cur_svg.viewbox
                        is_bg = vb is not None and rw >= vb[2] * 0.85 and rh >= vb[3] * 0.85
                        if rw > 0 and rh > 0 and not is_bg:
                            self._cur_svg.rects.append((rx, ry, rw, rh, didx, is_opaque))
                    except ValueError:
                        pass
            elif t in ("line", "polyline", "path"):
                self._cur_svg.draw_counter += 1
                didx = self._cur_svg.draw_counter
                if not self._in_svg_defs:
                    if t == "path" and not ad.get("d", "").strip():
                        self._cur_svg.empty_paths += 1
                    elif t == "polyline" and not ad.get("points", "").strip():
                        self._cur_svg.empty_paths += 1
                if ad.get("marker-end") or ad.get("marker-start"):
                    self._cur_svg.has_marker_or_arrow = True
                if t == "line" and ad.get("marker-end"):
                    try:
                        x2 = float(ad.get("x2", "")) + tx_cur
                        y2 = float(ad.get("y2", "")) + ty_cur
                        self._cur_svg.arrow_endpoints.append((x2, y2, didx))
                    except ValueError:
                        pass
                elif t == "path" and ad.get("marker-end"):
                    d_str = ad.get("d", "")
                    m_end = re.search(r"[MLCQST]\s*(?:[-+]?\d+(?:\.\d+)?[,\s]+)*?(-?\d+(?:\.\d+)?)[,\s]+(-?\d+(?:\.\d+)?)\s*$", d_str.strip())
                    if m_end:
                        self._cur_svg.arrow_endpoints.append((float(m_end.group(1)) + tx_cur, float(m_end.group(2)) + ty_cur, didx))
                self._cur_svg.connector_count += 1
            elif t == "text":
                self._cur_svg.draw_counter += 1
                didx = self._cur_svg.draw_counter
                self._cur_svg.text_count += 1
                fill = ad.get("fill", "").strip().lower()
                if fill in ("#fff", "#ffffff", "white", "#e6f2f2", "#eef", "#f8fafc"):
                    self._cur_svg.hardcoded_white_text += 1
                try:
                    tx = float(ad.get("x", "0") or "0") + tx_cur
                    ty = float(ad.get("y", "0") or "0") + ty_cur
                    fs_m = re.search(r"(\d+(?:\.\d+)?)", ad.get("font-size", "") or "12")
                    tfs = float(fs_m.group(1)) if fs_m else 12.0
                    self._cur_svg_text = {
                        "x": tx,
                        "y": ty,
                        "fs": tfs,
                        "anchor": ad.get("text-anchor", "start").strip().lower(),
                        "rotated": "rotate" in tr_str.lower(),
                        "draw_idx": didx,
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
        elif t == "title" and not self._in_svg:
            self._in_head_title = False
        elif t == self._in_heading:
            htxt = clean_ws("".join(self._heading_buf))
            if htxt:
                self.headings.append((t, htxt, self._cur_section_id))
                self._last_heading = htxt
                if self._active_blocks:
                    self._active_blocks[-1].local_heading = htxt
            self._in_heading = None
            self._heading_buf = []
        elif t == "p" and self._in_p:
            ptxt = clean_ws("".join(self._p_buf))
            if ptxt:
                self.paragraphs.append(ptxt)
            self._in_p = False
            self._p_buf = []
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
            self._in_svg_defs = False
            self._cur_svg = None
            self._svg_tx_stack = [(0.0, 0.0)]
            self._in_svg_text = False
            self._cur_svg_text = None
        elif t == "defs" and self._in_svg:
            self._in_svg_defs = False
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
                if popped["started_sec"]:
                    self._cur_section_id = ""
                if popped["started_nav"]:
                    self._in_nav = False
                if popped.get("pushed_svg_tx") and len(self._svg_tx_stack) > 1:
                    self._svg_tx_stack.pop()
                break

    def handle_data(self, data: str) -> None:
        if self._in_style:
            self.styles.append(data)
            return
        if self._in_script:
            self.scripts.append(data)
            return
        if self._in_head_title:
            return
        if self._in_svg_title and self._cur_svg is not None:
            self._cur_svg.title_text += data
            return
        if self._in_svg_desc and self._cur_svg is not None:
            self._cur_svg.desc_text += data
            return
        if self._in_svg_text and self._cur_svg_text is not None:
            self._cur_svg_text["text"] += data
            self.visible_with_svg_parts.append(data)
            return
        if self._in_svg:
            return

        self.body_text_parts.append(data)
        self.visible_with_svg_parts.append(data)
        if self._in_heading:
            self._heading_buf.append(data)
        if self._in_p:
            self._p_buf.append(data)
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
    check_finite_def: bool = False,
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
            if check_finite_def:
                m_def = re.match(r"^[^:]{1,70}:\s*(.+)$", sent.strip())
                body_def = m_def.group(1).strip() if m_def else sent.strip()
                if m_def or re.match(r"^(?:A|An|The|One|Two|Three|Any|All)\b", body_def):
                    main_clause = re.split(r"\b(?:that|which|where|when|who|whose)\b", body_def, maxsplit=1, flags=re.IGNORECASE)[0]
                    is_plural_start = bool(re.match(r"^(?:Two|Three|All|[A-Z][a-z]+s)\b", body_def))
                    noun_preceders = {"a", "an", "the", "of", "in", "on", "to", "for", "with", "by", "all", "two", "three", "one", "its", "their", "each", "every", "multiple", "many"}
                    verb_pat = FINITE_DEF_VERB_PL_RE if is_plural_start else FINITE_DEF_VERB_SG_RE
                    has_verb = False
                    for vm in verb_pat.finditer(main_clause):
                        before_words = re.findall(r"[A-Za-z]+", main_clause[:vm.start()])
                        prev_w = before_words[-1].lower() if before_words else ""
                        if prev_w not in noun_preceders:
                            has_verb = True
                            break
                    if not has_verb and is_plural_start:
                        for vm in FINITE_DEF_VERB_SG_RE.finditer(main_clause):
                            before_words = re.findall(r"[A-Za-z]+", main_clause[:vm.start()])
                            prev_w = before_words[-1].lower() if before_words else ""
                            if prev_w not in noun_preceders:
                                has_verb = True
                                break
                    if not has_verb:
                        issues.append("verbless_definition_fragment (use complete finite-verb sentence)")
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
    errs: list[str] = []
    if svg.empty_paths > 0:
        errs.append(f"SVG#{idx}: {svg.empty_paths} empty pre-JS <path>/<polyline> missing static d/points")
    for ax, ay, a_idx in svg.arrow_endpoints:
        for cx, cy, cr, _, _ in svg.circles:
            if math.hypot(cx - ax, cy - ay) <= cr * 0.7:
                errs.append(f"SVG#{idx}: <circle r={cr:.0f}> at ({cx:.0f},{cy:.0f}) covers arrow endpoint ({ax:.0f},{ay:.0f})")
                break
        for rx, ry, rw, rh, r_idx, is_opaque in svg.rects:
            if is_opaque and r_idx > a_idx and (rx + 3.0 <= ax <= rx + rw - 3.0) and (ry + 3.0 <= ay <= ry + rh - 3.0):
                errs.append(f"SVG#{idx}: later-painted <rect> at ({rx:.0f},{ry:.0f},{rw:.0f}x{rh:.0f}) covers arrow endpoint ({ax:.0f},{ay:.0f})")
                break

    # Detect Layer-4 edge-label pills (h <= 26px) partially overlapping Layer-3 node boxes (h >= 28px)
    for rx1, ry1, rw1, rh1, idx1, op1 in svg.rects:
        if not op1 or rh1 < 28.0:
            continue
        for rx2, ry2, rw2, rh2, idx2, op2 in svg.rects:
            if not op2 or rh2 > 26.0 or idx2 <= idx1:
                continue
            contained = (rx2 >= rx1 - 1.0 and rx2 + rw2 <= rx1 + rw1 + 1.0 and ry2 >= ry1 - 1.0 and ry2 + rh2 <= ry1 + rh1 + 1.0)
            if contained:
                continue
            ox = min(rx1 + rw1, rx2 + rw2) - max(rx1, rx2)
            oy = min(ry1 + rh1, ry2 + rh2) - max(ry1, ry2)
            if ox > 4.0 and oy > 2.0:
                errs.append(f"SVG#{idx}: edge-label pill <rect> at ({rx2:.0f},{ry2:.0f}) overlaps node <rect> at ({rx1:.0f},{ry1:.0f})")
                break

    boxes: list[tuple[float, float, float, float, str, int]] = []
    for tn in svg.text_nodes:
        txt = tn["text"]
        if re.search(r"[\^_]\{[^}]+\}", txt):
            errs.append(f"SVG#{idx}: raw LaTeX '{txt[:26]}' in SVG <text> (use Unicode/<tspan>)")
        if tn["rotated"]:
            continue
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
        t_idx = tn.get("draw_idx", 0)
        for cx, cy, cr, c_idx, is_opaque in svg.circles:
            if is_opaque and c_idx > t_idx:
                qx = max(left, min(cx, right))
                qy = max(top, min(cy, bot))
                if math.hypot(cx - qx, cy - qy) <= cr - 3.0:
                    errs.append(f"SVG#{idx}: later-painted <circle> covers text '{txt[:20]}'")
                    break
        for rx, ry, rw, rh, r_idx, is_opaque in svg.rects:
            if is_opaque and r_idx > t_idx:
                ox = min(right, rx + rw) - max(left, rx)
                oy = min(bot, ry + rh) - max(top, ry)
                if ox > 4.0 and oy > 4.0:
                    errs.append(f"SVG#{idx}: later-painted <rect> covers text '{txt[:20]}'")
                    break
        boxes.append((left, top, right, bot, txt, t_idx))

    for i in range(len(boxes)):
        l1, t1, r1, b1, s1, _ = boxes[i]
        for j in range(i + 1, len(boxes)):
            l2, t2, r2, b2, s2, _ = boxes[j]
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


def validate_file(path: Path, expected_depth: str | None = None) -> dict[str, Any]:
    raw_html = path.read_text(encoding="utf-8")
    parser = LessonHTMLParser()
    parser.feed(raw_html)

    css_text = "\n".join(parser.styles)
    js_text = "\n".join(parser.scripts)
    body_text = clean_ws(" ".join(parser.body_text_parts))
    visible_with_svg = clean_ws(" ".join(parser.visible_with_svg_parts))
    total_words = count_words(body_text)
    depth = (expected_depth or parser.declared_depth or "medium").lower()

    # 1. Standalone HTML, JS Syntax & WCAG 2.2 Contrast checks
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

    light_vars, dark_vars = extract_theme_vars(css_text)
    wcag_failures: list[str] = []
    wcag_ratios: list[float] = []
    for mode_name, vmap in (("light", light_vars), ("dark", dark_vars)):
        for bg_k, fg_k in (
            ("--fb-bg", "--fb-fg"),
            ("--fb-accent", "--fb-on-accent"),
            ("--fb-warn", "--fb-on-warn"),
            ("--fb-ok", "--fb-on-ok"),
        ):
            if bg_k in vmap and fg_k in vmap:
                ratio = wcag_contrast(vmap[bg_k], vmap[fg_k])
                if ratio is not None:
                    wcag_ratios.append(ratio)
                    if ratio < 4.5:
                        wcag_failures.append(f"{mode_name} {fg_k} on {bg_k} = {ratio}:1 (<4.5:1)")
    has_placeholder_token = bool(re.search(r"#PICK_DOMAIN|REPLACE_WITH_DOMAIN", css_text, re.IGNORECASE))
    min_wcag_ratio = min(wcag_ratios) if wcag_ratios else None

    hides_steps_css = bool(re.search(r"\.step\s*\{[^}]*display\s*:\s*none", css_text, re.DOTALL | re.IGNORECASE))
    js_no_comments = re.sub(r"//[^\n]*|/\*.*?\*/", "", js_text, flags=re.DOTALL)
    uses_innertext_on_hidden = bool(re.search(r"\.innerText\b", js_no_comments) and hides_steps_css)
    js_syntax_err = check_js_syntax(js_text)

    # 2. Structure, Navigable Layout, Depth Calibration, Acronym & Containment checks
    generic_headings = [
        h for _, h, _ in parser.headings
        if re.sub(r"^(?:(?:step|part|section)\s+\d+\s*[:.\-]\s*)", "", h.strip().lower()) in GENERIC_HEADINGS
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
        if count_words(p) > 90
    ]

    unexpanded_acronyms = []
    premature_acronyms = []
    for acr, exp_pat in ACRONYM_EXPANSIONS.items():
        acr_re = r"\bP&L\b" if acr == "P&L" else rf"\b{re.escape(acr)}\b"
        uses = len(re.findall(acr_re, visible_with_svg))
        m_exp = re.search(exp_pat, visible_with_svg, re.IGNORECASE)
        if uses >= 2 and not m_exp:
            unexpanded_acronyms.append(acr)
        elif uses >= 1 and m_exp:
            m_first = re.search(acr_re, visible_with_svg)
            if m_first and m_first.start() < m_exp.start() - 30:
                premature_acronyms.append(acr)

    has_active_toc_css = bool(re.search(r"(?:\.toc|nav)[^{]*\.active\b", css_text, re.IGNORECASE))
    has_scrollspy_js = bool(re.search(
        r"(?:classList\.(?:toggle|add)\s*\(\s*['\"]active['\"]|IntersectionObserver)",
        js_no_comments,
    ))
    dead_toc_active_css = has_active_toc_css and not has_scrollspy_js
    canvas_missing_dpr = parser.canvas_count > 0 and not bool(re.search(r"\bdevicePixelRatio\b", js_no_comments))

    # Fixed local heading-to-<ol> count check (only compares each block's own heading!)
    count_mismatches = []
    ste_proc_blocks = [b for b in parser.blocks if b.register == "ste" and b.ste_type in ("procedure", "recovery")]
    for blk in ste_proc_blocks:
        if blk.list_items and blk.local_heading:
            actual_n = len(blk.list_items)
            m = re.search(
                r"\b(two|three|four|five|six|seven|eight|nine|ten|\d+)[\s-]+(?:step|item|stage|guardrail)",
                blk.local_heading,
                re.IGNORECASE,
            )
            if m:
                promised = NUMBER_WORDS.get(m.group(1).lower())
                if promised and promised != actual_n:
                    count_mismatches.append(f"heading promises {promised} steps, <ol> has {actual_n} ({blk.local_heading})")

    oversized_ste_lists = [len(b.list_items) for b in ste_proc_blocks if len(b.list_items) > 7]
    section_count = len(parser.sections)
    has_toc_nav = len(parser.toc_anchor_links) >= 3
    locked_pagination_trap = hides_steps_css and not has_toc_nav

    # 3. SVG & Geometry checks
    svg_count = len(parser.svgs)
    accessible_svgs = sum(
        1 for s in parser.svgs
        if s.has_viewbox and s.has_title and s.has_desc and s.has_role_img and s.has_aria_labelledby and s.text_count >= 2
    )
    svgs_with_arrows = sum(1 for s in parser.svgs if s.has_marker_or_arrow)
    connector_svgs = sum(1 for s in parser.svgs if s.connector_count >= 2)
    overcrowded_svgs = sum(1 for s in parser.svgs if s.shape_count > 30)
    svg_small_font_count = sum(len(s.small_font_texts) for s in parser.svgs)
    svg_geom_errors: list[str] = []
    for idx, s in enumerate(parser.svgs, start=1):
        svg_geom_errors.extend(check_svg_geometry(s, idx))
    pixel_leaks = PIXEL_LEAK_RE.findall(body_text)

    # 4. Quiz, POE, Haladyna MC Balance & Overt Recall checks
    script_feedbacks = extract_script_feedback_strings(js_text)
    dom_feedbacks = [fb for q in parser.quizzes for fb in q.feedbacks]
    all_feedbacks = dom_feedbacks + script_feedbacks
    mc_quizzes = [q for q in parser.quizzes if len(q.options) >= 2]
    imbalanced_mc = []
    for idx, q in enumerate(mc_quizzes):
        wcs = [count_words(o) for o in q.options]
        if wcs and (max(wcs) - min(wcs)) > 8:
            imbalanced_mc.append({"quiz_index": idx + 1, "min_words": min(wcs), "max_words": max(wcs)})

    recall_quizzes = [q for q in parser.quizzes if q.qtype == "recall"]
    has_recall = len(recall_quizzes) > 0
    recall_without_input = [i + 1 for i, q in enumerate(recall_quizzes) if not q.has_input]
    short_mc_options = [i + 1 for i, q in enumerate(mc_quizzes) if len(q.options) < 4]
    mc_correct_keys = [q.correct_keys[0] for q in mc_quizzes if q.correct_keys]
    mc_key_bias_msg = ""
    if len(mc_correct_keys) >= 3:
        top_key, top_cnt = Counter(mc_correct_keys).most_common(1)[0]
        if (len(mc_correct_keys) >= 4 and top_cnt / len(mc_correct_keys) > 0.5) or (len(mc_correct_keys) == 3 and top_cnt == 3):
            mc_key_bias_msg = f"'{top_key}' used {top_cnt}/{len(mc_correct_keys)} times ({mc_correct_keys})"
    has_prediction_quiz = any(q.qtype == "prediction" for q in parser.quizzes)
    pred_ids_referenced = (
        all(bool(re.search(rf"['\"]{re.escape(pid)}['\"]", js_no_comments)) for pid in parser.prediction_input_ids)
        if parser.prediction_input_ids else True
    )
    prediction_wired = (parser.has_prediction_echo and pred_ids_referenced) if has_prediction_quiz else True
    substantive_feedbacks = [f for f in all_feedbacks if count_words(f) >= 8]
    truncated_or_short_mc_fbs: list[str] = []
    for q_idx, q in enumerate(mc_quizzes, start=1):
        if q.feedbacks:
            for fb in q.feedbacks:
                fb_s = fb.strip()
                if count_words(fb_s) < 6 or not re.search(r"[.!?]$", fb_s):
                    truncated_or_short_mc_fbs.append(f"quiz#{q_idx}: '{fb_s[:48]}'")
            if len(q.feedbacks) < len(q.options):
                truncated_or_short_mc_fbs.append(f"quiz#{q_idx}: only {len(q.feedbacks)}/{len(q.options)} options have feedback")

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
            tot, viols = check_ste_sentences(
                items, max_words=20, procedural=True, label=f"ste:{b.ste_type}",
                check_trailing_cond=True, atomic_li=bool(b.list_items), check_gerund_opener=True,
            )
            ste_proc_total += tot
            ste_proc_violations.extend(viols)
        elif b.ste_type == "warning":
            tot, viols = check_ste_sentences(
                items, max_words=20, procedural=False, label="ste:warning",
                check_trailing_cond=True, check_gerund_opener=True, check_compound_cmd=True,
            )
            ste_desc_total += tot
            ste_desc_violations.extend(viols)
        elif b.ste_type == "definition":
            tot, viols = check_ste_sentences(
                items, max_words=25, procedural=False, label="ste:definition",
                check_finite_def=True,
            )
            ste_desc_total += tot
            ste_desc_violations.extend(viols)
        else:
            tot, viols = check_ste_sentences(items, max_words=25, procedural=False, label=f"ste:{b.ste_type}")
            ste_desc_total += tot
            ste_desc_violations.extend(viols)

    if dom_feedbacks:
        tot, viols = check_ste_sentences(dom_feedbacks, max_words=25, procedural=False, label="ste:dom-feedback")
        ste_desc_total += tot
        ste_desc_violations.extend(viols)

    if script_feedbacks:
        tot, viols = check_ste_sentences(script_feedbacks, max_words=25, procedural=False, label="ste:script-feedback")
        ste_desc_total += tot
        ste_desc_violations.extend(viols)

    untagged_ol_total, untagged_ol_violations = (
        check_ste_sentences(parser.all_ol_items, max_words=20, procedural=True, label="all-ol", check_trailing_cond=True)
        if parser.all_ol_items else (0, [])
    )
    all_fb_total, all_fb_violations = check_ste_sentences(all_feedbacks, max_words=25, procedural=False, label="all-feedback")
    all_fb_ste_rate = round((all_fb_total - len(all_fb_violations)) / all_fb_total, 3) if all_fb_total > 0 else 0.0
    untagged_ol_ste_rate = (
        round((untagged_ol_total - len(untagged_ol_violations)) / untagged_ol_total, 3) if untagged_ol_total > 0 else 0.0
    )
    ste_total_checked = ste_proc_total + ste_desc_total
    ste_total_violations = len(ste_proc_violations) + len(ste_desc_violations)
    ste_compliance_rate = (
        round((ste_total_checked - ste_total_violations) / ste_total_checked, 3) if ste_total_checked > 0 else 0.0
    )

    # 6. Deterministic Scoring v7 (100 points total across 6 bands)
    scores: dict[str, float] = {}
    issues: list[str] = []

    # Band A: Standalone HTML, JS Validity & WCAG 2.2 Contrast Safety (15 pts)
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
        issues.append(f"Dark-mode contrast bug: {dark_contrast_bugs} hardcoded white-text fill(s) on accent/warn elements")
    if wcag_failures:
        a -= min(4.0, 2.0 * len(wcag_failures))
        issues.append(f"WCAG contrast < 4.5:1 on CSS tokens: {wcag_failures[:4]}")
    if has_placeholder_token:
        a -= 5.0
        issues.append("CRITICAL: Unfilled palette placeholder token left in CSS")
    if uses_innertext_on_hidden:
        a -= 2.0
        issues.append("JS uses .innerText on hidden .step DOM; sum .textContent instead")
    if js_syntax_err:
        a -= 5.0
        issues.append(f"CRITICAL: Inline JavaScript syntax error: {js_syntax_err}")
    scores["html_and_theme"] = max(0.0, round(a, 1))

    # Band B: Navigable Structure, Depth Calibration, Gap-Bridging & Containment (20 pts)
    b = 20.0
    if section_count < 4:
        b -= 6.0
        issues.append(f"Expected >= 4 structured <section> elements, found {section_count}")
    if not has_toc_nav:
        b -= 3.0
        issues.append("Missing navigable section table-of-contents (<nav> with >= 3 #section anchor links)")
    if locked_pagination_trap:
        b -= 3.0
        issues.append("Locked single-step pagination hides prior equations without jump navigation; use scrollable navigable layout")
    if not parser.declared_depth:
        b -= 2.0
        issues.append("Missing explicit data-depth='low|medium|high' attribute on <body> or <main>")
    if expected_depth and parser.declared_depth and parser.declared_depth != expected_depth.lower():
        b -= 3.0
        issues.append(f"Declared data-depth='{parser.declared_depth}' does not match requested --depth '{expected_depth}'")
    if depth == "low" and total_words > 2600:
        b -= 3.0
        issues.append(f"Low-depth lesson exceeds concise intuition ceiling ({total_words} words > 2600)")
    if depth == "high" and not parser.prereq_bridges:
        b -= 3.0
        issues.append("High-depth lesson missing explicit bounded prerequisite bridge (data-block='prereq-bridge' / data-bridge-unlocks)")
    if source_leaks:
        b -= 6.0
        issues.append(f"CRITICAL: External source leak references found: {sorted(set(source_leaks))}")
    if depth in ("medium", "high") and not parser.has_worked_example and not re.search(r"\bworked example\b", body_text, re.IGNORECASE):
        b -= 3.0
        issues.append("No explicit worked example block detected (add data-block='worked-example')")
    if unexpanded_acronyms:
        b -= min(4.0, 2.0 * len(unexpanded_acronyms))
        issues.append(f"Unexpanded domain acronym(s) on first use: {unexpanded_acronyms}")
    if premature_acronyms:
        b -= min(3.0, 1.5 * len(premature_acronyms))
        issues.append(f"Premature forward acronym(s) used before first expansion (check TOC/bridges): {premature_acronyms}")
    if dead_toc_active_css:
        b -= 1.5
        issues.append("Dead .active TOC CSS rule with no scroll-spy JS wiring (classList.toggle('active', ...) or IntersectionObserver)")
    if count_mismatches:
        b -= 3.0
        issues.append(f"Heading vs <ol> step-count mismatch: {count_mismatches}")
    scores["structure_and_containment"] = max(0.0, round(b, 1))

    # Band C: Visual / SVG Craft, Directionality & Geometry (15 pts)
    c = 15.0
    min_svgs = 3 if depth == "high" else 2
    if svg_count == 0:
        c = 0.0
        issues.append("No inline <svg> diagrams found")
    else:
        if svg_count < min_svgs:
            c -= 3.0
            issues.append(f"Found {svg_count} inline SVG(s); {depth}-depth lessons need >= {min_svgs} explanatory visuals")
        if accessible_svgs < svg_count:
            c -= 6.0
            issues.append(f"Only {accessible_svgs}/{svg_count} SVGs have viewBox, role='img', aria-labelledby, <title>, <desc>, and >= 2 static text labels")
        if connector_svgs > 0 and svgs_with_arrows == 0:
            c -= 4.0
            issues.append(f"0/{svg_count} SVGs define directional <marker> arrowheads on flow/connector lines")
        if overcrowded_svgs > 0:
            c -= 2.0
            issues.append(f"{overcrowded_svgs} SVG(s) exceed shape density budget (> 30 shapes)")
        if svg_small_font_count > 0:
            c -= 3.0
            issues.append(f"{svg_small_font_count} SVG <text> label(s) use font-size < 12px")
        if svg_geom_errors:
            c -= min(4.0, 2.0 * len(svg_geom_errors))
            issues.append(f"SVG static geometry issue(s): {svg_geom_errors[:4]}")
        if canvas_missing_dpr:
            c -= 1.5
            issues.append("<canvas> element present without window.devicePixelRatio HiDPI scaling in <script>")
        if pixel_leaks:
            c -= 1.5
            issues.append(f"Learner-facing prose/caption leaks SVG pixel coordinates: {pixel_leaks[:3]}")
    scores["visuals_and_svg"] = max(0.0, round(c, 1))

    # Band D: Retention, Closed POE Prediction, Haladyna MC Balance & Overt Recall (15 pts)
    d = 15.0
    min_mcs = 3 if depth == "high" else 2
    min_recalls = 2 if depth == "high" else 1
    if len(mc_quizzes) < min_mcs:
        d -= 5.0
        issues.append(f"Expected >= {min_mcs} applied multiple-choice checkpoints for {depth} depth, found {len(mc_quizzes)}")
    if short_mc_options:
        d -= 1.5
        issues.append(f"MC checkpoint(s) have < 4 options (use 4 balanced options a/b/c/d): quiz #{short_mc_options}")
    if mc_key_bias_msg:
        d -= 2.0
        issues.append(f"Haladyna MC answer-key bias ({mc_key_bias_msg}); rotate correct keys across a/b/c/d")
    if len(recall_quizzes) < min_recalls:
        d -= 4.0 if len(recall_quizzes) == 0 else 2.0
        issues.append(f"Expected >= {min_recalls} active free-recall prompt(s) for {depth} depth, found {len(recall_quizzes)}")
    if recall_without_input:
        d -= 2.0
        issues.append(f"Free-recall prompt(s) missing overt <textarea>/<input> before reveal: recall #{recall_without_input}")
    if has_prediction_quiz and not prediction_wired:
        d -= 3.0
        issues.append("Unclosed prediction loop: prediction input is unwired in <script> or never echoed later (add data-prediction-echo)")
    if len(substantive_feedbacks) < 2:
        d -= 4.0
        issues.append(f"Expected substantive explanatory feedback (>= 8 words) on checks, found {len(substantive_feedbacks)}")
    if truncated_or_short_mc_fbs:
        d -= 2.0
        issues.append(f"Short, missing, or quote-truncated MC data-feedback attribute(s): {truncated_or_short_mc_fbs[:3]}")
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
        issues.append(f"{len(long_paragraphs)} paragraph(s) exceed 90 words (wall of text)")
    if analogy_hits:
        e -= min(2.0, 1.0 * len(analogy_hits))
        issues.append(f"Cliché analogy detected (prefer real causes): {analogy_hits[:3]}")
    scores["iso_plain_language"] = max(0.0, round(e, 1))

    # Band F: ASD-STE100 Register Discipline (20 pts)
    f = 20.0
    if not ste_blocks:
        f = 4.0 if (untagged_ol_total > 0 and not untagged_ol_violations) else 0.0
        issues.append("No explicit data-register='ste' blocks found (definitions, feedback, procedures)")
    else:
        has_proc_block = any(blk.ste_type in ("procedure", "recovery") for blk in ste_blocks)
        has_def_block = any(blk.ste_type in ("definition", "feedback", "answer") for blk in ste_blocks)
        has_warn_block = any(blk.ste_type == "warning" for blk in ste_blocks)
        if depth in ("medium", "high") and not has_proc_block:
            f -= 4.0
            issues.append("Missing data-ste-type='procedure' or 'recovery' STE checklist (required for medium/high depth)")
        if not has_def_block:
            f -= 4.0
            issues.append("Missing data-ste-type='definition' or 'feedback' STE block")
        if has_proc_block and not has_warn_block:
            f -= 2.0
            issues.append("STE procedure present without pre-procedure hazard block (data-ste-type='warning')")
        if not plain_blocks:
            f -= 2.0
            issues.append("No explicit data-register='plain' narrative blocks found alongside STE blocks")
        if oversized_ste_lists:
            f -= 2.0
            issues.append(f"Ungrouped STE procedure exceeds 7 items ({oversized_ste_lists}); split into <= 7-step phases")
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
        "validator_version": 7,
        "declared_depth": parser.declared_depth,
        "evaluated_depth": depth,
        "total_score": total_score,
        "max_score": 100.0,
        "passed": total_score >= 95.0 and len(critical_failures) == 0,
        "critical_failure_count": len(critical_failures),
        "scores": scores,
        "metrics": {
            "total_words": total_words,
            "section_count": section_count,
            "has_toc_nav": has_toc_nav,
            "locked_pagination_trap": locked_pagination_trap,
            "prereq_bridge_count": len(parser.prereq_bridges),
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
            "premature_acronyms": premature_acronyms,
            "dead_toc_active_css": dead_toc_active_css,
            "canvas_missing_dpr": canvas_missing_dpr,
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
    good_high_html = """<!DOCTYPE html><html lang="en"><head><style>
    body { --fb-bg: #f8f9fb; --fb-fg: #171b24; --fb-accent: #312e81; --fb-on-accent: #ffffff; --fb-warn: #92400e; --fb-on-warn: #ffffff; --fb-ok: #115e59; --fb-on-ok: #ffffff; background: var(--background, var(--fb-bg)); color: var(--foreground, var(--fb-fg)); font-size: 16px; }
    @media (prefers-color-scheme: dark) { body { --fb-bg: #111319; --fb-fg: #e8ecf5; --fb-accent: #a5b4fc; --fb-on-accent: #121036; --fb-warn: #fbbf24; --fb-on-warn: #241402; --fb-ok: #5eead4; --fb-on-ok: #071d1b; } }
    </style></head><body data-depth="high">
    <nav aria-label="Sections"><a href="#s1">Problem</a><a href="#s2">Prereq</a><a href="#s3">Mechanism</a><a href="#s4">Checklist</a></nav>
    <main>
      <section id="s1">
        <h1>Why naive join nodes explode phi functions in a Control-Flow Graph (CFG)</h1>
        <div data-register="plain"><p>Compilers convert a Control-Flow Graph (CFG) into Static Single Assignment (SSA) form so each variable has one definition.</p></div>
        <div class="checkpoint" data-quiz="prediction"><textarea id="pred-input"></textarea></div>
      </section>
      <section id="s2">
        <h2>Prerequisite ramp: strict dominance unlocks the frontier boundary</h2>
        <div data-block="prereq-bridge" data-bridge-unlocks="DF(X) definition" data-register="plain"><p>Every path from entry to node Y passes through its dominator.</p></div>
        <div data-prediction-echo="true" data-register="plain"><p id="pred-echo-text"></p></div>
        <div data-register="ste" data-ste-type="definition"><p>A dominator node lies on every path from entry to the target block.</p></div>
        <svg viewBox="0 0 400 160" role="img" aria-labelledby="t1 d1"><title id="t1">CFG</title><desc id="d1">Dominance path</desc><defs><marker id="m1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--fb-accent)"/></marker></defs><rect x="20" y="40" width="80" height="40"/><line x1="100" y1="60" x2="180" y2="60" marker-end="url(#m1)"/><text x="30" y="65" font-size="14">Entry</text><text x="200" y="65" font-size="14">Join</text></svg>
        <div class="checkpoint" data-quiz="mc">
          <button data-option="a" data-correct="true" data-feedback="Correct. Every path from entry must traverse block B1 before entering B2.">Block B1 dominates block B2</button>
          <button data-option="b" data-correct="false" data-feedback="Incorrect. An alternate branch bypasses block B3 before reaching block B2.">Block B3 dominates block B2</button>
          <button data-option="c" data-correct="false" data-feedback="Incorrect. Block B2 cannot strictly dominate itself in a dominator tree.">Block B2 strictly dominates itself</button>
          <button data-option="d" data-correct="false" data-feedback="Incorrect. The exit block sits downstream and never dominates earlier branches.">Exit block dominates block B2</button>
        </div>
      </section>
      <section id="s3">
        <h2>Iterated dominance frontiers place minimal phi functions</h2>
        <div data-block="worked-example" data-register="plain"><p>Computing DF(B2) yields B4 directly.</p></div>
        <svg viewBox="0 0 400 160" role="img" aria-labelledby="t2 d2"><title id="t2">Tree</title><desc id="d2">Dom tree</desc><defs><marker id="m2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--fb-accent)"/></marker></defs><rect x="20" y="40" width="80" height="40"/><line x1="100" y1="60" x2="180" y2="60" marker-end="url(#m2)"/><text x="30" y="65" font-size="14">idom</text><text x="200" y="65" font-size="14">DF(X)</text></svg>
        <div class="checkpoint" data-quiz="mc">
          <button data-option="a" data-correct="false" data-feedback="Incorrect. Block B1 strictly dominates every node inside the inner branch.">Insert phi at block B1</button>
          <button data-option="b" data-correct="false" data-feedback="Incorrect. Block B2 has only one predecessor edge in the control flow.">Insert phi at block B2</button>
          <button data-option="c" data-correct="true" data-feedback="Correct. Block B4 sits in the dominance frontier where two definitions meet.">Insert phi at block B4</button>
          <button data-option="d" data-correct="false" data-feedback="Incorrect. Block B5 sits strictly dominated by the join node B4.">Insert phi at block B5</button>
        </div>
        <div class="checkpoint" data-quiz="recall"><textarea id="r1"></textarea><button>Reveal</button></div>
      </section>
      <section id="s4">
        <h2>Verify SSA invariants with two compact phases</h2>
        <svg viewBox="0 0 400 160" role="img" aria-labelledby="t3 d3"><title id="t3">Check</title><desc id="d3">Rename stack</desc><defs><marker id="m3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--fb-accent)"/></marker></defs><rect x="20" y="40" width="80" height="40"/><line x1="100" y1="60" x2="180" y2="60" marker-end="url(#m3)"/><text x="30" y="65" font-size="14">Push</text><text x="200" y="65" font-size="14">Pop</text></svg>
        <div data-register="ste" data-ste-type="warning"><p>CAUTION: Before you delete a phi node, verify that all incoming operands match.</p></div>
        <div data-register="ste" data-ste-type="procedure">
          <h3>Phase 1: Two-step frontier check</h3>
          <ol>
            <li>Compute the immediate dominator tree for every reachable basic block.</li>
            <li>Record every join block where a predecessor lies inside dominance.</li>
          </ol>
        </div>
        <div data-register="ste" data-ste-type="recovery">
          <h3>Phase 2: Three-step verification check</h3>
          <ol>
            <li>Confirm that every variable receives exactly one static assignment.</li>
            <li>Confirm that each variable definition dominates every use.</li>
            <li>If verification fails, dump the CFG and inspect missing frontier nodes.</li>
          </ol>
        </div>
        <div class="checkpoint" data-quiz="mc">
          <button data-option="a" data-correct="false" data-feedback="Incorrect. Removing stack pops leaks child branch versions into sibling blocks.">Skip stack pop after leaving child</button>
          <button data-option="b" data-correct="false" data-feedback="Incorrect. Renaming in arbitrary order can reach uses before definitions.">Rename blocks in random order</button>
          <button data-option="c" data-correct="false" data-feedback="Incorrect. Inserting phi nodes everywhere bloats the intermediate representation.">Place phi nodes at all blocks</button>
          <button data-option="d" data-correct="true" data-feedback="Correct. Preorder dominator traversal guarantees every definition visits before its dominated uses.">Traverse the dominator tree preorder</button>
        </div>
        <div class="checkpoint" data-quiz="recall"><textarea id="r2"></textarea><button>Reveal</button></div>
      </section>
    </main>
    <script>
      const p = document.getElementById('pred-input');
      const echo = document.getElementById('pred-echo-text');
      if (p && echo) { p.addEventListener('input', () => { echo.textContent = p.value; }); }
    </script>
    </body></html>"""

    good_low_html = """<!DOCTYPE html><html lang="en"><head><style>
    body { --fb-bg: #faf9fc; --fb-fg: #1c1926; --fb-accent: #5b21b6; --fb-on-accent: #ffffff; background: var(--background, var(--fb-bg)); color: var(--foreground, var(--fb-fg)); font-size: 16px; }
    @media (prefers-color-scheme: dark) { body { --fb-bg: #14121b; --fb-fg: #ece9f4; --fb-accent: #c4b5fd; --fb-on-accent: #1d0c3b; } }
    </style></head><body data-depth="low">
    <nav><a href="#p1">Problem</a><a href="#p2">Primes</a><a href="#p3">Line</a><a href="#p4">Takeaways</a></nav>
    <main>
      <section id="p1"><h1>Why prime numbers seem random yet obey a smooth curve</h1><div data-register="plain"><p>Counting primes looks jagged on small scales.</p></div></section>
      <section id="p2"><h2>Euler turned prime multiplication into one infinite sum</h2><div data-register="ste" data-ste-type="definition"><p>The Riemann zeta function sums reciprocal powers of all positive integers.</p></div><svg viewBox="0 0 360 140" role="img" aria-labelledby="lt1 ld1"><title id="lt1">Zeta</title><desc id="ld1">Sum</desc><defs><marker id="lm1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--fb-accent)"/></marker></defs><line x1="20" y1="70" x2="200" y2="70" marker-end="url(#lm1)"/><text x="30" y="50" font-size="14">Primes</text><text x="210" y="50" font-size="14">Zeta</text></svg></section>
      <section id="p3"><h2>Zeros on the half line keep prime errors as small as possible</h2><svg viewBox="0 0 360 140" role="img" aria-labelledby="lt2 ld2"><title id="lt2">Strip</title><desc id="ld2">Critical line</desc><defs><marker id="lm2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--fb-accent)"/></marker></defs><line x1="20" y1="70" x2="200" y2="70" marker-end="url(#lm2)"/><text x="30" y="50" font-size="14">Re(s)=1/2</text><text x="210" y="50" font-size="14">Error</text></svg>
      <div class="checkpoint" data-quiz="mc"><button data-option="a" data-correct="true" data-feedback="Correct. A zero with larger real part creates a larger prime-counting wave.">The prime error waves grow larger</button><button data-option="b" data-correct="false" data-feedback="Incorrect. Prime numbers are fixed integers and cannot disappear from arithmetic.">All prime numbers above ten disappear</button><button data-option="c" data-correct="false" data-feedback="Incorrect. Moving off the line increases error amplitude rather than removing error.">The prime count becomes perfectly smooth</button><button data-option="d" data-correct="false" data-feedback="Incorrect. The Euler product remains valid for real parts above one.">The Euler product stops working everywhere</button></div>
      <div class="checkpoint" data-quiz="mc"><button data-option="a" data-correct="false" data-feedback="Incorrect. Negative even integers are already proven trivial zeros.">All negative even numbers vanish completely</button><button data-option="b" data-correct="false" data-feedback="Incorrect. The sum diverges when the real part is one or less.">The original series converges at zero</button><button data-option="c" data-correct="true" data-feedback="Correct. Every non-trivial zero has real part equal to one half.">Every non-trivial zero has real part half</button><button data-option="d" data-correct="false" data-feedback="Incorrect. Prime numbers do not follow one simple constant gap.">Every consecutive prime gap equals two</button></div>
      <div class="checkpoint" data-quiz="recall"><textarea id="lr1"></textarea><button>Reveal</button></div></section>
      <section id="p4"><h2>What you can now explain about the Riemann Hypothesis</h2><div data-register="plain"><p>You can state the problem clearly.</p></div></section>
    </main></body></html>"""

    with tempfile.TemporaryDirectory() as td:
        p_high = Path(td) / "high.html"
        p_low = Path(td) / "low.html"
        p_high.write_text(good_high_html, encoding="utf-8")
        p_low.write_text(good_low_html, encoding="utf-8")
        rh = validate_file(p_high, expected_depth="high")
        rl = validate_file(p_low, expected_depth="low")
        assert rh["passed"] and rh["total_score"] == 100.0, f"High fixture failed: {rh['issues']} {rh['ste_violations_sample']}"
        assert rl["passed"] and rl["total_score"] == 100.0, f"Low fixture failed: {rl['issues']} {rl['ste_violations_sample']}"

        # Negative fixture testing all v6 + v7 + post-audit hardened checks: rect-covered arrow,
        # circle-covered text, edge-pill overlapping node rect, empty pre-JS path, raw LaTeX in SVG,
        # dead .active CSS, canvas without DPR, premature acronym (in SVG), verbless STE definition,
        # DOM data-feedback passive voice, quote-truncated data-feedback, <g transform> clipping,
        # missing role='img'/aria-labelledby, and insufficient high-depth recall count.
        bad_v7_html = good_low_html.replace(
            "</style>",
            ".toc-bar a.active { color: var(--fb-accent); }</style>",
        ).replace(
            "<nav>",
            "<nav class='toc-bar'><a href='#p1'>DFS intro</a>",
        ).replace(
            "The Riemann zeta function sums reciprocal powers of all positive integers.",
            "Zeta function: A complex function that sums reciprocal powers of positive integers.",
        ).replace(
            'data-feedback="Correct. A zero with larger real part creates a larger prime-counting wave."',
            'data-feedback="Correct. The prime wave is enlarged by moving the zero."',
        ).replace(
            'data-feedback="Incorrect. Prime numbers do not follow one simple constant gap."',
            'data-feedback="Incorrect. Prime gaps are "two" only."',
        ).replace(
            'role="img" aria-labelledby="lt2 ld2"',
            '',
        ).replace(
            "You can state the problem clearly.",
            "Depth-First Search (DFS) and Span-Level Uncertainty Estimation (SLUE) run here. <canvas id='c1'></canvas>",
        ).replace(
            '<line x1="20" y1="70" x2="200" y2="70" marker-end="url(#lm1)"/><text x="30" y="50" font-size="14">Primes</text><text x="210" y="50" font-size="14">Zeta</text>',
            '<line x1="20" y1="70" x2="200" y2="70" marker-end="url(#lm1)"/><path id="empty-curve" fill="none"/><g transform="translate(340, 0)"><text x="10" y="30" font-size="14">Clipped</text></g><text x="120" y="75" font-size="14">SLUE R^{T x d}</text><rect x="180" y="50" width="60" height="40" fill="var(--fb-surface)"/><rect x="220" y="60" width="60" height="20" fill="var(--fb-surface)"/><circle cx="140" cy="70" r="22" fill="var(--fb-surface)"/>',
        )
        p_bad = Path(td) / "bad_v7.html"
        p_bad.write_text(bad_v7_html, encoding="utf-8")
        rb = validate_file(p_bad, expected_depth="low")
        assert rb["metrics"]["dead_toc_active_css"], "Failed to catch dead .active TOC CSS"
        assert rb["metrics"]["canvas_missing_dpr"], "Failed to catch canvas missing devicePixelRatio"
        assert "DFS" in rb["metrics"]["premature_acronyms"], f"Failed to catch premature DFS: {rb['metrics']}"
        assert "SLUE" in rb["metrics"]["premature_acronyms"], f"Failed to catch premature SVG SLUE: {rb['metrics']}"
        assert rb["metrics"]["svg_geom_error_count"] >= 6, f"Failed to catch SVG v6/v7 + <g transform> errors: {rb['issues']}"
        assert rb["metrics"]["accessible_svgs"] < rb["metrics"]["svg_count"], "Failed to catch missing role='img'/aria-labelledby"
        assert any("verbless_definition_fragment" in str(v["issues"]) for v in rb["ste_violations_sample"]), f"Failed to catch verbless definition: {rb['ste_violations_sample']}"
        assert any(v["block"] == "ste:dom-feedback" and "passive_voice" in v["issues"] for v in rb["ste_violations_sample"]), f"Failed to score DOM data-feedback passive voice: {rb['ste_violations_sample']}"
        assert any("quote-truncated" in iss for iss in rb["issues"]), f"Failed to catch truncated data-feedback: {rb['issues']}"
        p_bad_high = Path(td) / "bad_high_recall.html"
        p_bad_high.write_text(good_high_html.replace('<div class="checkpoint" data-quiz="recall"><textarea id="r2"></textarea><button>Reveal</button></div>', ''), encoding="utf-8")
        rbh = validate_file(p_bad_high, expected_depth="high")
        assert any("Expected >= 2 active free-recall" in iss for iss in rbh["issues"]), f"Failed to enforce high-depth 2 recalls: {rbh['issues']}"
    print("validate_lesson.py v7 self-test passed (high + low + 15 hardened regression traps).")


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate standalone HTML lessons (v7, decoupled 3-depth).")
    ap.add_argument("files", nargs="*", help="HTML files to validate")
    ap.add_argument("--depth", choices=["low", "medium", "high"], help="Expected depth level")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    ap.add_argument("--self-test", action="store_true", help="Run internal self-test")
    args = ap.parse_args()

    if args.self_test:
        _self_test()
        return 0

    if not args.files:
        ap.error("Provide one or more HTML files, or run --self-test.")

    results = [validate_file(Path(f), expected_depth=args.depth) for f in args.files]
    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2))
    else:
        for r in results:
            status = "PASS" if r["passed"] else "FAIL"
            print(f"[{status}] {r['file']} [depth={r['evaluated_depth']}] — {r['total_score']}/{r['max_score']} (critical: {r['critical_failure_count']})")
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
