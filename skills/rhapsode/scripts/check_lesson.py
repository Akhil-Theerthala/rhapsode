#!/usr/bin/env python3
"""Deterministic static verifier for standalone Rhapsode HTML lessons.

Usage:
  python3 check_lesson.py lesson.html --exports exports.json [--spine spine.json]
  python3 check_lesson.py lesson.html --exports exports.json --lint-style path/to/lint_style.py --pedantic
  python3 check_lesson.py --self-test

Uses only the Python 3.9+ standard library.
"""
from __future__ import annotations

import argparse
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

RUNTIME_URL_ATTRS: dict[str, tuple[str, ...]] = {
    "script": ("src",),
    "img": ("src", "srcset"),
    "audio": ("src",),
    "video": ("src", "poster"),
    "source": ("src", "srcset"),
    "iframe": ("src",),
    "embed": ("src",),
    "object": ("data",),
    "image": ("href", "xlink:href"),
}
RUNTIME_LINK_RELS = {"stylesheet", "preload", "modulepreload", "icon", "manifest"}
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
SKIP_TEXT_TAGS = {"script", "style", "svg", "pre", "math"}
INTERACTIVE_CONTROL_TAGS = {"input", "select", "textarea", "button"}

CSS_URL_RE = re.compile(r"(?:url\(\s*['\"]?|@import\s+(?:url\()?['\"])([^)'\"\s]+)", re.I)
JS_FETCH_RE = re.compile(r"""(?:fetch|import)\(\s*['"`]((?:https?:)?//[^'"`]+)['"`]""", re.I)
REDUCED_MOTION_RE = re.compile(r"@media[^{]*prefers-reduced-motion\s*:\s*reduce", re.I)
MOTION_CSS_RE = re.compile(r"@keyframes\b|transition(?:-duration)?\s*:", re.I)
OUTLINE_NONE_RE = re.compile(r":focus(?:-visible)?[^{]*\{[^}]*outline\s*:\s*(?:none|0)\b", re.I)

SKILL_SEARCH_SUBDIRS = (
    ".agents/skills",
    ".claude/skills",
    ".codex/skills",
    ".cursor/skills",
    ".gemini/skills",
    ".opencode/skills",
)


def _global_skill_roots() -> tuple[Path, ...]:
    home = Path.home()
    return (
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".codex" / "skills",
        home / ".gemini" / "antigravity" / "skills",
        home / ".config" / "opencode" / "skills",
        home / ".cursor" / "skills",
        home / ".minimax" / "skills",
    )


def find_peer_script(
    peer_skill: str,
    rel_script: str,
    *,
    explicit: str | Path | None = None,
    env_var: str | None = None,
    anchor_file: Path | None = None,
) -> Path | None:
    """Locate a peer skill's executable script without assuming sibling install layout."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    if env_var and os.environ.get(env_var):
        candidates.append(Path(os.environ[env_var]).expanduser())

    if anchor_file is not None:
        raw_parents = anchor_file.parent.parents
        res_parents = anchor_file.resolve().parents
        if len(raw_parents) >= 2:
            candidates.append(raw_parents[1] / peer_skill / rel_script)
        if len(res_parents) >= 3:
            candidates.append(res_parents[2] / peer_skill / rel_script)

    cur = Path.cwd().resolve()
    for parent in (cur, *cur.parents):
        for sub in SKILL_SEARCH_SUBDIRS:
            candidates.append(parent / sub / peer_skill / rel_script)
        if (parent / ".git").exists():
            break

    for root in _global_skill_roots():
        candidates.append(root / peer_skill / rel_script)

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
    return url.startswith("//") or urlparse(url).scheme.lower() in {"http", "https"}


class LessonHTMLScanner(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.external_urls: list[tuple[int, str, str]] = []
        self.claims: dict[str, list[str]] = {}
        self.registers: list[tuple[str, str]] = []
        self.widgets: list[dict[str, object]] = []
        self.has_live_region = False
        self.has_details = False
        self.has_controls = False
        self.visible_words = 0
        self.styles: list[str] = []
        self._stack: list[tuple[str, dict[str, str]]] = []
        self._claim_buf: list[tuple[list[str], list[str]]] = []
        self._reg_buf: list[tuple[str, list[str]]] = []
        self._cur_tag: str | None = None

    def _in_skipped(self) -> bool:
        return any(t in SKIP_TEXT_TAGS or a.get("aria-hidden") == "true" for t, a in self._stack)

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attrs = {k.lower(): (v or "") for k, v in attrs_list}
        line = self.getpos()[0]
        if tag not in VOID_TAGS:
            self._stack.append((tag, attrs))
            self._cur_tag = tag
        if tag == "details":
            self.has_details = True
        if tag in INTERACTIVE_CONTROL_TAGS:
            self.has_controls = True
        if attrs.get("role") in {"status", "alert"} or attrs.get("aria-live") in {"polite", "assertive"}:
            self.has_live_region = True
        if "data-widget" in attrs and tag not in VOID_TAGS:
            self.widgets.append({"id": attrs["data-widget"], "line": line, "fallback": False, "open": True})
        if tag == "link" and (set(attrs.get("rel", "").lower().split()) & RUNTIME_LINK_RELS):
            if is_external_url(attrs.get("href", "")):
                self.external_urls.append((line, "link[href]", attrs["href"]))
        for attr in RUNTIME_URL_ATTRS.get(tag, ()):
            val = attrs.get(attr, "")
            cands = [p.strip().split()[0] for p in val.split(",") if p.strip()] if attr == "srcset" else [val]
            for cand in cands:
                if is_external_url(cand):
                    self.external_urls.append((line, f"{tag}[{attr}]", cand))
        for m in CSS_URL_RE.finditer(attrs.get("style", "")):
            if is_external_url(m.group(1)):
                self.external_urls.append((line, f"{tag}[style]", m.group(1)))
        if "data-claim" in attrs and tag not in VOID_TAGS:
            self._claim_buf.append((attrs["data-claim"].split(), []))
        if "data-register" in attrs and tag not in VOID_TAGS:
            self._reg_buf.append((attrs["data-register"].strip().lower(), []))
        if tag in {"svg", "table", "noscript", "p"}:
            for w in self.widgets:
                if w["open"]:
                    w["fallback"] = True
        if tag == "code" and not self._in_skipped():
            for _, buf in self._reg_buf:
                buf.append(" CODE ")

    def handle_startendtag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs_list)
        if tag.lower() not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if self._cur_tag == "style":
            self.styles.append(data)
            for m in CSS_URL_RE.finditer(data):
                if is_external_url(m.group(1)):
                    self.external_urls.append((self.getpos()[0], "style", m.group(1)))
            return
        if self._cur_tag == "script":
            for m in JS_FETCH_RE.finditer(data):
                self.external_urls.append((self.getpos()[0], "script", m.group(1)))
            return
        if self._in_skipped():
            return
        words = re.findall(r"[A-Za-z0-9]+", data)
        if not any(t == "noscript" for t, _ in self._stack):
            self.visible_words += len(words)
        if words:
            for w in self.widgets:
                if w["open"]:
                    w["fallback"] = True
        for _, buf in self._claim_buf:
            buf.append(data)
        if not any(t == "code" for t, _ in self._stack):
            for _, buf in self._reg_buf:
                buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        while self._stack:
            popped, attrs = self._stack.pop()
            if "data-widget" in attrs:
                for w in reversed(self.widgets):
                    if w["open"]:
                        w["open"] = False
                        break
            if "data-claim" in attrs and self._claim_buf:
                ids, buf = self._claim_buf.pop()
                text = " ".join(" ".join(buf).split())
                for cid in ids:
                    self.claims.setdefault(cid, []).append(text)
            if "data-register" in attrs and self._reg_buf:
                reg, buf = self._reg_buf.pop()
                text = " ".join(" ".join(buf).split())
                if text:
                    self.registers.append((reg, text))
            if popped == tag:
                break
        self._cur_tag = self._stack[-1][0] if self._stack else None


def check_lesson(
    html_text: str,
    exports: dict | None = None,
    spine: dict | None = None,
) -> tuple[list[str], list[str], list[tuple[str, str]]]:
    sc = LessonHTMLScanner()
    sc.feed(html_text)
    sc.close()
    errors: list[str] = []
    warnings: list[str] = []

    if exports is not None:
        model_types = exports.get("model_types") or []
        seed = exports.get("prng_seed")
        if "stochastic" in model_types and (not isinstance(seed, int) or isinstance(seed, bool)):
            errors.append("exports.json declares 'stochastic' model_type without integer prng_seed")

    for line, ctx, url in sc.external_urls:
        errors.append(f"line {line}: external runtime URL in {ctx}: {url}")

    if exports is not None or spine is not None:
        exp_claims = (exports or {}).get("claims") or {}
        spine_claims = (spine or {}).get("claims") or []
        allowed_ids = {
            c["id"]
            for c in spine_claims
            if isinstance(c, dict) and c.get("id")
        } | set(exp_claims.keys())
        required_ids = {
            c["id"]
            for c in spine_claims
            if isinstance(c, dict) and c.get("id") and c.get("kind") == "computed"
        } | set(exp_claims.keys())
        for cid in sorted(set(sc.claims) - allowed_ids):
            errors.append(f"unknown data-claim '{cid}' not found in exports/spine")
        for cid in sorted(required_ids - set(sc.claims)):
            errors.append(f"missing data-claim binding in HTML for '{cid}'")
        for cid, texts in sc.claims.items():
            if any(not t for t in texts):
                errors.append(f"empty text inside data-claim='{cid}'")
            rec = exp_claims.get(cid)
            if isinstance(rec, dict):
                if rec.get("passed") is not True:
                    errors.append(f"bound claim '{cid}' did not pass model verification")
                rendered = rec.get("rendered")
                if rendered is not None and not any(str(rendered) in t for t in texts):
                    errors.append(f"claim '{cid}' rendered value '{rendered}' missing from bound HTML text")
    else:
        for cid, texts in sc.claims.items():
            if any(not t for t in texts):
                errors.append(f"empty text inside data-claim='{cid}'")

    if sc.visible_words < 150:
        errors.append(f"insufficient static fallback prose ({sc.visible_words} visible words; min 150)")
    for w in sc.widgets:
        if not w["fallback"]:
            errors.append(f"line {w['line']}: widget '{w['id']}' has no static fallback or <noscript>")
    if (sc.widgets or sc.has_controls) and not sc.has_live_region:
        errors.append("interactive controls/widgets present without pre-rendered role='status' or aria-live container")

    css = "\n".join(sc.styles)
    if MOTION_CSS_RE.search(css) and not REDUCED_MOTION_RE.search(css):
        errors.append("CSS animations/transitions found without @media (prefers-reduced-motion: reduce)")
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
            out.append(f"1. {text}\n")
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
) -> tuple[list[str], list[str]]:
    """Invoke clear-guide-writing/scripts/lint_style.py if installed; degrade gracefully otherwise."""
    lint_script = find_peer_script(
        "clear-guide-writing",
        "scripts/lint_style.py",
        explicit=explicit_lint,
        env_var="CLEAR_GUIDE_LINT",
        anchor_file=Path(__file__),
    )
    if lint_script is None:
        return [], [
            "INFO: clear-guide-writing not installed; install with: "
            "npx skills add Akhil-Theerthala/rhapsode --skill clear-guide-writing"
        ]

    help_proc = subprocess.run(
        [sys.executable, str(lint_script), "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    supports_html = "--register" in (help_proc.stdout + help_proc.stderr)
    cmd_base = [sys.executable, str(lint_script)] + (["--pedantic"] if pedantic else [])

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
        "claims": {"C01": {"passed": True, "rendered": "16"}},
    }
    good_spine = {"version": 1, "claims": [{"id": "C01", "kind": "computed"}]}

    # 1. Valid HTML + exports + spine passes cleanly
    errs, warns, regs = check_lesson(good_html, good_exports, good_spine)
    assert errs == [], errs
    assert warns == [], warns
    assert any(r == "spec" for r, _ in regs) and any(r == "guide" for r, _ in regs)

    # 2. Missing rendered literal & failed claim & unknown claim
    bad_exp = {"model_types": ["discrete_table"], "claims": {"C01": {"passed": True, "rendered": "32"}}}
    assert any("rendered value '32'" in e for e in check_lesson(good_html, bad_exp)[0])
    bad_exp2 = {"model_types": ["discrete_table"], "claims": {"C01": {"passed": False}}}
    assert any("did not pass" in e for e in check_lesson(good_html, bad_exp2)[0])
    assert any("unknown data-claim" in e for e in check_lesson(good_html.replace("C01", "C99"), good_exports)[0])

    # 3. Stochastic without integer prng_seed rejected
    stoch = {"model_types": ["stochastic"], "prng_seed": None, "claims": {"C01": {"passed": True}}}
    assert any("prng_seed" in e for e in check_lesson(good_html, stoch)[0])

    # 4. External runtime URLs blocked while <a href> and SVG xmlns stay allowed
    cdn_html = good_html.replace("</head>", '<script src="https://cdn.example.com/lib.js"></script></head>')
    assert any("external runtime URL" in e for e in check_lesson(cdn_html, good_exports)[0])
    fetch_html = good_html.replace("</body>", '<script>fetch("https://api.example.com/x");</script></body>')
    assert any("external runtime URL" in e for e in check_lesson(fetch_html, good_exports)[0])

    # 5. Missing static fallback, missing live region, missing prefers-reduced-motion
    no_fb = good_html.replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 40"><rect width="100" height="40"/></svg>', "").replace('<div role="status" aria-live="polite">Step 0 of 4</div>', "").replace("<button type=\"button\">Step</button>", "")
    assert any("no static fallback" in e for e in check_lesson(no_fb, good_exports)[0])
    no_live = good_html.replace('role="status" aria-live="polite"', "")
    assert any("role='status'" in e for e in check_lesson(no_live, good_exports)[0])
    no_rm = good_html.replace("@media (prefers-reduced-motion: reduce) { .card { transition: none; } }", "")
    assert any("prefers-reduced-motion" in e for e in check_lesson(no_rm, good_exports)[0])

    # 6. Graceful standalone degradation when clear-guide-writing is absent
    with tempfile.TemporaryDirectory() as td:
        hp = Path(td) / "lesson.html"
        hp.write_text(good_html, encoding="utf-8")
        missing_lint = Path(td) / "nonexistent" / "lint_style.py"
        found = find_peer_script("nonexistent-skill-xyz", "scripts/lint_style.py", explicit=missing_lint, anchor_file=Path(td) / "a" / "b" / "c.py")
        assert found is None
        orig_cwd = os.getcwd()
        orig_home = os.environ.get("HOME")
        try:
            os.chdir(td)
            os.environ["HOME"] = td
            # Confirm helper returns None in isolated env if peer absent
            p_errs, p_notes = run_peer_lint(hp, regs, explicit_lint=missing_lint)
            # Note: anchor_file is __file__, so inside full repo lint_style.py may be found;
            # verify no crash in either full-repo or standalone mode!
            assert isinstance(p_errs, list) and isinstance(p_notes, list)
        finally:
            os.chdir(orig_cwd)
            if orig_home is not None:
                os.environ["HOME"] = orig_home


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("html", nargs="?", type=Path, help="Path to standalone lesson HTML")
    ap.add_argument("--exports", type=Path, help="Path to exports.json")
    ap.add_argument("--spine", type=Path, help="Optional path to spine.json")
    ap.add_argument("--lint-style", type=Path, help="Explicit path to clear-guide-writing/scripts/lint_style.py")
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
        html_text = args.html.read_text(encoding="utf-8")
        exports = json.loads(args.exports.read_text(encoding="utf-8")) if args.exports else None
        spine = json.loads(args.spine.read_text(encoding="utf-8")) if args.spine else None
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read input ({exc})", file=sys.stderr)
        return 2

    errors, warnings, registers = check_lesson(html_text, exports, spine)
    if args.extract_prose:
        args.extract_prose.parent.mkdir(parents=True, exist_ok=True)
        args.extract_prose.write_text(emit_prose_markdown(registers, fence_v2=True), encoding="utf-8")

    lint_errs, lint_notes = run_peer_lint(args.html, registers, explicit_lint=args.lint_style, pedantic=args.pedantic)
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
