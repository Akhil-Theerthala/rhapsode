# Verify the lesson

Treat `.lesson/<slug>/spine/spine.json`, `.lesson/<slug>/spine/exports.json`, `.lesson/<slug>/manifest.json`, and `lesson-plan.md` as executable acceptance criteria. Run all three gates in order and record commands and results in `.lesson/<slug>/html/v<N>/verification.md`. Any failed gate blocks delivery.

The reference model, export generation, hash freshness, and spine validity belong to **Episteme**. Rhapsode reuses a verified spine and checks that the draft or live HTML matches it.

## Gate 1. Spine binding, exports, and runtime parity

Confirm the spine is current before testing the HTML:

- `.lesson/<slug>/spine/review.json` has no open blocking checks for `spine.revision`.
- `manifest.json` `spine.sha256` and `spine.revision` match `spine.json`. If the live HTML is stale, verify the replacement draft before clearing the flag.
- For models with exports, check `spineRevision` and the model digest in `exports.json`. For `model.mode: "none"`, omit `--exports` and its path in Gate 2. Computed claims and interactive widgets require exports.
- Claim, source, concept, and symbol IDs used by the lesson exist in `spine.json`.

Run Episteme validation with the HTML to check claim bindings:

```bash
python3 <episteme-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json --html .lesson/<slug>/html/v<N>/draft.html
```

`validate_spine.py` blocks on unknown, hidden, or commented `data-claim` bindings and missing computed claim bindings. Every `data-claim` must match `spine.json` claim IDs.

When a JavaScript widget exists, verify `window.RhapsodeModel` matches `exports.json["test_vectors"]` through exact match for integers, booleans, and strings, and PEP 485 `isclose` (`rel_tol=1e-9, abs_tol=1e-12`) for numbers. Never call `Math.random()` inside `RhapsodeModel`. If a test vector fails, fix the widget or request an Episteme export update; never edit the spine directly.

### HTML contracts

- **`data-widget` contract:** Wrap every interactive widget in a container with `data-widget="<id>"` containing interactive controls paired with real state or output (`<output>`, `role="status"` or `aria-live`, `data-output`, or a widget hook, never a bare dummy button) and a non-empty static fallback (`<noscript>`, `[data-fallback]`, non-empty SVG shapes, or static prose).
- **Register contract:** Every prose block carries one written web register: `data-register="spec|step|guide"`. Interactive chrome may use `data-lint="ignore"`. `spoken` is for video narration and is not used in HTML lessons.
- **Manifest contract:** Keep `.lesson/<slug>/manifest.json` aligned with [manifest.example.json](../assets/manifest.example.json). Record the spine hash and revision behind the HTML deliverable. After Episteme changes the spine, `sync_hashes` marks the modality stale until Rhapsode rebuilds and re-verifies it.

If the HTML uses a new worked number or claim not present in `exports.json`, stop and ask Episteme to export it.

## Gate 2. Static HTML checks, prose registers, and semantic audit

Run the deterministic HTML checker and integrated prose register linter in one pass:

```bash
python3 <rhapsode-dir>/scripts/check_lesson.py .lesson/<slug>/html/v<N>/draft.html \
  --exports .lesson/<slug>/spine/exports.json \
  --spine .lesson/<slug>/spine/spine.json \
  --pedantic
```

`check_lesson.py` automatically discovers `lexis/scripts/lint_style.py` from trusted skill roots: sibling skill directory, `RHAPSODE_SKILLS_DIR`, `LEXIS_LINT`, or user home skill directories. It falls back to the legacy `clear-guide-writing` directory during migration. It never searches the current working directory. Pass `--lint-style` for an explicit path, or `--extract-prose <prose.md>` only when you want a Markdown dump of tagged registers. If neither skill is installed, record `prose_lint: skipped` and audit manually.

When `--spine` is supplied, `check_lesson.py` forwards it to the Lexis linter only when `lint_style.py --help` advertises `--spine`. Older Lexis and legacy `clear-guide-writing` run without it. The spine supplies learner context and terminology review, never proof of factual correctness. Explicit glossary aliases prompt review; intentional synonyms are legitimate.

`--pedantic` advisories are craft notices for author judgment. Review each notice against learner impact and record the decision. They do not fail Gate 2. Hard checker faults and Lexis hard errors exit non-zero and block delivery.

`check_lesson.py` blocks on unknown, missing, empty, hidden, or stale `data-claim` bindings, invalid `exports.json` types, missing `prng_seed`, external runtime URLs, insufficient static fallback, missing pre-rendered `role="status"` or `aria-live`, and CSS motion without a non-empty reduced-motion rule.

Follow deterministic checks with a complete top-to-bottom read:

- Every non-deferred taught concept has a grounded passage matching its `groundingPattern`, a worked case, and a boundary before any use or check.
- Keep a **single teaching home** with zero redundant restatement.
- The overall frame precedes any case study. Recaps add a synthesis, decision rule, or retrieval callback rather than repeated prose.
- Every symbol and metric is defined before use with 1:1 naming consistency.
- Prediction and POE reveals sit outside the prompt's viewport.
- MCQs have 3–4 plausible distractors with causal feedback. Every `REFUTATION_POE` concept has a Two-Tier check.
- Diagrams show the exact states compared in prose.

### Non-HTML deliverables

`check_lesson.py` verifies standalone HTML only and rejects binary files cleanly. For PDF, DOCX, PPTX, or XLSX deliverables:

1. Pass Gate 1 through Episteme validation without `--html`.
2. Lint source prose with `python3 <lexis-dir>/scripts/lint_style.py --pedantic <prose.md>`. Add `--spine .lesson/<slug>/spine/spine.json` when the installed Lexis supports it.
3. Inspect visual, contrast, and accessibility criteria in the exported document.

## Gate 3. WCAG 2.2 real-browser sweep

Open the draft or live HTML in a real browser (Chromium, Playwright, or DevTools) and pass all nine blocking checks:

| ID | Check | Blocking pass criterion |
|---|---|---|
| **B1** | **Offline zero-error load** | Zero console errors, zero uncaught page errors, and zero failed network requests with offline emulation enabled |
| **B2** | **Widget parity and sync** | Every preset, mode, minimum, maximum, interior sample, and threshold bracket (`t - eps`, `t`, `t + eps`) updates every dependent readout, caption, plot, and `data-claim` clause with zero stale state; `window.RhapsodeModel` passes `test_vectors` in `page.evaluate()` |
| **B3** | **Contrast (WCAG 1.4.3 / 1.4.11)** | Normal text `>= 4.5:1`, large text `>= 3:1`, active controls and meaningful chart marks `>= 3:1` |
| **B4** | **320 px reflow and overlap (WCAG 1.4.10)** | At `320x568` and `1280x800`, `scrollWidth <= clientWidth`, zero clipped text or overlapping SVG labels; wide tables scroll only inside their own `overflow-x: auto` + `tabindex="0"` container |
| **B5** | **Keyboard and focus (WCAG 2.4.11 / 2.4.13)** | Every interactive control is keyboard-reachable and operable, never fully hidden behind sticky bars, and shows a visible focus ring (`>= 2 px` perimeter, `>= 3:1` state contrast) |
| **B6** | **Target size (WCAG 2.5.8)** | Standalone interactive controls meet `>= 24x24 CSS px` or a valid spacing or inline exception |
| **B7** | **Reduced motion (WCAG 2.3.3)** | Under `prefers-reduced-motion: reduce`, non-essential CSS and JS animations stop while state updates stay intact |
| **B8** | **Live status messages (WCAG 4.1.3)** | Control changes and check submissions update a pre-rendered `role="status"` or `aria-live="polite"` node without stealing focus |
| **B9** | **No-JS and print resilience** | With JavaScript disabled, full prose, worked numbers, static widget fallbacks, and `<details>` answers work cleanly; print preview renders legible, unclipped pages |

**Advisory craft targets (non-blocking):** Aim for WCAG 1.4.6 AAA contrast (`>= 7:1`) on body prose and math labels, and capture a `375x812` phone screenshot alongside `320x568` and `1280x800`. Mark delivery **provisional** if any required browser check could not run.

## Promotion and delivery

1. Run Gates 1–3 on `.lesson/<slug>/html/v<N>/draft.html`.
2. When all pass, copy the draft to `.lesson/<slug>/html/lesson.html`. This is the single live HTML path for Parable and delivery.
3. Deliver to `lessons/<slug>.<ext>` or the user-named path.
4. Update `manifest.json` `modalities.html`: `artifactPath: "html/lesson.html"`, real `deliveredPath`, `completion: "final"`, current `spineRevision` and `spineSha256`, `stale: false`.
5. After any spine change, check `modalities.html.stale`. Re-run Gates 1–3 before clearing it.
