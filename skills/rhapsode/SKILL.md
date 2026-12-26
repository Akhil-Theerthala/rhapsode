---
name: rhapsode
description: >-
  Create, edit, or audit one verified interactive technical lesson (HTML
  explainer, study guide, paper walkthrough, or document) from a verified
  Episteme spine.
---

# Rhapsode

Build one coherent, verifiable interactive lesson from a **verified spine** prepared by **Episteme**. Keep a **single teaching home** per concept, **three-register prose**, **constructive checks**, and an **adaptive model oracle**. Keep every delivered artifact self-contained and offline-capable.

Rhapsode owns lesson planning, pedagogy, practice design, HTML build, and web verification. **Episteme** owns the spine, sources, learner settings, reference model, exports, and all factual changes. **Lexis** owns prose registers and lint. Delegate presentation craft through [Design routing](references/design-routing.md). In commands below, `<rhapsode-dir>` is this skill's installed directory and `<episteme-dir>` is the peer `episteme` skill directory.

- **New lesson:** start from a verified spine, then run Stages 1–3 in order.
- **Edit:** inspect the existing lesson, manifest, and spine first. Request spine changes from Episteme, update affected stages, and re-run every gate.
- **Audit:** evaluate the page against Stages 1–3 and report evidence-backed findings without modifying files.

If Episteme is missing, stop and ask the user to install it:

```sh
npx skills add Akhil-Theerthala/rhapsode --skill episteme
```

Do not author or edit the spine in Rhapsode. If a build step exposes a factual or model error, send a correction request to Episteme with the evidence.

## Workspace layout

Store working artifacts inside `.lesson/<slug>/`:

- `.lesson/<slug>/spine/` — `spine.json`, `exports.json`, `model.*`, and `review.json` owned by Episteme. Treat as read-only.
- `.lesson/<slug>/html/v<N>/` — `lesson-plan.md`, `draft.html`, `screenshots/`, `verification.md`. Start at `v0`; increment when refining.
- `.lesson/<slug>/html/lesson.html` — the one canonical live HTML path. Promote a verified draft here before review or delivery. Parable stores immutable copies under `.lesson/<slug>/parable/html/versions/v<N>/lesson.html`.
- `.lesson/<slug>/manifest.json` — workspace pointer matching [manifest.example.json](assets/manifest.example.json). Record `spine.sha256`, `spine.revision`, and `modalities.html.{activeVersion,artifactPath,deliveredPath,parableDir,spineRevision,spineSha256,stale,completion}`.

Publish the completed lesson to `lessons/<slug>.<ext>` (or the path the user names) and record it under `modalities.html.deliveredPath`. Keep working files inside `.lesson/<slug>/`.

## Start from verified material

Load `episteme`. Reuse `.lesson/<slug>/spine/spine.json` when it validates and matches the request. Otherwise ask Episteme to complete its Stages 1–4, including source review, `depth` and `entry_profile`, prerequisite order, reference model, `exports.json`, and `review.json`.

Read from `spine.json`:

- `depth` (`low`, `medium`, `high`) and `entry_profile` (`novice`, `practitioner`, or `advanced`).
- Core, prerequisite, boundary, and deferred concepts.
- Claims, symbols, and `visualHandoff`.

Do not derive target depth or learner background from Parable's review effort.

**Ready when:** `python3 <episteme-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json` exits `0`, `review.json` has no open blocking checks for the current revision, and the manifest records the current spine hash and revision.

## 1. Plan explanations, registers, and constructive checks

Copy [the lesson plan template](assets/lesson-plan.md) to `.lesson/<slug>/html/v<N>/lesson-plan.md` as a concise presentation and practice brief referencing `spine.json` IDs. Keep concept ledgers and claim records inside `spine.json` alone.

- Load `lexis` for **three-register prose**: explanatory narrative in `guide` register (ISO 24495-1 plain language), and definitions, procedures, warnings, and model answers in `spec` / `step` registers (STE-lite).
- Apply [Pedagogy](references/pedagogy.md) to confirm each concept's grounding pattern, enforce a **single teaching home**, and plan zero-re-explanation retrieval and interleaving callbacks.
- Apply [Assessment](references/assessment.md) to design **constructive checks** (ICAP >= Constructive widgets, 3–4 plausible-option MCQs, Two-Tier diagnostics for `REFUTATION_POE` concepts, and written recall or faded tasks) whose initial states are simulated forward through the reference model and exported.
- When `entry_profile` is `novice`, plan concrete anchors before formalism and a connected prerequisite ramp. When `entry_profile` is `advanced`, omit routine ramps to prevent expertise reversal.

If the plan needs a new example or claim that is not in `exports.json`, request an Episteme update before building.

**Ready when:** `lesson-plan.md` is written, every core concept has a grounding pattern, single teaching home, constructive check, and model-derived states in `exports.json`, and the spine revision is unchanged or newly verified.

## 2. Direct the build with Web Adapter routing

Route visual and format work sequentially via [Design routing](references/design-routing.md) using the **Web Adapter**: load `frontend-design` for responsive page identity and interaction states, then `diagram-design` or `anatomy` for explanatory visuals, or the matching format skill for non-HTML deliverables.

Build in `.lesson/<slug>/html/v<N>/draft.html`. Inject `exports.json` values at build time into static HTML and embedded data. For interactive widgets:

- Mark each widget container with `data-widget="<id>"`.
- Isolate pure deterministic math inside `<script id="rhapsode-model">` exposing `window.RhapsodeModel` matching `exports.json["test_vectors"]`.
- Wrap every widget in a constructive task with real controls and live output.
- Provide non-empty static fallbacks (`<noscript>` or `data-fallback`) and native `<details>` disclosures.
- Pre-render `role="status"` / `aria-live` containers and include non-empty `@media (prefers-reduced-motion: reduce)` rules.
- Bind every computed conclusion visibly with `data-claim="<id>"` matching `spine.json` claim IDs.
- Tag prose blocks with `data-register="spec|step|guide"`.

If design work settles a `visualHandoff` for companion videos, ask Episteme to record it in the spine. Do not edit `spine.json` directly.

**Ready when:** every non-deferred concept links to a grounded passage, bound claim, and constructive check, and static fallbacks render complete content without JavaScript.

## 3. Run verification and deliver

Execute the three gates in [Verification](references/verification.md):

1. **Gate 1 (Spine and oracle parity):** Validate the draft or live HTML with Episteme. For widgets, also compare `window.RhapsodeModel` with the exported `test_vectors` using the parity rules in Verification.
   ```bash
   python3 <episteme-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json --html .lesson/<slug>/html/v<N>/draft.html
   ```
2. **Gate 2 (Static HTML and prose):** Run the deterministic HTML checker with integrated prose lint:
   ```bash
   python3 <rhapsode-dir>/scripts/check_lesson.py .lesson/<slug>/html/v<N>/draft.html \
     --exports .lesson/<slug>/spine/exports.json \
     --spine .lesson/<slug>/spine/spine.json \
     --pedantic
   ```
   For `model.mode: "none"`, omit `--exports` and its path. If a lesson needs computed claims or interactive widgets, first ask Episteme for a model and exports.

   `check_lesson.py` looks for `lexis/scripts/lint_style.py` first and falls back to legacy `clear-guide-writing` in trusted skill roots. Pass `--lint-style` for a custom path. If neither is installed, record `prose_lint: skipped` and audit manually.
3. **Gate 3 (WCAG 2.2 browser sweep):** Run all nine blocking checks in Verification. Record the evidence for B1–B9.

Fix every hard fault and repeat affected gates. When every gate passes on the draft, promote it to the canonical live path `.lesson/<slug>/html/lesson.html`, publish to `lessons/<slug>.<ext>`, update `manifest.json` with `artifactPath: "html/lesson.html"`, `completion: "final"`, current `spineRevision` and `spineSha256`, `stale: false`, and log evidence in `.lesson/<slug>/html/v<N>/verification.md`. Report `depth`, `entry_profile`, skills used, spine revision, and verification evidence. Mark delivery **provisional** if any required check could not run.

**Done when:** Gates 1–3 pass or an unrunnable browser check is marked **provisional**, `html/lesson.html` matches the delivered lesson, `manifest.json` records the current spine revision and `modalities.html`, and verification evidence is logged.
