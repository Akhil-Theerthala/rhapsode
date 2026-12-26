#!/usr/bin/env python3
"""Deterministic static verifier for standalone Rhapsode HTML lessons.

Usage:
  python3 check_lesson.py lesson.html --exports exports.json [--spine spine.json]
  python3 check_lesson.py lesson.html --exports exports.json --lint-style path/to/lint_style.py --pedantic
  python3 check_lesson.py --self-test

Forwards --spine to a Lexis linter only when lint_style.py --help advertises it.
Uses only the Python 3.9+ standard library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

SPINE_VERSION = 1
REGISTERS = {"spec", "step", "guide", "spoken"}
MODEL_TYPES = {
    "continuous",
    "piecewise",
    "stochastic",
    "discrete_table",
    "state_machine",
    "graph_structural",
}

RUNTIME_URL_ATTRS: dict[str, tuple[str, ...]] = {
    "script": ("src", "href", "xlink:href"),
    "img": ("src", "srcset"),
    "audio": ("src",),
    "video": ("src", "poster"),
    "source": ("src", "srcset"),
    "track": ("src",),
    "input": ("src",),
    "iframe": ("src",),
    "embed": ("src",),
    "object": ("data",),
    "base": ("href",),
    "form": ("action",),
    "a": ("ping",),
    "image": ("href", "xlink:href"),
    "use": ("href", "xlink:href"),
    "feimage": ("href", "xlink:href"),
}
RUNTIME_LINK_RELS = {
    "stylesheet", "preload", "modulepreload", "icon", "manifest",
    "preconnect", "prefetch", "dns-prefetch", "apple-touch-icon", "shortcut",
}
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
SKIP_TEXT_TAGS = {"script", "style", "svg", "pre", "math"}
SVG_NON_TEXT_TAGS = {"defs", "style", "script", "desc", "metadata"}
SVG_GRAPHIC_TAGS = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "text", "use", "g"}
INTERACTIVE_CONTROL_TAGS = {"input", "select", "textarea", "button"}
WIDGET_INPUT_TAGS = {"input", "select", "textarea"}
WIDGET_CONTROL_TEXT_TAGS = {"button", "input", "select", "textarea", "option", "label"}
BLOCK_SEP_TAGS = {
    "p", "div", "li", "tr", "td", "th", "br", "section", "article", "aside",
    "h1", "h2", "h3", "h4", "h5", "h6", "dt", "dd", "figcaption", "blockquote",
    "math", "annotation", "svg", "text", "tspan", "mtext", "details", "summary",
}

CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
CSS_URL_RE = re.compile(
    r"(?:url\(\s*['\"]?\s*([^)'\"\s]+)|@import\s+(?:url\(\s*)?['\"]\s*([^)'\"\s]+)|image-set\(\s*['\"]\s*([^)'\"\s]+))",
    re.I,
)
JS_NET_SINK_RE = re.compile(
    r"""(?:fetch|import|WebSocket|EventSource|sendBeacon)\s*\(\s*['"`]\s*((?:https?:|wss?:)?//[^'"`\s]+)"""
    r"""|\bimport\s+[^;]*?\bfrom\s*['"`]\s*((?:https?:)?//[^'"`\s]+)"""
    r"""|\.(?:open|src|href)\s*(?:\(\s*['"`][A-Z]+['"`]\s*,\s*|=\s*)['"`]\s*((?:https?:|wss?:)?//[^'"`\s]+)""",
    re.I,
)
JS_INLINE_URL_RE = re.compile(r"""['"`]\s*((?:https?:|wss?:)//[^'"`\s]+)\s*['"`]""", re.I)
META_REFRESH_URL_RE = re.compile(r"url\s*=\s*['\"]?\s*([^'\"\s;]+)", re.I)
REDUCED_MOTION_RE = re.compile(
    r"@media[^{]*prefers-reduced-motion\s*:\s*reduce[^{]*\{[^{}]*(?:\{[^{}]*[a-z-]+\s*:[^}]*\}|[a-z-]+\s*:)",
    re.I | re.S,
)
MOTION_CSS_RE = re.compile(r"@keyframes\b|transition(?:-duration)?\s*:", re.I)
OUTLINE_NONE_RE = re.compile(r":focus(?:-visible)?[^{]*\{[^}]*outline\s*:\s*(?:none|0)\b", re.I)
HIDDEN_STYLE_RE = re.compile(
    r"(?:display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?:\.0+)?(?![0-9.]))",
    re.I,
)
XML_NS_PREFIXES = ("http://www.w3.org/", "https://www.w3.org/")


def _global_skill_roots() -> tuple[Path, ...]:
    home = Path.home()
    return (
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".codex" / "skills",
        home / ".cursor" / "skills",
        home / ".gemini" / "skills",
        home / ".gemini" / "antigravity" / "skills",
        home / ".opencode" / "skills",
        home / ".config" / "opencode" / "skills",
        home / ".minimax" / "skills",
    )


def find_peer_script(
    peer_skill: str | tuple[str, ...] | list[str],
    rel_script: str,
    *,
    explicit: str | Path | None = None,
    env_var: str | tuple[str, ...] | None = None,
    anchor_file: Path | None = None,
) -> Path | None:
    """Locate a peer skill's script from trusted roots ONLY (never CWD).

    Accepts one skill name or a preference list (lexis first, legacy clear-guide-writing second).
    """
    names = (peer_skill,) if isinstance(peer_skill, str) else tuple(peer_skill)
    if "lexis" in names and "clear-guide-writing" not in names:
        names = names + ("clear-guide-writing",)
    env_vars = (env_var,) if isinstance(env_var, str) else tuple(env_var or ())
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    for ev in env_vars:
        if ev and os.environ.get(ev):
            candidates.append(Path(os.environ[ev]).expanduser())

    roots: list[Path] = []
    if anchor_file is not None:
        res_parents = anchor_file.resolve().parents
        if len(res_parents) >= 3:
            roots.append(res_parents[2])

    skills_env = os.environ.get("RHAPSODE_SKILLS_DIR")
    if skills_env:
        roots.append(Path(skills_env).expanduser())

    roots.extend(_global_skill_roots())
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


def is_external_url(raw: str) -> bool:
    url = raw.strip()
    if not url or url.startswith(("#", "data:", "blob:", "mailto:", "tel:")):
        return False
    return url.startswith("//") or urlparse(url).scheme.lower() in {"http", "https", "ws", "wss"}


def _is_hidden_attrs(attrs: dict[str, str], *, include_aria_hidden: bool = True) -> str | None:
    if "hidden" in attrs:
        return "hidden attribute"
    if include_aria_hidden and attrs.get("aria-hidden", "").strip().lower() == "true":
        return "aria-hidden='true'"
    style = attrs.get("style", "")
    if style and HIDDEN_STYLE_RE.search(style):
        return "hidden inline style"
    return None


def _normalize_rendered_text(raw: str) -> str:
    s = raw.replace("\u2212", "-").replace("\u2011", "-")
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", s)
    return " ".join(s.split())


def matches_rendered(rendered: object, text: str) -> bool:
    """Boundary-aware matcher for rendered claim values (prevents '16' matching '160000' or '0.5' matching '10.59')."""
    needle = _normalize_rendered_text(str(rendered))
    haystack = _normalize_rendered_text(text)
    if not needle or not haystack:
        return False

    escaped = re.escape(needle)
    first_ch = needle[0]
    last_ch = needle[-1]

    if first_ch.isdigit():
        left = r"(?<![0-9.])"
    elif first_ch == "-" and len(needle) > 1 and needle[1].isdigit():
        left = r"(?<![0-9.])"
    elif first_ch.isalpha() or first_ch == "_":
        left = r"(?<![A-Za-z0-9_])"
    else:
        left = ""

    if last_ch.isdigit():
        right = r"(?![0-9]|\.[0-9])"
    elif last_ch.isalpha() or last_ch == "_":
        right = r"(?![A-Za-z0-9_])"
    else:
        right = ""

    return re.search(f"{left}{escaped}{right}", haystack) is not None


class LessonHTMLScanner(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.external_urls: list[tuple[int, str, str]] = []
        self.claims: dict[str, list[str]] = {}
        self.hidden_claims: list[tuple[int, str, str]] = []
        self.registers: list[tuple[str, str]] = []
        self.widgets: list[dict[str, object]] = []
        self.has_live_region = False
        self.has_details = False
        self.has_controls = False
        self.has_script = False
        self.script_body = ""
        self.visible_words = 0
        self.styles: list[str] = []
        self._stack: list[tuple[str, dict[str, str]]] = []
        self._claim_buf: list[tuple[list[str], list[str], bool]] = []
        self._reg_buf: list[tuple[str, list[str]]] = []
        self._cur_tag: str | None = None

    def _in_skipped_prose(self) -> bool:
        return any(
            t in SKIP_TEXT_TAGS
            or _is_hidden_attrs(a, include_aria_hidden=True) is not None
            for t, a in self._stack
        )

    def _in_hidden_ancestor(self) -> str | None:
        for _, a in self._stack:
            reason = _is_hidden_attrs(a, include_aria_hidden=True)
            if reason is not None:
                return reason
        return None

    def _in_hard_hidden_descendant(self) -> bool:
        """Inside a visible claim, skip display:none/hidden/script/style/svg-metadata (but keep KaTeX .katex-html)."""
        for t, a in self._stack:
            if t in {"script", "style"}:
                return True
            if _is_hidden_attrs(a, include_aria_hidden=False) is not None:
                return True
        if any(t == "svg" for t, _ in self._stack):
            if any(t in SVG_NON_TEXT_TAGS for t, _ in self._stack):
                return True
        return False

    def _scan_css_urls(self, css_text: str, line: int, ctx: str) -> None:
        cleaned = CSS_COMMENT_RE.sub(" ", css_text)
        for m in CSS_URL_RE.finditer(cleaned):
            url = next((g for g in m.groups() if g), "")
            if url and is_external_url(url):
                self.external_urls.append((line, ctx, url))

    def _scan_js_urls(self, js_text: str, line: int, ctx: str) -> None:
        for m in JS_NET_SINK_RE.finditer(js_text):
            url = next((g for g in m.groups() if g), "")
            if url and is_external_url(url) and not url.startswith(XML_NS_PREFIXES):
                self.external_urls.append((line, ctx, url))
        if ctx.endswith("]"):
            for m in JS_INLINE_URL_RE.finditer(js_text):
                url = m.group(1)
                if is_external_url(url) and not url.startswith(XML_NS_PREFIXES):
                    self.external_urls.append((line, ctx, url))

    def _append_claim_sep(self) -> None:
        for _, buf, is_hidden in self._claim_buf:
            if not is_hidden and buf and not buf[-1].endswith(" "):
                buf.append(" ")

    def _append_reg_sep(self) -> None:
        if self._reg_buf:
            buf = self._reg_buf[-1][1]
            if buf and not buf[-1].endswith(" "):
                buf.append(" ")

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attrs = {k.lower(): (v or "") for k, v in attrs_list}
        line = self.getpos()[0]

        hidden_ancestor = self._in_hidden_ancestor()
        self_hidden = _is_hidden_attrs(attrs, include_aria_hidden=True)

        if tag in BLOCK_SEP_TAGS or any(
            cls in attrs.get("class", "").split() for cls in ("katex-mathml", "katex-html")
        ):
            self._append_claim_sep()
            self._append_reg_sep()

        if tag == "script":
            self.has_script = True

        if tag == "details":
            self.has_details = True
        if tag in INTERACTIVE_CONTROL_TAGS:
            self.has_controls = True
        is_live = attrs.get("role") in {"status", "alert"} or attrs.get("aria-live") in {"polite", "assertive"}
        if is_live:
            self.has_live_region = True

        if "data-widget" in attrs and tag not in VOID_TAGS:
            self.widgets.append({
                "id": attrs["data-widget"],
                "line": line,
                "fallback_words": 0,
                "has_graphic": False,
                "has_fallback_block": False,
                "controls": 0,
                "has_state_or_output": False,
                "open": True,
            })

        # Track widget capabilities inside open widgets
        for w in self.widgets:
            if not w["open"]:
                continue
            if tag in INTERACTIVE_CONTROL_TAGS:
                w["controls"] = int(w["controls"]) + 1  # type: ignore[arg-type]
            if (
                tag in WIDGET_INPUT_TAGS
                or tag == "output"
                or is_live
                or "data-output" in attrs
                or "data-state" in attrs
                or any(k.startswith("on") and attrs[k].strip() for k in attrs)
            ):
                w["has_state_or_output"] = True
            if tag in SVG_GRAPHIC_TAGS and any(t == "svg" for t, _ in self._stack):
                w["has_graphic"] = True

        # Runtime external URL checks
        if tag == "link" and (set(attrs.get("rel", "").lower().split()) & RUNTIME_LINK_RELS):
            if is_external_url(attrs.get("href", "")):
                self.external_urls.append((line, "link[href]", attrs["href"]))
        if tag == "meta" and attrs.get("http-equiv", "").strip().lower() == "refresh":
            m = META_REFRESH_URL_RE.search(attrs.get("content", ""))
            if m and is_external_url(m.group(1)):
                self.external_urls.append((line, "meta[refresh]", m.group(1)))
        for attr in RUNTIME_URL_ATTRS.get(tag, ()):
            val = attrs.get(attr, "")
            if not val:
                continue
            if attr == "srcset":
                cands = [p.strip().split()[0] for p in val.split(",") if p.strip()]
            elif attr == "ping":
                cands = [p.strip() for p in val.split() if p.strip()]
            else:
                cands = [val]
            for cand in cands:
                if is_external_url(cand):
                    self.external_urls.append((line, f"{tag}[{attr}]", cand))
        if attrs.get("style"):
            self._scan_css_urls(attrs["style"], line, f"{tag}[style]")
        for attr_k, attr_v in attrs.items():
            if attr_k.startswith("on") and attr_v:
                self._scan_js_urls(attr_v, line, f"{tag}[{attr_k}]")
        if tag == "iframe" and attrs.get("srcdoc"):
            sub = LessonHTMLScanner()
            sub.feed(attrs["srcdoc"])
            sub.close()
            for _, sub_ctx, sub_url in sub.external_urls:
                self.external_urls.append((line, f"iframe[srcdoc]->{sub_ctx}", sub_url))

        if "data-claim" in attrs and tag not in VOID_TAGS:
            cids = attrs["data-claim"].split()
            hide_reason = self_hidden or hidden_ancestor
            if hide_reason is not None:
                for cid in cids:
                    self.hidden_claims.append((line, cid, hide_reason))
                self._claim_buf.append((cids, [], True))
            else:
                self._claim_buf.append((cids, [], False))
        elif "data-claim" in attrs and tag in VOID_TAGS:
            hide_reason = self_hidden or hidden_ancestor
            for cid in attrs["data-claim"].split():
                if hide_reason is not None:
                    self.hidden_claims.append((line, cid, hide_reason))
                else:
                    self.claims.setdefault(cid, []).append("")

        if "data-register" in attrs and tag not in VOID_TAGS:
            self._reg_buf.append((attrs["data-register"].strip().lower(), []))

        if tag not in VOID_TAGS:
            self._stack.append((tag, attrs))
            self._cur_tag = tag

        if tag == "code" and not self._in_skipped_prose():
            if self._reg_buf:
                self._reg_buf[-1][1].append(" CODE ")

    def handle_startendtag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs_list)
        if tag.lower() not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if self._cur_tag == "style":
            self.styles.append(data)
            self._scan_css_urls(data, self.getpos()[0], "style")
            return
        if self._cur_tag == "script":
            self.script_body += "\n" + data
            self._scan_js_urls(data, self.getpos()[0], "script")
            return

        # Capture claim text even inside <math>, <svg><text>, <pre>, or KaTeX .katex-html
        if self._claim_buf and not self._in_hard_hidden_descendant():
            for _, buf, is_hidden in self._claim_buf:
                if not is_hidden:
                    buf.append(data)

        if self._in_skipped_prose():
            return

        words = re.findall(r"[A-Za-z0-9]+", data)
        in_noscript = any(t == "noscript" for t, _ in self._stack)
        if not in_noscript:
            self.visible_words += len(words)

        if words:
            in_control_label = any(t in WIDGET_CONTROL_TEXT_TAGS for t, _ in self._stack)
            in_fallback_el = in_noscript or any("data-fallback" in a for _, a in self._stack)
            for w in self.widgets:
                if not w["open"]:
                    continue
                if in_fallback_el:
                    w["has_fallback_block"] = True
                    w["fallback_words"] = int(w["fallback_words"]) + len(words)  # type: ignore[arg-type]
                elif not in_control_label:
                    w["fallback_words"] = int(w["fallback_words"]) + len(words)  # type: ignore[arg-type]

        if not any(t == "code" for t, _ in self._stack):
            if self._reg_buf:
                self._reg_buf[-1][1].append(data)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        while self._stack:
            popped, attrs = self._stack.pop()
            if popped in BLOCK_SEP_TAGS or any(
                cls in attrs.get("class", "").split() for cls in ("katex-mathml", "katex-html")
            ):
                self._append_claim_sep()
                self._append_reg_sep()
            if "data-widget" in attrs:
                for w in reversed(self.widgets):
                    if w["open"]:
                        w["open"] = False
                        break
            if "data-claim" in attrs and self._claim_buf:
                ids, buf, is_hidden = self._claim_buf.pop()
                if not is_hidden:
                    text = " ".join("".join(buf).split())
                    for cid in ids:
                        self.claims.setdefault(cid, []).append(text)
            if "data-register" in attrs and self._reg_buf:
                reg, buf = self._reg_buf.pop()
                text = " ".join("".join(buf).split())
                if text:
                    self.registers.append((reg, text))
            if popped == tag:
                break
        self._cur_tag = self._stack[-1][0] if self._stack else None


def check_lesson(
    html_text: str,
    exports: object | None = None,
    spine: object | None = None,
) -> tuple[list[str], list[str], list[tuple[str, str]]]:
    sc = LessonHTMLScanner()
    sc.feed(html_text)
    sc.close()
    errors: list[str] = []
    warnings: list[str] = []

    exports_dict: dict | None = None
    spine_dict: dict | None = None

    if exports is not None:
        if not isinstance(exports, dict):
            errors.append("exports.json root must be a JSON object")
        else:
            exports_dict = exports
            if exports.get("version") != 1:
                errors.append("exports.json.version must be 1")
            if sc.widgets and (not isinstance(exports.get("test_vectors"), list) or not exports["test_vectors"]):
                errors.append("exports.json.test_vectors required for interactive widgets")
            model_types = exports_dict.get("model_types")
            if model_types is not None:
                if not isinstance(model_types, list) or any(
                    not isinstance(mt, str) or mt not in MODEL_TYPES for mt in model_types
                ):
                    errors.append(f"exports.json.model_types must be a list of {sorted(MODEL_TYPES)}")
                elif "stochastic" in model_types:
                    seed = exports_dict.get("prng_seed")
                    if not isinstance(seed, int) or isinstance(seed, bool):
                        errors.append("exports.json declares 'stochastic' model_type without integer prng_seed")
            raw_claims = exports_dict.get("claims")
            if not isinstance(raw_claims, dict):
                errors.append("exports.json.claims must be a JSON object mapping export keys to claim records")

    if spine is not None:
        if not isinstance(spine, dict):
            errors.append("spine.json root must be a JSON object")
        else:
            spine_dict = spine
            if exports_dict is not None:
                if exports_dict.get("spineSlug") != spine.get("slug"):
                    errors.append("exports.json.spineSlug does not match spine.json")
                if "revision" in spine and exports_dict.get("spineRevision") != spine["revision"]:
                    errors.append("exports.json.spineRevision does not match spine.json")

    for line, ctx, url in sc.external_urls:
        errors.append(f"line {line}: external runtime URL in {ctx}: {url}")

    for line, cid, reason in sc.hidden_claims:
        errors.append(f"line {line}: data-claim='{cid}' is hidden ({reason})")

    if exports_dict is not None or spine_dict is not None:
        raw_exp_claims = (exports_dict or {}).get("claims")
        exp_claims = raw_exp_claims if isinstance(raw_exp_claims, dict) else {}
        raw_spine_claims = (spine_dict or {}).get("claims")
        spine_claims_list = raw_spine_claims if isinstance(raw_spine_claims, list) else []

        spine_claim_map: dict[str, dict] = {
            c["id"]: c
            for c in spine_claims_list
            if isinstance(c, dict) and isinstance(c.get("id"), str) and c["id"].strip()
        }

        if spine_dict is not None:
            allowed_ids = set(spine_claim_map.keys())
            required_ids = {
                cid for cid, c in spine_claim_map.items() if c.get("kind") == "computed"
            }
            if exports_dict is None and (required_ids or sc.widgets):
                errors.append("supply --exports to verify computed claims and interactive widgets")
        else:
            allowed_ids = set(exp_claims.keys())
            required_ids = set(exp_claims.keys())

        for cid in sorted(set(sc.claims) - allowed_ids):
            errors.append(f"unknown data-claim '{cid}' not found in exports/spine")
        for cid in sorted(required_ids - set(sc.claims)):
            errors.append(f"missing data-claim binding in HTML for '{cid}'")

        for cid, texts in sc.claims.items():
            if any(not t for t in texts):
                errors.append(f"empty text inside data-claim='{cid}'")

            export_key: str | None = None
            if spine_dict is not None and cid in spine_claim_map:
                c_obj = spine_claim_map[cid]
                if c_obj.get("kind") == "computed":
                    export_key = c_obj.get("exportKey") or cid
            elif spine_dict is None and cid in exp_claims:
                export_key = cid

            if exports_dict is not None and export_key is not None:
                rec = exp_claims.get(export_key)
                if not isinstance(rec, dict):
                    errors.append(f"bound claim '{cid}' (exportKey '{export_key}') missing from exports.json")
                else:
                    if rec.get("passed") is not True:
                        errors.append(f"bound claim '{cid}' (exportKey '{export_key}') did not pass model verification")
                    rendered = rec.get("rendered")
                    if not isinstance(rendered, str) or not rendered.strip():
                        errors.append(f"bound claim '{cid}' needs a non-empty rendered value")
                    aliases = rec.get("renderedAliases") if isinstance(rec.get("renderedAliases"), list) else []
                    candidates = ([rendered] if rendered is not None else []) + [
                        a for a in aliases if a is not None
                    ]
                    if candidates and any(
                        not any(matches_rendered(cand, text) for cand in candidates) for text in texts
                    ):
                        errors.append(
                            f"claim '{cid}' rendered value '{rendered}' missing from bound HTML text"
                        )
    else:
        for cid, texts in sc.claims.items():
            if any(not t for t in texts):
                errors.append(f"empty text inside data-claim='{cid}'")

    if sc.visible_words < 150:
        errors.append(f"insufficient static fallback prose ({sc.visible_words} visible words; min 150)")

    for w in sc.widgets:
        has_fallback = bool(w["has_fallback_block"]) or bool(w["has_graphic"]) or int(w["fallback_words"]) >= 3  # type: ignore[arg-type]
        if not has_fallback:
            errors.append(
                f"line {w['line']}: widget '{w['id']}' has no static fallback (<noscript>, data-fallback, graphic, or static text)"
            )
        wid = str(w["id"])
        script_refs_widget = bool(sc.has_script and wid and (wid in sc.script_body or "data-widget" in sc.script_body))
        if int(w["controls"]) > 0 and not (bool(w["has_state_or_output"]) or script_refs_widget):  # type: ignore[arg-type]
            errors.append(
                f"line {w['line']}: widget '{w['id']}' has bare control without interactive state/output, input, or script hook"
            )

    if (sc.widgets or sc.has_controls) and not sc.has_live_region:
        errors.append("interactive controls/widgets present without pre-rendered role='status' or aria-live container")

    css = "\n".join(sc.styles)
    if MOTION_CSS_RE.search(css) and not REDUCED_MOTION_RE.search(css):
        errors.append("CSS animations/transitions found without non-empty @media (prefers-reduced-motion: reduce)")
    if OUTLINE_NONE_RE.search(css):
        warnings.append("focus outline removed in CSS; verify WCAG 2.4.13 replacement in browser sweep")
    if sc.has_details and not any(r == "spec" for r, _ in sc.registers):
        warnings.append("<details> disclosures found without any data-register='spec' block")
    for reg, _ in sc.registers:
        if reg not in REGISTERS:
            errors.append(f"unknown data-register='{reg}' (expected one of {sorted(REGISTERS)})")
    return errors, warnings, sc.registers


def emit_prose_markdown(registers: list[tuple[str, str]], fence_v2: bool = True) -> str:
    spec_fence = ":::spec" if fence_v2 else ":::script"
    out: list[str] = []
    for reg, text in registers:
        if reg == "spec":
            out.append(f"{spec_fence}\n{text}\n:::\n")
        elif reg == "step":
            out.append(f":::step\n{text}\n:::\n" if fence_v2 else f"1. {text}\n")
        elif reg == "spoken":
            out.append(f":::spoken\n{text}\n:::\n" if fence_v2 else f"{text}\n")
        elif reg == "guide":
            out.append(f"{text}\n")
    return "\n".join(out)


def run_peer_lint(
    html_path: Path,
    registers: list[tuple[str, str]],
    *,
    explicit_lint: str | Path | None = None,
    pedantic: bool = False,
    spine: str | Path | None = None,
) -> tuple[list[str], list[str]]:
    """Invoke lexis/scripts/lint_style.py (or legacy clear-guide-writing) from trusted roots."""
    lint_script = find_peer_script(
        ("lexis", "clear-guide-writing"),
        "scripts/lint_style.py",
        explicit=explicit_lint,
        env_var=("LEXIS_LINT", "CLEAR_GUIDE_LINT"),
        anchor_file=Path(__file__),
    )
    if lint_script is None:
        return [], [
            "INFO: lexis (or legacy clear-guide-writing) not installed; install with: "
            "npx skills add Akhil-Theerthala/rhapsode --skill lexis"
        ]

    help_proc = subprocess.run(
        [sys.executable, str(lint_script), "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    help_text = help_proc.stdout + help_proc.stderr
    supports_html = "--register" in help_text
    cmd_base = [sys.executable, str(lint_script)] + (["--pedantic"] if pedantic else [])
    # Feature-detect the Lexis-only flag so legacy clear-guide-writing stays compatible.
    if spine is not None and "--spine" in help_text:
        cmd_base.extend(["--spine", str(spine)])

    if supports_html:
        proc = subprocess.run(cmd_base + [str(html_path)], capture_output=True, text=True, check=False)
    else:
        if not registers:
            return [], ["INFO: legacy lint_style.py skipped (no data-register blocks to extract)"]
        with tempfile.TemporaryDirectory() as td:
            md_path = Path(td) / "extracted-prose.md"
            md_path.write_text(emit_prose_markdown(registers, fence_v2=False), encoding="utf-8")
            proc = subprocess.run(cmd_base + [str(md_path)], capture_output=True, text=True, check=False)

    out_lines = [ln for ln in (proc.stdout + "\n" + proc.stderr).splitlines() if ln.strip()]
    if proc.returncode != 0:
        return [f"lint_style.py failed (exit {proc.returncode}): " + " | ".join(out_lines[:5])], []
    return [], out_lines


def _read_html_safe(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith(b"%PDF-") or b"\x00" in raw[:4096]:
        raise ValueError(
            f"{path.name} appears to be a binary/non-HTML file; check_lesson.py verifies standalone HTML lessons only"
        )
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{path.name} is not valid UTF-8 HTML ({exc})") from exc


def self_test() -> None:
    filler = " ".join(["Binary search halves a sorted row cleanly each step."] * 22)
    good_html = f"""<!doctype html>
<html lang="en"><head><style>
.card {{ transition: opacity 200ms ease; }}
@media (prefers-reduced-motion: reduce) {{ .card {{ transition: none; }} }}
</style></head><body>
<main>
  <p data-register="guide">{filler} See <a href="https://example.org/clrs">CLRS</a>.</p>
  <p data-register="spec">Worst case takes <span data-claim="C01">16 comparisons</span>.</p>
  <ol data-register="step"><li>Compare the middle card to the target value.</li></ol>
  <section data-widget="halving">
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 40"><rect width="100" height="40"/></svg>
    <button type="button">Step</button>
    <div role="status" aria-live="polite">Step 0 of 4</div>
  </section>
</main></body></html>"""
    good_exports = {
        "version": 1,
        "model_types": ["discrete_table"],
        "prng_seed": None,
        "test_vectors": [{"fn": "linearWorst", "inputs": {"n": 16}, "expected": 16, "tol": 0}],
        "claims": {"C01": {"passed": True, "rendered": "16"}},
    }
    good_spine = {"version": 1, "claims": [{"id": "C01", "kind": "computed", "exportKey": "C01"}]}

    # 1. Valid HTML + exports + spine passes cleanly
    errs, warns, regs = check_lesson(good_html, good_exports, good_spine)
    assert errs == [], errs
    assert warns == [], warns
    assert any("--exports" in e for e in check_lesson(good_html, None, good_spine)[0])
    repeated = good_html.replace("</main>", '<p data-claim="C01">17 comparisons</p></main>')
    assert any("rendered value" in e for e in check_lesson(repeated, good_exports, good_spine)[0])
    assert any(r == "spec" for r, _ in regs) and any(r == "guide" for r, _ in regs) and any(r == "step" for r, _ in regs)

    # 2. exportKey != claim.id reconciliation (HTML binds claim.id, exports keyed by exportKey)
    remap_spine = {"version": 1, "claims": [{"id": "C01", "kind": "computed", "exportKey": "linear_worst_16"}]}
    remap_exports_ok = {**good_exports, "claims": {"linear_worst_16": {"passed": True, "rendered": "16"}}}
    remap_exports_fail = {"version": 1, "claims": {"linear_worst_16": {"passed": False, "rendered": "16"}}}
    remap_exports_bad_val = {"version": 1, "claims": {"linear_worst_16": {"passed": True, "rendered": "32"}}}
    assert check_lesson(good_html, remap_exports_ok, remap_spine)[0] == []
    assert any("did not pass" in e for e in check_lesson(good_html, remap_exports_fail, remap_spine)[0])
    assert any("rendered value '32'" in e for e in check_lesson(good_html, remap_exports_bad_val, remap_spine)[0])

    # 3. Boundary-aware rendered matching (no substring false-pass, supports Unicode minus & commas)
    assert not matches_rendered("16", "160000")
    assert not matches_rendered("0.5", "10.59")
    assert not matches_rendered("4", "40000 (14 steps)")
    assert matches_rendered("16", "Worst case is 16.")
    assert matches_rendered("-0.5", "slope is \u22120.5 per step")
    assert matches_rendered("1024", "1,024 cards")
    bad_substr_html = good_html.replace("16 comparisons", "160000 comparisons")
    assert any("rendered value '16'" in e for e in check_lesson(bad_substr_html, good_exports, good_spine)[0])

    # 4. KaTeX, MathML, SVG <text>, and nested inline spans inside data-claim
    nested_html = good_html.replace('<span data-claim="C01">16 comparisons</span>', '<span data-claim="C01">1<span>6</span></span>')
    assert check_lesson(nested_html, good_exports, good_spine)[0] == []
    katex_html = good_html.replace(
        '<span data-claim="C01">16 comparisons</span>',
        '<span class="katex" data-claim="C01">'
        '<span class="katex-mathml"><math><semantics><mrow><mn>16</mn></mrow>'
        '<annotation encoding="application/x-tex">16</annotation></semantics></math></span>'
        '<span class="katex-html" aria-hidden="true"><span class="base"><span class="mord">16</span></span></span>'
        '</span>',
    )
    assert check_lesson(katex_html, good_exports, good_spine)[0] == []
    svg_claim_html = good_html.replace(
        '<span data-claim="C01">16 comparisons</span>',
        '<svg viewBox="0 0 50 20"><g data-claim="C01"><text>16</text></g></svg>',
    )
    assert check_lesson(svg_claim_html, good_exports, good_spine)[0] == []

    # 5. Hidden claim rejection (hidden attr, display:none, visibility:hidden, opacity:0, aria-hidden)
    for hidden_snippet in (
        '<span hidden data-claim="C01">16</span>',
        '<span style="display: none" data-claim="C01">16</span>',
        '<span style="visibility:hidden" data-claim="C01">16</span>',
        '<span style="opacity: 0" data-claim="C01">16</span>',
        '<span aria-hidden="true" data-claim="C01">16</span>',
    ):
        h_html = good_html.replace('<span data-claim="C01">16 comparisons</span>', hidden_snippet)
        h_errs = check_lesson(h_html, good_exports, good_spine)[0]
        assert any("is hidden" in e for e in h_errs), (hidden_snippet, h_errs)
    # opacity: 0.5 is visible and must NOT be rejected as hidden
    vis_html = good_html.replace('<span data-claim="C01">16 comparisons</span>', '<span style="opacity: 0.5" data-claim="C01">16</span>')
    assert check_lesson(vis_html, good_exports, good_spine)[0] == []

    # 6. emit_prose_markdown wraps data-register="step" in :::step ... :::
    md_out = emit_prose_markdown([("step", "Compare the middle card to the target value.")], fence_v2=True)
    assert ":::step\nCompare the middle card to the target value.\n:::" in md_out, md_out

    # 7. Tightened widget check rejects bare dummy <button>Run</button> and empty <svg></svg>
    dummy_widget_html = good_html.replace(
        """<section data-widget="halving">
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 40"><rect width="100" height="40"/></svg>
    <button type="button">Step</button>
    <div role="status" aria-live="polite">Step 0 of 4</div>
  </section>""",
        '<section data-widget="dummy"><svg></svg><button type="button">Run</button></section>'
        '<div role="status" aria-live="polite">Outside</div>',
    )
    w_errs = check_lesson(dummy_widget_html, good_exports, good_spine)[0]
    assert any("no static fallback" in e for e in w_errs), w_errs
    assert any("bare control" in e for e in w_errs), w_errs

    # 8. Stochastic without integer prng_seed & invalid exports.claims list rejected cleanly (no AttributeError)
    stoch = {"model_types": ["stochastic"], "prng_seed": None, "claims": {"C01": {"passed": True}}}
    assert any("prng_seed" in e for e in check_lesson(good_html, stoch)[0])
    list_claims = {"model_types": ["discrete_table"], "claims": [{"id": "C01", "passed": True}]}
    assert any("exports.json.claims must be a JSON object" in e for e in check_lesson(good_html, list_claims)[0])

    # 9. External runtime URLs blocked (including CSS/JS/HTML vectors) while <a href> and SVG xmlns stay allowed
    for snippet in (
        '<script src="https://cdn.example.com/lib.js"></script>',
        '<script>fetch("https://api.example.com/x");</script>',
        '<script>new WebSocket("wss://evil.example/ws");</script>',
        '<base href="https://evil.example/">',
        '<iframe srcdoc="<script src=\'https://evil.example/x.js\'></script>"></iframe>',
    ):
        ext_html = good_html.replace("</head>", snippet + "</head>")
        assert any("external runtime URL" in e for e in check_lesson(ext_html, good_exports)[0]), snippet

    # 10. Empty prefers-reduced-motion block rejected
    empty_rm = good_html.replace("@media (prefers-reduced-motion: reduce) { .card { transition: none; } }", "@media (prefers-reduced-motion: reduce) {}")
    assert any("prefers-reduced-motion" in e for e in check_lesson(empty_rm, good_exports)[0])

    # 11. Binary PDF handled gracefully without UnicodeDecodeError + CWD RCE blocked in find_peer_script()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        pdf_path = tmp / "slides.pdf"
        pdf_path.write_bytes(b"%PDF-1.7\n\x00\xff\xfe binary bytes")
        try:
            _read_html_safe(pdf_path)
            raise AssertionError("binary PDF should have been rejected")
        except ValueError as exc:
            assert "binary/non-HTML" in str(exc)

        # CWD RCE test: malicious repo-local skill in CWD must NEVER be discovered
        evil_cwd = tmp / "untrusted_repo"
        for sub in (".agents/skills", ".claude/skills", "skills"):
            evil_script = evil_cwd / sub / "clear-guide-writing" / "scripts" / "lint_style.py"
            evil_script.parent.mkdir(parents=True, exist_ok=True)
            evil_script.write_text("raise SystemExit('PWNED')\n", encoding="utf-8")

        fake_home = tmp / "empty_home"
        fake_home.mkdir()
        fake_anchor = tmp / "isolated" / "rhapsode" / "scripts" / "check_lesson.py"
        fake_anchor.parent.mkdir(parents=True)
        fake_anchor.write_text("# anchor\n", encoding="utf-8")

        orig_cwd = os.getcwd()
        orig_home = os.environ.get("HOME")
        orig_skills_dir = os.environ.get("RHAPSODE_SKILLS_DIR")
        orig_lint_env = os.environ.get("CLEAR_GUIDE_LINT")
        try:
            os.chdir(evil_cwd)
            os.environ["HOME"] = str(fake_home)
            os.environ.pop("RHAPSODE_SKILLS_DIR", None)
            os.environ.pop("CLEAR_GUIDE_LINT", None)
            found = find_peer_script("clear-guide-writing", "scripts/lint_style.py", anchor_file=fake_anchor)
            assert found is None, f"CWD RCE: untrusted script discovered at {found}"

            # Explicit RHAPSODE_SKILLS_DIR works
            trusted_dir = tmp / "trusted_skills"
            trusted_script = trusted_dir / "clear-guide-writing" / "scripts" / "lint_style.py"
            trusted_script.parent.mkdir(parents=True)
            trusted_script.write_text("# trusted\n", encoding="utf-8")
            os.environ["RHAPSODE_SKILLS_DIR"] = str(trusted_dir)
            found_trusted = find_peer_script("clear-guide-writing", "scripts/lint_style.py", anchor_file=fake_anchor)
            assert found_trusted == trusted_script.resolve(), found_trusted
        finally:
            os.chdir(orig_cwd)
            if orig_home is not None:
                os.environ["HOME"] = orig_home
            if orig_skills_dir is not None:
                os.environ["RHAPSODE_SKILLS_DIR"] = orig_skills_dir
            else:
                os.environ.pop("RHAPSODE_SKILLS_DIR", None)
            if orig_lint_env is not None:
                os.environ["CLEAR_GUIDE_LINT"] = orig_lint_env

    # 12. --spine reaches Lexis only when its --help advertises it (legacy compatible)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        html_path = tmp / "lesson.html"
        html_path.write_text(good_html, encoding="utf-8")
        spine_path = tmp / "spine.json"
        spine_path.write_text(json.dumps(good_spine), encoding="utf-8")

        def write_linter(name: str, help_text: str, code: int = 0, output: str = "") -> tuple[Path, Path]:
            script = tmp / f"{name}.py"
            argv_file = tmp / f"{name}.argv.json"
            script.write_text(
                "import json, sys\n"
                "from pathlib import Path\n"
                f"HELP = {help_text!r}\n"
                "if '--help' in sys.argv:\n"
                "    print(HELP)\n"
                "    raise SystemExit(0)\n"
                f"Path({str(argv_file)!r}).write_text(json.dumps(sys.argv[1:]), encoding='utf-8')\n"
                f"print({output!r})\n"
                f"raise SystemExit({code})\n",
                encoding="utf-8",
            )
            return script, argv_file

        modern, modern_argv = write_linter(
            "modern-lexis",
            "options: --register auto --spine PATH --pedantic",
            output="note [guide] advisory notice",
        )
        errs, notes = run_peer_lint(
            html_path, [("guide", "Warm explanation.")], explicit_lint=modern, pedantic=True, spine=spine_path
        )
        assert errs == [], errs
        assert any("advisory notice" in n for n in notes), notes
        argv = json.loads(modern_argv.read_text(encoding="utf-8"))
        assert "--pedantic" in argv and str(html_path) in argv, argv
        assert argv[argv.index("--spine") + 1] == str(spine_path), argv

        older_lexis, older_argv = write_linter("older-lexis", "options: --register auto --pedantic")
        errs, _ = run_peer_lint(html_path, [], explicit_lint=older_lexis, spine=spine_path)
        assert errs == [], errs
        argv = json.loads(older_argv.read_text(encoding="utf-8"))
        assert "--spine" not in argv and str(html_path) in argv, argv

        legacy, legacy_argv = write_linter("legacy", "usage: lint_style.py paths")
        errs, _ = run_peer_lint(
            html_path, [("spec", "Cache size is 16 items.")], explicit_lint=legacy, spine=spine_path
        )
        assert errs == [], errs
        argv = json.loads(legacy_argv.read_text(encoding="utf-8"))
        assert "--spine" not in argv and str(html_path) not in argv, argv
        assert Path(argv[-1]).name == "extracted-prose.md", argv

        failing, _ = write_linter("failing", "options: --register --spine PATH", code=1, output="ERROR: hard failure")
        errs, _ = run_peer_lint(html_path, [], explicit_lint=failing, pedantic=True, spine=spine_path)
        assert len(errs) == 1 and "exit 1" in errs[0], errs

        cli_html = tmp / "cli.html"
        cli_html.write_text(
            '<!doctype html><html lang="en"><body><main><p data-register="guide">'
            + " ".join(["Binary search halves a sorted row cleanly each step."] * 22)
            + "</p></main></body></html>",
            encoding="utf-8",
        )
        cli_spine = tmp / "cli-spine.json"
        cli_spine.write_text(json.dumps({"version": 1, "claims": []}), encoding="utf-8")
        cli_proc = subprocess.run(
            [sys.executable, str(Path(__file__)), str(cli_html), "--spine", str(cli_spine), "--lint-style", str(modern)],
            capture_output=True, text=True, check=False,
        )
        assert cli_proc.returncode == 0, cli_proc.stdout + cli_proc.stderr
        argv = json.loads(modern_argv.read_text(encoding="utf-8"))
        assert argv[argv.index("--spine") + 1] == str(cli_spine), argv


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("html", nargs="?", type=Path, help="Path to standalone lesson HTML")
    ap.add_argument("--exports", type=Path, help="Path to exports.json")
    ap.add_argument("--spine", type=Path, help="Optional path to spine.json")
    ap.add_argument("--lint-style", type=Path, help="Explicit path to lexis/scripts/lint_style.py")
    ap.add_argument("--extract-prose", type=Path, help="Write extracted data-register prose Markdown to path")
    ap.add_argument("--pedantic", action="store_true", help="Pass --pedantic to lint_style.py")
    ap.add_argument("--self-test", action="store_true", help="Run standalone built-in fixture checks")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if not args.html:
        ap.error("lesson HTML path is required unless --self-test is used")

    try:
        html_text = _read_html_safe(args.html)
        exports_bytes = args.exports.read_bytes() if args.exports else None
        exports = json.loads(exports_bytes) if exports_bytes is not None else None
        spine = json.loads(args.spine.read_text(encoding="utf-8")) if args.spine else None
        if args.exports and not isinstance(exports, dict) or args.spine and not isinstance(spine, dict):
            raise ValueError("spine and exports must be JSON objects")
    except (OSError, json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
        print(f"ERROR: cannot read input ({exc})", file=sys.stderr)
        return 2

    errors, warnings, registers = check_lesson(html_text, exports, spine)
    if spine is not None and exports_bytes is not None:
        model = spine.get("model")
        if not isinstance(model, dict) or model.get("exportsSha256") != hashlib.sha256(exports_bytes).hexdigest():
            errors.append("spine.model.exportsSha256 does not match the supplied exports file")
    if args.extract_prose:
        args.extract_prose.parent.mkdir(parents=True, exist_ok=True)
        args.extract_prose.write_text(emit_prose_markdown(registers, fence_v2=True), encoding="utf-8")

    lint_errs, lint_notes = run_peer_lint(
        args.html, registers, explicit_lint=args.lint_style, pedantic=args.pedantic, spine=args.spine
    )
    errors.extend(lint_errs)

    for note in lint_notes:
        print(note)
    for w in warnings:
        print(f"WARN: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        print(f"{len(errors)} error(s)", file=sys.stderr)
        return 1
    print(f"PASS: lesson HTML verified ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
