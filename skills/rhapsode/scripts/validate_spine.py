#!/usr/bin/env python3
"""Validate canonical Knowledge Spine (spine.json + exports.json) and consumer bindings.

Usage:
  python3 validate_spine.py .lesson/<slug>/spine/spine.json
  python3 validate_spine.py spine.json --plan ../video/plan.json --html ../html/v0/lesson.html
  python3 validate_spine.py --self-test

Uses only the Python 3.9+ standard library.
"""
from __future__ import annotations

import argparse
import copy
import graphlib
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

SPINE_VERSION = 1
DEPTHS = {"low", "medium", "high"}
EFFORTS = {"low", "medium", "high", "ultra"}
CONCEPT_STATUSES = {"core", "prereq", "boundary", "deferred"}
SOURCE_STATUSES = {"explicit", "assumed", "added", "boundary_only"}
SOURCE_KINDS = {"file", "url", "citation", "inline"}
EDGE_RELATIONS = {"requires", "causes", "contrasts_with", "example_of"}
CLAIM_KINDS = {"computed", "source_fact", "boundary"}
EPISTEMIC_STATUSES = {"verified", "simplified", "contested", "dated", "assumed"}
MODEL_MODES = {"executable", "truth_table", "none"}

HEX64 = re.compile(r"^[0-9a-f]{64}$")
SOURCE_ID_RE = re.compile(r"^SRC[0-9]{2,}$")
CONCEPT_ID_RE = re.compile(r"^K[0-9]{2,}$")
SYMBOL_ID_RE = re.compile(r"^SYM[0-9]{2,}$")
CLAIM_ID_RE = re.compile(r"^C[0-9]{2,}$")
BAD_SPOKEN_RE = re.compile(r"(;|<speak\b|<break\b|\S+/\S+|\[[A-Za-z][A-Za-z\s-]{1,30}\])", re.I)
DATA_CLAIM_RE = re.compile(r'data-claim="([^"]+)"')

SCHEMAS: dict[str, set[str]] = {
    "root": {
        "version", "slug", "title", "depth", "entryState", "sources",
        "concepts", "edges", "symbols", "claims", "model", "visualHandoff",
    },
    "entry": {"id", "label"},
    "source": {"id", "label", "kind", "path", "uri", "sha256", "locator"},
    "concept": {"id", "name", "status", "sourceStatus", "summary", "boundary", "sourceRefs", "deferReason"},
    "edge": {"from", "to", "relation"},
    "symbol": {"id", "symbol", "quantity", "domainUnits", "spokenForm", "onScreen", "conceptId"},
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
    "edge.relation": EDGE_RELATIONS,
    "claim.kind": CLAIM_KINDS,
    "claim.epistemic": EPISTEMIC_STATUSES,
    "model.mode": MODEL_MODES,
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_rel(base: Path, raw: object) -> Path | None:
    if not isinstance(raw, str) or not raw or Path(raw).is_absolute():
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


def check_visual_handoff(vh: object, errs: list[str]) -> None:
    if vh is None:
        return
    obj = check_obj(vh, "visualHandoff", "visualHandoff", errs)
    if obj is None:
        return
    for dict_key in ("palette", "typography", "symbolRoles"):
        val = obj.get(dict_key)
        if val is not None:
            if not isinstance(val, dict) or any(
                not isinstance(k, str) or not isinstance(v, str) or not v.strip() for k, v in val.items()
            ):
                errs.append(f"visualHandoff.{dict_key}: must be an object mapping strings to non-empty strings")
    for str_key in ("metaphor", "motif", "theme"):
        val = obj.get(str_key)
        if val is not None and (not isinstance(val, str) or not val.strip()):
            errs.append(f"visualHandoff.{str_key}: must be null or a non-empty string")
    metaphors = obj.get("metaphors")
    if metaphors is not None and (not isinstance(metaphors, list) or any(not isinstance(m, dict) for m in metaphors)):
        errs.append("visualHandoff.metaphors: must be a list of objects")


def validate_spine(
    spine_path: Path,
    workspace_root: Path | None = None,
    plan_path: Path | None = None,
    html_path: Path | None = None,
    skip_source_files: bool = False,
) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    spine_path = spine_path.resolve()
    spine_dir = spine_path.parent
    default_root = spine_dir.parents[2] if len(spine_dir.parents) >= 3 else spine_dir
    ws_root = (workspace_root or default_root).resolve()

    try:
        raw = json.loads(spine_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"spine.json: cannot read JSON ({exc})"], []

    spine = check_obj(raw, "root", "spine", errs, ("slug", "title"))
    if spine is None:
        return errs, []
    if spine.get("version") != SPINE_VERSION:
        errs.append(f"spine.version: must be {SPINE_VERSION}")
    check_enum(spine, "depth", "depth", "spine", errs)
    check_visual_handoff(spine.get("visualHandoff"), errs)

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
        if sid in source_ids:
            errs.append(f"sources: duplicate id {sid!r}")
        if sid:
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
        if cid in concepts:
            errs.append(f"concepts: duplicate id {cid!r}")
            continue
        status = check_enum(c, "status", "concept.status", w, errs)
        check_enum(c, "sourceStatus", "concept.sourceStatus", w, errs)
        if status == "deferred" and not (isinstance(c.get("deferReason"), str) and c["deferReason"].strip()):
            errs.append(f"{w}.deferReason: required for deferred concept")
        srefs = c.get("sourceRefs")
        if not isinstance(srefs, list) or any(r not in source_ids for r in srefs):
            errs.append(f"{w}.sourceRefs: must reference valid source IDs")
        concepts[cid] = c
    if not any(c.get("status") == "core" for c in concepts.values()):
        errs.append("concepts: at least one 'core' concept required")

    # 4. Edges: DAG acyclicity + entry-state roots + zero unused prereqs
    preds: dict[str, set[str]] = {cid: set() for cid in concepts}
    req_in_c: dict[str, set[str]] = {cid: set() for cid in concepts}
    req_in_e: dict[str, set[str]] = {cid: set() for cid in concepts}
    req_out: dict[str, set[str]] = {cid: set() for cid in concepts}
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
        if rel in {"requires", "causes"} and src in concepts:
            preds[dst].add(src)
        if rel == "requires":
            if src in entry_ids:
                req_in_e[dst].add(src)
            else:
                req_in_c[dst].add(src)
                req_out[src].add(dst)

    topo_order: list[str] = []
    try:
        topo_order = list(graphlib.TopologicalSorter(preds).static_order())
    except graphlib.CycleError as exc:
        errs.append(f"edges: cycle detected ({' -> '.join(exc.args[1])})")

    for cid, c in concepts.items():
        if c.get("status") in {"core", "prereq"} and not req_in_c[cid]:
            if not req_in_e[cid] and c.get("sourceStatus") != "assumed":
                errs.append(f"concepts[{cid}]: root concept must link from entryState or have sourceStatus 'assumed'")
        if c.get("status") == "prereq" and not req_out[cid]:
            errs.append(f"concepts[{cid}]: unused prereq has no outgoing 'requires' edge")

    # 5. Symbols: strict 1:1 symbol <-> quantity bijection + ElevenLabs v4 spokenForm hygiene
    sym_ids: set[str] = set()
    seen_syms: set[str] = set()
    seen_quants: set[str] = set()
    raw_symbols = spine.get("symbols")
    if not isinstance(raw_symbols, list):
        errs.append("spine.symbols: must be a list")
        raw_symbols = []
    for i, item in enumerate(raw_symbols):
        w = f"symbols[{i}]"
        s = check_obj(item, "symbol", w, errs, ("id", "symbol", "quantity", "domainUnits", "spokenForm", "onScreen", "conceptId"))
        if s is None:
            continue
        sid = s.get("id") if isinstance(s.get("id"), str) else ""
        tok = s.get("symbol") if isinstance(s.get("symbol"), str) else ""
        qty = s.get("quantity") if isinstance(s.get("quantity"), str) else ""
        spoken = s.get("spokenForm") if isinstance(s.get("spokenForm"), str) else ""
        if sid in sym_ids:
            errs.append(f"symbols: duplicate id {sid!r}")
        if tok and tok in seen_syms:
            errs.append(f"symbols: duplicate symbol {tok!r} (violates 1:1 bijection)")
        if qty and qty.casefold().strip() in seen_quants:
            errs.append(f"symbols: duplicate quantity {qty!r} (violates 1:1 bijection)")
        if s.get("conceptId") not in concepts:
            errs.append(f"{w}.conceptId: unknown concept {s.get('conceptId')!r}")
        if spoken and BAD_SPOKEN_RE.search(spoken):
            errs.append(f"{w}.spokenForm: disallowed TTS token (slash, semicolon, SSML, or [tag])")
        if sid:
            sym_ids.add(sid)
        if tok:
            seen_syms.add(tok)
        if qty:
            seen_quants.add(qty.casefold().strip())

    # 6. Claims + bidirectional exports.json parity
    model = check_obj(spine.get("model"), "model", "model", errs) or {}
    mode = check_enum(model, "mode", "model.mode", "model", errs)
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
        if cid in claims:
            errs.append(f"claims: duplicate id {cid!r}")
        if cid:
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
            if not isinstance(ekey, str) or not ekey.strip():
                errs.append(f"{w}.exportKey: required for computed claim")
            else:
                computed_keys.add(ekey)
        elif ekey is not None:
            errs.append(f"{w}.exportKey: must be null when kind is {ckind!r}")

    if mode in {"executable", "truth_table"}:
        epath = safe_rel(spine_dir, model.get("exportsPath") or "exports.json")
        if epath is None or not epath.is_file():
            errs.append(f"model.exportsPath: exports file not found ({model.get('exportsPath')})")
        else:
            pinned_exp = model.get("exportsSha256")
            if pinned_exp is not None:
                if not isinstance(pinned_exp, str) or not HEX64.fullmatch(pinned_exp):
                    errs.append("model.exportsSha256: must be null or 64-hex lowercase SHA-256")
                elif sha256_file(epath) != pinned_exp:
                    errs.append("model.exportsSha256: exports.json digest mismatch")
            try:
                exp = json.loads(epath.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                errs.append(f"exports.json: invalid JSON ({exc})")
                exp = {}
            if not isinstance(exp, dict):
                errs.append("exports.json: root must be an object")
                exp = {}
            if exp.get("version") != SPINE_VERSION or exp.get("spineSlug") != spine.get("slug"):
                errs.append(f"exports.json: version must be {SPINE_VERSION} and spineSlug must match spine.slug")
            if mode == "executable" and model.get("scriptPath"):
                mpath = safe_rel(spine_dir, model["scriptPath"])
                if mpath is None or not mpath.is_file():
                    errs.append(f"model.scriptPath: file not found ({model['scriptPath']})")
                elif exp.get("modelSha256") != sha256_file(mpath):
                    errs.append("exports.json: modelSha256 missing or stale against scriptPath")
            exp_claims = exp.get("claims") if isinstance(exp.get("claims"), dict) else {}
            for k in sorted(computed_keys - set(exp_claims)):
                errs.append(f"exports.json: missing computed claim {k!r}")
            for k in sorted(set(exp_claims) - computed_keys):
                errs.append(f"exports.json: orphan exported claim {k!r} not in spine.json")
            for k in sorted(computed_keys & set(exp_claims)):
                rec = exp_claims[k]
                if not isinstance(rec, dict) or rec.get("passed") is not True:
                    errs.append(f"exports.json.claims[{k}]: passed must be true")
                elif mode == "executable" and rec.get("counterexamplePassed") is not True:
                    errs.append(f"exports.json.claims[{k}]: counterexamplePassed must be true")
                elif not (isinstance(rec.get("clause"), str) and rec["clause"].strip()):
                    errs.append(f"exports.json.claims[{k}]: non-empty clause required")

    # 7. Optional consumer bindings (Mimesis plan.json & Rhapsode HTML)
    spine_sha = sha256_file(spine_path)
    if plan_path is not None:
        try:
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errs.append(f"plan.json: cannot read JSON ({exc})")
            plan = None
        if isinstance(plan, dict):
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
            if ref is not None and (not isinstance(ref, dict) or ref.get("sha256") != spine_sha):
                errs.append("plan.json: spineRef.sha256 does not match spine.json")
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
                        if tok not in seen_syms:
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
        except OSError as exc:
            errs.append(f"html: cannot read file ({exc})")
        else:
            bound = {cid for raw_attr in DATA_CLAIM_RE.findall(html_text) for cid in raw_attr.split()}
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
            "modelSha256": model_sha,
            "values": {"n": 16, "halvings": 4},
            "claims": {
                "C01": {
                    "passed": True,
                    "operands": {"n": 16, "halvings": 4},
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
            "entryState": [{"id": "E01", "label": "Ordering numbers"}],
            "sources": [{"id": "SRC01", "label": "Notes", "kind": "file", "path": "notes.md", "sha256": src_sha}],
            "concepts": [
                {
                    "id": "K01", "name": "Linear scan", "status": "prereq", "sourceStatus": "explicit",
                    "summary": "Checks one item per step.", "boundary": "Works on unsorted lists.", "sourceRefs": ["SRC01"],
                },
                {
                    "id": "K02", "name": "Binary halving", "status": "core", "sourceStatus": "explicit",
                    "summary": "One middle check drops half.", "boundary": "Needs sorted input.", "sourceRefs": ["SRC01"],
                },
            ],
            "edges": [
                {"from": "E01", "to": "K01", "relation": "requires"},
                {"from": "K01", "to": "K02", "relation": "requires"},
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
                "palette": {"ground": "#11161D", "ink": "#F4F1EA", "muted": "#8A94A3", "accent": "#F59E0B"},
                "metaphor": "Row of sorted cards",
                "motif": "anchor-window",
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
        html_path.write_text('<p data-claim="C01">4 steps</p>', encoding="utf-8")

        # 1. Valid pass with --plan and --html
        errs, order = validate_spine(spine_path, workspace_root=root, plan_path=plan_path, html_path=html_path)
        assert errs == [], errs
        assert order == ["K01", "K02"], order

        def run_case(mutated: dict, name: str) -> list[str]:
            p = spine_dir / f"{name}.json"
            p.write_text(json.dumps(mutated), encoding="utf-8")
            return validate_spine(p, workspace_root=root)[0]

        # 2. Source SHA-256 drift
        bad = copy.deepcopy(base_spine)
        bad["sources"][0]["sha256"] = "0" * 64
        assert any("digest mismatch" in e for e in run_case(bad, "bad_sha"))

        # 3. DAG cycle
        bad = copy.deepcopy(base_spine)
        bad["edges"].append({"from": "K02", "to": "K01", "relation": "requires"})
        assert any("cycle detected" in e for e in run_case(bad, "cycle"))

        # 4. Ungrounded root + unused prereq
        bad = copy.deepcopy(base_spine)
        bad["edges"] = []
        errs_root = run_case(bad, "ungrounded")
        assert any("root concept" in e for e in errs_root) and any("unused prereq" in e for e in errs_root)

        # 5. 1:1 symbol bijection + TTS slash rejection
        bad = copy.deepcopy(base_spine)
        bad["symbols"].append({
            "id": "SYM02", "symbol": "m", "quantity": "Middle Index", "domainUnits": "int",
            "spokenForm": "left/right index", "onScreen": "m", "conceptId": "K02",
        })
        errs_sym = run_case(bad, "bad_sym")
        assert any("bijection" in e for e in errs_sym) and any("disallowed TTS" in e for e in errs_sym)

        # 6. Missing hedgeNote when epistemic != verified
        bad = copy.deepcopy(base_spine)
        bad["claims"][0]["hedgeNote"] = None
        assert any("hedgeNote" in e for e in run_case(bad, "bad_hedge"))

        # 7. Stale exportsSha256 / modelSha256 / missing claim parity
        bad = copy.deepcopy(base_spine)
        bad["model"]["exportsSha256"] = "f" * 64
        assert any("exports.json digest mismatch" in e for e in run_case(bad, "bad_exp_sha"))

        # 8. Standalone Tier C (model.mode == "none")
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

        # 9. Bundled example asset check (when run from repo or installed skill)
        assets_spine = Path(__file__).resolve().parents[1] / "assets" / "spine.example.json"
        if assets_spine.is_file():
            ex_errs, _ = validate_spine(assets_spine)
            assert ex_errs == [], f"spine.example.json failed: {ex_errs}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spine", nargs="?", type=Path, help="Path to spine.json")
    ap.add_argument("--workspace-root", type=Path, help="Workspace root for resolving kind='file' sources")
    ap.add_argument("--plan", type=Path, help="Optional Mimesis plan.json to cross-check against spine")
    ap.add_argument("--html", type=Path, help="Optional Rhapsode HTML lesson to check data-claim bindings")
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

    errs, order = validate_spine(
        args.spine,
        workspace_root=args.workspace_root,
        plan_path=args.plan,
        html_path=args.html,
        skip_source_files=args.skip_source_files,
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
