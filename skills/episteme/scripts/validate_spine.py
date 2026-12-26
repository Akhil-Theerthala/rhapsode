#!/usr/bin/env python3
"""Validate canonical Knowledge Spine (spine.json + exports.json) and consumer bindings.

Usage:
  python3 validate_spine.py .lesson/<slug>/spine/spine.json --pre-export
  python3 validate_spine.py .lesson/<slug>/spine/spine.json --sync-hashes
  python3 validate_spine.py spine.json --plan ../video/plan.json --html ../html/lesson.html
  python3 validate_spine.py --self-test

Uses only the Python 3.9+ standard library.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import graphlib
import hashlib
import json
import re
import sys
import tempfile
import unicodedata
from collections import deque
from html.parser import HTMLParser
from pathlib import Path

SPINE_VERSION = 1
DEPTHS = {"low", "medium", "high"}
EFFORTS = {"low", "medium", "high", "ultra"}
ENTRY_PROFILES = {"novice", "practitioner", "advanced"}
ENTRY_PROFILE_ALIASES = {"course_baseline": "practitioner", "researcher": "advanced"}
LEGACY_ENTRY_PROFILE_DEFAULT = "practitioner"


def normalize_entry_profile(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    text = value.strip().lower().replace("-", "_")
    if text in ENTRY_PROFILES:
        return text
    return ENTRY_PROFILE_ALIASES.get(text)


def spine_revision(spine: dict) -> int:
    raw = spine.get("revision", 1)
    return raw if isinstance(raw, int) and not isinstance(raw, bool) and raw >= 1 else 1
CONCEPT_STATUSES = {"core", "prereq", "boundary", "deferred"}
SOURCE_STATUSES = {"explicit", "assumed", "added", "boundary_only"}
GROUNDING_PATTERNS = {
    "REFUTATION_POE",
    "CONTRASTING_CASES",
    "WORKED_TO_FADED",
    "DIRECT_GROUNDING",
}
SOURCE_KINDS = {"file", "url", "citation", "inline"}
EDGE_RELATIONS = {"requires", "causes", "contrasts_with", "example_of"}
CLAIM_KINDS = {"computed", "source_fact", "boundary"}
EPISTEMIC_STATUSES = {"verified", "simplified", "contested", "dated", "assumed"}
MODEL_MODES = {"executable", "truth_table", "none"}
MODEL_TYPES = {
    "continuous",
    "piecewise",
    "stochastic",
    "discrete_table",
    "state_machine",
    "graph_structural",
}

HEX64 = re.compile(r"^[0-9a-f]{64}$")
ENTRY_ID_RE = re.compile(r"^E[0-9]{2,}$")
SOURCE_ID_RE = re.compile(r"^SRC[0-9]{2,}$")
CONCEPT_ID_RE = re.compile(r"^K[0-9]{2,}$")
SYMBOL_ID_RE = re.compile(r"^SYM[0-9]{2,}$")
CLAIM_ID_RE = re.compile(r"^C[0-9]{2,}$")
BAD_SPOKEN_RE = re.compile(
    r"(;|<[A-Za-z/][^>]*>|\S+/\S+|\[[^\]]+\]|\\[A-Za-z]+|\$)",
    re.I,
)
HIDDEN_STYLE_RE = re.compile(
    r"(?:display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?:\.0+)?(?![0-9.]))",
    re.I,
)
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

SCHEMAS: dict[str, set[str]] = {
    "root": {
        "version", "slug", "title", "depth", "entry_profile", "revision",
        "entryState", "sources", "concepts", "edges", "symbols", "glossary",
        "claims", "model", "visualHandoff",
    },
    "entry": {"id", "label"},
    "source": {"id", "label", "kind", "path", "uri", "sha256", "locator"},
    "concept": {
        "id", "name", "status", "sourceStatus", "groundingPattern",
        "summary", "boundary", "sourceRefs", "deferReason",
    },
    "edge": {"from", "to", "relation"},
    "symbol": {"id", "symbol", "quantity", "domainUnits", "spokenForm", "onScreen", "conceptId"},
    "glossaryEntry": {"conceptId", "preferred", "aliases", "spoken", "definition"},
    "claim": {
        "id", "kind", "statement", "epistemic", "hedgeNote", "scope",
        "predicate", "exportKey", "counterexample", "conceptIds", "sourceRefs",
    },
    "model": {"mode", "scriptPath", "command", "exportsPath", "exportsSha256"},
    "visualHandoff": {"palette", "metaphor", "motif", "theme", "typography", "symbolRoles", "metaphors"},
}
ENUMS: dict[str, set[str]] = {
    "depth": DEPTHS,
    "source.kind": SOURCE_KINDS,
    "concept.status": CONCEPT_STATUSES,
    "concept.sourceStatus": SOURCE_STATUSES,
    "concept.groundingPattern": GROUNDING_PATTERNS,
    "edge.relation": EDGE_RELATIONS,
    "claim.kind": CLAIM_KINDS,
    "claim.epistemic": EPISTEMIC_STATUSES,
    "model.mode": MODEL_MODES,
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _norm_token(raw: str) -> str:
    return unicodedata.normalize("NFKC", raw).strip()


def _default_workspace_root(spine_dir: Path) -> Path:
    resolved = spine_dir.resolve()
    if (
        resolved.name == "spine"
        and len(resolved.parents) >= 3
        and resolved.parents[1].name == ".lesson"
    ):
        return resolved.parents[2]
    return resolved


def safe_rel(base: Path, raw: object) -> Path | None:
    if not isinstance(raw, str) or not raw.strip() or "\x00" in raw or Path(raw).is_absolute():
        return None
    target = (base / raw).resolve()
    try:
        target.relative_to(base.resolve())
    except ValueError:
        return None
    return target


def check_obj(obj: object, kind: str, where: str, errs: list[str], req: tuple[str, ...] = ()) -> dict | None:
    if not isinstance(obj, dict):
        errs.append(f"{where}: must be an object")
        return None
    for key in obj:
        if key not in SCHEMAS[kind]:
            errs.append(f"{where}.{key}: unexpected key")
    for key in req:
        val = obj.get(key)
        if not isinstance(val, str) or not val.strip():
            errs.append(f"{where}.{key}: non-empty string required")
    return obj


def check_enum(obj: dict, key: str, enum_name: str, where: str, errs: list[str]) -> str | None:
    val = obj.get(key)
    if not isinstance(val, str) or val not in ENUMS[enum_name]:
        errs.append(f"{where}.{key}: invalid value {val!r}")
        return None
    return val


def check_visual_handoff(
    vh: object,
    errs: list[str],
    concepts: dict[str, dict],
    seen_syms: set[str],
    sym_ids: set[str],
) -> None:
    if vh is None:
        return
    obj = check_obj(vh, "visualHandoff", "visualHandoff", errs)
    if obj is None:
        return
    for dict_key in ("palette", "typography", "symbolRoles"):
        val = obj.get(dict_key)
        if val is not None:
            if not isinstance(val, dict) or any(
                not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
                for k, v in val.items()
            ):
                errs.append(f"visualHandoff.{dict_key}: must be an object mapping non-empty strings to non-empty strings")
    symbol_roles = obj.get("symbolRoles")
    if isinstance(symbol_roles, dict):
        for k in symbol_roles:
            if isinstance(k, str) and _norm_token(k) not in seen_syms and k not in sym_ids:
                errs.append(f"visualHandoff.symbolRoles: unknown symbol {k!r} not in spine.symbols")
    for str_key in ("metaphor", "motif", "theme"):
        val = obj.get(str_key)
        if val is not None and (not isinstance(val, str) or not val.strip()):
            errs.append(f"visualHandoff.{str_key}: must be null or a non-empty string")
    metaphors = obj.get("metaphors")
    if metaphors is not None:
        if not isinstance(metaphors, list) or any(not isinstance(m, dict) for m in metaphors):
            errs.append("visualHandoff.metaphors: must be a list of objects")
        else:
            for i, m in enumerate(metaphors):
                cids = m.get("conceptIds")
                if cids is not None:
                    if not isinstance(cids, list) or any(not isinstance(x, str) or x not in concepts for x in cids):
                        errs.append(f"visualHandoff.metaphors[{i}].conceptIds: must reference valid concept IDs")


class _ClaimAttrScanner(HTMLParser):
    """Extract visible data-claim bindings while ignoring comments, script/style, and hidden elements."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.bound: set[str] = set()
        self.hidden: list[tuple[int, str]] = []
        self._hidden_depth = 0
        self._stack: list[tuple[str, bool]] = []

    @staticmethod
    def _is_hidden_attrs(attrs: dict[str, str]) -> bool:
        if "hidden" in attrs:
            return True
        if attrs.get("aria-hidden", "").strip().lower() == "true":
            return True
        style = attrs.get("style", "")
        if style and HIDDEN_STYLE_RE.search(style):
            return True
        return False

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attrs = {k.lower(): (v or "") for k, v in attrs_list}
        is_hidden = self._is_hidden_attrs(attrs)
        effectively_hidden = is_hidden or self._hidden_depth > 0
        if "data-claim" in attrs:
            line = self.getpos()[0]
            for cid in attrs["data-claim"].split():
                if effectively_hidden:
                    self.hidden.append((line, cid))
                else:
                    self.bound.add(cid)
        if tag not in VOID_TAGS:
            self._stack.append((tag, is_hidden))
            if is_hidden:
                self._hidden_depth += 1

    def handle_startendtag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs_list)
        if tag.lower() not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        while self._stack:
            popped, was_hidden = self._stack.pop()
            if was_hidden:
                self._hidden_depth = max(0, self._hidden_depth - 1)
            if popped == tag:
                break


def _mark_stale_modalities(manifest: dict, spine_sha: str, revision: int) -> list[str]:
    """Flag deliverables whose recorded spine hash/revision no longer matches the live spine."""
    notes: list[str] = []
    modalities = manifest.get("modalities")
    if not isinstance(modalities, dict):
        return notes
    spine_meta = manifest.get("spine") if isinstance(manifest.get("spine"), dict) else {}
    old_sha = spine_meta.get("sha256")
    old_rev = spine_meta.get("revision")
    spine_changed = (isinstance(old_sha, str) and old_sha != spine_sha) or (
        isinstance(old_rev, int) and old_rev != revision
    )
    for name, mod in modalities.items():
        if not isinstance(mod, dict):
            continue
        rec_sha = mod.get("spineSha256")
        rec_rev = mod.get("spineRevision")
        mismatch = (
            (isinstance(rec_sha, str) and rec_sha != spine_sha)
            or (isinstance(rec_rev, int) and rec_rev != revision)
            or (spine_changed and rec_sha is None and rec_rev is None and bool(mod.get("activeVersion")))
        )
        if mismatch:
            if mod.get("stale") is not True:
                notes.append(f"flagged modalities.{name} stale (spine revision {revision}, sha {spine_sha[:12]})")
            mod["stale"] = True
            mod["staleReason"] = "spine changed; re-run affected checks and rebuild this deliverable"
    return notes


def sync_hashes(
    spine_path: Path,
    manifest_path: Path | None = None,
    *,
    workspace_root: Path | None = None,
    skip_source_files: bool = False,
) -> list[str]:
    """Sync exports/spine/manifest hashes only when exports are fresh; flag stale deliverables.

    A changed model script makes exports.json stale. The sync refuses to attach the new model
    digest to old results; regenerate exports.json first, then sync.
    """
    notes: list[str] = []
    spine_path = spine_path.resolve()
    spine_dir = spine_path.parent
    errors, _ = validate_spine(spine_path, workspace_root, skip_source_files=skip_source_files,
                               check_export_hash=False)
    if errors:
        raise RuntimeError("refusing to sync invalid evidence: " + "; ".join(errors))

    try:
        spine = json.loads(spine_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"cannot read spine.json: {exc}") from exc
    if not isinstance(spine, dict):
        raise RuntimeError("spine.json root must be a JSON object")

    model = spine.get("model")
    spine_changed = False
    if isinstance(model, dict) and model.get("mode") in {"executable", "truth_table"}:
        epath = safe_rel(spine_dir, model.get("exportsPath") or "exports.json")
        if epath is None or not epath.is_file():
            raise RuntimeError("exports.json not found; regenerate exports before syncing hashes")
        exp_sha = sha256_file(epath)
        if model.get("exportsSha256") != exp_sha:
            model["exportsSha256"] = exp_sha
            spine_changed = True
            notes.append(f"updated spine.json exportsSha256 -> {exp_sha[:12]}")

    target_manifest = manifest_path.resolve() if manifest_path is not None else None
    if (
        target_manifest is None
        and spine_dir.name == "spine"
        and len(spine_dir.parents) >= 3
        and spine_dir.parents[1].name == ".lesson"
    ):
        target_manifest = spine_dir.parent / "manifest.json"

    if target_manifest is not None and target_manifest.is_file():
        try:
            manifest = json.loads(target_manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise RuntimeError(f"cannot read {target_manifest}: {exc}") from exc
        if not isinstance(manifest, dict) or not isinstance(manifest.get("spine"), dict):
            raise RuntimeError(f"{target_manifest}: expected a manifest with a spine object")
    elif target_manifest is not None:
        manifest = {"schemaVersion": "1.0", "slug": spine["slug"], "modalities": {}, "spine": {}}
    if spine_changed:
        spine_path.write_text(json.dumps(spine, indent=2) + "\n", encoding="utf-8")
    if target_manifest is not None:
        spine_sha = sha256_file(spine_path)
        revision = spine_revision(spine)
        before = copy.deepcopy(manifest)
        notes.extend(_mark_stale_modalities(manifest, spine_sha, revision))
        manifest["spine"].update(sha256=spine_sha, revision=revision)
        if target_manifest.parent == spine_dir.parent:
            manifest["spine"]["path"] = f"{spine_dir.name}/{spine_path.name}"
            manifest["spine"]["exportsPath"] = (
                f"{spine_dir.name}/{epath.relative_to(spine_dir)}" if model["mode"] != "none" else None
            )
        if manifest != before:
            manifest["updatedAt"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            target_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            notes.append(f"updated {target_manifest.name} at revision {revision}, sha {spine_sha[:12]}")

    return notes


def migrate_legacy_spine(spine_path: Path, entry_profile: str | None = None, *,
                         workspace_root: Path | None = None, skip_source_files: bool = False) -> list[str]:
    """Add learner settings and a revision to older valid spines without changing concept IDs."""
    spine_path = spine_path.resolve()
    errors, _ = validate_spine(spine_path, workspace_root, skip_source_files=skip_source_files)
    if errors:
        raise RuntimeError("refusing to migrate invalid evidence: " + "; ".join(errors))
    try:
        spine = json.loads(spine_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"cannot read spine.json: {exc}") from exc
    if not isinstance(spine, dict):
        raise RuntimeError("spine.json root must be a JSON object")
    notes: list[str] = []
    profile = normalize_entry_profile(entry_profile) if entry_profile is not None else None
    if entry_profile is not None and profile is None:
        raise RuntimeError("entry_profile must be novice, practitioner, or advanced")
    current = normalize_entry_profile(spine.get("entry_profile"))
    target = current or profile or LEGACY_ENTRY_PROFILE_DEFAULT
    if current and profile and current != profile:
        raise RuntimeError("change an existing learner profile through a new reviewed revision")
    if spine.get("entry_profile") != target:
        spine["entry_profile"] = target
        notes.append(f"set spine.entry_profile -> {target}")
    if "revision" not in spine:
        spine["revision"] = 1
        notes.append("set spine.revision -> 1")
        model = spine["model"]
        if model["mode"] != "none":
            if not model.get("exportsPath"):
                model["exportsPath"] = "exports.json"
                notes.append("set model.exportsPath -> exports.json")
            path = safe_rel(spine_path.parent, model["exportsPath"])
            exports = json.loads(path.read_text(encoding="utf-8"))
            if "spineRevision" in exports and (type(exports["spineRevision"]) is not int or exports["spineRevision"] != 1):
                raise RuntimeError("legacy exports have a conflicting revision")
            if "spineRevision" not in exports:
                exports["spineRevision"] = 1
                path.write_text(json.dumps(exports, indent=2) + "\n", encoding="utf-8")
                model["exportsSha256"] = sha256_file(path)
                notes.append("set exports.spineRevision -> 1 and refreshed exportsSha256")
    if notes:
        spine_path.write_text(json.dumps(spine, indent=2) + "\n", encoding="utf-8")
    return notes


def validate_spine(
    spine_path: Path,
    workspace_root: Path | None = None,
    plan_path: Path | None = None,
    html_path: Path | None = None,
    skip_source_files: bool = False,
    pre_export: bool = False,
    check_export_hash: bool = True,
) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    spine_path = spine_path.resolve()
    spine_dir = spine_path.parent
    ws_root = (workspace_root or _default_workspace_root(spine_dir)).resolve()

    try:
        raw = json.loads(spine_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        return [f"spine.json: cannot read JSON ({exc})"], []

    spine = check_obj(raw, "root", "spine", errs, ("slug", "title"))
    if spine is None:
        return errs, []
    if spine.get("version") != SPINE_VERSION:
        errs.append(f"spine.version: must be {SPINE_VERSION}")
    check_enum(spine, "depth", "depth", "spine", errs)
    if "entry_profile" in spine:
        if normalize_entry_profile(spine.get("entry_profile")) is None:
            errs.append(
                "spine.entry_profile: must be 'novice', 'practitioner', or 'advanced' "
                "(legacy alias 'course_baseline' accepted)"
            )
    if "revision" in spine:
        rev = spine.get("revision")
        if not isinstance(rev, int) or isinstance(rev, bool) or rev < 1:
            errs.append("spine.revision: must be a positive integer")

    # 1. Entry states
    entry_ids: set[str] = set()
    entries = spine.get("entryState")
    if not isinstance(entries, list) or not entries:
        errs.append("spine.entryState: must be a non-empty list")
        entries = []
    for i, item in enumerate(entries):
        o = check_obj(item, "entry", f"entryState[{i}]", errs, ("id", "label"))
        if o and isinstance(o.get("id"), str) and o["id"].strip():
            eid = o["id"].strip()
            if not ENTRY_ID_RE.fullmatch(eid):
                errs.append(f"entryState[{i}].id: invalid format {eid!r} (expected E01..)")
            if eid in entry_ids:
                errs.append(f"entryState: duplicate id {eid!r}")
            entry_ids.add(eid)

    # 2. Sources + live SHA-256 verification
    source_ids: set[str] = set()
    sources = spine.get("sources")
    if not isinstance(sources, list):
        errs.append("spine.sources: must be a list")
        sources = []
    for i, item in enumerate(sources):
        w = f"sources[{i}]"
        s = check_obj(item, "source", w, errs, ("id", "label"))
        if s is None:
            continue
        sid = s.get("id") if isinstance(s.get("id"), str) else ""
        if sid:
            if not SOURCE_ID_RE.fullmatch(sid):
                errs.append(f"{w}.id: invalid format {sid!r} (expected SRC01..)")
            if sid in source_ids:
                errs.append(f"sources: duplicate id {sid!r}")
            source_ids.add(sid)
        kind = check_enum(s, "kind", "source.kind", w, errs)
        digest = s.get("sha256")
        if kind == "file":
            spath = safe_rel(ws_root, s.get("path"))
            if spath is None:
                errs.append(f"{w}.path: workspace-relative path required")
            if not isinstance(digest, str) or not HEX64.fullmatch(digest):
                errs.append(f"{w}.sha256: file source requires 64-hex lowercase SHA-256")
            elif spath is not None and not skip_source_files:
                if not spath.is_file():
                    errs.append(f"{w}.path: file not found ({s.get('path')})")
                elif sha256_file(spath) != digest:
                    errs.append(f"{w}.sha256: digest mismatch for {s.get('path')}")
        elif digest is not None and (not isinstance(digest, str) or not HEX64.fullmatch(digest)):
            errs.append(f"{w}.sha256: must be null or 64-hex lowercase SHA-256")

    # 3. Concepts
    concepts: dict[str, dict] = {}
    raw_concepts = spine.get("concepts")
    if not isinstance(raw_concepts, list) or not raw_concepts:
        errs.append("spine.concepts: must be a non-empty list")
        raw_concepts = []
    for i, item in enumerate(raw_concepts):
        w = f"concepts[{i}]"
        c = check_obj(item, "concept", w, errs, ("id", "name", "summary", "boundary"))
        if c is None:
            continue
        cid = c.get("id") if isinstance(c.get("id"), str) else ""
        if not cid:
            continue
        if not CONCEPT_ID_RE.fullmatch(cid):
            errs.append(f"{w}.id: invalid format {cid!r} (expected K01..)")
        if cid in concepts:
            errs.append(f"concepts: duplicate id {cid!r}")
            continue
        if cid in entry_ids:
            errs.append(f"concepts: id {cid!r} collides with entryState id")
        status = check_enum(c, "status", "concept.status", w, errs)
        check_enum(c, "sourceStatus", "concept.sourceStatus", w, errs)
        if c.get("groundingPattern") is not None:
            check_enum(c, "groundingPattern", "concept.groundingPattern", w, errs)
        if status == "deferred" and not (isinstance(c.get("deferReason"), str) and c["deferReason"].strip()):
            errs.append(f"{w}.deferReason: required for deferred concept")
        srefs = c.get("sourceRefs")
        if not isinstance(srefs, list) or any(r not in source_ids for r in srefs):
            errs.append(f"{w}.sourceRefs: must reference valid source IDs")
        concepts[cid] = c
    if not any(c.get("status") == "core" for c in concepts.values()):
        errs.append("concepts: at least one 'core' concept required")

    # 3b. Optional glossary: known concept IDs, non-empty strings, unambiguous names
    if "glossary" in spine:
        raw_glossary = spine.get("glossary")
        if not isinstance(raw_glossary, list):
            errs.append("spine.glossary: must be a list")
        else:
            glossary_names: dict[str, tuple[int, str]] = {}
            for i, item in enumerate(raw_glossary):
                w = f"glossary[{i}]"
                g = check_obj(item, "glossaryEntry", w, errs, ("conceptId", "preferred"))
                if g is None:
                    continue
                cid = g.get("conceptId")
                if isinstance(cid, str) and cid.strip() and cid not in concepts:
                    errs.append(f"{w}.conceptId: unknown concept {cid!r}")
                names: list[tuple[str, str]] = []
                pref = g.get("preferred")
                if isinstance(pref, str) and pref.strip():
                    names.append(("preferred", pref))
                for key in ("spoken", "definition"):
                    if key in g:
                        val = g.get(key)
                        if not isinstance(val, str) or not val.strip():
                            errs.append(f"{w}.{key}: non-empty string required")
                if "aliases" in g:
                    aliases = g.get("aliases")
                    if not isinstance(aliases, list):
                        errs.append(f"{w}.aliases: must be a list of non-empty strings")
                    else:
                        for j, alias in enumerate(aliases):
                            if not isinstance(alias, str) or not alias.strip():
                                errs.append(f"{w}.aliases[{j}]: non-empty string required")
                            else:
                                names.append((f"aliases[{j}]", alias))
                for field, name in names:
                    norm = _norm_token(name).casefold()
                    prior = glossary_names.get(norm)
                    if prior is not None and prior[0] != i:
                        errs.append(
                            f"{w}.{field}: glossary name {name!r} conflicts with "
                            f"glossary[{prior[0]}].{prior[1]} (case-insensitive)"
                        )
                    elif prior is None:
                        glossary_names[norm] = (i, f"{field} {name!r}")

    # 4. Edges: DAG acyclicity + entry-state/causes grounding + zero unused prereqs
    preds: dict[str, set[str]] = {cid: set() for cid in concepts}
    dep_out: dict[str, set[str]] = {cid: set() for cid in concepts}
    dep_in_e: dict[str, set[str]] = {cid: set() for cid in concepts}
    seen_edges: set[tuple[str, str, str]] = set()
    raw_edges = spine.get("edges")
    if not isinstance(raw_edges, list):
        errs.append("spine.edges: must be a list")
        raw_edges = []
    for i, item in enumerate(raw_edges):
        w = f"edges[{i}]"
        e = check_obj(item, "edge", w, errs, ("from", "to", "relation"))
        if e is None:
            continue
        src, dst = e.get("from"), e.get("to")
        rel = check_enum(e, "relation", "edge.relation", w, errs)
        if not rel or not isinstance(src, str) or not isinstance(dst, str):
            continue
        if src not in concepts and src not in entry_ids:
            errs.append(f"{w}.from: unknown id {src!r}")
            continue
        if dst not in concepts or src == dst:
            errs.append(f"{w}: invalid target or self-loop ({src!r}->{dst!r})")
            continue
        key = (src, dst, rel)
        if key in seen_edges:
            errs.append(f"{w}: duplicate edge {key}")
            continue
        seen_edges.add(key)
        if rel in {"requires", "causes"}:
            if src in entry_ids:
                dep_in_e[dst].add(src)
            elif src in concepts:
                preds[dst].add(src)
                dep_out[src].add(dst)
                if concepts[src].get("status") == "deferred" and concepts[dst].get("status") in {"core", "prereq"}:
                    errs.append(
                        f"{w}: {concepts[dst]['status']} concept {dst!r} cannot depend on deferred concept {src!r}"
                    )

    topo_order: list[str] = []
    try:
        topo_order = list(graphlib.TopologicalSorter(preds).static_order())
    except graphlib.CycleError as exc:
        errs.append(f"edges: cycle detected ({' -> '.join(exc.args[1])})")

    # Reachability grounding from entryState or sourceStatus == 'assumed' through non-deferred concepts
    grounded: set[str] = set()
    q: deque[str] = deque()
    for cid, c in concepts.items():
        if c.get("status") == "deferred":
            continue
        if dep_in_e[cid] or c.get("sourceStatus") == "assumed":
            grounded.add(cid)
            q.append(cid)
    while q:
        cur = q.popleft()
        for nxt in dep_out[cur]:
            if nxt not in grounded and concepts[nxt].get("status") != "deferred":
                grounded.add(nxt)
                q.append(nxt)

    # Backward reachability from core concepts so prereqs cannot feed only deferred concepts
    reaches_core: set[str] = {cid for cid, c in concepts.items() if c.get("status") == "core"}
    rq: deque[str] = deque(reaches_core)
    while rq:
        cur = rq.popleft()
        for prev in preds[cur]:
            if prev not in reaches_core and concepts[prev].get("status") != "deferred":
                reaches_core.add(prev)
                rq.append(prev)

    for cid, c in concepts.items():
        if c.get("status") in {"core", "prereq"} and cid not in grounded:
            errs.append(
                f"concepts[{cid}]: root concept must trace from entryState or sourceStatus 'assumed' via non-deferred requires/causes"
            )
        if c.get("status") == "prereq" and cid not in reaches_core:
            errs.append(f"concepts[{cid}]: unused prereq does not feed any 'core' concept via requires/causes")

    # 5. Symbols: strict 1:1 symbol <-> quantity bijection + ElevenLabs v4 spokenForm hygiene
    sym_ids: set[str] = set()
    seen_syms: set[str] = set()
    seen_quants: set[str] = set()
    seen_spoken: set[str] = set()
    seen_onscreen: set[str] = set()
    raw_symbols = spine.get("symbols")
    if not isinstance(raw_symbols, list):
        errs.append("spine.symbols: must be a list")
        raw_symbols = []
    for i, item in enumerate(raw_symbols):
        w = f"symbols[{i}]"
        s = check_obj(
            item,
            "symbol",
            w,
            errs,
            ("id", "symbol", "quantity", "domainUnits", "spokenForm", "onScreen", "conceptId"),
        )
        if s is None:
            continue
        sid = s.get("id") if isinstance(s.get("id"), str) else ""
        tok = _norm_token(s["symbol"]) if isinstance(s.get("symbol"), str) else ""
        qty = _norm_token(s["quantity"]).casefold() if isinstance(s.get("quantity"), str) else ""
        spoken = s.get("spokenForm") if isinstance(s.get("spokenForm"), str) else ""
        spoken_norm = _norm_token(spoken).casefold()
        onscreen_norm = _norm_token(s["onScreen"]) if isinstance(s.get("onScreen"), str) else ""
        if sid:
            if not SYMBOL_ID_RE.fullmatch(sid):
                errs.append(f"{w}.id: invalid format {sid!r} (expected SYM01..)")
            if sid in sym_ids:
                errs.append(f"symbols: duplicate id {sid!r}")
        if tok and tok in seen_syms:
            errs.append(f"symbols: duplicate symbol {s.get('symbol')!r} (violates 1:1 bijection)")
        if qty and qty in seen_quants:
            errs.append(f"symbols: duplicate quantity {s.get('quantity')!r} (violates 1:1 bijection)")
        if spoken_norm and spoken_norm in seen_spoken:
            errs.append(f"symbols: duplicate spokenForm {spoken!r} (violates 1:1 bijection)")
        if onscreen_norm and onscreen_norm in seen_onscreen:
            errs.append(f"symbols: duplicate onScreen {s.get('onScreen')!r} (violates 1:1 bijection)")
        if s.get("conceptId") not in concepts:
            errs.append(f"{w}.conceptId: unknown concept {s.get('conceptId')!r}")
        if spoken and BAD_SPOKEN_RE.search(spoken):
            errs.append(f"{w}.spokenForm: disallowed TTS token (slash, semicolon, LaTeX, XML/SSML, or [tag])")
        if sid:
            sym_ids.add(sid)
        if tok:
            seen_syms.add(tok)
        if qty:
            seen_quants.add(qty)
        if spoken_norm:
            seen_spoken.add(spoken_norm)
        if onscreen_norm:
            seen_onscreen.add(onscreen_norm)

    # Validate visualHandoff now that concepts and symbols are known
    check_visual_handoff(spine.get("visualHandoff"), errs, concepts, seen_syms, sym_ids)

    # 6. Claims + bidirectional exports.json parity
    model = check_obj(spine.get("model"), "model", "model", errs) or {}
    mode = check_enum(model, "mode", "model.mode", "model", errs)
    if mode == "none" and any(model.get(key) is not None for key in ("exportsPath", "exportsSha256")):
        errs.append("model: omit exportsPath and exportsSha256 or set both to null for mode 'none'")
    if mode in ("truth_table", "executable") and "revision" in spine and safe_rel(spine_dir, model.get("exportsPath")) is None:
        errs.append("model.exportsPath: relative path inside the spine folder required")
    claims: dict[str, dict] = {}
    computed_keys: set[str] = set()
    raw_claims = spine.get("claims")
    if not isinstance(raw_claims, list):
        errs.append("spine.claims: must be a list")
        raw_claims = []
    for i, item in enumerate(raw_claims):
        w = f"claims[{i}]"
        cl = check_obj(item, "claim", w, errs, ("id", "statement", "scope"))
        if cl is None:
            continue
        cid = cl.get("id") if isinstance(cl.get("id"), str) else ""
        if cid:
            if not CLAIM_ID_RE.fullmatch(cid):
                errs.append(f"{w}.id: invalid format {cid!r} (expected C01..)")
            if cid in claims:
                errs.append(f"claims: duplicate id {cid!r}")
            claims[cid] = cl
        ckind = check_enum(cl, "kind", "claim.kind", w, errs)
        epis = check_enum(cl, "epistemic", "claim.epistemic", w, errs)
        if epis and epis != "verified" and not (isinstance(cl.get("hedgeNote"), str) and cl["hedgeNote"].strip()):
            errs.append(f"{w}.hedgeNote: required when epistemic is {epis!r}")
        cids = cl.get("conceptIds")
        if not isinstance(cids, list) or not cids or any(x not in concepts for x in cids):
            errs.append(f"{w}.conceptIds: non-empty list of valid concept IDs required")
        srefs = cl.get("sourceRefs")
        if not isinstance(srefs, list) or any(x not in source_ids for x in srefs):
            errs.append(f"{w}.sourceRefs: must reference valid source IDs")
        elif ckind == "source_fact" and not srefs:
            errs.append(f"{w}.sourceRefs: source_fact requires at least one sourceRef")
        if ckind in {"computed", "boundary"} and not (isinstance(cl.get("counterexample"), str) and cl["counterexample"].strip()):
            errs.append(f"{w}.counterexample: required for {ckind!r} claim")
        ekey = cl.get("exportKey")
        if ckind == "computed":
            if mode == "none":
                errs.append(f"{w}: computed claim incompatible with model.mode 'none'")
            if not isinstance(cl.get("predicate"), str) or not cl["predicate"].strip():
                errs.append(f"{w}.predicate: non-empty predicate required for computed claim")
            if not isinstance(ekey, str) or not ekey.strip():
                errs.append(f"{w}.exportKey: required for computed claim")
            elif ekey in computed_keys:
                errs.append(f"{w}.exportKey: duplicate exportKey {ekey!r}")
            else:
                computed_keys.add(ekey)
        elif ekey is not None:
            errs.append(f"{w}.exportKey: must be null when kind is {ckind!r}")

    if mode in {"executable", "truth_table"} and not pre_export:
        epath = safe_rel(spine_dir, model.get("exportsPath") or "exports.json")
        if epath is None or not epath.is_file():
            errs.append(f"model.exportsPath: exports file not found ({model.get('exportsPath')})")
        else:
            pinned_exp = model.get("exportsSha256")
            if check_export_hash and (not isinstance(pinned_exp, str) or not HEX64.fullmatch(pinned_exp)):
                errs.append(
                    "model.exportsSha256: required 64-hex lowercase SHA-256 (run --sync-hashes to populate)"
                )
            elif check_export_hash and sha256_file(epath) != pinned_exp:
                errs.append("model.exportsSha256: exports.json digest mismatch")

            try:
                exp = json.loads(epath.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
                errs.append(f"exports.json: invalid JSON ({exc})")
                exp = {}
            if not isinstance(exp, dict):
                errs.append("exports.json: root must be an object")
                exp = {}
            if exp.get("version") != SPINE_VERSION or exp.get("spineSlug") != spine.get("slug"):
                errs.append(f"exports.json: version must be {SPINE_VERSION} and spineSlug must match spine.slug")
            if "revision" in spine and (type(exp.get("spineRevision")) is not int or exp.get("spineRevision") != spine["revision"]):
                errs.append(
                    "exports.json.spineRevision: must match spine.revision; regenerate exports.json after a revision change"
                )

            if mode == "executable":
                script_raw = model.get("scriptPath")
                if not isinstance(script_raw, str) or not script_raw.strip():
                    errs.append("model.scriptPath: required when model.mode is 'executable'")
                else:
                    mpath = safe_rel(spine_dir, script_raw)
                    if mpath is None or not mpath.is_file():
                        errs.append(f"model.scriptPath: file not found ({script_raw})")
                    elif exp.get("modelSha256") != sha256_file(mpath):
                        errs.append("exports.json: modelSha256 missing or stale against scriptPath")

            elif "modelSha256" not in exp or exp["modelSha256"] is not None:
                errs.append("exports.json.modelSha256: must be null for truth tables")
            mtypes = exp.get("model_types")
            if not isinstance(mtypes, list) or any(not isinstance(mt, str) or mt not in MODEL_TYPES for mt in mtypes):
                errs.append(f"exports.json.model_types: must be a list of {sorted(MODEL_TYPES)}")
            elif "stochastic" in mtypes and type(exp.get("prng_seed")) is not int:
                errs.append("exports.json.prng_seed: integer required when 'stochastic' in model_types")
            elif "prng_seed" not in exp or (exp["prng_seed"] is not None and type(exp["prng_seed"]) is not int):
                errs.append("exports.json.prng_seed: integer or null required")
            if not isinstance(exp.get("values"), dict):
                errs.append("exports.json.values: object required")
            if "test_vectors" in exp and not isinstance(exp["test_vectors"], list):
                errs.append("exports.json.test_vectors: list required")

            raw_exp_claims = exp.get("claims")
            if not isinstance(raw_exp_claims, dict):
                errs.append("exports.json.claims: must be an object")
                exp_claims: dict = {}
            else:
                exp_claims = raw_exp_claims

            for k in sorted(computed_keys - set(exp_claims)):
                errs.append(f"exports.json: missing computed claim {k!r}")
            for k in sorted(set(exp_claims) - computed_keys):
                errs.append(f"exports.json: orphan exported claim {k!r} not in spine.json")
            for k in sorted(computed_keys & set(exp_claims)):
                rec = exp_claims[k]
                if not isinstance(rec, dict) or rec.get("passed") is not True:
                    errs.append(f"exports.json.claims[{k}]: passed must be true")
                elif rec.get("counterexamplePassed") is not True:
                    errs.append(f"exports.json.claims[{k}]: counterexamplePassed must be true")
                elif not (isinstance(rec.get("clause"), str) and rec["clause"].strip()):
                    errs.append(f"exports.json.claims[{k}]: non-empty clause required")
                if isinstance(rec, dict):
                    if not isinstance(rec.get("operands"), dict) or not {"result", "tolerance"} <= rec.keys():
                        errs.append(f"exports.json.claims[{k}]: operands object, result and tolerance required")
                    if not isinstance(rec.get("rendered"), str) or not rec["rendered"].strip():
                        errs.append(f"exports.json.claims[{k}]: non-empty rendered string required")

    # 7. Optional consumer bindings (Mimesis plan.json & Rhapsode HTML)
    spine_sha = sha256_file(spine_path)
    if plan_path is not None:
        try:
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            errs.append(f"plan.json: cannot read JSON ({exc})")
            plan = None
        if not isinstance(plan, dict):
            errs.append("plan.json: object required")
        else:
            sp_raw = plan.get("spinePath")
            if sp_raw is not None:
                if not isinstance(sp_raw, str) or not sp_raw.strip():
                    errs.append("plan.json: spinePath must be a non-empty string or null")
                else:
                    sp_cand = Path(sp_raw.strip())
                    sp_resolved = sp_cand.resolve() if sp_cand.is_absolute() else (plan_path.resolve().parent / sp_cand).resolve()
                    if sp_resolved != spine_path.resolve():
                        errs.append(f"plan.json: spinePath {sp_raw!r} does not resolve to {spine_path.name}")
            ref = plan.get("spineRef")
            if sp_raw is not None and not isinstance(ref, dict):
                errs.append("plan.json: spineRef required when spinePath is set")
            if ref is not None and (not isinstance(ref, dict) or ref.get("sha256") != spine_sha):
                errs.append("plan.json: spineRef.sha256 does not match spine.json")
            if isinstance(ref, dict) and "revision" in spine and ref.get("revision") != spine.get("revision"):
                errs.append("plan.json: spineRef.revision does not match spine.json")
            if isinstance(ref, dict) and ref.get("exportsSha256") != model.get("exportsSha256"):
                errs.append("plan.json: spineRef.exportsSha256 does not match spine.json")
            for cid in plan.get("claims") or []:
                if cid not in claims:
                    errs.append(f"plan.json: claim {cid!r} not in spine.json")
            for lid in plan.get("ledger") or []:
                if lid not in concepts and lid not in sym_ids:
                    errs.append(f"plan.json: ledger {lid!r} not in spine.json")
            for sid in plan.get("sources") or []:
                if sid not in source_ids:
                    errs.append(f"plan.json: source {sid!r} not in spine.json")
            for ent in plan.get("continuity") or []:
                if isinstance(ent, dict):
                    for tok in ent.get("symbols") or []:
                        if not isinstance(tok, str) or _norm_token(tok) not in seen_syms:
                            errs.append(f"plan.json: continuity symbol {tok!r} not in spine.json")
            for scene in plan.get("scenes") or []:
                if not isinstance(scene, dict):
                    continue
                for line in scene.get("lines") or []:
                    if not isinstance(line, dict):
                        continue
                    for field in ("evidence", "onScreenEvidence"):
                        for tag in line.get(field) or []:
                            if not isinstance(tag, str) or ":" not in tag:
                                continue
                            prefix, val = tag.split(":", 1)
                            if prefix == "claim" and val not in claims:
                                errs.append(f"plan.json: {field} tag {tag!r} not in spine.claims")
                            elif prefix == "ledger" and val not in concepts and val not in sym_ids:
                                errs.append(f"plan.json: {field} tag {tag!r} not in spine.concepts/symbols")
                            elif prefix == "source" and val not in source_ids:
                                errs.append(f"plan.json: {field} tag {tag!r} not in spine.sources")

    if html_path is not None:
        try:
            html_text = html_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errs.append(f"html: cannot read file ({exc})")
        else:
            scanner = _ClaimAttrScanner()
            scanner.feed(html_text)
            scanner.close()
            for line_no, cid in scanner.hidden:
                errs.append(f"html:{line_no}: data-claim={cid!r} is inside a hidden element")
            bound = scanner.bound
            for cid in sorted(bound - set(claims)):
                errs.append(f"html: unknown data-claim={cid!r}")
            for cid in sorted({c["id"] for c in claims.values() if c.get("kind") == "computed"} - bound):
                errs.append(f"html: computed claim {cid!r} unbound in HTML")

    return errs, topo_order


def self_test() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        src_doc = root / "notes.md"
        src_doc.write_text("# Binary Search Notes\n", encoding="utf-8")
        src_sha = sha256_file(src_doc)

        spine_dir = root / ".lesson" / "binary-search" / "spine"
        spine_dir.mkdir(parents=True)
        model_py = spine_dir / "model.py"
        model_py.write_text("assert 16 // 2 == 8\n", encoding="utf-8")
        model_sha = sha256_file(model_py)

        exports = {
            "version": 1,
            "spineSlug": "binary-search",
            "spineRevision": 1,
            "modelSha256": model_sha,
            "model_types": ["state_machine", "graph_structural"],
            "prng_seed": None,
            "values": {"n": 16, "halvings": 4},
            "claims": {
                "C01": {
                    "passed": True,
                    "operands": {"n": 16, "halvings": 4},
                    "rendered": "4",
                    "result": True,
                    "tolerance": None,
                    "counterexamplePassed": True,
                    "clause": "Halving 16 sorted cards reaches 1 card in 4 halvings.",
                }
            },
        }
        exports_path = spine_dir / "exports.json"
        exports_path.write_text(json.dumps(exports, indent=2), encoding="utf-8")
        exports_sha = sha256_file(exports_path)

        base_spine = {
            "version": 1,
            "slug": "binary-search",
            "title": "Binary search",
            "depth": "medium",
            "entry_profile": "practitioner",
            "revision": 1,
            "entryState": [{"id": "E01", "label": "Ordering numbers"}],
            "sources": [{"id": "SRC01", "label": "Notes", "kind": "file", "path": "notes.md", "sha256": src_sha}],
            "concepts": [
                {
                    "id": "K01", "name": "Linear scan", "status": "prereq", "sourceStatus": "explicit",
                    "groundingPattern": "DIRECT_GROUNDING",
                    "summary": "Checks one item per step.", "boundary": "Works on unsorted lists.", "sourceRefs": ["SRC01"],
                },
                {
                    "id": "K02", "name": "Binary halving", "status": "core", "sourceStatus": "explicit",
                    "groundingPattern": "CONTRASTING_CASES",
                    "summary": "One middle check drops half.", "boundary": "Needs sorted input.", "sourceRefs": ["SRC01"],
                },
            ],
            "edges": [
                {"from": "E01", "to": "K01", "relation": "requires"},
                {"from": "K01", "to": "K02", "relation": "causes"},
            ],
            "symbols": [
                {
                    "id": "SYM01", "symbol": "mid", "quantity": "middle index", "domainUnits": "int",
                    "spokenForm": "the middle index", "onScreen": "mid", "conceptId": "K02",
                }
            ],
            "claims": [
                {
                    "id": "C01", "kind": "computed", "statement": "16 sorted cards halve to 1 in 4 steps.",
                    "epistemic": "simplified", "hedgeNote": "Power-of-two halving illustration.",
                    "scope": "n = 16", "predicate": "log2(16) == 4", "exportKey": "C01",
                    "counterexample": "Unsorted input can drop target.", "conceptIds": ["K02"], "sourceRefs": ["SRC01"],
                }
            ],
            "model": {
                "mode": "executable", "scriptPath": "model.py", "command": "python3 model.py",
                "exportsPath": "exports.json", "exportsSha256": exports_sha,
            },
            "visualHandoff": {
                "theme": "dark",
                "palette": {"canvas": "#11161D", "ink": "#F4F1EA", "accent": "#F59E0B", "accent2": "#8A94A3"},
                "typography": {"display": "Plus Jakarta Sans", "body": "Inter", "mono": "IBM Plex Mono"},
                "symbolRoles": {"mid": "accent"},
                "metaphors": [{"id": "window", "conceptIds": ["K02"], "analogy": "Row of sorted cards"}],
            },
        }
        spine_path = spine_dir / "spine.json"
        spine_path.write_text(json.dumps(base_spine, indent=2), encoding="utf-8")

        plan_path = root / "plan.json"
        plan_path.write_text(json.dumps({
            "claims": ["C01"], "ledger": ["K02"], "sources": ["SRC01"],
            "continuity": [{"id": "window", "symbols": ["mid"]}],
            "scenes": [{"lines": [{"evidence": ["claim:C01", "ledger:K02", "source:SRC01"]}]}],
        }), encoding="utf-8")
        html_path = root / "lesson.html"
        html_path.write_text("<p data-claim='C01'>4 steps</p>", encoding="utf-8")

        # 1. Valid pass with --plan and --html (including single-quoted attr & causes grounding)
        errs, order = validate_spine(spine_path, workspace_root=root, plan_path=plan_path, html_path=html_path)
        assert errs == [], errs
        assert order == ["K01", "K02"], order

        def run_case(mutated: dict, name: str, **kwargs: object) -> list[str]:
            p = spine_dir / f"{name}.json"
            p.write_text(json.dumps(mutated), encoding="utf-8")
            return validate_spine(p, workspace_root=root, **kwargs)[0]  # type: ignore[arg-type]

        # 2. Invalid groundingPattern rejected
        bad = copy.deepcopy(base_spine)
        bad["concepts"][1]["groundingPattern"] = "BOGUS_PATTERN"
        assert any("groundingPattern" in e for e in run_case(bad, "bad_gp"))

        # 3. --pre-export succeeds before exports.json exists
        pre_dir = root / ".lesson" / "pre-demo" / "spine"
        pre_dir.mkdir(parents=True)
        pre_spine = copy.deepcopy(base_spine)
        pre_spine["model"]["exportsSha256"] = None
        pre_path = pre_dir / "spine.json"
        pre_path.write_text(json.dumps(pre_spine, indent=2), encoding="utf-8")
        assert validate_spine(pre_path, workspace_root=root, pre_export=True)[0] == []
        assert any("exports file not found" in e for e in validate_spine(pre_path, workspace_root=root)[0])

        # 4. --sync-hashes rejects stale exports, accepts fresh exports, and flags stale deliverables
        sync_dir = root / ".lesson" / "sync-demo" / "spine"
        sync_dir.mkdir(parents=True)
        model_script = sync_dir / "model.py"
        model_script.write_text("assert 8 // 2 == 4\n", encoding="utf-8")
        sync_exp = copy.deepcopy(exports)
        sync_exp["modelSha256"] = "0" * 64
        (sync_dir / "exports.json").write_text(json.dumps(sync_exp, indent=2), encoding="utf-8")
        sync_sp = copy.deepcopy(base_spine)
        sync_sp["model"]["exportsSha256"] = None
        sync_sp_path = sync_dir / "spine.json"
        sync_sp_path.write_text(json.dumps(sync_sp, indent=2), encoding="utf-8")
        assert validate_spine(sync_sp_path, workspace_root=root)[0] != []
        try:
            sync_hashes(sync_sp_path)
        except RuntimeError as exc:
            assert "stale" in str(exc)
        else:
            raise AssertionError("sync_hashes accepted stale exports after model change")
        assert json.loads((sync_dir / "exports.json").read_text())["modelSha256"] == "0" * 64
        sync_exp["modelSha256"] = sha256_file(model_script)
        (sync_dir / "exports.json").write_text(json.dumps(sync_exp, indent=2), encoding="utf-8")
        manifest_path = sync_dir.parent / "manifest.json"
        manifest_path.write_text(json.dumps({
            "spine": {"sha256": "0" * 64, "revision": 1},
            "modalities": {"html": {"activeVersion": "v0", "spineSha256": "0" * 64, "spineRevision": 1}},
        }), encoding="utf-8")
        notes = sync_hashes(sync_sp_path)
        assert any("exportsSha256" in note for note in notes), notes
        assert validate_spine(sync_sp_path, workspace_root=root)[0] == []
        synced_manifest = json.loads(manifest_path.read_text())
        assert synced_manifest["modalities"]["html"]["stale"] is True
        assert synced_manifest["spine"]["revision"] == 1

        # 4b. Legacy entry_profile alias accepted; missing learner settings migrate without ID changes
        legacy = copy.deepcopy(base_spine)
        legacy["entry_profile"] = "course_baseline"
        assert run_case(legacy, "legacy_alias") == []
        legacy_missing = copy.deepcopy(base_spine)
        legacy_missing.pop("entry_profile")
        legacy_missing.pop("revision")
        legacy_exports = copy.deepcopy(exports)
        legacy_exports.pop("spineRevision")
        legacy_exp_path = spine_dir / "legacy_exports.json"
        legacy_exp_path.write_text(json.dumps(legacy_exports), encoding="utf-8")
        legacy_missing["model"].update(exportsPath=legacy_exp_path.name, exportsSha256=sha256_file(legacy_exp_path))
        legacy_path = spine_dir / "legacy_missing.json"
        legacy_path.write_text(json.dumps(legacy_missing), encoding="utf-8")
        assert validate_spine(legacy_path, workspace_root=root)[0] == []
        migrated = migrate_legacy_spine(legacy_path, "novice")
        assert any("entry_profile" in note for note in migrated), migrated
        loaded = json.loads(legacy_path.read_text())
        assert loaded["entry_profile"] == "novice" and loaded["revision"] == 1
        assert validate_spine(legacy_path)[0] == []
        assert migrate_legacy_spine(legacy_path, "novice") == []
        assert [c["id"] for c in loaded["concepts"]] == ["K01", "K02"]

        # 5. HTML comment and hidden data-claim cannot pass --html
        comment_html = root / "comment.html"
        comment_html.write_text('<!-- <p data-claim="C01">4</p> --><p>Nothing bound.</p>', encoding="utf-8")
        assert any("unbound in HTML" in e for e in validate_spine(spine_path, workspace_root=root, html_path=comment_html)[0])
        hidden_html = root / "hidden.html"
        hidden_html.write_text('<p hidden data-claim="C01">4</p>', encoding="utf-8")
        hidden_errs = validate_spine(spine_path, workspace_root=root, html_path=hidden_html)[0]
        assert any("hidden element" in e for e in hidden_errs) and any("unbound in HTML" in e for e in hidden_errs)

        # 6. ws_root widening bug fixed for non-.lesson depth-3 paths
        non_lesson = root / "a" / "b"
        non_lesson.mkdir(parents=True)
        assert _default_workspace_root(non_lesson) == non_lesson.resolve()
        assert _default_workspace_root(spine_dir) == root.resolve()

        # 7. DAG: core depending on deferred + prereq feeding only deferred rejected
        bad = copy.deepcopy(base_spine)
        bad["concepts"].append({
            "id": "K03", "name": "Deferred detail", "status": "deferred", "sourceStatus": "added",
            "summary": "Deferred.", "boundary": "Out of scope.", "sourceRefs": ["SRC01"], "deferReason": "Time-boxed",
        })
        bad["edges"] = [
            {"from": "E01", "to": "K01", "relation": "requires"},
            {"from": "K01", "to": "K03", "relation": "requires"},
            {"from": "K03", "to": "K02", "relation": "requires"},
        ]
        dag_errs = run_case(bad, "deferred_dep")
        assert any("cannot depend on deferred" in e for e in dag_errs), dag_errs
        assert any("unused prereq" in e for e in dag_errs), dag_errs

        # 8. Executable mode cannot bypass scriptPath or exportsSha256; truth_table requires counterexamplePassed
        bad = copy.deepcopy(base_spine)
        bad["model"]["scriptPath"] = None
        bad["model"]["exportsSha256"] = None
        exec_errs = run_case(bad, "exec_bypass")
        assert any("scriptPath: required" in e for e in exec_errs), exec_errs
        assert any("exportsSha256: required" in e for e in exec_errs), exec_errs

        tt_dir = root / ".lesson" / "tt-demo" / "spine"
        tt_dir.mkdir(parents=True)
        tt_exp = copy.deepcopy(exports)
        tt_exp["claims"]["C01"]["counterexamplePassed"] = False
        (tt_dir / "exports.json").write_text(json.dumps(tt_exp, indent=2), encoding="utf-8")
        tt_sp = copy.deepcopy(base_spine)
        tt_sp["model"] = {
            "mode": "truth_table", "scriptPath": None, "command": None,
            "exportsPath": "exports.json", "exportsSha256": sha256_file(tt_dir / "exports.json"),
        }
        tt_sp_path = tt_dir / "spine.json"
        tt_sp_path.write_text(json.dumps(tt_sp, indent=2), encoding="utf-8")
        assert any("counterexamplePassed" in e for e in validate_spine(tt_sp_path, workspace_root=root)[0])

        # 9. Source SHA-256 drift, DAG cycle, ungrounded root, 1:1 bijection + TTS + dead ID regexes
        bad = copy.deepcopy(base_spine)
        bad["sources"][0]["sha256"] = "0" * 64
        assert any("digest mismatch" in e for e in run_case(bad, "bad_sha"))

        bad = copy.deepcopy(base_spine)
        bad["edges"].append({"from": "K02", "to": "K01", "relation": "requires"})
        assert any("cycle detected" in e for e in run_case(bad, "cycle"))

        bad = copy.deepcopy(base_spine)
        bad["edges"] = []
        errs_root = run_case(bad, "ungrounded")
        assert any("root concept" in e for e in errs_root) and any("unused prereq" in e for e in errs_root)

        bad = copy.deepcopy(base_spine)
        bad["symbols"].append({
            "id": "SYM02", "symbol": "m", "quantity": "Middle Index", "domainUnits": "int",
            "spokenForm": "left/right $x$", "onScreen": "m", "conceptId": "K02",
        })
        errs_sym = run_case(bad, "bad_sym")
        assert any("bijection" in e for e in errs_sym) and any("disallowed TTS" in e for e in errs_sym)

        bad = copy.deepcopy(base_spine)
        bad["claims"][0]["id"] = "bad claim id"
        assert any("invalid format" in e for e in run_case(bad, "bad_id"))

        # 10. visualHandoff symbolRoles & metaphors.conceptIds validation
        bad = copy.deepcopy(base_spine)
        bad["visualHandoff"]["symbolRoles"] = {"ghost": "accent"}
        bad["visualHandoff"]["metaphors"] = [{"id": "m1", "conceptIds": ["K99"]}]
        vh_errs = run_case(bad, "bad_vh")
        assert any("symbolRoles" in e for e in vh_errs) and any("metaphors[0].conceptIds" in e for e in vh_errs)

        # 11. Missing hedgeNote when epistemic != verified
        bad = copy.deepcopy(base_spine)
        bad["claims"][0]["hedgeNote"] = None
        assert any("hedgeNote" in e for e in run_case(bad, "bad_hedge"))

        # 12. Standalone Tier C (model.mode == "none")
        tierc = copy.deepcopy(base_spine)
        tierc["model"] = {"mode": "none"}
        tierc["claims"] = [{
            "id": "C01", "kind": "source_fact", "statement": "Binary search needs sorted data.",
            "epistemic": "verified", "hedgeNote": None, "scope": "Ordered lists",
            "predicate": None, "exportKey": None, "counterexample": None,
            "conceptIds": ["K02"], "sourceRefs": ["SRC01"],
        }]
        tierc["visualHandoff"] = None
        assert run_case(tierc, "tierc") == []
        tierc["model"]["exportsPath"] = "exports.json"
        assert any("exportsPath" in e for e in run_case(tierc, "tierc_stale"))

        # 13. Bundled example asset check (when run from repo or installed skill)
        assets_spine = Path(__file__).resolve().parents[1] / "assets" / "spine.example.json"
        if assets_spine.is_file():
            ex_errs, _ = validate_spine(assets_spine)
            assert ex_errs == [], f"spine.example.json failed: {ex_errs}"

        # 14. Optional glossary: valid forms pass; invalid keys, IDs, list types, blanks, and collisions fail
        gloss = copy.deepcopy(base_spine)
        gloss["glossary"] = [
            {
                "conceptId": "K02", "preferred": "Search interval", "aliases": ["search window"],
                "spoken": "Search interval", "definition": "Positions still under consideration.",
            },
            {"conceptId": "K01", "preferred": "Linear scan", "aliases": [], "spoken": "linear scan"},
        ]
        assert run_case(gloss, "glossary_ok") == []

        bad = copy.deepcopy(gloss)
        bad["glossary"][0]["unexpected"] = "x"
        assert any("unexpected key" in e for e in run_case(bad, "glossary_unknown_key"))

        bad = copy.deepcopy(gloss)
        bad["glossary"][0]["conceptId"] = "K99"
        assert any("unknown concept" in e for e in run_case(bad, "glossary_unknown_id"))

        bad = copy.deepcopy(gloss)
        bad["glossary"][0]["conceptId"] = " "
        assert any("conceptId" in e and "non-empty string" in e for e in run_case(bad, "glossary_blank_id"))

        bad = copy.deepcopy(gloss)
        bad["glossary"][0]["preferred"] = "  "
        assert any("preferred" in e and "non-empty string" in e for e in run_case(bad, "glossary_blank_pref"))

        bad = copy.deepcopy(gloss)
        bad["glossary"][0]["aliases"] = "search window"
        assert any("aliases" in e and "list" in e for e in run_case(bad, "glossary_alias_type"))

        bad = copy.deepcopy(gloss)
        bad["glossary"][0]["aliases"] = ["search window", " "]
        assert any("aliases[1]" in e for e in run_case(bad, "glossary_blank_alias"))

        bad = copy.deepcopy(gloss)
        bad["glossary"][0]["spoken"] = " "
        assert any("spoken" in e for e in run_case(bad, "glossary_blank_spoken"))

        bad = copy.deepcopy(gloss)
        bad["glossary"][1]["preferred"] = "search INTERVAL"
        assert any("conflicts" in e for e in run_case(bad, "glossary_pref_collision"))

        bad = copy.deepcopy(gloss)
        bad["glossary"][1]["aliases"] = ["Search Window"]
        assert any("conflicts" in e for e in run_case(bad, "glossary_alias_collision"))

        bad = copy.deepcopy(gloss)
        bad["glossary"][1]["aliases"] = ["SEARCH interval"]
        assert any("conflicts" in e for e in run_case(bad, "glossary_alias_pref_collision"))

        bad = copy.deepcopy(gloss)
        bad["glossary"] = {"conceptId": "K02", "preferred": "Search interval"}
        assert any("glossary" in e and "list" in e for e in run_case(bad, "glossary_not_list"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spine", nargs="?", type=Path, help="Path to spine.json")
    ap.add_argument("--workspace-root", type=Path, help="Workspace root for resolving kind='file' sources")
    ap.add_argument("--plan", type=Path, help="Optional Mimesis plan.json to cross-check against spine")
    ap.add_argument("--html", type=Path, help="Optional Rhapsode HTML lesson to check data-claim bindings")
    ap.add_argument("--manifest", type=Path, help="Optional manifest.json to sync spine.sha256 with --sync-hashes")
    ap.add_argument("--pre-export", action="store_true", help="Stage 2 mode: validate spine.json before exports.json exists")
    ap.add_argument("--sync-hashes", action="store_true", help="Validate fresh exports, then update exportsSha256/spine/manifest and flag stale deliverables")
    ap.add_argument("--migrate-legacy", action="store_true", help="Add missing entry_profile/revision to an older spine without changing IDs")
    ap.add_argument("--entry-profile", choices=sorted(ENTRY_PROFILES), help="Learner profile for --migrate-legacy")
    ap.add_argument("--skip-source-files", action="store_true", help="Skip reading local file sources on disk")
    ap.add_argument("--print-order", action="store_true", help="Print topological concept order on pass")
    ap.add_argument("--self-test", action="store_true", help="Run standalone built-in fixture checks")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if not args.spine:
        ap.error("spine path is required unless --self-test is used")

    if args.migrate_legacy:
        try:
            migrate_notes = migrate_legacy_spine(args.spine, args.entry_profile,
                                                workspace_root=args.workspace_root, skip_source_files=args.skip_source_files)
        except (RuntimeError, OSError, ValueError) as exc:
            print(f"FAIL: --migrate-legacy: {exc}", file=sys.stderr)
            return 1
        for note in migrate_notes:
            print(f"MIGRATE: {note}")

    if args.sync_hashes or args.migrate_legacy:
        try:
            sync_notes = sync_hashes(args.spine, manifest_path=args.manifest,
                                     workspace_root=args.workspace_root, skip_source_files=args.skip_source_files)
        except (RuntimeError, OSError) as exc:
            print(f"FAIL: --sync-hashes: {exc}", file=sys.stderr)
            return 1
        for note in sync_notes:
            print(f"SYNC: {note}")

    errs, order = validate_spine(
        args.spine,
        workspace_root=args.workspace_root,
        plan_path=args.plan,
        html_path=args.html,
        skip_source_files=args.skip_source_files,
        pre_export=args.pre_export,
    )
    if errs:
        for e in errs:
            print(f"FAIL: {e}", file=sys.stderr)
        print(f"{len(errs)} failure(s)", file=sys.stderr)
        return 1
    if args.print_order:
        print(" ".join(order))
    print(f"PASS: spine valid ({len(order)} concepts, sha256={sha256_file(args.spine.resolve())[:12]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
