#!/usr/bin/env python3
"""Validate an Epos series manifest against the shared spine and episode assignments.

Usage:
  python3 check_series.py .lesson/<series-slug>/series.json
  python3 check_series.py .lesson/<series-slug>/series.json --workspace-root . --spine .lesson/<series-slug>/spine/spine.json
  python3 check_series.py --self-test
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

SCHEMA_VERSION = "1.0"
DEPTHS = {"low", "medium", "high"}
EFFORTS = {"low", "medium", "high", "ultra"}
ENTRY_PROFILES = {"novice", "practitioner", "advanced"}
ENTRY_PROFILE_ALIASES = {"course_baseline": "practitioner", "researcher": "advanced"}
COMPLETIONS = {"plan", "preview", "final"}
STATUSES = {"planned", "plan-reviewed", "previewed", "rendered", "verified", "provisional", "stale"}
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")

SERIES_KEYS = {
    "schemaVersion", "seriesSlug", "title", "finalLearningGoal", "entry_profile", "depth",
    "reviewEffort", "episodeCountRationale", "spine", "sharedConventions", "episodes", "playlistIndex",
}
SPINE_KEYS = {"path", "exportsPath", "revision", "sha256"}
CONVENTION_KEYS = {"notation", "recurringExamples", "visual", "pronunciation", "narrator", "appliesTo"}
NARRATOR_KEYS = {"voiceId", "voiceName", "notes"}
EPISODE_KEYS = {
    "order", "lessonSlug", "title", "centralQuestion", "learningOutcome", "workedExample",
    "primaryConceptIds", "prerequisiteEpisodeSlugs", "recallConceptIds", "planPath",
    "deliveredVideoPath", "deliveredCaptionsPath", "reviewPath", "completion", "status", "spineRevision",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize_profile(value):
    if not isinstance(value, str):
        return None
    text = value.strip().lower().replace("-", "_")
    if text in ENTRY_PROFILES:
        return text
    return ENTRY_PROFILE_ALIASES.get(text)


def _safe_rel(raw):
    if not isinstance(raw, str) or not raw.strip() or "\x00" in raw:
        return None
    p = Path(raw)
    if not p.parts or p.is_absolute() or ".." in p.parts:
        return None
    return p


def validate_series(series_path: Path, workspace_root: Path | None = None, spine_path: Path | None = None):
    errs: list[str] = []
    try:
        data = json.loads(series_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"series: cannot read JSON ({exc})"]
    if not isinstance(data, dict):
        return ["series: root must be an object"]
    for key in data:
        if key not in SERIES_KEYS:
            errs.append(f"series.{key}: unexpected key")
    if data.get("schemaVersion") != SCHEMA_VERSION:
        errs.append(f"series.schemaVersion: must be {SCHEMA_VERSION}")
    for key in ("title", "finalLearningGoal"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            errs.append(f"series.{key}: non-empty string required")
    if not isinstance(data.get("seriesSlug"), str) or not SLUG_RE.fullmatch(data["seriesSlug"]):
        errs.append("series.seriesSlug: lowercase slug required")
    series_profile = normalize_profile(data.get("entry_profile"))
    if series_profile is None:
        errs.append("series.entry_profile: must be novice, practitioner, or advanced")
    if not isinstance(data.get("depth"), str) or data["depth"] not in DEPTHS:
        errs.append("series.depth: must be low, medium, or high")
    if not isinstance(data.get("reviewEffort"), str) or data["reviewEffort"] not in EFFORTS:
        errs.append("series.reviewEffort: must be low, medium, high, or ultra")

    spine = data.get("spine")
    spine_rev = None
    if not isinstance(spine, dict):
        errs.append("series.spine: object required")
        spine = {}
    else:
        for key in spine:
            if key not in SPINE_KEYS:
                errs.append(f"series.spine.{key}: unexpected key")
        for key in ("path", "exportsPath"):
            if key == "exportsPath" and spine.get(key) is None:
                continue
            if _safe_rel(spine.get(key)) is None:
                errs.append(f"series.spine.{key}: project-relative path required")
        spine_rev = spine.get("revision")
        if not isinstance(spine_rev, int) or isinstance(spine_rev, bool) or spine_rev < 1:
            errs.append("series.spine.revision: positive integer required")
            spine_rev = None
        if not isinstance(spine.get("sha256"), str) or not HEX64.fullmatch(spine["sha256"]):
            errs.append("series.spine.sha256: lowercase 64-hex SHA-256 required")
    # With --spine alone, check assignments before episode plans exist.
    series_path = series_path.resolve()
    if workspace_root is None and series_path.parent.parent.name == ".lesson":
        root = series_path.parents[2]
        if spine_path is None:
            workspace_root = root
    else:
        root = (workspace_root or Path.cwd()).resolve()
    resolved_spine = root / spine["path"] if _safe_rel(spine.get("path")) else None
    if spine_path is not None and resolved_spine != spine_path.resolve():
        errs.append("series.spine.path: does not match --spine")
    spine_doc = None
    exports_sha = None
    if resolved_spine is not None and resolved_spine.is_file():
        try:
            spine_doc = json.loads(resolved_spine.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errs.append(f"spine: cannot read spine ({exc})")
            spine_doc = None
        if not isinstance(spine_doc, dict) or not isinstance(spine_doc.get("concepts"), list):
            errs.append("spine: object with a concepts list required")
            spine_doc = None
        else:
            model = spine_doc.get("model")
            if not isinstance(model, dict) or model.get("mode") not in ("none", "truth_table", "executable"):
                errs.append("spine.model.mode: invalid or missing model")
            elif model["mode"] == "none":
                if spine.get("exportsPath") is not None:
                    errs.append("series.spine.exportsPath: leave null for a spine without exports")
            else:
                exports_sha = model.get("exportsSha256")
                exports = _safe_rel(spine.get("exportsPath"))
                linked = _safe_rel(model.get("exportsPath"))
                if not exports or not linked or root / exports != resolved_spine.parent / linked:
                    errs.append("series.spine.exportsPath: does not match the shared model")
                elif not (root / exports).is_file() or sha256_file(root / exports) != exports_sha:
                    errs.append("series.spine.exportsPath: missing or stale exports")
            doc_rev = spine_doc.get("revision", 1)
            if spine_rev is not None and doc_rev != spine_rev:
                errs.append(f"series.spine.revision ({spine_rev}) != spine.revision ({doc_rev})")
            if isinstance(spine.get("sha256"), str) and spine["sha256"] != sha256_file(resolved_spine):
                errs.append("series.spine.sha256: does not match spine.json")
            doc_profile = normalize_profile(spine_doc.get("entry_profile"))
            if series_profile and doc_profile and series_profile != doc_profile:
                errs.append("series.entry_profile: differs from spine.entry_profile")
            if data.get("depth") and spine_doc.get("depth") != data.get("depth"):
                errs.append("series.depth: differs from spine.depth")
    else:
        errs.append(f"spine: file not found: {resolved_spine}")

    conventions = data.get("sharedConventions")
    if not isinstance(conventions, dict):
        errs.append("series.sharedConventions: object required")
        conventions = {}
    else:
        for key in conventions:
            if key not in CONVENTION_KEYS:
                errs.append(f"series.sharedConventions.{key}: unexpected key")
        for key in ("notation", "recurringExamples", "visual", "pronunciation"):
            if not isinstance(conventions.get(key), str) or not conventions[key].strip():
                errs.append(f"series.sharedConventions.{key}: non-empty string required")
        if conventions.get("appliesTo") != "series":
            errs.append("series.sharedConventions.appliesTo: must be 'series'")
        narrator = conventions.get("narrator")
        if not isinstance(narrator, dict):
            errs.append("series.sharedConventions.narrator: object required")
        else:
            for key in narrator:
                if key not in NARRATOR_KEYS:
                    errs.append(f"series.sharedConventions.narrator.{key}: unexpected key")
            for key in ("voiceId", "voiceName", "notes"):
                val = narrator.get(key)
                if val is not None and (not isinstance(val, str) or not val.strip()):
                    errs.append(f"series.sharedConventions.narrator.{key}: non-empty string or null")

    episodes = data.get("episodes")
    if not isinstance(episodes, list) or not episodes:
        errs.append("series.episodes: non-empty list required")
        episodes = []
    if len(episodes) not in (3, 4) and not (
        isinstance(data.get("episodeCountRationale"), str) and data["episodeCountRationale"].strip()
    ):
        errs.append("series.episodeCountRationale: required when episode count is not the default 3 or 4")

    seen_slugs: set[str] = set()
    primary_owner: dict[str, int] = {}
    by_slug: dict[str, dict] = {}
    orders: list[int] = []
    for idx, ep in enumerate(episodes):
        where = f"episodes[{idx}]"
        if not isinstance(ep, dict):
            errs.append(f"{where}: object required")
            continue
        for key in ep:
            if key not in EPISODE_KEYS:
                errs.append(f"{where}.{key}: unexpected key")
        slug = ep.get("lessonSlug")
        if not isinstance(slug, str) or not SLUG_RE.fullmatch(slug):
            errs.append(f"{where}.lessonSlug: unique lowercase slug required")
            slug = None
        elif slug in seen_slugs:
            errs.append(f"{where}.lessonSlug: duplicate slug {slug!r}")
        if slug:
            seen_slugs.add(slug)
            by_slug[slug] = ep
        order = ep.get("order")
        if not isinstance(order, int) or isinstance(order, bool) or order < 1:
            errs.append(f"{where}.order: positive integer required")
        else:
            orders.append(order)
        for key in ("title", "centralQuestion", "learningOutcome", "workedExample"):
            if not isinstance(ep.get(key), str) or not ep[key].strip():
                errs.append(f"{where}.{key}: non-empty string required")
        if not isinstance(ep.get("completion"), str) or ep["completion"] not in COMPLETIONS:
            errs.append(f"{where}.completion: must be plan, preview, or final")
        if not isinstance(ep.get("status"), str) or ep["status"] not in STATUSES:
            errs.append(f"{where}.status: invalid status {ep.get('status')!r}")
        elif ep["status"] not in ("provisional", "stale"):
            expected = {"planned": "plan", "plan-reviewed": "plan", "previewed": "preview"}.get(ep["status"], "final")
            if ep.get("completion") != expected:
                errs.append(f"{where}.completion: {ep['status']} requires {expected}")
        revision = ep.get("spineRevision")
        if type(revision) is not int or revision < 1:
            errs.append(f"{where}.spineRevision: positive integer required")
        elif spine_rev and (revision > spine_rev or (revision < spine_rev and ep.get("status") != "stale")):
            errs.append(f"{where}.spineRevision: older revisions require stale status, current is {spine_rev}")
        for key in ("planPath", "deliveredVideoPath", "deliveredCaptionsPath", "reviewPath"):
            if key.startswith("delivered") and ep.get("completion") != "final":
                if ep.get(key) is not None:
                    errs.append(f"{where}.{key}: leave null until final delivery")
                continue
            if _safe_rel(ep.get(key)) is None:
                errs.append(f"{where}.{key}: project-relative path required")

    if orders != list(range(1, len(episodes) + 1)):
        errs.append("episodes.order: list episodes in contiguous order from 1")

    # Concept ownership and recall rules
    for idx, ep in enumerate(episodes):
        if not isinstance(ep, dict):
            continue
        where = f"episodes[{idx}]"
        primary = ep.get("primaryConceptIds")
        if not isinstance(primary, list) or not primary or any(not isinstance(x, str) or not x.strip() for x in primary):
            errs.append(f"{where}.primaryConceptIds: non-empty list required")
            primary = []
        if len(set(primary)) != len(primary):
            errs.append(f"{where}.primaryConceptIds: duplicate concept IDs")
        for cid in primary:
            if cid in primary_owner:
                errs.append(f"{where}.primaryConceptIds: {cid!r} already has primary episode {primary_owner[cid] + 1}")
            else:
                primary_owner[cid] = idx
        prereqs = ep.get("prerequisiteEpisodeSlugs")
        if not isinstance(prereqs, list) or any(not isinstance(x, str) or not x.strip() for x in prereqs):
            errs.append(f"{where}.prerequisiteEpisodeSlugs: list of slugs required")
            prereqs = []
        current_slug = ep.get("lessonSlug")
        for pre in prereqs:
            if pre == current_slug:
                errs.append(f"{where}.prerequisiteEpisodeSlugs: episode cannot require itself")
            elif pre not in by_slug:
                errs.append(f"{where}.prerequisiteEpisodeSlugs: unknown slug {pre!r}")
            elif isinstance(ep.get("order"), int) and isinstance(by_slug[pre].get("order"), int) and by_slug[pre]["order"] >= ep["order"]:
                errs.append(f"{where}.prerequisiteEpisodeSlugs: {pre!r} must come before this episode")
        recall = ep.get("recallConceptIds")
        if not isinstance(recall, list) or any(not isinstance(x, str) or not x.strip() for x in recall):
            errs.append(f"{where}.recallConceptIds: list of earlier concept IDs required")
            recall = []
        for cid in recall:
            if primary_owner.get(cid, idx) >= idx:
                errs.append(f"{where}.recallConceptIds: {cid!r} is not taught by an earlier episode")

    # Coverage of spine core concepts when the spine is available
    if spine_doc is not None:
        concepts = {c["id"]: c.get("status") for c in spine_doc["concepts"]
                    if isinstance(c, dict) and isinstance(c.get("id"), str)}
        for cid, status in concepts.items():
            if status == "core" and cid not in primary_owner:
                errs.append(f"primaryConceptIds: spine core concept {cid!r} has no primary teaching episode")
        for cid in primary_owner:
            if concepts.get(cid) not in ("core", "prereq"):
                errs.append(f"primaryConceptIds: {cid!r} must be a core or prerequisite concept")
        edges = spine_doc.get("edges", [])
        if not isinstance(edges, list):
            errs.append("spine.edges: list required")
            edges = []
        for edge in edges:
            if not isinstance(edge, dict) or edge.get("relation") != "requires":
                continue
            src, dst = edge.get("from"), edge.get("to")
            if isinstance(src, str) and isinstance(dst, str) and src in primary_owner and dst in primary_owner:
                if primary_owner[src] > primary_owner[dst]:
                    errs.append(f"primaryConceptIds: prerequisite {src} is taught after {dst}")

    if workspace_root is not None:
        ws = workspace_root.resolve()
        for idx, ep in enumerate(episodes):
            if not isinstance(ep, dict):
                continue
            plan_rel = _safe_rel(ep.get("planPath"))
            if plan_rel:
                try:
                    plan = json.loads((ws / plan_rel).read_text(encoding="utf-8"))
                    if not isinstance(plan, dict):
                        raise ValueError("plan must be an object")
                    meta, ref = plan.get("meta"), plan.get("spineRef")
                    if not isinstance(meta, dict) or meta.get("slug") != ep.get("lessonSlug"):
                        raise ValueError("plan slug differs from lessonSlug")
                    if not isinstance(ref, dict) or type(ref.get("revision")) is not int or ref["revision"] != ep.get("spineRevision"):
                        raise ValueError("plan revision differs from episode revision")
                    if ep.get("status") != "stale":
                        if ref.get("sha256") != spine.get("sha256"):
                            raise ValueError("plan does not pin the shared spine")
                        if ref.get("exportsSha256") != exports_sha:
                            raise ValueError("plan exportsSha256 differs from the shared model")
                        if "depth" in meta and meta["depth"] != data.get("depth"):
                            raise ValueError("plan depth differs from the series")
                        if "entry_profile" in meta and normalize_profile(meta["entry_profile"]) != series_profile:
                            raise ValueError("plan entry_profile differs from the series")
                    for key, expected in (("seriesPath", series_path), ("spinePath", resolved_spine)):
                        if not isinstance(plan.get(key), str) or (ws / plan_rel.parent / plan[key]).resolve() != expected:
                            raise ValueError(f"{key} does not match the manifest")
                except (OSError, ValueError) as exc:
                    errs.append(f"episodes[{idx}].planPath: {exc}")
            if ep.get("completion") == "final":
                for key in ("deliveredVideoPath", "deliveredCaptionsPath"):
                    rel = _safe_rel(ep.get(key))
                    if rel and not (ws / rel).is_file():
                        errs.append(f"episodes[{idx}].{key}: file not found for a final render")
        if any(isinstance(ep, dict) and ep.get("completion") == "final" for ep in episodes):
            index_rel = _safe_rel(data.get("playlistIndex"))
            if index_rel is None or not (ws / index_rel).is_file():
                errs.append("series.playlistIndex: ordered playlist index file required after final delivery")

    return errs


def self_test() -> None:
    root = Path(__file__).resolve().parents[1]
    example = root / "assets" / "series.example.json"
    assert example.is_file(), "series.example.json missing"
    data = json.loads(example.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        series_dir = ws / ".lesson" / data["seriesSlug"]
        spine_dir = series_dir / "spine"
        spine_dir.mkdir(parents=True)
        spine = {
            "version": 1, "slug": data["seriesSlug"], "title": "Series spine",
            "depth": data["depth"], "entry_profile": data["entry_profile"], "revision": 1,
            "entryState": [{"id": "E01", "label": "Basic arithmetic"}],
            "sources": [], "concepts": [
                {"id": "K02", "name": "Sorted order elimination", "status": "core", "sourceStatus": "explicit", "summary": "S", "boundary": "B", "sourceRefs": []},
                {"id": "K03", "name": "Logarithmic bound", "status": "core", "sourceStatus": "explicit", "summary": "S", "boundary": "B", "sourceRefs": []},
            ],
            "edges": [], "symbols": [], "claims": [], "model": {"mode": "none"},
        }
        spine_path = spine_dir / "spine.json"
        spine_path.write_text(json.dumps(spine), encoding="utf-8")
        data["spine"]["sha256"] = sha256_file(spine_path)
        data["spine"]["revision"] = 1
        data["spine"]["exportsPath"] = None
        for ep in data["episodes"]:
            ep["spineRevision"] = 1
            plan = ws / ep["planPath"]
            plan.parent.mkdir(parents=True)
            plan.write_text(json.dumps({
                "meta": {"slug": ep["lessonSlug"]},
                "spineRef": {"revision": 1, "sha256": data["spine"]["sha256"]},
                "seriesPath": f"../../{data['seriesSlug']}/series.json",
                "spinePath": f"../../{data['seriesSlug']}/spine/spine.json",
            }), encoding="utf-8")
        series_path = series_dir / "series.json"
        series_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        errs = validate_series(series_path, workspace_root=ws, spine_path=spine_path)
        assert errs == [], errs

        bad = json.loads(json.dumps(data))
        bad["episodes"][1]["primaryConceptIds"] = ["K02"]
        series_path.write_text(json.dumps(bad), encoding="utf-8")
        dup_errs = validate_series(series_path, workspace_root=ws, spine_path=spine_path)
        assert any("already has primary episode" in e for e in dup_errs), dup_errs

        bad = json.loads(json.dumps(data))
        bad["episodes"][0]["recallConceptIds"] = ["K03"]
        series_path.write_text(json.dumps(bad), encoding="utf-8")
        recall_errs = validate_series(series_path, workspace_root=ws, spine_path=spine_path)
        assert any("not taught by an earlier episode" in e for e in recall_errs), recall_errs

        bad = json.loads(json.dumps(data))
        bad["episodes"][1]["lessonSlug"] = bad["episodes"][0]["lessonSlug"]
        series_path.write_text(json.dumps(bad), encoding="utf-8")
        slug_errs = validate_series(series_path, workspace_root=ws, spine_path=spine_path)
        assert any("duplicate slug" in e for e in slug_errs), slug_errs

        series_path.write_text(json.dumps(data), encoding="utf-8")
        plan.unlink()
        assert any("planPath" in e for e in validate_series(series_path))
        assert validate_series(series_path, spine_path=spine_path) == []
        data["spine"]["revision"] = spine["revision"] = 2
        spine_path.write_text(json.dumps(spine), encoding="utf-8")
        data["spine"]["sha256"] = sha256_file(spine_path)
        series_path.write_text(json.dumps(data), encoding="utf-8")
        assert any("stale" in e for e in validate_series(series_path, spine_path=spine_path))
        for ep in data["episodes"]:
            ep["status"] = "stale"
        series_path.write_text(json.dumps(data), encoding="utf-8")
        assert validate_series(series_path, spine_path=spine_path) == []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("series", nargs="?", type=Path, help="Path to series.json")
    ap.add_argument("--workspace-root", type=Path, help="Project root for checking episode files")
    ap.add_argument("--spine", type=Path, help="Shared spine.json path")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if not args.series:
        ap.error("series path is required unless --self-test is used")
    errs = validate_series(args.series, args.workspace_root, args.spine)
    if errs:
        for e in errs:
            print(f"FAIL: {e}", file=sys.stderr)
        print(f"{len(errs)} failure(s)", file=sys.stderr)
        return 1
    print("PASS: series manifest valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
