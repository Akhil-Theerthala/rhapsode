# Worked Example: Evidence-First Critique & Adjudication

Use this calibration sample to anchor `POLISH` vs `MUST_FIX` vs `HARD_FAULT`, `>= 3 POLISH` escalation, `C7.1` vs `W2.3` feedback exemption, gate-crossing (`3 vs 4`) adjudication, and the Stage 3.5 vs Stage 6 `V3` cap.

## 1. Sample Technical Critique (Web Pack `W1–W3` — `medium` / `practitioner`)

```markdown
# Parable Critique — v0

- **Reviewer:** `reviewer-a` (reasoning: `medium`) | **Role:** `technical`
- **Modality Pack:** `Web (W1–W3)`
- **Candidate:** `.lesson/binary-search/parable/html/versions/v0/lesson.html`

## 1. Checks Completed & Modality Limits
- **Checks completed:** Source audit against `spine.json` + `exports.json`; reviewed `check_lesson.py` summary (0 errors); inspected interactive widget DOM and `<noscript>` fallback.
- **Checks not completed / limits:** Live screen-reader audio pass not run; verified ARIA roles and focus styles statically.

## 2. Binary Check Matrix (Evaluate Before Scoring)
| Dim | Checks (`PASS` / `FAIL` / `N/A`) | First Evidence Pointer (Required for every `FAIL`) |
|---|---|---|
| C1 | C1.1: PASS · C1.2: PASS · C1.3: PASS | — |
| C2 | C2.1: PASS · C2.2: PASS · C2.3: PASS | — |
| C3 | C3.1: PASS · C3.2: PASS · C3.3: PASS | — |
| C4 | C4.1: PASS · C4.2: PASS · C4.3: PASS | — |
| C5 | C5.1: PASS · C5.2: PASS · C5.3: PASS | — |
| C6 | C6.1: PASS · C6.2: FAIL · C6.3: PASS | `K03` (`REFUTATION_POE`): paragraph above prompt reveals "unsorted input breaks halving" before learner commits prediction. |
| C7 | C7.1: PASS · C7.2: PASS · C7.3: PASS | — *(Note: causal feedback in Check 2 is exempt from `C7.1` delete test.)* |
| W1 | W1.1: PASS · W1.2: PASS · W1.3: PASS | — |
| W2 | W2.1: FAIL · W2.2: PASS · W2.3: PASS | Widget `#mid-explorer` allows clicking "Reveal Trace" with empty prediction field (theater-constructive wrapper). |
| W3 | W3.1: PASS · W3.2: PASS · W3.3: PASS | — *(3 minor spacing/wording polishes -> auto-escalates W3 to 3 / `REVISE_MINOR`.)* |

## 3. Coded Findings (`HARD_FAULT` -> `MUST_FIX` -> `POLISH`)
- **[F1] [MUST_FIX] [GROUND] [C6]** `K03` (`#unsorted-poe`) — **Evidence:** Line 94 states the counterexample result directly above the Predict prompt -> **Consequence:** Learner reads the spoiler instead of activating the misconception -> **Fix:** Move the explanation below the gated Observe step so Prediction -> Observation -> Explanation runs cleanly.
- **[F2] [MUST_FIX] [PRACTICE] [W2]** `#mid-explorer` — **Evidence:** `Reveal Trace` button stays enabled when `<input id="pred-idx">` is blank -> **Consequence:** Learner can click through without predicting against `RhapsodeModel` -> **Fix:** Gate Reveal on a valid integer commitment and evaluate it via `RhapsodeModel.step()`.
- **[F3] [POLISH] [ACCESS] [W3]** `#mid-explorer`, `#check-2`, `#footer-note` — **Evidence:** Three separate narrow-viewport label wraps (`360px`) causing minor crowding (no overlap/clipping) -> **Consequence:** Cumulative mobile visual friction (`>= 3 POLISH` in `W3` caps `W3` at `3` / `REVISE_MINOR`) -> **Fix:** Stack control labels vertically below `480px`.

## 4. Anchored BARS Scores (Derived Strictly from Sections 2–3)
| C1 | C2 | C3 | C4 | C5 | C6 | C7 | W1 | W2 | W3 | Total | Mean | Min | Hard Faults | Verdict |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 5 | 5 | 5 | 5 | 5 | 3 | 5 | 5 | 3 | 3 | 44/50 | 4.40 | 3 | none | REVISE_MINOR |

## 5. Strengths to Preserve
- Clean `data-claim` bindings matching `exports.json` (`C4 = 5`).
- Crisp causal feedback inside Check 2 diagnosing off-by-one midpoint errors (`W2.3`).
```

## 2. Calibration Notes for Coordinators

- **Gate-crossing adjudication (`3 vs 4`):** Suppose `reviewer-b` scored `C7 = 3` (`LOAD`) claiming Check 2's causal feedback repeated Section 2, while `reviewer-a` scored `C7 = 5`. Even though `3 vs 5` (or `3 vs 4`) crosses the `C7 >= 4` critical floor, Step 2 Evidence Audit checks `rubric.md` `C7.1`'s explicit exemption for `W2.3` causal widget feedback, dismisses the false-positive `LOAD` finding with counter-evidence, and lifts `reviewer-b`'s `C7` ceiling back to `4`/`5`.
- **Video-Plan Stage 3.5 vs Stage 6 `V3` cap:**
  - At **Stage 3.5 (`Video-Plan`, pre-TTS)**: a spotless `plan.json` passing `check_plan.py --stage plan` on canonical `.lesson/<slug>/video/plan.json` with clean audio-mix specs and honest handoff earns **`V3 = 5`**.
  - At **Stage 6 (`Video-Render`, post-render)**: even when `qa_video.py --verify`, `narrate.py --scan-leaks`, `check_plan.py --stage deliver`, and contact sheets all pass cleanly, **`V3` caps at `4` (`PROVISIONAL` / `HUMAN_GATE_PENDING`)** until explicit human listening & watch sign-off is logged.
