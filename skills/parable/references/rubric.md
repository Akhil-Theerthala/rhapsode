# Parable Lesson & Video-Plan Rubric

> **Active-pack slicing rule:** Coordinators send each technical reviewer **Core-7 (`C1–C7`) + ONLY the single active modality pack** (`Web Pack W1–W3` **OR** `Video-Plan Pack V1–V3` — never both!). Do **not** send this rubric to `novice-reader` (use the lightweight brief in [reviewer-brief.md](reviewer-brief.md)).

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

**Overall candidate verdict:** `REVISE_MAJOR` if any dimension scores `<= 2` or any confirmed `HARD_FAULT` exists; `REVISE_MINOR` if any dimension scores `3` (including `>= 3 POLISH` escalation) or misses the effort's floor/total gate in [effort.md](effort.md); `ACCEPT` only when every effort gate closes cleanly.

**Operational `POLISH` vs `MUST_FIX` test:** Label a finding `POLISH` only when it refines phrasing, pacing, or visual spacing while leaving comprehension, accuracy, transfer validity, and all 3 binary checks `PASS`. Label it `MUST_FIX` whenever it blurs a distinction/condition, weakens comprehension, or fails a binary check; `>= 3 POLISH` findings in one dimension auto-escalate that dimension to score `3` (`REVISE_MINOR`).

---

## Core-7 dimensions (Shared across Web & Video-Plan)

### C1. Scope & Source Fidelity
- **Checks:** `C1.1` Taught claims match supplied sources or justified gap-fill within the research ceiling. `C1.2` Every deferred concept appears visibly in the boundary/deferral section (zero silent drops). `C1.3` Source gaps or contradictions are stated honestly.
- **5:** Faithful scope; cleanly separates taught, assumed, deferred, and contradictory material. **4:** Faithful scope and visible deferrals; 1–2 localized phrasing polishes. **3:** Meaningful omission, mild over-extrapolation, detour, or `>= 3 POLISH` (`MUST_FIX`). **1–2:** Silently drops an essential/assessed concept, invents unsupported coverage, or drifts off goal (`HARD_FAULT`). **0:** Ignores request/sources.

### C2. Conceptual Breadth & Completeness
- **Checks:** `C2.1` Every essential concept and prerequisite is explicitly taught (beyond bare naming in a list/table). `C2.2` Load-bearing distinctions, validity conditions, and boundaries appear where they change an answer. `C2.3` Every concept tested in a check or ending was grounded earlier.
- **5:** Every essential concept, distinction, condition, and boundary covered cleanly before use. **4:** All core concepts/boundaries covered; 1–2 minor edge notes could tighten. **3:** Compresses or omits a meaningful distinction, condition, or link (`MUST_FIX`). **1–2:** Omits a core/assessed concept or reduces topic to bare labels (`HARD_FAULT`). **0:** Core subject absent.

### C3. Depth & Audience Calibration
- **Checks:** `C3.1` Assumed background matches declared `entry_profile` (`novice` — or unspecified at `ultra`: literacy + arithmetic only, concrete anchor before jargon; `practitioner` or `advanced`/`researcher`: audit rigor at that declared profile, avoiding elementary expertise-reversal padding). `C3.2` Higher depth adds mechanism, derivation, or failure diagnosis rather than restating basics. `C3.3` Every simplification or omitted proof states its validity limit.
- **5:** Exact learner calibration and DOK rigor throughout; every simplification honestly bounded. **4:** Clean calibration across core concepts; 1–2 localized stretches slightly terse or dense. **3:** Key concept too shallow, miscalibrated to `entry_profile`, padded by restatement, or unlabeled simplification (`MUST_FIX`). **1–2:** Assumes unavailable prerequisites, obscures core ideas in unexplained jargon, or presents a false simplification as complete (`HARD_FAULT`). **0:** Unusable for target learner.

### C4. Accuracy & Verified Spine
- **Checks:** `C4.1` Definitions, formulas, calculations, code, worked values, and answer keys match sources and `spine.json`/`exports.json`. `C4.2` Quantified claims (`always`, `only`, `equals`, `all`), units, domains, and symbols hold cleanly without drift. `C4.3` Analogies and simplifications stay truthful within stated bounds.
- **5:** Zero factual, math, code, notation, or source errors; all validity conditions stated (`ultra` requires `C4 = 5`). **4:** Accurate throughout; 1–2 minor wording/rounding polishes altering zero results. **3:** Localized imprecision, missing condition, or mild source misreading not reversing core understanding (`MUST_FIX`). **1–2:** Any false central claim, wrong calculation/answer key, invalid proof, export mismatch, or source contradiction (`HARD_FAULT`). **0:** Pervasively inaccurate.

### C5. Sequencing & Narrative Coherence
- **Checks:** `C5.1` Every prerequisite, term, and symbol arrives before use or testing. `C5.2` Conceptual frame precedes any case study or procedure applying it. `C5.3` Every opened curiosity promise, goal, or contrast pays off cleanly.
- **5:** Seamless causal/prerequisite order; frames precede cases; every promise pays off on beat. **4:** Sound sequence throughout; 1–2 minor transitions could bridge smoother. **3:** Abrupt jump, forward reference, late-framing case study, or soft payoff (`MUST_FIX`). **1–2:** Disconnected list, broken prerequisite dependency, or broken central promise (`HARD_FAULT` when reasoning breaks). **0:** Incoherent order.

### C6. Concrete Grounding & Intuition
- **Checks:** `C6.1` Every abstract concept has a concrete worked instance, mechanism trace, or visual anchor. `C6.2` Contrasts/non-examples isolate confusable concepts by one load-bearing difference; whenever a concept declares `groundingPattern == "REFUTATION_POE"` (or `"refutation_poe"`), the lesson enforces an explicit **Prediction -> Observation -> Explanation** sequence *before* revealing the counter-evidence (zero answer-spoiling prose above the prompt). `C6.3` Explanations show *why/how* mechanisms behave rather than asserting labels.
- **5:** Every abstraction becomes predictive through sharp instances, genuine contrasts/refutations (zero fake strawmen), and transparent mechanisms. **4:** Core ideas well-grounded; 1–2 minor concepts could sharpen a non-example. **3:** Key idea stays asserted, rests on one thin example, or spoils/short-circuits a `REFUTATION_POE` sequence (`MUST_FIX`). **1–2:** Mostly definitions/procedures without mechanism, or dodges required refutation on a central misconception (`HARD_FAULT` if core reasoning fails). **0:** Pure abstraction.

### C7. Clarity, Voice & Cognitive Load
- **Checks:** `C7.1` **One teaching home:** core definitions, distinctions, and rationale are taught once and pass the delete test (recaps synthesize or cue retrieval). **Exemption:** post-attempt causal explanatory feedback on constructive widgets and diagnostic checks (`W2.3`) is explicitly exempt from `C7.1` delete-test cuts. `C7.2` Names, symbols, and chunking stay consistent and filler-free. `C7.3` Register fits modality: crisp `spec`/`guide` prose for Web; natural **presenter voice** (zero manual stiffness or AI-slop) for Video.
- **5:** Effortless flow; single teaching home; consistent naming; crisp modality register; zero filler. **4:** Clear, non-redundant exposition throughout; 1–2 slightly wordy lines. **3:** Restates exposition across sections, adds a restatement recap, mixes names, or drifts stiff/verbose (`MUST_FIX`). **1–2:** Unfollowable without outside help, or repetition/stiffness overwhelms meaning. **0:** Unreadable.

---

## Web Pack (`W1–W3` — Slice ONLY this pack for Rhapsode HTML reviews)

### W1. Visual & Interactive Representation
- **Checks:** `W1.1` Every diagram and widget serves a clear conceptual purpose, matches text + `exports.json`/`RhapsodeModel`, and genuinely lets the learner alter, predict, or inspect the underlying mechanism (zero cosmetic toggles or decorative sliders). `W1.2` Controls update all dependent outputs, captions, and live regions consistently with zero stale state. `W1.3` Static / no-JS fallback (`<noscript>` or `[data-fallback]`) preserves essential understanding.
- **5:** Visuals and mechanism-coupled controls make concepts unmistakably clear; exact export parity; clean static fallback. **4:** Accurate, synced, purposeful visuals/controls; 1–2 spacing/label polishes. **3:** Loosely connected/crowded diagram, decorative control, or secondary feedback gap (`MUST_FIX`). **1–2:** Misleading visual, wrong widget math/feedback, boundary-input crash, or broken static fallback (`HARD_FAULT`). **0:** Missing/broken visuals.

### W2. Practice & Transfer
- **Checks:** `W2.1` Checks and constructive widgets enforce **real constructive commitment** (ICAP >= Constructive): learners must enter a structured prediction, alter parameters to hit a target, or reconstruct a trace evaluated against `RhapsodeModel` / `exports.json` *before* reveal (theater-constructive widgets — cosmetic toggles, sliders with no conceptual question, or always-clickable Reveal beside an optional textarea — fail `W2.1`); `REFUTATION_POE` concepts include a Two-Tier diagnostic check after POE. `W2.2` Distractors reflect real misconceptions on fresh transfer scenarios without leaking answers via stem cues. `W2.3` Post-attempt feedback gives causal diagnosis explaining *why* the learner's commitment succeeded or failed (exempt from `C7.1` delete-test cuts).
- **5:** Fresh transfer cases, gated constructive widgets, authentic distractors, and causal feedback aligned to every capability. **4:** Covers intended capabilities with fresh constructive checks and causal feedback; 1–2 hint/distractor polishes. **3:** Theater-constructive wrapper, recognition-only item, stock-example reuse, missing Two-Tier on `REFUTATION_POE`, or terse non-causal feedback (`MUST_FIX`). **1–2:** Wrong answer key (`HARD_FAULT`), leaked answers, untaught items, or missing practice for an essential capability. **0:** Practice absent/broken.

### W3. Usability, Accessibility & Robustness
- **Checks:** `W3.1` Deterministic `check_lesson.py`, offline self-containment (zero external runtime URLs), and zero console errors pass clean. `W3.2` Keyboard navigation, visible focus, ARIA names/live regions, and non-empty `prefers-reduced-motion` hold across all controls. `W3.3` WCAG 2.2 contrast and desktop/mobile reflow show zero clipping, overlap, or broken boundary states.
- **5:** Flawless WCAG 2.2 keyboard/focus/contrast/reflow, reduced motion, offline operation, and zero console errors. **4:** Accessible, offline-clean, error-free; 1–2 minor responsive spacing polishes. **3:** Localized keyboard, focus-order, naming, or narrow-viewport friction with workaround (`MUST_FIX`). **1–2:** Keyboard/screen-reader barrier, external runtime dependency, console error, or broken layout (`HARD_FAULT`). **0:** Unusable.

---

## Video-Plan Pack (`V1–V3` — Slice ONLY this pack for Mimesis Stage 3.5 / Stage 6 reviews)

> **Stage split:** **Stage 3.5 (`Video-Plan`, pre-TTS)** is audited by Parable on canonical `.lesson/<slug>/video/plan.json` + `script.md` (`check_plan.py --stage plan`). **Stage 6 (`Video-Render`, post-render)** is owned by Mimesis (`qa_video.py`, `narrate.py --scan-leaks`, `check_plan.py --stage deliver`, contact sheets, `ffprobe`/`ebur128`, human sign-off).

### V1. Hook, Pacing & Presenter Delivery
- **Checks:** `V1.1` Cold Open delivers a 0–5s hook, 5–15s pattern interrupt, and 15–30s curiosity promise (opening with tension rather than a syllabus announcement). `V1.2` Sentence/WPM contrast, `Delivery` shifts, and 60–90s re-hooks vary cleanly with `<= 35%` dead-air ratio. `V1.3` Resonant ending lands at peak insight (`<= 1.2s` settle; direct close rather than *"In conclusion"* telegraphing).
- **5:** Magnetic Cold Open, dynamic vocal/pace contrast, earned tension, and sharp resonant ending. **4:** Strong hook, varied `Delivery` rhythm, healthy dead-air, clean ending; 1–2 lines could tighten. **3:** Slow hook, flat `Delivery` stretch, awkward pop-quiz pause, or lingering ending (`MUST_FIX`). **1–2:** Syllabus open, monotone recitation, `> 35%` dead air, or flat summary ending (`MUST_FIX` / `HARD_FAULT` if unwatchable). **0:** No retention arc.

### V2. Clean Frame & Motion Choreography
- **Checks:** `V2.1` Visual state changes occur every 4–7s (zero `> 7s` static droughts) with smooth scene continuity and pre-cue motion. `V2.2` Editorial **clean frame** holds: `chrome: "none"`, `>= 35%` negative space, uncluttered canvas, and `onScreen: ""` whenever visuals carry the meaning. `V2.3` Typography meets 1080p/mobile floor (`>= 28–32px`), clear Squint-Test focal boss, and zero clipping/overlap/swapped labels on sampled frames.
- **5:** Editorial cinema **clean frame** throughout; 4–7s visual choreography reinforces speech; crisp hierarchy. **4:** Clean frame holds with zero chrome/type/overlap defects; 1–2 beat transition polishes. **3:** A `> 7s` static drought, `< 35%` breathing room, or light on-screen echo of speech (`MUST_FIX`). **1–2:** Persistent chrome/HUD, text wall duplicating speech, `< 28px` text, swapped labels, or broken transition (`HARD_FAULT`). **0:** Static slides or illegible frames.

### V3. Telemetry, Sync & Honest Modality Readiness
> **Modality honesty boundary:** Text and vision reviewers score `V3` strictly on deterministic plan/telemetry checks and sampled stills. Voice warmth, prosody, pronunciation nuance, subtle TTS/SFX artifacts, and full-motion watch feel stay human-verified. Any **Stage 6** video without logged human listening/watch sign-off caps `V3` at **`4`** (`PROVISIONAL` / `HUMAN_GATE_PENDING`).

- **Checks:** `V3.1` Deterministic checks pass: `check_plan.py --stage plan` on canonical `.lesson/<slug>/video/plan.json` at Stage 3.5; `check_plan.py --stage deliver`, `narrate.py --scan-leaks`, `qa_video.py --verify`, and `captions.json`<->`.srt` sync at Stage 6. `V3.2` Audio-mix spec holds when narrated: continuous room tone, `<= 2` micro-SFX/scene (`-14` to `-22 dB` under voice); Stage 6 two-pass linear `ebur128` (`-14` to `-18 LUFS`, `<= -1.0 dBTP`) and mode-aware `silencedetect` pass (`N/A` if silent with `soundDesign.mode: "off"`). `V3.3` Caption-mode matches spec (`sidecar` clean pixels + `.srt`; `burned_in` floating subtitles) AND `HUMAN_GATE_PENDING` or user sign-off is logged truthfully.
- **5:** All deterministic checks, telemetry, sync, and caption rules pass cleanly (at Stage 3.5, plan-level spec and handoff are spotless; at Stage 6, **explicit human listening & watch sign-off is recorded**). **4:** Deterministic checks and telemetry pass; Stage 6 **caps at `4` (`PROVISIONAL`)** while human sign-off is pending (or Stage 3.5 has 1–2 minor timing/SFX polishes). **3:** Structurally valid, with fixable timing/hold drift or incomplete modality disclosure (`MUST_FIX`). **1–2:** Fails `check_plan.py`, key-leak scan, `qa_video.py --verify`, caption pixels, SFX clutter (`> 2`/scene), or fabricates audio-taste approval (`HARD_FAULT`). **0:** Unverified/broken deliverable.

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
