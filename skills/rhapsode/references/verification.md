# Verify the lesson (Three-Gate Verification)

Treat `.lesson/<slug>/spine/spine.json`, `exports.json`, and `lesson-plan.md` as executable acceptance criteria. Run all three gates in order and record commands and results in `.lesson/<slug>/html/v<N>/verification.md`. Any failed gate blocks delivery.

## Gate 1. Adaptive model oracle, exports, and verified spine

Run the Stage 3 reference model from its initial state, simulate forward, and keep distinct execution phases separate. Declare `"model_types"` in `exports.json` (`continuous`, `piecewise`, `stochastic`, `discrete_table`, or a combination) and execute every applicable regime:

| Regime | Applies to | Required assertion |
|---|---|---|
| **`R1_NOMINAL`** | All `model_types` | Every worked case, UI preset, and exercise initial state (derived from a legal origin or asserted state invariant). |
| **`R2_BOUNDARY_EXTREMES`** | `continuous`, `piecewise`, `stochastic` (opt `discrete_table`) | Closed endpoints and open-endpoint approaches (2-value BVA). |
| **`R3_THRESHOLD_BRACKET`** | `piecewise` (opt `stochastic` if thresholded) | For every threshold `t`, test `t - eps`, `t`, and `t + eps` (3-value BVA) verifying the declared tie rule at `t`. |
| **`R4_DEGENERATE`** | All `model_types` (where legal) | Zero, empty, singleton, and tied inputs yield finite output (`math.isfinite`) or a documented sentinel. |
| **`R5_INVALID_REJECTION`** | All executable models | Out-of-domain inputs and type-space mismatches (e.g., logits passed as probabilities) raise `ValueError`/`TypeError`. |
| **`R6_METAMORPHIC_INVARIANT`** | `continuous`, `piecewise`, `stochastic` (opt `discrete_table`) | At least two domain-true metamorphic relations (conservation, monotonicity, shift/scale/permutation invariance, or large-`N` convergence). |
| **`P1_CROSS_RUNTIME_PARITY`** | Any lesson with a JS widget | Inlined `<script id="rhapsode-model">` matches `exports.json["test_vectors"]` via exact match (ints/bools/strings) and PEP 485 `isclose` (`rel_tol=1e-9, abs_tol=1e-12` defaults). |

- **Stochastic determinism (`prng_seed`):** When `"stochastic"` is in `model_types`, record integer `prng_seed` and `prng_algorithm` in `exports.json`, isolate RNG state via `random.Random(seed)` (never global `random.seed()`), and avoid `Math.random()` in JS (use a precomputed draw buffer in `exports.json` or a shared verified 32-bit PRNG). Verify distributional claims across a small validation seed set (e.g., 5 seeds) or an analytic bound.
- **Unrounded claims & counterexamples:** Evaluate every computed claim predicate on unrounded operands, verify its declared domain, tolerance, and tie rule, and test at least one discriminating counterexample that flips the verdict (`counterexamplePassed: true`). Check every universal quantifier (**always**, **never**, **only**, **all**) across all active regimes.
- **Source & spine audit:** Have a fresh reviewer with source access audit model rules against the supplied material (or cite each rule to its source yourself and record the gap). Run `python3 scripts/validate_spine.py .lesson/<slug>/spine/spine.json --html <draft.html>` and confirm exit `0`.

## Gate 2. Static HTML checks, prose registers, and semantic audit

Run the deterministic HTML checker and prose register linter first:

```bash
python3 scripts/check_lesson.py <draft.html> \
  --exports .lesson/<slug>/spine/exports.json \
  --spine .lesson/<slug>/spine/spine.json \
  --extract-prose .lesson/<slug>/html/v<N>/extracted-prose.md
```

Then run `clear-guide-writing`'s `lint_style.py --pedantic` on `extracted-prose.md` (or record `prose_lint: skipped` and audit manually if `clear-guide-writing` is not installed). `check_lesson.py` blocks on unknown/missing/empty/stale `data-claim` bindings, missing `prng_seed`, external runtime URLs (while permitting `<a href>` citations and SVG `xmlns`), insufficient static fallback (`< 150` visible words or widgets lacking fallback/`<noscript>`), missing pre-rendered `role="status"`/`aria-live` when widgets exist, and CSS motion lacking `@media (prefers-reduced-motion: reduce)`.

Follow deterministic checks with a complete top-to-bottom read:

- Every taught concept has a grounded passage (matching its ledger pattern), worked case, and boundary before any use or check, with a **single teaching home** and zero redundant restatement.
- The overall frame precedes any case study; recaps add a synthesis, decision rule, or retrieval callback rather than repeating prose.
- Every symbol and metric is defined before use with 1:1 naming consistency; every implication direction and execution phase matches the model.
- Prediction/POE reveals sit outside the prompt's viewport; MCQs have 3–4 plausible distractors with causal feedback; `REFUTATION_POE` concepts include a Two-Tier check; diagrams show the exact states compared in prose.

## Gate 3. WCAG 2.2 real-browser sweep

Open `<draft.html>` in a real browser (Chromium/Playwright or DevTools) and pass all nine blocking checks (**B1–B9**):

| ID | Check | Blocking Pass Criterion |
|---|---|---|
| **B1** | **Offline zero-error load** | `0` console errors, `0` uncaught page errors, `0` failed network requests with offline emulation enabled. |
| **B2** | **Widget parity & sync** | Every preset, mode, min, max, interior sample, and threshold bracket (`t - eps`, `t`, `t + eps`) updates every dependent readout, caption, plot, and `data-claim` clause with zero stale state; `RhapsodeModel` passes `test_vectors` in `page.evaluate()`. |
| **B3** | **Contrast (WCAG 1.4.3 / 1.4.11)** | Normal text `>= 4.5:1`, large text `>= 3:1`, active UI controls/borders/pressed states and meaningful chart marks/arrows `>= 3:1`. |
| **B4** | **320 px reflow & overlap (WCAG 1.4.10)** | At `320x568` and `1280x800`: `scrollWidth <= clientWidth` (zero page-level horizontal scroll), zero clipped text or overlapping SVG labels; wide tables/diagrams scroll only inside their own `overflow-x: auto` + `tabindex="0"` container. |
| **B5** | **Keyboard & focus (WCAG 2.4.11 / 2.4.13)** | Every interactive control is keyboard-reachable and operable, never fully hidden behind sticky bars, and shows a visible focus ring (`>= 2 px` perimeter, `>= 3:1` state contrast); focus moves sensibly if a control disables or rerenders. |
| **B6** | **Target size (WCAG 2.5.8)** | Standalone interactive controls (`button`, `input`, `summary`, tabs, slider thumbs) meet `>= 24x24 CSS px` (or valid WCAG spacing/inline exception). |
| **B7** | **Reduced motion (WCAG 2.3.3)** | Under `prefers-reduced-motion: reduce`, non-essential CSS and JS animations stop cleanly while interactive state updates stay intact. |
| **B8** | **Live status messages (WCAG 4.1.3)** | Control changes and check submissions update a pre-rendered `role="status"` / `aria-live="polite"` node with matching state text without stealing focus. |
| **B9** | **No-JS & print resilience** | With JavaScript disabled, full prose, worked numbers, static widget fallbacks, and `<details>`/`<summary>` answers work cleanly; print preview with JS enabled renders legible, unclipped pages. |

**Advisory craft targets (non-blocking):** Aim for WCAG 1.4.6 AAA contrast (`>= 7:1`) on body prose and math labels, and capture a `375x812` phone screenshot alongside `320x568` and `1280x800`. Mark delivery **provisional** if any required browser check could not run.
