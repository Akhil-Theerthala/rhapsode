#!/usr/bin/env python3
"""Fast stdlib-only CI parity and standalone portability suite for the skill repository.

Usage:
  python3 scripts/check_suite.py
  python3 scripts/check_suite.py --strict-warnings
  python3 scripts/check_suite.py --only frontmatter,links,packaging,parity,golden,standalone

Runs six deterministic suites without external dependencies:
  1. frontmatter : Agent Skills open spec compliance, allowed fields, and line/char budgets
  2. links       : Containment inside each skill root, zero ../ escapes, zero cross-skill imports
  3. packaging   : Parity across skills/, install.sh (install_core), and scripts/package_skill.py
  4. parity      : Schema/enum/slop parity across validate_spine.py, check_plan.py, lint_style.py
  5. golden      : Cross-skill spine.example.json -> plan.example.json / HTML / lint integration
  6. standalone  : Copies each skill alone into an isolated /tmp dir (empty HOME) and runs --self-test
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import pkgutil
import json
import os
import re
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import time
from pathlib import Path
from typing import Any
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / "skills"

ALLOWED_FRONTMATTER_FIELDS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME_CHARS = 64
SPEC_MAX_DESC_CHARS = 1024
SUITE_MAX_DESC_CHARS = 280
MAX_COMPAT_CHARS = 500
MAX_SKILL_MD_LINES = 200
MAX_REFERENCE_LINES = 250
WRITING_SKILLS = ("lexis", "akroasis")
MAX_WRITING_SKILL_BYTES = 4 * 1024
MAX_AGGREGATE_DESC_CHARS = 1550

EXPECTED_SELF_TEST_SCRIPTS = {
    ("episteme", "validate_spine.py"),
    ("rhapsode", "check_lesson.py"),
    ("mimesis", "check_plan.py"),
    ("mimesis", "narrate.py"),
    ("mimesis", "qa_video.py"),
    ("epos", "check_series.py"),
    ("lexis", "lint_style.py"),
}

FORBIDDEN_CROSS_MODULES = {
    "core",
    "episteme",
    "rhapsode",
    "parable",
    "mimesis",
    "epos",
    "lexis",
    "akroasis",
    "clear_guide_writing",
    "lint_style",
    "validate_spine",
    "check_lesson",
    "check_plan",
    "check_series",
    "narrate",
}

ZERO_FP_TECHNICAL_SENTENCES = (
    "CPU utilization stays below seventy percent.",
    "The loss landscape has one global basin.",
    "Prefix private helpers with a leading underscore.",
    "This sample acts as a high-leverage point.",
    "Compute the pivotal quantity before testing.",
)

HARD_TIER1_SLOP_SENTENCES = (
    "We delve into this algorithm next.",
    "It is important to note that the window shrinks.",
    "This proof stands as a testament to rigor.",
    "At the end of the day, the bound holds.",
    "We embark on a journey through the proof.",
)

ADVISORY_TIER1_WORD_SENTENCES = (
    ("This result is a rich tapestry of ideas.", "tapestry"),
    ("We utilize this bound to finish.", "utilize"),
    ("The proof boasts a clean structure.", "boast"),
    ("The vibrant proof is clear.", "vibrant"),
    ("The final testament is clear.", "testament"),
)

SPOKEN_TRANSITION_SENTENCES = (
    "Furthermore, the window shrinks.",
    "Moreover, the bound holds.",
    "Additionally, the scan stops.",
    "In conclusion, the window shrinks by half.",
    "To summarize, one card remains.",
)

MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", re.S)


class SuiteResult:
    def __init__(self, name: str) -> None:
        self.name = name
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.notes: list[str] = []
        self.elapsed_ms: int = 0

    def fail(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def note(self, msg: str) -> None:
        self.notes.append(msg)

    @property
    def ok(self) -> bool:
        return not self.errors


def _stdlib_modules() -> set[str]:
    if hasattr(sys, "stdlib_module_names"):
        return set(sys.stdlib_module_names)  # type: ignore[attr-defined]
    # Python 3.9 also ships native modules such as math in lib-dynload.
    stdlib_dir = sysconfig.get_path("stdlib")
    roots = [stdlib_dir, str(Path(stdlib_dir) / "lib-dynload")]
    return set(sys.builtin_module_names) | {mod.name for mod in pkgutil.iter_modules(roots)}


def _skill_dirs() -> list[Path]:
    if not SKILLS_ROOT.is_dir():
        return []
    return sorted(
        p for p in SKILLS_ROOT.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name != "__pycache__"
    )


def _unquote(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
        return val[1:-1]
    return val


def parse_frontmatter(text: str) -> tuple[dict[str, Any] | None, str, str | None]:
    """Minimal stdlib YAML frontmatter parser supporting scalars, folded/literal blocks, and 1-level maps."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, text, "missing or malformed YAML frontmatter block (--- ... ---)"

    raw_fm, body = match.group(1), match.group(2)
    lines = raw_fm.splitlines()
    data: dict[str, Any] = {}
    idx = 0
    while idx < len(lines):
        raw = lines[idx]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        if raw[0].isspace():
            return None, body, f"unexpected indentation in frontmatter line {idx + 1}: {raw!r}"
        key, sep, rest = raw.partition(":")
        if not sep:
            return None, body, f"invalid frontmatter line {idx + 1}: {raw!r}"
        key = key.strip()
        val_str = rest.strip()
        idx += 1

        if val_str in (">", ">-", "|", "|-"):
            block_lines: list[str] = []
            while idx < len(lines):
                nxt = lines[idx]
                if nxt.strip() == "":
                    block_lines.append("")
                    idx += 1
                elif nxt[0].isspace():
                    block_lines.append(nxt.strip())
                    idx += 1
                else:
                    break
            if val_str.startswith(">"):
                joined = " ".join(part for part in block_lines if part)
            else:
                joined = "\n".join(block_lines).strip()
            data[key] = joined
        elif val_str == "":
            # Nested 1-level map (e.g., metadata:) or multiline folded plain value
            nested: dict[str, str] = {}
            plain_parts: list[str] = []
            while idx < len(lines):
                nxt = lines[idx]
                if not nxt.strip():
                    idx += 1
                    continue
                if nxt[0].isspace():
                    sub = nxt.strip()
                    if ":" in sub and not plain_parts:
                        sk, _, sv = sub.partition(":")
                        nested[sk.strip()] = _unquote(sv)
                    else:
                        plain_parts.append(sub)
                    idx += 1
                else:
                    break
            data[key] = nested if nested else " ".join(plain_parts)
        else:
            # Handle simple plain multiline continuations if indented on next lines
            parts = [_unquote(val_str)]
            while idx < len(lines) and lines[idx].startswith((" ", "\t")):
                parts.append(lines[idx].strip())
                idx += 1
            data[key] = " ".join(parts)

    return data, body, None


def _load_module(path: Path, mod_name: str) -> Any:
    spec = importlib.util.spec_from_file_location(mod_name, str(path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot create import spec for {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)
    return module


def _run_py(script: Path, args: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


# ---------------------------------------------------------------------------
# Suite 1: Agent Skills Open Spec & Budgets
# ---------------------------------------------------------------------------
def suite_frontmatter() -> SuiteResult:
    res = SuiteResult("frontmatter")
    skills = _skill_dirs()
    if not skills:
        res.fail("No skill directories found under skills/")
        return res

    total_desc_chars = 0
    skill_md_sizes: dict[str, int] = {}
    for skill_dir in skills:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            res.fail(f"{skill_dir.name}: missing SKILL.md")
            continue

        skill_md_sizes[skill_dir.name] = skill_md.stat().st_size
        text = skill_md.read_text(encoding="utf-8")
        line_count = len(text.splitlines())
        if line_count > MAX_SKILL_MD_LINES:
            res.fail(f"{skill_dir.name}/SKILL.md: {line_count} lines exceeds cap ({MAX_SKILL_MD_LINES})")

        fm, _, parse_err = parse_frontmatter(text)
        if parse_err or fm is None:
            res.fail(f"{skill_dir.name}/SKILL.md: {parse_err}")
            continue

        unknown_keys = sorted(set(fm.keys()) - ALLOWED_FRONTMATTER_FIELDS)
        if unknown_keys:
            res.fail(f"{skill_dir.name}/SKILL.md: disallowed frontmatter keys {unknown_keys}")

        name = fm.get("name")
        if not isinstance(name, str) or not name:
            res.fail(f"{skill_dir.name}/SKILL.md: missing required 'name' field")
        else:
            if len(name) > MAX_NAME_CHARS or not NAME_RE.fullmatch(name):
                res.fail(
                    f"{skill_dir.name}/SKILL.md: invalid name {name!r} "
                    f"(must match ^[a-z0-9]+(?:-[a-z0-9]+)*$, <= {MAX_NAME_CHARS} chars)"
                )
            if name != skill_dir.name:
                res.fail(f"{skill_dir.name}/SKILL.md: name {name!r} does not match directory name {skill_dir.name!r}")

        desc = fm.get("description")
        if not isinstance(desc, str) or not desc.strip():
            res.fail(f"{skill_dir.name}/SKILL.md: missing or empty 'description' field")
        else:
            dlen = len(desc.strip())
            total_desc_chars += dlen
            if dlen > SPEC_MAX_DESC_CHARS:
                res.fail(f"{skill_dir.name}/SKILL.md: description {dlen} chars exceeds spec max ({SPEC_MAX_DESC_CHARS})")
            elif dlen > SUITE_MAX_DESC_CHARS:
                res.fail(f"{skill_dir.name}/SKILL.md: description {dlen} chars exceeds suite budget ({SUITE_MAX_DESC_CHARS})")

        compat = fm.get("compatibility")
        if isinstance(compat, str) and len(compat) > MAX_COMPAT_CHARS:
            res.fail(f"{skill_dir.name}/SKILL.md: compatibility {len(compat)} chars exceeds max ({MAX_COMPAT_CHARS})")

        refs_dir = skill_dir / "references"
        if refs_dir.is_dir():
            for ref in sorted(refs_dir.glob("*.md")):
                ref_lines = len(ref.read_text(encoding="utf-8").splitlines())
                if ref_lines > MAX_REFERENCE_LINES:
                    res.fail(f"{skill_dir.name}/references/{ref.name}: {ref_lines} lines exceeds cap ({MAX_REFERENCE_LINES})")

    for required_skill in WRITING_SKILLS:
        size_bytes = skill_md_sizes.get(required_skill)
        if size_bytes is None:
            res.fail(f"missing required writing skill: skills/{required_skill}/SKILL.md")
        elif size_bytes > MAX_WRITING_SKILL_BYTES:
            res.fail(
                f"{required_skill}/SKILL.md: {size_bytes} bytes exceeds "
                f"{MAX_WRITING_SKILL_BYTES}-byte budget"
            )

    if total_desc_chars >= MAX_AGGREGATE_DESC_CHARS:
        res.fail(
            f"aggregate skill descriptions {total_desc_chars} chars must be "
            f"< {MAX_AGGREGATE_DESC_CHARS} across {len(skills)} skills"
        )

    sizes_note = ", ".join(
        f"{name}={skill_md_sizes[name]}B" if name in skill_md_sizes else f"{name}=missing"
        for name in WRITING_SKILLS
    )
    res.note(
        f"checked {len(skills)} skills; context load: aggregate descriptions = "
        f"{total_desc_chars} chars (<{MAX_AGGREGATE_DESC_CHARS} for 7); "
        f"SKILL.md bytes: {sizes_note}"
    )
    return res


# ---------------------------------------------------------------------------
# Suite 2: Containment, Link Integrity & Zero Cross-Import
# ---------------------------------------------------------------------------
def _iter_markdown_links(text: str) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    for line_no, raw in enumerate(text.splitlines(), 1):
        stripped = raw.lstrip()
        if stripped.startswith(("```", "~~~")):
            ch = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_char = ch
            elif stripped.startswith(fence_char):
                in_fence = False
                fence_char = ""
            continue
        if in_fence:
            continue
        cleaned = INLINE_CODE_RE.sub("", raw)
        for match in MD_LINK_RE.finditer(cleaned):
            raw_target = match.group(1).strip()
            if raw_target.startswith("<") and raw_target.endswith(">"):
                raw_target = raw_target[1:-1].strip()
            target = raw_target.split()[0] if raw_target else ""
            if target:
                found.append((line_no, target))
    return found


def suite_links() -> SuiteResult:
    res = SuiteResult("links")
    stdlib = _stdlib_modules()
    checked_md = 0
    checked_py = 0

    for skill_dir in _skill_dirs():
        skill_root = skill_dir.resolve()

        # Check symlinks & harness-locked variables across all files
        for path in sorted(skill_dir.rglob("*")):
            if "__pycache__" in path.parts:
                continue
            if path.is_symlink():
                try:
                    resolved = path.resolve(strict=True)
                except OSError:
                    res.fail(f"{path.relative_to(REPO_ROOT)}: broken symlink")
                    continue
                if not resolved.is_relative_to(skill_root):
                    res.fail(f"{path.relative_to(REPO_ROOT)}: symlink escapes skill root -> {resolved}")

            if path.is_file() and path.suffix in (".md", ".py", ".sh"):
                content = path.read_text(encoding="utf-8", errors="replace")
                if "${CLAUDE_SKILL_DIR}" in content or "$CLAUDE_SKILL_DIR" in content:
                    res.fail(
                        f"{path.relative_to(REPO_ROOT)}: uses Claude-Code-only CLAUDE_SKILL_DIR "
                        "(use harness-agnostic discovery)"
                    )

        # Check markdown relative links
        for md in sorted(skill_dir.rglob("*.md")):
            checked_md += 1
            text = md.read_text(encoding="utf-8")
            for line_no, target in _iter_markdown_links(text):
                if target.startswith(("http://", "https://", "mailto:", "#", "{{", "<")):
                    continue
                rel_part = target.split("#", 1)[0].strip()
                if not rel_part:
                    continue
                if Path(rel_part).is_absolute():
                    res.fail(f"{md.relative_to(REPO_ROOT)}:{line_no}: absolute link {target!r} is not portable")
                    continue

                resolved = (md.parent / rel_part).resolve()
                if not resolved.is_relative_to(skill_root):
                    res.fail(f"{md.relative_to(REPO_ROOT)}:{line_no}: link {target!r} escapes skill root")
                elif not resolved.exists():
                    res.fail(f"{md.relative_to(REPO_ROOT)}:{line_no}: broken link {target!r}")

        # AST zero-cross-import & stdlib-only check on bundled Python scripts
        scripts_dir = skill_dir / "scripts"
        if scripts_dir.is_dir():
            local_py_stems = {p.stem for p in scripts_dir.glob("*.py")}
            for py_file in sorted(scripts_dir.glob("*.py")):
                checked_py += 1
                src = py_file.read_text(encoding="utf-8")
                try:
                    tree = ast.parse(src, filename=str(py_file))
                except SyntaxError as exc:
                    res.fail(f"{py_file.relative_to(REPO_ROOT)}: syntax error: {exc}")
                    continue

                rel_py = py_file.relative_to(REPO_ROOT)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            top = alias.name.split(".")[0]
                            if top in local_py_stems:
                                continue
                            if top in FORBIDDEN_CROSS_MODULES:
                                res.fail(f"{rel_py}:{node.lineno}: forbidden cross-skill import {alias.name!r}")
                            elif top not in stdlib:
                                res.fail(f"{rel_py}:{node.lineno}: non-stdlib import {alias.name!r}")
                    elif isinstance(node, ast.ImportFrom):
                        if node.level and node.level > 0:
                            res.fail(f"{rel_py}:{node.lineno}: relative import forbidden in standalone skill script")
                        elif node.module:
                            top = node.module.split(".")[0]
                            if top in local_py_stems:
                                continue
                            if top in FORBIDDEN_CROSS_MODULES:
                                res.fail(f"{rel_py}:{node.lineno}: forbidden cross-skill import from {node.module!r}")
                            elif top not in stdlib:
                                res.fail(f"{rel_py}:{node.lineno}: non-stdlib import from {node.module!r}")
                    elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                        if node.func.attr in ("append", "insert", "extend"):
                            val = node.func.value
                            if (
                                isinstance(val, ast.Attribute)
                                and val.attr == "path"
                                and isinstance(val.value, ast.Name)
                                and val.value.id == "sys"
                            ):
                                res.fail(f"{rel_py}:{node.lineno}: sys.path mutation forbidden in standalone skill script")

    res.note(f"checked {checked_md} markdown files and {checked_py} python scripts")
    return res


# ---------------------------------------------------------------------------
# Suite 3: Packaging & Installer Parity
# ---------------------------------------------------------------------------
def _extract_package_skills(pkg_path: Path) -> list[str]:
    tree = ast.parse(pkg_path.read_text(encoding="utf-8"), filename=str(pkg_path))
    # 1. Explicit SKILLS = (...) / [...]
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "SKILLS":
                    if isinstance(node.value, (ast.Tuple, ast.List)):
                        vals = [
                            elt.value for elt in node.value.elts
                            if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
                        ]
                        if vals:
                            return vals
    # 2. Inline literal tuple/list in `for name in (...)`
    for node in ast.walk(tree):
        if isinstance(node, ast.For) and isinstance(node.iter, (ast.Tuple, ast.List)):
            vals = [
                elt.value for elt in node.iter.elts
                if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
            ]
            if "rhapsode" in vals:
                return vals
    return []


def _extract_install_core_skills(install_sh: Path) -> list[str]:
    text = install_sh.read_text(encoding="utf-8")
    fn_match = re.search(r"install_core\s*\(\)\s*\{(.*?)\n\}", text, re.S)
    if not fn_match:
        return []
    body = fn_match.group(1)
    loop_match = re.search(r"for\s+\w+\s+in\s+([^;\n]+);", body)
    if not loop_match:
        return []
    return [tok.strip().strip("\"'") for tok in loop_match.group(1).split() if tok.strip()]


def suite_packaging() -> SuiteResult:
    res = SuiteResult("packaging")
    actual = sorted(p.name for p in _skill_dirs())
    pkg_script = REPO_ROOT / "scripts" / "package_skill.py"
    install_sh = REPO_ROOT / "install.sh"

    if not pkg_script.is_file():
        res.fail("missing scripts/package_skill.py")
    else:
        pkg_skills = sorted(_extract_package_skills(pkg_script))
        if pkg_skills != actual:
            res.fail(f"scripts/package_skill.py skills {pkg_skills} != skills/ dirs {actual}")

    if not install_sh.is_file():
        res.fail("missing install.sh")
    else:
        core_skills = sorted(_extract_install_core_skills(install_sh))
        if core_skills != actual:
            res.fail(f"install.sh install_core() skills {core_skills} != skills/ dirs {actual}")
        # Check bash syntax cleanly
        bash_check = subprocess.run(["bash", "-n", str(install_sh)], capture_output=True, text=True)
        if bash_check.returncode != 0:
            res.fail(f"install.sh syntax error: {bash_check.stderr.strip()}")

    # Verify no stray .env or secrets inside skills/
    for skill_dir in _skill_dirs():
        for path in skill_dir.rglob("*"):
            if path.is_file() and (path.name == ".env" or path.name.startswith(".env.")):
                res.fail(f"{path.relative_to(REPO_ROOT)}: secret .env file inside skill tree")

    res.note(f"verified parity across {len(actual)} skills: {', '.join(actual)}")
    return res


# ---------------------------------------------------------------------------
# Suite 4: Cross-Skill Schema & Enum Parity
# ---------------------------------------------------------------------------
def suite_parity() -> SuiteResult:
    res = SuiteResult("parity")
    paths = {
        "validate_spine": SKILLS_ROOT / "episteme" / "scripts" / "validate_spine.py",
        "check_lesson": SKILLS_ROOT / "rhapsode" / "scripts" / "check_lesson.py",
        "check_plan": SKILLS_ROOT / "mimesis" / "scripts" / "check_plan.py",
        "check_series": SKILLS_ROOT / "epos" / "scripts" / "check_series.py",
        "lint_style": SKILLS_ROOT / "lexis" / "scripts" / "lint_style.py",
    }
    for label, path in paths.items():
        if not path.is_file():
            res.fail(f"missing required script: {path.relative_to(REPO_ROOT)}")
    if not res.ok:
        return res

    mods: dict[str, Any] = {}
    for label, path in paths.items():
        try:
            mods[label] = _load_module(path, f"_suite_mod_{label}")
        except Exception as exc:
            res.fail(f"failed to import {path.relative_to(REPO_ROOT)}: {exc}")
    if not res.ok:
        return res

    vs = mods["validate_spine"]
    cp = mods["check_plan"]
    ls = mods["lint_style"]

    # 1. Spine version parity
    spine_ver = getattr(vs, "SPINE_VERSION", None)
    if spine_ver != 1:
        res.fail(f"validate_spine.SPINE_VERSION is {spine_ver!r}, expected 1")
    cp_spine_ver = getattr(cp, "SPINE_VERSION", None)
    if cp_spine_ver is not None and cp_spine_ver != spine_ver:
        res.fail(f"check_plan.SPINE_VERSION ({cp_spine_ver!r}) != validate_spine.SPINE_VERSION ({spine_ver!r})")

    # 2. Effort and entry_profile enum parity (efforts include ultra; profiles are standardized)
    cp_efforts = getattr(cp, "EFFORTS", None)
    expected_efforts = {"low", "medium", "high", "ultra"}
    if set(cp_efforts or ()) != expected_efforts:
        res.fail(f"check_plan.EFFORTS is {cp_efforts!r}, expected {sorted(expected_efforts)}")
    expected_profiles = {"novice", "practitioner", "advanced"}
    for label, mod in (("validate_spine", vs), ("check_plan", cp), ("check_series", mods["check_series"])):
        if mod.EFFORTS != expected_efforts or mod.DEPTHS != {"low", "medium", "high"}:
            res.fail(f"{label}: depth or effort values differ")
        profiles = getattr(mod, "ENTRY_PROFILES", None)
        aliases = getattr(mod, "ENTRY_PROFILE_ALIASES", None)
        if set(profiles or ()) != expected_profiles:
            res.fail(f"{label}.ENTRY_PROFILES is {profiles!r}, expected {sorted(expected_profiles)}")
        if not isinstance(aliases, dict) or aliases.get("course_baseline") != "practitioner":
            res.fail(f"{label}.ENTRY_PROFILE_ALIASES must map course_baseline to practitioner")

    # 3. Clean Frame strict chrome mode (zero 'minimal' sediment)
    cp_chrome = getattr(cp, "CHROME_MODES", None)
    if set(cp_chrome or ()) != {"none"}:
        res.fail(f"check_plan.CHROME_MODES is {cp_chrome!r}, expected {{'none'}}")

    # 4. Tier-1 slop/spoken parity, advisory isolated words, and zero-FP technical terms
    for const_name in ("TIER1_SLOP_PATTERNS", "TIER1_SPOKEN_PATTERNS"):
        ls_val = getattr(ls, const_name, None)
        cp_val = getattr(cp, const_name, None)
        if not isinstance(ls_val, tuple) or not ls_val:
            res.fail(f"lint_style.py missing exported non-empty tuple {const_name}")
        if not isinstance(cp_val, tuple) or not cp_val:
            res.fail(f"check_plan.py missing exported non-empty tuple {const_name}")
        elif isinstance(ls_val, tuple) and ls_val != cp_val:
            res.fail(
                f"{const_name} parity mismatch:\n"
                f"  lint_style={ls_val!r}\n"
                f"  check_plan={cp_val!r}"
            )
    if not hasattr(ls, "lint_text"):
        res.fail("lint_style.py missing exported function lint_text(text, register)")
    if not hasattr(cp, "spoken_prose_errors"):
        res.fail("check_plan.py missing spoken_prose_errors()")

    if hasattr(ls, "lint_text") and hasattr(cp, "spoken_prose_errors"):
        for sent in ZERO_FP_TECHNICAL_SENTENCES:
            for reg in ("spec", "guide", "spoken"):
                errs, _ = ls.lint_text(sent, reg)
                if errs:
                    res.fail(f"lint_style.lint_text({reg!r}) false-positive hard error on {sent!r}: {errs}")
            cp_errs, _ = cp.spoken_prose_errors(sent, "parity", is_tts=False)
            if cp_errs:
                res.fail(f"check_plan.spoken_prose_errors false-positive hard error on {sent!r}: {cp_errs}")

        for sent in HARD_TIER1_SLOP_SENTENCES:
            for reg in ("spec", "guide", "step", "spoken"):
                ls_errs, _ = ls.lint_text(sent, reg)
                if not ls_errs:
                    res.fail(f"lint_style.lint_text({reg!r}) missed hard multiword Tier-1 slop: {sent!r}")
            cp_errs, _ = cp.spoken_prose_errors(sent, "parity", is_tts=False)
            if not cp_errs:
                res.fail(f"check_plan.spoken_prose_errors missed hard multiword Tier-1 slop: {sent!r}")

        for sent, word in ADVISORY_TIER1_WORD_SENTENCES:
            for reg in ("spec", "guide", "spoken"):
                ls_errs, ls_advs = ls.lint_text(sent, reg)
                if ls_errs:
                    res.fail(
                        f"lint_style.lint_text({reg!r}) hard-failed isolated advisory word "
                        f"{word!r}: {sent!r}: {ls_errs}"
                    )
                elif not any(word in item.message.lower() for item in ls_advs):
                    res.fail(
                        f"lint_style.lint_text({reg!r}) missed advisory for isolated word "
                        f"{word!r}: {sent!r}"
                    )
            cp_errs, _ = cp.spoken_prose_errors(sent, "parity", is_tts=False)
            if cp_errs:
                res.fail(
                    f"check_plan.spoken_prose_errors hard-failed isolated advisory word "
                    f"{word!r}: {sent!r}: {cp_errs}"
                )

        for sent in SPOKEN_TRANSITION_SENTENCES:
            ls_spoken_errs, _ = ls.lint_text(sent, "spoken")
            ls_guide_errs, _ = ls.lint_text(sent, "guide")
            cp_errs, _ = cp.spoken_prose_errors(sent, "parity", is_tts=False)
            if not ls_spoken_errs:
                res.fail(f"lint_style.lint_text('spoken') missed spoken-only Tier-1 phrase: {sent!r}")
            if ls_guide_errs:
                res.fail(f"lint_style.lint_text('guide') hard-failed written transition: {sent!r}: {ls_guide_errs}")
            if not cp_errs:
                res.fail(f"check_plan.spoken_prose_errors missed spoken-only Tier-1 phrase: {sent!r}")

    res.note("verified SPINE_VERSION=1, EFFORTS(+ultra), CHROME_MODES={'none'}, exact Tier-1 hard/advisory parity")
    return res


# ---------------------------------------------------------------------------
# Suite 5: Golden Cross-Skill Spine Integration
# ---------------------------------------------------------------------------
def suite_golden() -> SuiteResult:
    res = SuiteResult("golden")
    validate_spine = SKILLS_ROOT / "episteme" / "scripts" / "validate_spine.py"
    check_lesson = SKILLS_ROOT / "rhapsode" / "scripts" / "check_lesson.py"
    check_plan = SKILLS_ROOT / "mimesis" / "scripts" / "check_plan.py"
    check_series = SKILLS_ROOT / "epos" / "scripts" / "check_series.py"
    lint_style = SKILLS_ROOT / "lexis" / "scripts" / "lint_style.py"
    spine_example = SKILLS_ROOT / "episteme" / "assets" / "spine.example.json"
    exports_example = SKILLS_ROOT / "episteme" / "assets" / "exports.example.json"
    plan_example = SKILLS_ROOT / "mimesis" / "assets" / "plan.example.json"
    script_example = SKILLS_ROOT / "mimesis" / "assets" / "script.example.md"
    series_example = SKILLS_ROOT / "epos" / "assets" / "series.example.json"

    for req in (
        validate_spine, check_lesson, check_plan, check_series, lint_style,
        spine_example, exports_example, plan_example, script_example, series_example,
    ):
        if not req.is_file():
            res.fail(f"missing golden dependency: {req.relative_to(REPO_ROOT)}")
    if not res.ok:
        return res

    # 1. Validate spine.example.json directly
    p_vs = _run_py(validate_spine, [str(spine_example)])
    if p_vs.returncode != 0:
        res.fail(f"validate_spine.py failed on spine.example.json:\n{p_vs.stdout}{p_vs.stderr}".strip())

    # 2. Cross-skill integration in isolated temp workspace
    with tempfile.TemporaryDirectory(prefix="check_suite_golden_") as tmp_str:
        tmp = Path(tmp_str)
        spine_dir = tmp / "spine"
        spine_dir.mkdir()

        spine_copy = spine_dir / spine_example.name
        exports_copy = spine_dir / exports_example.name
        shutil.copy2(spine_example, spine_copy)
        shutil.copy2(exports_example, exports_copy)

        spine_data = json.loads(spine_copy.read_text(encoding="utf-8"))
        # If spine references a differently named exportsPath (e.g. exports.json), mirror it too
        model_meta = spine_data.get("model") if isinstance(spine_data, dict) else None
        if isinstance(model_meta, dict) and isinstance(model_meta.get("exportsPath"), str):
            exp_target = (spine_dir / model_meta["exportsPath"]).resolve()
            if exp_target.is_relative_to(tmp.resolve()) and not exp_target.exists():
                exp_target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(exports_example, exp_target)

        # Link plan.example.json -> spine/spine.example.json with revision pin
        plan_data = json.loads(plan_example.read_text(encoding="utf-8"))
        plan_data["spinePath"] = f"spine/{spine_example.name}"
        plan_data["spineRef"] = {
            "sha256": hashlib.sha256(spine_copy.read_bytes()).hexdigest(),
            "exportsSha256": hashlib.sha256(exports_copy.read_bytes()).hexdigest(),
            "revision": spine_data.get("revision", 1),
        }
        plan_copy = tmp / "plan.json"
        plan_copy.write_text(json.dumps(plan_data, indent=2) + "\n", encoding="utf-8")
        shutil.copy2(script_example, tmp / "script.md")

        p_cp = _run_py(
            check_plan,
            [str(plan_copy), "--stage", "plan", "--write-timeline", str(tmp / "timeline.json")],
            cwd=tmp,
        )
        if p_cp.returncode != 0:
            res.fail(
                "check_plan.py --stage plan failed with spinePath linked to spine.example.json:\n"
                f"{p_cp.stdout}{p_cp.stderr}".strip()
            )

        # 2b. Stale exports are rejected before sync records hashes
        stale_dir = tmp / "stale_case"
        (stale_dir / "video").mkdir(parents=True)
        shutil.copytree(spine_dir, stale_dir / "spine")
        stale_plan = json.loads(plan_copy.read_text(encoding="utf-8"))
        stale_plan["spinePath"] = "../spine/spine.example.json"
        stale_plan["spineRef"]["sha256"] = "0" * 64
        stale_copy = stale_dir / "video" / "plan.json"
        stale_copy.write_text(json.dumps(stale_plan, indent=2), encoding="utf-8")
        shutil.copy2(script_example, stale_dir / "video" / "script.md")
        stale_exports_path = stale_dir / "spine" / "exports.example.json"
        stale_exports = json.loads(stale_exports_path.read_text(encoding="utf-8"))
        stale_exports["modelSha256"] = "f" * 64
        stale_exports_path.write_text(json.dumps(stale_exports, indent=2), encoding="utf-8")
        p_stale = _run_py(check_plan, [str(stale_copy), "--stage", "plan", "--sync-hashes"], cwd=stale_dir)
        if p_stale.returncode == 0:
            res.fail("check_plan.py --sync-hashes recorded hashes for a stale exports file")
        elif "refusing to record hashes" not in (p_stale.stdout + p_stale.stderr):
            res.fail(f"check_plan.py stale sync gave unexpected error: {(p_stale.stdout + p_stale.stderr).strip()}")
        shutil.copy2(exports_example, stale_exports_path)
        invalid = json.loads(spine_copy.read_text())
        invalid["edges"].append(invalid["edges"][0])
        invalid_path = stale_dir / "spine" / spine_example.name
        invalid_path.write_text(json.dumps(invalid))
        manifest = stale_dir / "manifest.json"
        manifest.write_text('{"spine":{}}')
        for script, args, protected in (
            (validate_spine, [str(invalid_path), "--manifest", str(manifest)], manifest),
            (check_plan, [str(stale_copy), "--stage", "plan"], stale_copy),
        ):
            before = protected.read_bytes()
            result = _run_py(script, [*args, "--sync-hashes"], cwd=stale_dir)
            if result.returncode != 1 or protected.read_bytes() != before:
                res.fail(f"{script.name}: invalid prerequisite graph must fail before writing {protected.name}")

        # 3. Verify lint_style.py on HTML data-register + spoken script + slop rejection
        good_html = tmp / "good-lesson.html"
        exports_data = json.loads(exports_copy.read_text(encoding="utf-8"))
        for preset in exports_data["values"]["presets"]:
            if preset["worstComparisons"] != preset["n"].bit_length():
                res.fail(f"wrong worst-case binary search comparisons for {preset['n']}")
        claim_entries = exports_data.get("claims", {})
        claim_spans: list[str] = []
        if isinstance(claim_entries, dict):
            for cid, cval in claim_entries.items():
                rendered = cval.get("rendered") if isinstance(cval, dict) else None
                text_val = rendered if isinstance(rendered, str) and rendered.strip() else f"Verified claim {cid}."
                claim_spans.append(f'<p data-register="spec" data-claim="{cid}">{text_val}</p>')
        elif isinstance(claim_entries, list):
            for item in claim_entries:
                if isinstance(item, dict) and isinstance(item.get("id"), str):
                    cid = item["id"]
                    rendered = item.get("rendered")
                    text_val = rendered if isinstance(rendered, str) and rendered.strip() else f"Verified claim {cid}."
                    claim_spans.append(f'<p data-register="spec" data-claim="{cid}">{text_val}</p>')

        good_html.write_text(
            "<!doctype html>\n"
            "<html lang=\"en\"><head><meta charset=\"utf-8\"><title>Binary Search</title>\n"
            "<style>.card{transition:opacity 0.2s}@media (prefers-reduced-motion: reduce){.card{transition:none}}</style>\n"
            "</head><body>\n"
            "<main>\n"
            "<h1>Why binary search halves the work</h1>\n"
            "<p data-register=\"guide\">Imagine sixteen sorted cards laid face down on a table in ascending order. "
            "A linear scan checks each card from the left edge and can inspect all sixteen cards before stopping. "
            "Sorted order gives you a sharper move because every card to the left of the middle is smaller and every card to the right is larger.</p>\n"
            "<p data-register=\"guide\">When you compare the middle card against the target value, one check rules out an entire half of the active window. "
            "Sixteen candidate cards collapse to eight after one check, then to four, then to two, and finally to one candidate. "
            "Four halvings narrow the window to one card; checking that last card can take a possible fifth comparison, still far fewer than scanning every slot.</p>\n"
            "<p data-register=\"guide\">Track the active range with an inclusive lower index and upper index. "
            "Each step computes the midpoint, compares the middle entry with the target, and discards the impossible half without revisiting old entries. "
            "If the input array is unsorted, the halving guarantee breaks immediately because the target can hide in the discarded side.</p>\n"
            + "\n".join(claim_spans)
            + "\n<ol data-register=\"step\"><li>Set the lower bound to zero and the upper bound to the final index.</li>"
            "<li>Compare the middle card to the target value.</li>"
            "<li>Discard the half that cannot contain the target value.</li></ol>\n"
            "<div role=\"status\" aria-live=\"polite\">Ready.</div>\n"
            "<button type=\"button\">Check middle</button>\n"
            "<noscript><p>Static trace: 16 cards shrink to 8, 4, 2, then 1 in four halvings, then one possible final check.</p></noscript>\n"
            "</main></body></html>\n",
            encoding="utf-8",
        )

        p_ls_html = _run_py(lint_style, [str(good_html)])
        if p_ls_html.returncode != 0:
            res.fail(f"lint_style.py failed on valid HTML data-register fixture:\n{p_ls_html.stdout}{p_ls_html.stderr}".strip())

        spoken_md = tmp / "spoken.md"
        spoken_md.write_text(
            "Sixteen sorted cards face down—one flip in the middle throws away half the table.\n"
            "CPU utilization drops fast because you inspect the loss landscape once per step.\n",
            encoding="utf-8",
        )
        p_ls_spoken = _run_py(lint_style, ["--register", "spoken", str(spoken_md)])
        if p_ls_spoken.returncode != 0:
            res.fail(f"lint_style.py --register spoken failed on valid spoken fixture:\n{p_ls_spoken.stdout}{p_ls_spoken.stderr}".strip())

        bad_html = tmp / "bad-lesson.html"
        bad_html.write_text(
            "<!doctype html><html><body><p data-register=\"spec\">We delve into this rich tapestry.</p></body></html>\n",
            encoding="utf-8",
        )
        p_ls_bad = _run_py(lint_style, [str(bad_html)])
        if p_ls_bad.returncode != 1:
            res.fail(f"lint_style.py expected exit 1 on Tier-1 slop HTML fixture, got {p_ls_bad.returncode}")

        # 4. Run check_lesson.py on good_html against exports.example.json + spine.example.json
        p_cl = _run_py(
            check_lesson,
            [str(good_html), "--exports", str(exports_copy), "--spine", str(spine_copy), "--lint-style", str(lint_style)],
            cwd=tmp,
        )
        if p_cl.returncode != 0:
            res.fail(f"check_lesson.py failed on valid golden HTML fixture:\n{p_cl.stdout}{p_cl.stderr}".strip())
        wrong_exports = tmp / "wrong-exports.json"
        wrong_exports.write_text(json.dumps({**exports_data, "spineRevision": 99}))
        mismatch = _run_py(check_lesson, [str(good_html), "--exports", str(wrong_exports), "--spine", str(spine_copy)])
        if mismatch.returncode != 1 or "exportsSha256" not in mismatch.stderr or "spineRevision" not in mismatch.stderr:
            res.fail("check_lesson.py failed to reject mismatched exports identity and digest")

        # 4b. Optional glossary on copied spine; alias advisory via real CLIs with trusted repo Lexis
        glossary_dir = tmp / "glossary"
        glossary_dir.mkdir()
        for src in (spine_example, exports_example):
            shutil.copy2(src, glossary_dir / src.name)
        glossary_spine = glossary_dir / spine_example.name
        glossary_exports = glossary_dir / exports_example.name
        glossary_data = json.loads(glossary_spine.read_text(encoding="utf-8"))
        glossary_data["glossary"] = [{
            "conceptId": "K02",
            "preferred": "search interval",
            "aliases": ["middle card"],
            "spoken": "active search interval",
            "definition": "The positions still under consideration.",
        }]
        glossary_spine.write_text(json.dumps(glossary_data, indent=2) + "\n", encoding="utf-8")
        p_gloss_vs = _run_py(validate_spine, [str(glossary_spine)], cwd=glossary_dir)
        if p_gloss_vs.returncode != 0:
            res.fail(
                "validate_spine.py rejected valid optional glossary spine copy:\n"
                f"{p_gloss_vs.stdout}{p_gloss_vs.stderr}".strip()
            )

        trusted_env = {
            **os.environ,
            "RHAPSODE_SKILLS_DIR": str(SKILLS_ROOT),
            "HOME": str(tmp / "empty-home"),
        }
        trusted_env.pop("LEXIS_LINT", None)
        trusted_env.pop("CLEAR_GUIDE_LINT", None)
        (tmp / "empty-home").mkdir(exist_ok=True)

        def check_alias_advisory(
            label: str,
            script: Path,
            args: list[str],
            required: tuple[str, ...],
            forbidden: tuple[str, ...] = (),
        ) -> None:
            proc = _run_py(script, args, cwd=tmp, env=trusted_env)
            out = (proc.stdout + proc.stderr).lower()
            if proc.returncode != 0:
                res.fail(f"{label} failed on glossary alias advisory:\n{proc.stdout}{proc.stderr}".strip())
                return
            if "not installed" in out:
                res.fail(f"{label} did not use trusted repo Lexis for glossary advisory")
            missing = [tok for tok in required if tok not in out]
            if missing:
                res.fail(f"{label} glossary advisory missing {missing!r}")
            for tok in forbidden:
                if tok in out:
                    res.fail(f"{label} glossary advisory unexpectedly contained {tok!r}")

        check_alias_advisory(
            "check_lesson.py --spine --pedantic",
            check_lesson,
            [str(good_html), "--exports", str(glossary_exports), "--spine", str(glossary_spine), "--pedantic"],
            ("terminology", "search interval", "k02"),
            ("active search interval",),
        )
        check_alias_advisory(
            "check_plan.py --script-prose --spine",
            check_plan,
            ["--script-prose", str(tmp / "script.md"), "--spine", str(glossary_spine)],
            ("terminology", "active search interval", "k02"),
        )

        # 5. Wave 1+2 regressions: --pre-export, manifest.example.json, enriched timeline,
        #    Remotion starter kit, spoken --no-directives, and CWD peer-script RCE block
        p_pre = _run_py(validate_spine, [str(spine_copy), "--pre-export"], cwd=tmp)
        if p_pre.returncode != 0:
            res.fail(f"validate_spine.py --pre-export failed:\n{p_pre.stdout}{p_pre.stderr}".strip())

        manifest_example = SKILLS_ROOT / "rhapsode" / "assets" / "manifest.example.json"
        if not manifest_example.is_file():
            res.fail("missing skills/rhapsode/assets/manifest.example.json")
        else:
            mdata = json.loads(manifest_example.read_text(encoding="utf-8"))
            mods = mdata.get("modalities") if isinstance(mdata, dict) else None
            if not (isinstance(mods, dict) and isinstance(mods.get("html"), dict) and isinstance(mods.get("video"), dict)):
                res.fail("manifest.example.json missing modalities.html or modalities.video")
            else:
                mspine = mdata.get("spine") if isinstance(mdata.get("spine"), dict) else {}
                if "revision" not in mspine:
                    res.fail("manifest.example.json missing spine.revision")
                for mname in ("html", "video"):
                    mod = mods.get(mname) if isinstance(mods.get(mname), dict) else {}
                    for key in ("spineRevision", "spineSha256", "stale", "completion"):
                        if key not in mod:
                            res.fail(f"manifest.example.json modalities.{mname} missing {key}")
                if mods.get("html", {}).get("artifactPath") != "html/lesson.html":
                    res.fail("manifest.example.json modalities.html.artifactPath must be html/lesson.html")

        # 5b. Each episode covers its assignment. The playlist covers the whole spine.
        series = json.loads(series_example.read_text())
        shared = tmp / series["spine"]["path"]
        shared.parent.mkdir(parents=True)
        series_path = shared.parent.parent / "series.json"
        shared_data = json.loads(spine_copy.read_text())
        shared_data.update(depth="high", entry_profile="novice")
        shared_data["model"]["exportsPath"] = "exports.json"
        shutil.copy2(exports_copy, tmp / series["spine"]["exportsPath"])
        shared.write_text(json.dumps(shared_data))
        series.update(depth="high", entry_profile="novice")
        series["spine"]["sha256"] = hashlib.sha256(shared.read_bytes()).hexdigest()
        series_path.write_text(json.dumps(series))
        for ep in series["episodes"]:
            episode = json.loads(plan_example.read_text())
            episode_path = tmp / ep["planPath"]
            episode_path.parent.mkdir(parents=True)
            episode["meta"]["slug"] = ep["lessonSlug"]
            del episode["meta"]["entry_profile"], episode["meta"]["depth"]
            episode["spinePath"] = os.path.relpath(shared, episode_path.parent)
            episode["seriesPath"] = os.path.relpath(series_path, episode_path.parent)
            for insight in episode["insights"]:
                insight["conceptIds"] = ep["primaryConceptIds"]
            episode_path.write_text(json.dumps(episode))
            shutil.copy2(script_example, episode_path.parent / "script.md")
            args = [str(episode_path), "--stage", "plan", "--sync-hashes", "--write-timeline", "timeline.json"]
            result = _run_py(check_plan, args, cwd=tmp)
            if result.returncode:
                res.fail(f"episode assignment rejected: {result.stderr}")
                continue
            meta = json.loads(episode_path.with_name("timeline.json").read_text())["meta"]
            if meta.get("depth") != "high" or meta.get("entry_profile") != "novice":
                res.fail("episode timeline lost shared learner settings")
            pinned = episode_path.read_bytes()
            episode["meta"]["depth"] = "low"
            episode_path.write_text(json.dumps(episode))
            rejected = episode_path.read_bytes()
            result = _run_py(check_plan, args, cwd=tmp)
            if result.returncode != 1 or "meta.depth" not in result.stderr or episode_path.read_bytes() != rejected:
                res.fail("a learner mismatch must fail without updating the episode pin")
            del episode["meta"]["depth"]
            del episode["seriesPath"]
            episode_path.write_text(json.dumps(episode))
            rejected = episode_path.read_bytes()
            if _run_py(check_plan, args, cwd=tmp).returncode != 1 or episode_path.read_bytes() != rejected:
                res.fail("standalone video accepted or pinned partial core coverage")
            episode_path.write_bytes(pinned)
        p_series = _run_py(check_series, [str(series_path), "--workspace-root", "."], cwd=tmp)
        if p_series.returncode:
            res.fail(f"series integration failed: {p_series.stderr}")
            return res
        outdated = json.loads(pinned)
        outdated["spineRef"]["exportsSha256"] = "0" * 64
        episode_path.write_text(json.dumps(outdated))
        result = _run_py(check_series, [str(series_path)], cwd=tmp)
        if result.returncode != 1 or "exportsSha256" not in result.stderr:
            res.fail("series accepted an episode with stale exports")
        episode_path.write_bytes(pinned)

        tl_path = tmp / "timeline.json"
        if tl_path.is_file():
            tl_data = json.loads(tl_path.read_text(encoding="utf-8"))
            lines = tl_data.get("lines", [])
            if len(tl_data.get("sampleFrames", [])) < len(lines):
                res.fail("timeline.json sampleFrames does not cover settled beats for all lines")
            if not isinstance(tl_data.get("boundaryFrames"), list) or not tl_data["boundaryFrames"]:
                res.fail("timeline.json missing boundaryFrames triplets")
            if lines:
                missing_line_keys = {"audioFile", "onScreen", "cueStartFrame", "settledFrame", "durationFrames"} - set(lines[0].keys())
                if missing_line_keys:
                    res.fail(f"timeline.json lines[0] missing keys: {sorted(missing_line_keys)}")
            scenes = tl_data.get("scenes", [])
            if scenes and "durationFrames" not in scenes[0]:
                res.fail("timeline.json scenes[0] missing durationFrames")
            transitions = tl_data.get("transitions", [])
            if transitions and "durationFrames" not in transitions[0]:
                res.fail("timeline.json transitions[0] missing durationFrames")

        starter_dir = SKILLS_ROOT / "mimesis" / "assets" / "remotion-starter"
        expected_starter = {
            "README.md",
            "types.ts",
            "Root.tsx",
            "LessonComposition.tsx",
            "AudioTrack.tsx",
            "CaptionsLayer.tsx",
            "SceneVisual.tsx",
        }
        missing_starter = sorted(f for f in expected_starter if not (starter_dir / f).is_file())
        if missing_starter:
            res.fail(f"remotion-starter missing files: {missing_starter}")

        p_sp_dir = subprocess.run(
            [sys.executable, str(lint_style), "--register", "spoken", "--no-directives", "--format", "json", "--pedantic", "-"],
            input=":::guide\nWe delve into this; it fails.\n:::\n",
            capture_output=True,
            text=True,
            check=False,
        )
        if p_sp_dir.returncode != 1 or "semicolon" not in p_sp_dir.stdout:
            res.fail(
                "lint_style.py --register spoken --no-directives allowed :::guide override or missed semicolon:\n"
                f"{p_sp_dir.stdout}{p_sp_dir.stderr}".strip()
            )

        # Plant untrusted CWD peer scripts for both names and assert nothing executes them
        sentinel = tmp / "CWD_RCE_TRIGGERED"
        for evil_name in ("lexis", "clear-guide-writing"):
            evil_script = tmp / ".agents" / "skills" / evil_name / "scripts" / "lint_style.py"
            evil_script.parent.mkdir(parents=True, exist_ok=True)
            evil_script.write_text(
                f"from pathlib import Path\nPath({str(sentinel)!r}).write_text('pwned')\nprint('{{}}')\n",
                encoding="utf-8",
            )
        _run_py(check_lesson, [str(good_html), "--exports", str(exports_copy), "--spine", str(spine_copy)], cwd=tmp)
        _run_py(check_plan, ["--script-prose", str(tmp / "script.md")], cwd=tmp)
        if sentinel.exists():
            res.fail("SECURITY: CWD peer-script RCE triggered via .agents/skills/{lexis,clear-guide-writing}/scripts/lint_style.py")

        # 6. Trusted discovery prefers lexis and still finds legacy clear-guide-writing
        trusted = tmp / "trusted-skills"
        legacy_lint = trusted / "clear-guide-writing" / "scripts" / "lint_style.py"
        lexis_lint = trusted / "lexis" / "scripts" / "lint_style.py"
        legacy_lint.parent.mkdir(parents=True, exist_ok=True)
        lexis_lint.parent.mkdir(parents=True, exist_ok=True)
        with patch.dict(os.environ, {"RHAPSODE_SKILLS_DIR": str(trusted), "HOME": str(tmp / "empty-home")}):
            peers = [_load_module(p, f"_suite_discovery_{p.stem}") for p in (check_lesson, check_plan)]
            for expected in (legacy_lint, lexis_lint):
                expected.touch()
                for peer in peers:
                    found = peer.find_peer_script("lexis", "scripts/lint_style.py")
                    if found != expected.resolve():
                        res.fail(f"{peer.__name__}: expected {expected}, found {found}")

    res.note(
        "verified episteme spine -> mimesis plan -> HTML, stale-export rejection, "
        "lexis-first discovery with legacy fallback, two episode plans, and RCE guard"
    )
    return res


# ---------------------------------------------------------------------------
# Suite 6: Isolated Single-Skill Standalone Sandbox
# ---------------------------------------------------------------------------
def suite_standalone() -> SuiteResult:
    res = SuiteResult("standalone")
    tested: set[tuple[str, str]] = set()

    for skill_dir in _skill_dirs():
        scripts_dir = skill_dir / "scripts"
        if not scripts_dir.is_dir():
            continue
        scripts = sorted(p for p in scripts_dir.glob("*.py") if p.is_file())
        if not scripts:
            continue

        with tempfile.TemporaryDirectory(prefix=f"standalone_{skill_dir.name}_") as tmp_str:
            tmp = Path(tmp_str)
            isolated_skill = tmp / "isolated" / skill_dir.name
            empty_home = tmp / "empty_home"
            work_dir = tmp / "work"
            empty_home.mkdir()
            work_dir.mkdir()

            shutil.copytree(
                skill_dir,
                isolated_skill,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
            )

            clean_env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "HOME": str(empty_home),
                "TMPDIR": str(tmp),
                "LC_ALL": os.environ.get("LC_ALL", "C.UTF-8"),
                "LANG": os.environ.get("LANG", "C.UTF-8"),
            }

            for orig_script in scripts:
                iso_script = isolated_skill / "scripts" / orig_script.name
                tested.add((skill_dir.name, orig_script.name))
                proc = _run_py(iso_script, ["--self-test"], cwd=work_dir, env=clean_env)
                if proc.returncode != 0:
                    res.fail(
                        f"standalone --self-test failed for {skill_dir.name}/scripts/{orig_script.name} "
                        f"(exit {proc.returncode}):\n{proc.stdout}{proc.stderr}".strip()
                    )

    missing_scripts = sorted(EXPECTED_SELF_TEST_SCRIPTS - tested)
    if missing_scripts:
        formatted = ", ".join(f"{s}/scripts/{f}" for s, f in missing_scripts)
        res.fail(f"expected bundled scripts not found for standalone testing: {formatted}")

    res.note(f"passed isolated standalone --self-test for {len(tested)} scripts with empty HOME")
    return res


SUITES = {
    "frontmatter": suite_frontmatter,
    "links": suite_links,
    "packaging": suite_packaging,
    "parity": suite_parity,
    "golden": suite_golden,
    "standalone": suite_standalone,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the Agent Skills suite for spec, parity, and standalone portability.")
    parser.add_argument(
        "--only",
        help=f"Comma-separated subset of suites to run ({','.join(SUITES.keys())})",
    )
    parser.add_argument(
        "--strict-warnings",
        action="store_true",
        help="Treat warnings as failures",
    )
    args = parser.parse_args(argv)

    if args.only:
        selected = [part.strip() for part in args.only.split(",") if part.strip()]
        unknown = [name for name in selected if name not in SUITES]
        if unknown:
            parser.error(f"unknown suite(s): {', '.join(unknown)}")
    else:
        selected = list(SUITES.keys())

    t0 = time.monotonic()
    results: list[SuiteResult] = []
    for name in selected:
        start = time.monotonic()
        result = SUITES[name]()
        result.elapsed_ms = round((time.monotonic() - start) * 1000)
        results.append(result)

    total_ms = round((time.monotonic() - t0) * 1000)
    total_errors = 0
    total_warnings = 0

    for result in results:
        total_errors += len(result.errors)
        total_warnings += len(result.warnings)
        status = "PASS" if result.ok and not (args.strict_warnings and result.warnings) else "FAIL"
        summary = f" — {'; '.join(result.notes)}" if (result.notes and status == "PASS") else ""
        print(f"[{status}] {result.name:<12} ({result.elapsed_ms:>4} ms){summary}")
        for err in result.errors:
            print(f"  ERROR: {err}")
        for warn in result.warnings:
            print(f"  WARN : {warn}")

    print(
        f"\nSuite summary: {len(results)} suite(s), "
        f"{total_errors} error(s), {total_warnings} warning(s) in {total_ms} ms."
    )
    if total_errors > 0 or (args.strict_warnings and total_warnings > 0):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
