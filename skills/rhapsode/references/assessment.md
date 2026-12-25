# Plan constructive checks and transfer

Match every check to the **verified spine** and the promised learner action. If the learner must diagnose failures, present a fresh failure case and ask which condition broke. If the learner must compare methods, present a new case with a meaningful trade-off.

## Enforce the ICAP >= Constructive gate

Classify every interactive widget and check by **observable overt learner behavior** (Chi & Wylie, 2014):

| ICAP Mode | Overt Learner Behavior | Lesson Gate |
|---|---|---|
| **Passive** | Reads prose, views static chart, or watches autoplay animation | Static figure only; never counts as a widget or check |
| **Active** | Drags sliders, clicks preset tabs, hovers tooltips, or steps an animation *without generating an externalized output* | **Insufficient alone**—requires a Constructive Wrapper |
| **Constructive** | Generates an externalized prediction, causal warrant, target configuration, missing step, or fresh-case diagnosis beyond presented text | **Required minimum** for every core widget and check |

Standalone offline HTML lessons cannot natively satisfy true ICAP Interactive (which requires reciprocal constructive turn-taking with a live partner or adaptive conversational tutor). Treat **ICAP >= Constructive** as the honest engineering bar.

### Four approved Constructive Wrappers for HTML widgets

Mark every interactive widget container with `data-widget="<id>"` and pair it with at least one wrapper whose execution/reveal is gated on a non-empty structured learner commitment evaluated against `window.RhapsodeModel` (never an always-clickable Reveal button next to an optional textarea):

1. **Predict-Commit-Test (POE Widget):** Learner commits a predicted value/direction and a brief causal reason before unlocking the run and comparing against computed output.
2. **Target-Constraint Synthesis:** Learner tunes controls to satisfy an unseen quantitative or qualitative invariant (for example, triggering a boundary condition while holding another variable fixed) and confirms why it holds.
3. **Fault-Induction / Boundary Diagnosis:** Learner inspects a misbehaving preset or pushes inputs until an assumption breaks, then identifies which validity condition failed.
4. **Faded-Step Execution Workbench:** Widget reveals intermediate states of a procedure or derivation with one or more steps backward-faded; learner supplies the missing step before advancing.

## Author high-validity checks

- **Prediction / POE:** Require both an outcome prediction and a brief causal warrant before revealing the explanation. Use only concepts already taught, keep the answer outside the prompt's viewport, and let the learner compare their committed prediction against model-verified counter-evidence.
- **Multiple choice (Haladyna et al., 2002):** Write **3–4 plausible options** of parallel grammar and length; use 3 strong options rather than padding a weak fourth filler. Place the central problem in a positive stem (bold and capitalize any unavoidable negative such as **NOT** or **EXCEPT**). Avoid "All of the above" and "None of the above." Rotate keyed positions across checks, keep unique stem phrasing out of only the correct option, and tie every distractor to a plausible misconception with causal feedback explaining why it holds or fails.
- **Two-Tier diagnostic (Treagust, 1988):** Required for every concept grounded with `REFUTATION_POE`. Tier 1 tests the predicted outcome; Tier 2 tests the causal justification using misconception-based distractors. Feedback must distinguish all four states—right+right (mastery), right+wrong (lucky guess or surface rule), wrong+wrong (active misconception), and wrong+right (procedural slip).
- **Written recall and faded completion:** Ask the learner to complete a backward-faded step, reconstruct a mechanism, or apply a rule to a fresh case. Provide writing space before revealing the model answer. Ensure the rubric-backed model answer covers every part of the prompt, lists valid alternatives, and remains independent of adjacent checks.

## Schedule spaced retrieval and interleaving

Map every essential concept and distinction in `spine.json` to at least one teaching block and one **constructive check**. Leave deferred or optional material untested, and build fresh cases instead of changing one digit of the worked example.

Separate **blocked drill** from **spaced retrieval and interleaving**:

- Place at least one **later-section retrieval callback** (at `medium` and `high` depth) that requires recalling an earlier concept on a fresh scenario *without* re-explaining it; link back to its **single teaching home** only inside post-attempt feedback.
- Include at least one **interleaved discrimination set** (at `medium` and `high` depth) mixing 2–4 confusable concepts or methods from earlier sections without section labels, so the learner must first decide *which* rule applies before solving.

## Guard check integrity

Verify every stem against the lesson's declared conditions and include the qualifier that makes the answer unique. Derive every exercise initial state from a legal origin or assert its state invariants, simulate it forward through the Stage 3 model, and export the exact values and model answers into `exports.json`. Ensure every check stays meaningful even after an adjacent answer disclosure has been opened.
