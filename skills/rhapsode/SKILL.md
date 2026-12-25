---
name: rhapsode
description: >-
  Create, edit, or audit one verified interactive technical lesson (HTML or
  document) from papers, slides, notes, or a brief. Builds the verified spine,
  executable reference model, bound claims, and constructive checks.
---

# Rhapsode

Build one coherent, verifiable interactive lesson anchored on a **verified spine**, a **single teaching home** per concept, **three-register prose**, **constructive checks**, and an **adaptive model oracle**. Keep every delivered artifact self-contained and offline-capable.

For a new lesson, execute all six stages in order. For an edit, inspect the existing lesson and spine first, update affected stages, and re-run every gate. For an audit, evaluate the page against all six stages and report evidence-backed findings without modifying the lesson.

This skill owns the **verified spine**, pedagogy, reference model, practice design, and verification. Delegate presentation craft through [Design routing](references/design-routing.md) to the installed design skills.

## Workspace layout

Store every working artifact inside `.lesson/<slug>/`:

- `.lesson/<slug>/spine/` — `spine.json`, `exports.json`, `model.*` (canonical **verified spine**; read-only downstream for `parable` and `mimesis`).
- `.lesson/<slug>/html/v<N>/` — `lesson-plan.md`, `draft.html`, `screenshots/`, `verification.md` (start at `v0`; increment when refining).
- `.lesson/<slug>/manifest.json` — mutable workspace pointer tracking `activeVersion`, `spineSha256`, `exportsSha256`, and delivered output paths.

Write the completed lesson to `lessons/<slug>.<ext>` (or the path the user names) and record it in `manifest.json`. Keep all other working files inside `.lesson/<slug>/`.

## 1. Audit material, depth, and entry profile

Read all supplied material. Inventory what it teaches, assumes, omits, contradicts, or leaves unresolved. Compute lowercase SHA-256 digests for every local source file.

Select the target rigor (`depth`: `low` | `medium` | `high`) and optional starting scaffolding (`entry_profile`: `novice` | `practitioner` | `advanced`) using [Depth](references/depth.md). Cover every essential concept in the supplied scope; defer a concept only when the user explicitly requests a time-boxed subset, and record its deferral reason visibly. Fill blocking gaps from reliable primary sources only.

**Ready when:** Every selected concept serves the goal, every added prerequisite unlocks a named concept, and source boundaries are explicit.

## 2. Author the verified spine

Write `.lesson/<slug>/spine/spine.json` (schema version `1`) holding `entryState`, `sources` (with SHA-256 digests), `concepts` (including each concept's chosen grounding pattern and boundary), `edges` (acyclic `requires`/`causes` DAG plus `contrasts_with`/`example_of`), `symbols` (strict 1:1 symbol-to-quantity bijection with TTS-safe `spokenForm` and `onScreen`), atomic hedged `claims`, and `model` metadata. If a valid `spine.json` already exists for `<slug>`, reuse it instead of re-auditing.

Validate structure, hashes, DAG acyclicity, entry-state grounding, and symbol bijection with:

```bash
python3 scripts/validate_spine.py .lesson/<slug>/spine/spine.json
```

**Ready when:** `validate_spine.py` passes (pre-export) and every taught concept traces back to `entryState` or an explicit assumption.

## 3. Build the adaptive model oracle and export ground truth

Choose a compact set of examples that expose each core relationship. Build the smallest executable model (`.lesson/<slug>/spine/model.py`, or a checked truth table when non-executable) that generates every worked number, diagram value, control preset, and exercise state. Simulate forward from legal initial states and keep distinct execution phases separate.

Apply the **adaptive model oracle** regimes in [Verification](references/verification.md) Gate 1 (`continuous`, `piecewise`, `stochastic` with explicit integer `prng_seed`, `discrete_table`). Audit every model rule against the supplied sources using a fresh reviewer when available; fix any rule error before planning prose.

Export `.lesson/<slug>/spine/exports.json` containing `model_types`, `prng_seed` (when stochastic), `values`, `claims` (unrounded operands, domain, tolerance, tie rule, discriminating counterexample verdict, and canonical factual `clause`), and `test_vectors` (whenever continuous JS widgets are planned). Re-run `python3 scripts/validate_spine.py .lesson/<slug>/spine/spine.json` to confirm bidirectional claim parity, then initialize `.lesson/<slug>/manifest.json` (`activeVersion: "v0"`).

**Ready when:** All applicable Gate 1 assertions and `validate_spine.py` exit `0`, every planned example lives in `exports.json`, and topological concept order is locked.

## 4. Plan explanations, registers, and constructive checks

Copy [the lesson plan template](assets/lesson-plan.md) to `.lesson/<slug>/html/v<N>/lesson-plan.md` as a concise presentation and practice brief referencing `spine.json` IDs (keep the concept ledger and claim records inside `spine.json` alone).

- Load `clear-guide-writing` for **three-register prose**: write explanatory narrative in `guide` register (ISO 24495-1 plain language) and definitions, procedures, warnings, and model answers in `spec` / `step` registers (STE-lite).
- Apply [Pedagogy](references/pedagogy.md) to route each concept to its best grounding pattern (`REFUTATION_POE` strictly when a genuine misconception exists, `CONTRASTING_CASES`, `WORKED_TO_FADED`, or `DIRECT_GROUNDING`), enforce a **single teaching home**, and plan zero-re-explanation retrieval and interleaving callbacks.
- Apply [Assessment](references/assessment.md) to design **constructive checks** (ICAP >= Constructive widgets, 3–4 plausible-option MCQs, Two-Tier diagnostics for `REFUTATION_POE` concepts, and written recall/faded tasks) whose initial states are simulated forward through the model and re-exported.

**Ready when:** Every core concept has a grounding pattern, a **single teaching home**, a **constructive check**, and model-derived states in `exports.json`.

## 5. Direct the build with Web Adapter routing

Route visual and format work sequentially via [Design routing](references/design-routing.md) using the **Web Adapter**: load `frontend-design` for responsive page identity and interaction states, then `diagram-design` or `anatomy` for explanatory visuals (or the matching format skill for non-HTML deliverables). Once palette and visual metaphors settle, optionally record `visualHandoff` in `spine.json` so companion videos carry the same visual identity.

Inject `exports.json` values at build time into static HTML and embedded data. For interactive widgets, isolate pure math inside `<script id="rhapsode-model">` matching `exports.json` `test_vectors`, wrap every widget in a constructive task, provide static non-JS fallbacks and native `<details>` disclosures, pre-render `role="status"` / `aria-live` containers, and include `@media (prefers-reduced-motion: reduce)`. Bind every computed conclusion with `data-claim="<id>"` and tag prose blocks with `data-register="spec|step|guide"`.

**Ready when:** Every `spine.json` concept links to a grounded passage, bound claim, and constructive check, and static fallbacks render complete content without JavaScript.

## 6. Run three-gate verification and deliver

Execute all three gates in [Verification](references/verification.md):

1. **Gate 1 (Oracle & Spine):** `python3 scripts/validate_spine.py .lesson/<slug>/spine/spine.json --html <draft.html>` plus Python-to-JS `isclose` parity on `test_vectors`.
2. **Gate 2 (Static HTML & Prose):** `python3 scripts/check_lesson.py <draft.html> --exports .lesson/<slug>/spine/exports.json --spine .lesson/<slug>/spine/spine.json --extract-prose <prose.md>` followed by `clear-guide-writing`'s `lint_style.py --pedantic` and a full semantic read-through.
3. **Gate 3 (WCAG 2.2 Browser Sweep):** Verify blocking checks B1–B9 (offline load, widget parity, contrast, 320 px reflow, keyboard/focus, 24x24 px targets, reduced motion, live regions, no-JS & print).

Fix every **hard fault** and repeat affected gates. When every gate passes, publish to `lessons/<slug>.<ext>`, update `manifest.json`, and report depth, `entry_profile`, skills used, and verification evidence (mark the delivery **provisional** if any required check could not run).
