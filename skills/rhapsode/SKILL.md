---
name: rhapsode
description: >-
  Create, edit, or audit one verified interactive technical lesson (HTML
  explainer, study guide, paper walkthrough, or document) from papers, slides,
  notes, or a brief.
---

# Rhapsode

Build one coherent, verifiable interactive lesson anchored on a **verified spine**, a **single teaching home** per concept, **three-register prose**, **constructive checks**, and an **adaptive model oracle**. Keep every delivered artifact self-contained and offline-capable.

For a new lesson, execute all six stages in order. For an edit, inspect the existing lesson and spine first, update affected stages, and re-run every gate. For an audit, evaluate the page against all six stages and report evidence-backed findings without modifying the lesson.

This skill owns the **verified spine**, pedagogy, reference model, practice design, and verification. Delegate presentation craft through [Design routing](references/design-routing.md) to the installed design skills. In commands below, `<rhapsode-dir>` is this skill's installed directory and `<clear-guide-writing-dir>` is the peer `clear-guide-writing` skill directory when installed.

## Workspace layout

Store every working artifact inside `.lesson/<slug>/`:

- `.lesson/<slug>/spine/` — `spine.json`, `exports.json`, `model.*` (canonical **verified spine**; read-only downstream for `parable` and `mimesis`).
- `.lesson/<slug>/html/v<N>/` — `lesson-plan.md`, `draft.html`, `screenshots/`, `verification.md` (start at `v0`; increment when refining).
- `.lesson/<slug>/manifest.json` — unified workspace pointer following [manifest.example.json](assets/manifest.example.json) (`schemaVersion`, `slug`, `updatedAt`, `spine.{path,exportsPath,sha256}`, and `modalities.{html,video}` tracking `activeVersion`, artifact/plan paths, delivered paths, and `parableDir`).

Write the completed lesson to `lessons/<slug>.<ext>` (or the path the user names) and record it under `modalities.html.deliveredPath` in `manifest.json`. Keep all other working files inside `.lesson/<slug>/`.

## 1. Audit material, depth, and entry profile

Read all supplied material. Inventory what it teaches, assumes, omits, contradicts, or leaves unresolved. Compute lowercase SHA-256 digests for every local source file.

Select target rigor (`depth`: `low` | `medium` | `high`) and optional starting scaffolding (`entry_profile`: `novice` | `practitioner` | `advanced`) using [Depth](references/depth.md). Cover every essential concept in the supplied scope; defer a concept only when the user explicitly requests a time-boxed subset, and record its `deferReason` visibly. Fill blocking gaps from reliable primary sources only.

**Ready when:** Local source SHA-256 digests, `depth`, `entry_profile`, concept scope, and any user-requested deferrals are recorded with explicit source boundaries.

## 2. Author the verified spine

Write `.lesson/<slug>/spine/spine.json` (schema version `1`, matching [spine.example.json](assets/spine.example.json)) holding `entryState`, `sources` (with SHA-256 digests), `concepts` (including `groundingPattern`: `REFUTATION_POE` | `CONTRASTING_CASES` | `WORKED_TO_FADED` | `DIRECT_GROUNDING` and `boundary`), `edges` (acyclic `requires`/`causes` DAG plus `contrasts_with`/`example_of`), `symbols` (strict 1:1 symbol-to-quantity bijection with TTS-safe `spokenForm` and `onScreen`), atomic hedged `claims`, and `model` metadata. If a valid `spine.json` already exists for `<slug>`, reuse it instead of re-auditing.

Validate structure, hashes, DAG acyclicity, entry-state grounding, and symbol bijection before model export with:

```bash
python3 <rhapsode-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json --pre-export
```

**Ready when:** `validate_spine.py --pre-export` exits `0` and every non-deferred taught concept traces back to `entryState` or an explicit assumption.

## 3. Build the adaptive model oracle and export ground truth

Choose a compact set of examples exposing each core relationship. Build the smallest executable model (`.lesson/<slug>/spine/model.py`, or a checked truth table when non-executable) generating every worked number, diagram value, control preset, and exercise state. Simulate forward from legal initial states and keep distinct execution phases separate.

Apply the **adaptive model oracle** regimes in [Verification](references/verification.md) Gate 1 (`continuous`, `piecewise`, `stochastic` with explicit integer `prng_seed`, `discrete_table`, `state_machine`, `graph_structural`). Audit every model rule against the supplied sources using a fresh reviewer when available; fix any rule error before planning prose.

Export `.lesson/<slug>/spine/exports.json` following [exports.example.json](assets/exports.example.json) (`version`, `spineSlug`, `modelSha256`, `model_types`, `prng_seed`, `values`, `claims` with `passed`, `rendered`, `counterexamplePassed`, and canonical factual `clause`, plus `test_vectors` whenever any JS widget is planned). Sync digests and confirm bidirectional parity, then initialize `.lesson/<slug>/manifest.json` from [manifest.example.json](assets/manifest.example.json):

```bash
python3 <rhapsode-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json --sync-hashes
```

**Ready when:** All applicable Gate 1 assertions and `validate_spine.py` exit `0`, every planned example lives in `exports.json`, `manifest.json` is initialized, and topological concept order is locked.

## 4. Plan explanations, registers, and constructive checks

Copy [the lesson plan template](assets/lesson-plan.md) to `.lesson/<slug>/html/v<N>/lesson-plan.md` as a concise presentation and practice brief referencing `spine.json` IDs (keep the concept ledger and claim records inside `spine.json` alone).

- Load `clear-guide-writing` for **three-register prose**: write explanatory narrative in `guide` register (ISO 24495-1 plain language) and definitions, procedures, warnings, and model answers in `spec` / `step` registers (STE-lite).
- Apply [Pedagogy](references/pedagogy.md) to confirm each concept's grounding pattern (`REFUTATION_POE` strictly when a genuine misconception exists, `CONTRASTING_CASES`, `WORKED_TO_FADED`, or `DIRECT_GROUNDING`), enforce a **single teaching home**, and plan zero-re-explanation retrieval and interleaving callbacks.
- Apply [Assessment](references/assessment.md) to design **constructive checks** (ICAP >= Constructive widgets, 3–4 plausible-option MCQs, Two-Tier diagnostics for `REFUTATION_POE` concepts, and written recall/faded tasks) whose initial states are simulated forward through the model and re-exported.

**Ready when:** `lesson-plan.md` is written, every core concept has a grounding pattern, single teaching home, constructive check, and model-derived states in `exports.json`, and `validate_spine.py --sync-hashes` exits `0`.

## 5. Direct the build with Web Adapter routing

Route visual and format work sequentially via [Design routing](references/design-routing.md) using the **Web Adapter**: load `frontend-design` for responsive page identity and interaction states, then `diagram-design` or `anatomy` for explanatory visuals (or the matching format skill for non-HTML deliverables). Once palette and visual metaphors settle, optionally record canonical `visualHandoff` (`theme`, `palette`, `typography`, `symbolRoles`, `metaphors`) in `spine.json` so companion videos carry the same visual identity.

Inject `exports.json` values at build time into static HTML and embedded data. For interactive widgets, mark each widget container with `data-widget="<id>"`, isolate pure deterministic math inside `<script id="rhapsode-model">` exposing `window.RhapsodeModel` matching `exports.json["test_vectors"]`, wrap every widget in a constructive task with real controls + live output, provide non-empty static fallbacks (`<noscript>` or `data-fallback`) and native `<details>` disclosures, pre-render `role="status"` / `aria-live` containers, and include non-empty `@media (prefers-reduced-motion: reduce)` rules. Bind every computed conclusion visibly with `data-claim="<id>"` (matching `spine.json` `claim.id`) and tag prose blocks with `data-register="spec|step|guide"`.

**Ready when:** Every non-deferred `spine.json` concept links to a grounded passage, bound claim, and constructive check, and static fallbacks render complete content without JavaScript.

## 6. Run three-gate verification and deliver

Execute all three gates in [Verification](references/verification.md):

1. **Gate 1 (Oracle & Spine):** `python3 <rhapsode-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json --html <draft.html>` plus Python-to-JS `isclose` parity on `window.RhapsodeModel` against `test_vectors`.
2. **Gate 2 (Static HTML & Prose):** `python3 <rhapsode-dir>/scripts/check_lesson.py <draft.html> --exports .lesson/<slug>/spine/exports.json --spine .lesson/<slug>/spine/spine.json --pedantic` (auto-invokes `<clear-guide-writing-dir>/scripts/lint_style.py` directly on `<draft.html>` from trusted skill roots; pass `--lint-style <clear-guide-writing-dir>/scripts/lint_style.py` if installed outside standard home/sibling paths) followed by a full semantic read-through.
3. **Gate 3 (WCAG 2.2 Browser Sweep):** Verify blocking checks B1–B9 (offline load, widget parity, contrast, 320 px reflow, keyboard/focus, 24x24 px targets, reduced motion, live regions, no-JS & print).

Fix every **hard fault** and repeat affected gates. When every gate passes, publish to `lessons/<slug>.<ext>`, update `manifest.json`, and report depth, `entry_profile`, skills used, and verification evidence (mark the delivery **provisional** if any required check could not run).

**Done when:** Gates 1–3 pass (or any unrunnable browser check is explicitly marked **provisional**), `lessons/<slug>.<ext>` is written, `manifest.json` records synced `spine.sha256` and `modalities.html`, and verification evidence is logged in `.lesson/<slug>/html/v<N>/verification.md`.
