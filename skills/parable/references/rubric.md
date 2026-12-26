# Parable Lesson & Video-Plan Rubric

> **Active-pack slicing rule:** Coordinators send each technical reviewer this Core-7 file plus ONLY the single active modality pack: [rubric-web.md](rubric-web.md) (`W1–W3`) **OR** [rubric-video.md](rubric-video.md) (`V1–V3`), never both. Do **not** send this rubric to `novice-reader` (use the lightweight brief in [reviewer-brief.md](reviewer-brief.md)). Reviewers do not load target skills, Lexis, or Akroasis; the prose criteria below are self-contained.

Evaluate each candidate against the request, supplied sources, agreed scope/deferrals, effort, depth, `entry_profile`, and active modality pack. Every technical review scores **10 dimensions** (`0–5` whole numbers, total `/50`, mean `0.00–5.00`). Before scoring, build a private reference map from the request and sources. Concepts listed in the visible boundary/deferral section count as transparently deferred.

## Closed BARS score-ceiling & verdict table

Evaluate each dimension's **3 binary checks (`PASS | FAIL | N/A`)** *before* assigning its integer score. Every defect-count cell maps deterministically to a score ceiling and dimension verdict (`ACCEPT` | `REVISE_MINOR` | `REVISE_MAJOR`):

| Score | Verdict | Binary Checks & Defect-Count Cell | Operational Meaning |
|---|---|---|---|
| **5** | `ACCEPT` | `3/3 PASS` (ex-`N/A`), `0 HARD_FAULT`, `0 MUST_FIX`, `0 POLISH` | Meets every anchor cleanly with zero friction. |
| **4** | `ACCEPT` *(or `REVISE_MINOR` on `ultra` if `C4` or total `< 48/50`)* | `3/3 PASS` (ex-`N/A`), `0 HARD_FAULT`, `0 MUST_FIX`, **`1–2 POLISH`** | Sound and usable; only 1–2 localized polish items remain. |
| **3** | `REVISE_MINOR` | (`3/3 PASS`, `0 HARD_FAULT`, `0 MUST_FIX`, **`>= 3 POLISH`**) **OR** (`1 FAIL` **OR** `>= 1 MUST_FIX`, with `0 HARD_FAULT`) | Cumulative polish (`>= 3 POLISH` in one dim) or a real localized defect (`MUST_FIX` / `1 FAIL`) blocks critical `>= 4` gates. |
| **1–2** | `REVISE_MAJOR` | `>= 2 FAIL` **OR** `>= 1 HARD_FAULT` (`2` = localized; `1` = pervasive) | Mis-teaches, breaks a contract/gate, or fails multiple checks. |
| **0** | `REVISE_MAJOR` | `3/3 FAIL` or dimension absent/broken | Requirement missing, unusable, or contradicts the goal. |

**Overall candidate verdict:** Use the single acceptance rule in [effort.md](effort.md). A confirmed `HARD_FAULT` or open `MUST_FIX` blocks acceptance at every effort. A score of `3` is `REVISE_MINOR`; each effort's score-3 rule decides whether it blocks.

**Operational `POLISH` vs `MUST_FIX` test:** Label a finding `POLISH` only when it refines phrasing, pacing, or visual spacing while leaving comprehension, accuracy, transfer validity, and all 3 binary checks `PASS`. Label it `MUST_FIX` whenever it blurs a distinction or condition, weakens comprehension, or fails a binary check. `>= 3 POLISH` findings in one dimension escalate that dimension to score `3` (`REVISE_MINOR`).

**Creative defaults vs mandatory checks:** Timing, composition, and style targets labeled "default" are creative defaults, not mandatory rules. A reviewer may prefer a deviation, but must not issue `HARD_FAULT` or `MUST_FIX` for a departure from a creative default unless it harms accuracy, accessibility, comprehension, or the stated learning goal. Every such finding must explain how the deviation affects learning and why the default would teach better in this case. Mandatory checks are binary checks, verified facts, accessibility floors, clean-frame contract, caption mode, and deterministic gates.

---

## Core-7 dimensions (Shared across Web & Video-Plan)

### C1. Scope & Source Fidelity
- **Checks:** `C1.1` Taught claims match supplied sources or justified gap-fill within the research ceiling. `C1.2` Every deferred concept appears visibly in the boundary/deferral section (zero silent drops). `C1.3` Source gaps or contradictions are stated honestly.
- **5:** Faithful scope; cleanly separates taught, assumed, deferred, and contradictory material. **4:** Faithful scope and visible deferrals; 1–2 localized phrasing polishes. **3:** Meaningful omission, mild over-extrapolation, detour, or `>= 3 POLISH` (`MUST_FIX`). **1–2:** Silently drops an essential/assessed concept, invents unsupported coverage, or drifts off goal (`HARD_FAULT`). **0:** Ignores request/sources.

### C2. Conceptual Breadth & Completeness
- **Checks:** `C2.1` Every essential concept and prerequisite is explicitly taught (beyond bare naming in a list/table). `C2.2` Load-bearing distinctions, validity conditions, and boundaries appear where they change an answer. `C2.3` Every concept tested in a check or ending was grounded earlier.
- **5:** Every essential concept, distinction, condition, and boundary covered cleanly before use. **4:** All core concepts/boundaries covered; 1–2 minor edge notes could tighten. **3:** Compresses or omits a meaningful distinction, condition, or link (`MUST_FIX`). **1–2:** Omits a core/assessed concept or reduces topic to bare labels (`HARD_FAULT`). **0:** Core subject absent.

### C3. Depth & Audience Calibration
- **Checks:** `C3.1` Assumed background matches declared `entry_profile` (`novice`: literacy and arithmetic only with a concrete anchor before jargon; `practitioner`: adjacent fluency with brief refreshers for blocking gaps; `advanced`: audit rigor without elementary expertise-reversal padding; legacy aliases `course_baseline` and `researcher` normalize to their target value). `C3.2` Higher `depth` adds mechanism, derivation, or failure diagnosis rather than restating basics; review effort never changes depth. `C3.3` Every simplification or omitted proof states its validity limit.
- **5:** Exact learner calibration and DOK rigor throughout; every simplification honestly bounded. **4:** Clean calibration across core concepts; 1–2 localized stretches slightly terse or dense. **3:** Key concept too shallow, miscalibrated to `entry_profile`, padded by restatement, or unlabeled simplification (`MUST_FIX`). **1–2:** Assumes unavailable prerequisites, obscures core ideas in unexplained jargon, or presents a false simplification as complete (`HARD_FAULT`). **0:** Unusable for target learner.

### C4. Accuracy & Verified Spine
- **Checks:** `C4.1` Definitions, formulas, calculations, code, worked values, and answer keys match sources and `spine.json`/`exports.json`. `C4.2` Quantified claims (`always`, `only`, `equals`, `all`), units, domains, and symbols hold cleanly without drift. `C4.3` Analogies and simplifications stay truthful within stated bounds. Edits preserve original meaning: numbers, qualifiers, quantifiers, negation, scope, assumptions, causes, and uncertainty.
- **5:** Zero factual, math, code, notation, or source errors; all validity conditions stated (`ultra` requires `C4 = 5`). **4:** Accurate throughout; 1–2 minor wording/rounding polishes altering zero results. **3:** Localized imprecision, missing condition, or mild source misreading not reversing core understanding (`MUST_FIX`). **1–2:** Any false central claim, wrong calculation/answer key, invalid proof, export mismatch, or source contradiction (`HARD_FAULT`). **0:** Pervasively inaccurate.

### C5. Sequencing & Narrative Coherence
- **Checks:** `C5.1` Every prerequisite, term, and symbol arrives before use or testing. `C5.2` Conceptual frame precedes any case study or procedure applying it. `C5.3` Every opened curiosity promise, goal, or contrast pays off cleanly.
- **5:** Seamless causal/prerequisite order; frames precede cases; every promise pays off on beat. **4:** Sound sequence throughout; 1–2 minor transitions could bridge smoother. **3:** Abrupt jump, forward reference, late-framing case study, or soft payoff (`MUST_FIX`). **1–2:** Disconnected list, broken prerequisite dependency, or broken central promise (`HARD_FAULT` when reasoning breaks). **0:** Incoherent order.

### C6. Concrete Grounding & Intuition
- **Checks:** `C6.1` Every abstract concept has a concrete worked instance, mechanism trace, or visual anchor. `C6.2` Contrasts/non-examples isolate confusable concepts by one load-bearing difference; whenever a concept declares `groundingPattern == "REFUTATION_POE"` (or `"refutation_poe"`), the lesson enforces an explicit **Prediction -> Observation -> Explanation** sequence *before* revealing the counter-evidence (zero answer-spoiling prose above the prompt). `C6.3` Explanations show *why/how* mechanisms behave rather than asserting labels.
- **5:** Every abstraction becomes predictive through sharp instances, genuine contrasts/refutations (zero fake strawmen), and transparent mechanisms. **4:** Core ideas well-grounded; 1–2 minor concepts could sharpen a non-example. **3:** Key idea stays asserted, rests on one thin example, or spoils/short-circuits a `REFUTATION_POE` sequence (`MUST_FIX`). **1–2:** Mostly definitions/procedures without mechanism, or dodges required refutation on a central misconception (`HARD_FAULT` if core reasoning fails). **0:** Pure abstraction.

### C7. Clarity, Voice & Cognitive Load
- **Checks:** `C7.1` **One teaching home:** core definitions, distinctions, and rationale are taught once and pass the delete test (recaps synthesize or cue retrieval). **Exemption:** post-attempt causal explanatory feedback on constructive widgets and diagnostic checks (`W2.3`) is explicitly exempt from `C7.1` delete-test cuts. `C7.2` Names, symbols, and chunking stay consistent and filler-free. `C7.3` Register fits modality: Web prose uses written `guide`, `spec`, and `step` registers with hard lint errors fixed. Video spoken lines use natural **presenter voice** that a listener can follow on one hearing without the screen.
- **5:** Effortless flow; single teaching home; consistent naming; crisp modality register; spoken lines land on first hearing; zero filler. **4:** Clear, non-redundant exposition throughout; 1–2 slightly wordy lines. **3:** Restates exposition across sections, adds a restatement recap, mixes names, or spoken lines need a replay to follow (`MUST_FIX`). **1–2:** Unfollowable without outside help, or repetition/stiffness overwhelms meaning. **0:** Unreadable.

---

## Modality packs (load active pack only)

- **Web (`W1–W3`):** Load [rubric-web.md](rubric-web.md) for Rhapsode HTML reviews.
- **Video (`V1–V3`):** Load [rubric-video.md](rubric-video.md) for Mimesis Stage 3.5 or Stage 6 reviews.

---

## Severity tiers & 10-code defect vocabulary

| Code | Primary Dims | Defect Scope (Web & Video-Plan) |
|---|---|---|
| `FACT` | `C4`, `W1`, `V2` | False claim, math/code/key error, `exports.json` mismatch, swapped label, source contradiction. |
| `SCOPE` | `C1`, `C2`, `C3` | Missing essential capability, silent un-deferred drop, invented claim, wrong `entry_profile` floor. |
| `ORDER` | `C5`, `V1` | Prerequisite used before taught, forward reference, case study before frame, broken promise. |
| `GROUND` | `C6`, `C3` | Asserted abstraction lacking worked instance/contrast, fake strawman, spoiled/dodged `REFUTATION_POE`, unlabeled simplification. |
| `LOAD` | `C7`, `V2` | Repeated exposition (fails delete test, excluding `W2.3` causal feedback), filler, manual/AI-slop prose, or Mayer Redundancy text-wall. |
| `PRACTICE` | `W2`, `V1` | Theater-constructive widget, recognition-only quiz, stock example, leaked distractor, non-causal feedback, awkward video pop-quiz. |
| `VISUAL` | `W1`, `V2` | Cosmetic/broken widget or fallback; Video chrome/HUD, `> 7s` drought, `< 35%` space, `< 28px`, clipping. |
| `ACCESS` | `W3`, `V3` | WCAG 2.2 keyboard/focus/contrast/reflow, external runtime URL, console error, caption/SRT/`check_plan.py` fail. |
| `PACING` | `V1`, `C7` | Syllabus Cold Open, monotone `Delivery`, missing re-hooks, `> 35%` dead air, *"In conclusion"* ending. |
| `AUDIO_SPEC` | `V3` | Off-target LUFS/dBTP/LRA, non-linear loudnorm pumping, missing room tone, `> 2` SFX/scene, unlogged human audio gate. |

## Series Pack (complete playlist review)

An Epos playlist uses the dedicated [Series review](series-review.md) checks `SR1–SR5`: cross-episode prerequisites, concept ownership and non-repetition, difficulty progression, promises and final learning goal, and shared conventions with production state. Use the same severity vocabulary and the single acceptance rule in [effort.md](effort.md).
