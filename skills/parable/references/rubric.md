# Parable v0.3 Lesson & Video-Plan Rubric

Evaluate each candidate against the request, supplied sources, agreed scope/deferrals, effort, depth, `entry_profile`, and modality pack (`Web` or `Video-Plan`). Every run scores **10 dimensions** (`0–5` whole numbers, total `/50`, mean `0.00–5.00`): **Core-7 (`C1–C7`)** plus either **Web Pack (`W1–W3`)** or **Video-Plan Pack (`V1–V3`)**.

Before scoring, build a private reference map from the request and supplied sources (what they teach, assume, contradict, or omit). A concept listed as deferred in the visible boundary section is not missing. Never reward length, decoration, or template compliance by itself.

## Score-ceiling BARS rule

Evaluate each dimension's **3 binary checks (`PASS | FAIL | N/A`)** *before* assigning its integer score. Every integer score obeys this ceiling:

| Score | BARS Meaning | Required Binary Check & Defect Ceiling |
|---|---|---|
| **5** | **Exceptional** — meets every anchor throughout with zero friction. | `3/3 PASS` (ex-`N/A`), `0 HARD_FAULT`, `0 MUST_FIX`, `0 POLISH`. |
| **4** | **Pass / Strong** — sound and usable; only minor localized polish remains. | `3/3 PASS` (ex-`N/A`), `0 HARD_FAULT`, `0 MUST_FIX`, `<= 2 POLISH`. |
| **3** | **Fail / Gaps** — main intent clear, but holds a real fixable defect. | `1 FAIL` OR `>= 1 MUST_FIX`; `0 HARD_FAULT`. Blocks critical gates. |
| **1–2** | **Serious Defect** — mis-teaches, breaks a contract, or fails multiple checks (`2` = localized `HARD_FAULT` or `2 FAIL`; `1` = pervasive). | `>= 2 FAIL` OR `>= 1 HARD_FAULT`. |
| **0** | **Missing / Broken** — requirement absent, unusable, or contradicts goal. | `3/3 FAIL` or dimension absent/broken. |

## Core-7 dimensions (Web & Video)

### C1. Scope & Source Fidelity
- **Checks:** `C1.1` Taught claims match supplied sources or justified gap-fill within research ceiling. `C1.2` Every deferred concept appears in the visible boundary section (zero silent drops). `C1.3` Unresolved source gaps or contradictions are stated honestly.
- **5:** Sound scope; cleanly separates taught, assumed, omitted, and contradictory source material; transparent deferrals; zero detours. **4:** Faithful scope and visible deferrals; at most 1 minor secondary detail could tighten. **3:** One meaningful omission, mild source over-extrapolation, or unnecessary detour (`MUST_FIX`). **1–2:** Silently drops an essential/assessed concept, invents unsupported coverage, or drifts off goal (`HARD_FAULT`). **0:** Ignores request/sources.

### C2. Conceptual Breadth & Completeness
- **Checks:** `C2.1` Every essential concept and prerequisite is explicitly grounded (not only named in a table/list). `C2.2` Load-bearing distinctions, validity conditions, and boundaries appear where they change an answer. `C2.3` Zero surprise concepts appear first in a check or ending.
- **5:** Every essential concept, distinction, condition, and boundary covered cleanly before use. **4:** All core concepts/boundaries covered; at most 1 secondary edge note could be crisper. **3:** Compresses or omits a meaningful distinction, condition, or link (`MUST_FIX`). **1–2:** Omits a core/assessed concept or reduces topic to labels (`HARD_FAULT`). **0:** Core subject absent.

### C3. Depth & Audience Calibration
- **Checks:** `C3.1` Assumed background matches `entry_profile` (`novice`: literacy + arithmetic only, zero unexplained jargon; `advanced`: no expertise-reversal padding). `C3.2` Higher depth adds mechanism, derivation, or failure diagnosis rather than restating basics. `C3.3` Every simplification or omitted proof is labeled with its limit.
- **5:** Exact learner calibration and DOK rigor throughout; every simplification labeled honestly. **4:** Clean calibration across core concepts; at most 1 minor stretch slightly terse or dense. **3:** Key concept too shallow, too advanced, padded by restatement, or carries unlabeled simplification (`MUST_FIX`). **1–2:** Assumes unavailable prerequisites, hides core ideas in jargon, or presents an incomplete/false simplification as complete (`HARD_FAULT`). **0:** Unusable for target learner.

### C4. Accuracy & Verified Spine
- **Checks:** `C4.1` Definitions, formulas, calculations, code, worked values, and answer keys match sources and `spine.json`/`exports.json`. `C4.2` Universal/quantified claims (`always`, `never`, `only`, `equals`, `all`), units, domains, and symbols hold without drift. `C4.3` Analogies and simplifications stay truthful within stated bounds.
- **5:** Zero factual, math, code, notation, or source errors; all conditions stated (`ultra` requires `C4 = 5`). **4:** Accurate throughout; at most 1 minor phrasing/rounding polish that alters no result. **3:** Localized imprecision, missing condition, or mild source misreading not reversing core understanding (`MUST_FIX`). **1–2:** Any false central claim, wrong calculation/answer key, invalid proof, export mismatch, or source contradiction (`HARD_FAULT`). **0:** Pervasively inaccurate.

### C5. Sequencing & Narrative Coherence
- **Checks:** `C5.1` Every prerequisite, term, and symbol arrives before use or testing. `C5.2` Overall conceptual frame precedes any case study or procedure applying it. `C5.3` Every opened curiosity promise, goal, or contrast pays off cleanly.
- **5:** Seamless causal/prerequisite order; frames precede cases; every promise pays off on beat. **4:** Sound sequence throughout; at most 1 minor transition could bridge smoother. **3:** Abrupt jump, brief forward reference, late-framing case study, or soft promise payoff (`MUST_FIX`). **1–2:** Disconnected list, broken prerequisite dependency, or broken central promise (`HARD_FAULT` when reasoning fails). **0:** Incoherent order.

### C6. Concrete Grounding & Intuition
- **Checks:** `C6.1` Every abstract concept has a concrete worked instance, mechanism trace, or visual anchor. `C6.2` Contrasts or non-examples isolate easily confused concepts by one load-bearing difference. `C6.3` Explanations show *why/how* mechanisms behave instead of asserting labels.
- **5:** Every abstraction becomes predictive through sharp instances, contrasts, and transparent mechanisms (uses refutation only for genuine misconceptions, zero fake strawmen). **4:** Core ideas well-grounded; at most 1 minor concept could use a sharper non-example. **3:** Important idea stays asserted or rests on one thin example (`MUST_FIX`). **1–2:** Mostly definitions/procedures without meaning or mechanism. **0:** Pure abstraction.

### C7. Clarity, Voice & Cognitive Load
- **Checks:** `C7.1` **One teaching home:** zero restated definitions, distinctions, or rationale across sections (passes delete test; recaps synthesize or cue retrieval). `C7.2` Names, symbols, and chunking stay consistent and free of filler. `C7.3` Register fits modality: crisp `spec`/`guide` prose for Web; natural **presenter voice** (zero manual stiffness or AI-slop) for Video.
- **5:** Effortless flow; single teaching home; consistent naming; crisp modality register; zero filler. **4:** Clear, non-redundant teaching throughout; at most 1–2 slightly wordy lines. **3:** Repeats a point across sections, includes a restatement recap, mixes names, or drifts stiff/verbose (`MUST_FIX`). **1–2:** Unfollowable without outside help, or repetition/manual stiffness overwhelms meaning. **0:** Unreadable.

## Web Pack (`W1–W3` — Rhapsode lessons)

### W1. Visual & Interactive Representation
- **Checks:** `W1.1` Every diagram and widget serves a clear conceptual purpose and matches text + `exports.json`. `W1.2` Controls update all dependent outputs, captions, and live regions consistently without stale state. `W1.3` Static / no-JS fallback preserves essential understanding.
- **5:** Visuals/controls make mechanisms unmistakably clear; exact export parity; clean static fallback. **4:** Accurate, synced, purposeful visuals/controls; minor spacing/label polish only. **3:** Loosely connected/crowded diagram or secondary control feedback gap (`MUST_FIX`). **1–2:** Misleading visual, wrong widget feedback, boundary-input crash, or broken static fallback (`HARD_FAULT`). **0:** Missing/broken visuals.

### W2. Practice & Transfer
- **Checks:** `W2.1` Checks require **constructive checks** (ICAP >= Constructive) on fresh scenarios rather than verbatim worked examples. `W2.2` Distractors reflect real misconceptions without leaking answers via stem cues. `W2.3` Feedback gives causal diagnosis; written recall/faded tasks require reconstruction.
- **5:** Fresh transfer cases, authentic distractors, causal feedback, and spaced/interleaved retrieval aligned to every capability. **4:** Covers intended capabilities with fresh cases and causal feedback; minor hint/distractor polish. **3:** Tests surface recognition, reuses stock examples, or gives terse non-causal feedback (`MUST_FIX`). **1–2:** Wrong answer key (`HARD_FAULT`), leaked answers, untaught items, or missing practice for essential capability. **0:** Practice absent/broken.

### W3. Usability, Accessibility & Robustness
- **Checks:** `W3.1` Deterministic `check_lesson.py`, offline self-containment (zero external runtime URLs), and zero console errors pass clean. `W3.2` Keyboard navigation, visible focus, ARIA names/live regions, and `prefers-reduced-motion` hold across all controls. `W3.3` WCAG 2.2 contrast and desktop/mobile reflow show zero clipping, overlap, or broken boundary states.
- **5:** Flawless WCAG 2.2 keyboard/focus/contrast/reflow, reduced motion, offline operation, and zero console errors. **4:** Fully accessible, offline-clean, error-free; minor responsive spacing polish only. **3:** Localized keyboard, focus-order, naming, or narrow-viewport friction with workaround (`MUST_FIX`). **1–2:** Keyboard/screen-reader barrier, external network dependency breaking offline use, console errors, or broken layout (`HARD_FAULT`). **0:** Unusable.

## Video-Plan Pack (`V1–V3` — Mimesis Stage 3.5 & Stage 6)

### V1. Hook, Pacing & Presenter Delivery
- **Checks:** `V1.1` Cold Open hits 0–5s hard hook, 5–15s pattern interrupt, 15–30s curiosity promise (zero syllabus announcements). `V1.2` Sentence/WPM contrast, `Delivery` shifts, and 60–90s re-hooks vary cleanly with `<= 35%` dead-air ratio. `V1.3` Resonant ending lands at peak insight (`<= 1.2s` settle; zero *"In conclusion"* telegraphing).
- **5:** Magnetic Cold Open, dynamic vocal/pace contrast, earned tension, and sharp resonant ending. **4:** Strong hook, varied `Delivery` rhythm, healthy dead-air, clean ending; 1–2 lines could tighten. **3:** Slow hook, flat `Delivery` stretch, awkward pop-quiz pause, or lingering ending (`MUST_FIX`). **1–2:** Syllabus open, monotone manual recitation, `> 35%` dead air, or flat summary ending (`MUST_FIX` / `HARD_FAULT` if unwatchable). **0:** No retention arc.

### V2. Clean Frame & Motion Choreography
- **Checks:** `V2.1` Visual state changes occur every 4–7s (zero `> 7s` static droughts) with clear scene continuity. `V2.2` **Clean frame** holds: `chrome: "none"` (zero HUD/progress/clock/badge trays), `>= 35%` negative space, and `onScreen: ""` default when visuals speak. `V2.3` Typography meets 1080p/mobile floor (`>= 28–32px`), clear Squint-Test boss, and zero clipping/overlap/swapped labels on sampled frames.
- **5:** Editorial cinema **clean frame** throughout; 4–7s visual choreography reinforces speech cleanly; crisp hierarchy. **4:** Clean frame holds with zero chrome/text-wall/type defects; 1 minor beat transition polish. **3:** A `> 7s` static drought, `< 35%` breathing room, or light on-screen echo of speech (`MUST_FIX`). **1–2:** Any HUD chrome, boxes-in-boxes cards, text wall duplicating speech, `< 28px` text, swapped labels, or broken transition (`HARD_FAULT`). **0:** Static slides or illegible frames.

### V3. Telemetry, Sync & Honest Modality Readiness
> **Modality honesty boundary:** Text and vision reviewers score `V3` **strictly** on deterministic script/plan/FFmpeg telemetry and sampled still frames. **Voice warmth, prosody, expressiveness, domain pronunciation, subtle TTS/SFX artifacts, and full-motion watch feel stay human-verified.** Any Stage 6 video without logged human listening/watch sign-off caps `V3` at **`4`** and carries status **`PROVISIONAL` (`HUMAN_GATE_PENDING`)**.

- **Checks:** `V3.1` `check_plan.py` passes (`--stage plan` at Stage 3.5; `--stage deliver`, key-leak scan, `ffprobe` parity, and `captions.json`↔`.srt` sync at Stage 6). `V3.2` Audio-mix spec/telemetry holds when narrated: continuous room tone, `<= 2` micro-SFX/scene (`-14` to `-22 dB` under voice); Stage 6 `ebur128` (`-14` to `-16 LUFS`, `<= -1.0 dBTP`, `LRA 4–8 LU` / `<= 10 LU`) and `silencedetect` pass (`N/A` if silent with `soundDesign.mode: "off"`). `V3.3` Caption-mode pixels match (`sidecar` clean pixels + SRT; `burned` floating subtitles, zero trays) AND `HUMAN_GATE_PENDING` or user sign-off is logged truthfully.
- **5:** All deterministic checks, telemetry, sync, and caption pixels pass cleanly; at Stage 6, **explicit human listening & watch sign-off is recorded** (at Stage 3.5, plan-level spec and handoff plan are spotless). **4:** All deterministic checks and telemetry pass; Stage 6 **caps at `4` (`PROVISIONAL`)** while human sign-off is pending (or Stage 3.5 has 1 minor timing/SFX polish). **3:** Structurally valid, but has fixable telemetry/hold drift or incomplete modality disclosure (`MUST_FIX`). **1–2:** Fails `check_plan.py`, key-leak scan, `ffprobe`, LUFS/dBTP, caption-mode pixels, SFX clutter (`> 2`/scene), or fabricates audio-taste approval (`HARD_FAULT`). **0:** Unverified/broken deliverable.

## Severity tiers & 10-code defect vocabulary

Assign **one severity** and **one primary code** to every finding:

- **`HARD_FAULT`:** Blocks pass gate unconditionally; caps dimension at `<= 2`. Must be fixed or refuted with deterministic/source evidence.
- **`MUST_FIX`:** Blocks critical gates (`>= 4`) and all `high`/`ultra` dims; caps dimension at `<= 3`.
- **`POLISH`:** Allows score `4`; blocks only `5` and `ultra >= 48/50`. Deferrable if low-leverage.

| Code | Primary Dims | Defect Scope (Web & Video) |
|---|---|---|
| `FACT` | `C4`, `W1`, `V2` | False claim, math/code/key error, `exports.json` mismatch, swapped label, source contradiction. |
| `SCOPE` | `C1`, `C2`, `C3` | Missing essential capability, silent un-deferred drop, invented claim, wrong `entry_profile` floor. |
| `ORDER` | `C5`, `V1` | Prerequisite used before taught, forward reference, case study before frame, broken promise. |
| `GROUND` | `C6`, `C3` | Asserted abstraction lacking worked instance/contrast, fake strawman, or unlabeled simplification. |
| `LOAD` | `C7`, `V2` | Repeated teaching home (fails delete test), filler, manual/AI-slop prose, or Mayer Redundancy text-wall. |
| `PRACTICE` | `W2`, `V1` | Stock-example/recognition quiz, weak/leaked distractor, non-causal feedback, awkward video pop-quiz. |
| `VISUAL` | `W1`, `V2` | Bad diagram/widget state/fallback; Video HUD chrome, `> 7s` drought, `< 35%` space, `< 28px`, clipping. |
| `ACCESS` | `W3`, `V3` | WCAG 2.2 keyboard/focus/contrast/reflow, offline external URL, console error, caption/SRT/`check_plan.py` fail. |
| `PACING` | `V1`, `C7` | Syllabus Cold Open, monotone `Delivery`, missing re-hooks, `> 35%` dead air, *"In conclusion"* ending. |
| `AUDIO_SPEC` | `V3` | Off-target LUFS/dBTP/LRA, silence pumping, missing room tone, `> 2` SFX/scene, or unlogged human audio gate. |
