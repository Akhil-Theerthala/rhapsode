# Generation 3 Critique, Real-World Research Synthesis, Ablation Audit, and Final Skill v4 Action Plan

## 1. Generation 2 vs. Generation 3 Evaluation Results

### 1.1 Deterministic Metrics (Validator v3, Pass Threshold >= 95.0, Zero Criticals)

| Cohort | Validator v3 Mean | Pass Rate | Mean Words | Distinct Accent Hues | Min WCAG Ratio | SVG Geom Errors | `.innerText` Bugs | Atomic STE Violations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gen 0 (Baseline)** (`cohort-alpha/`) | 64.5 / 100 | 0 / 5 | 2,446 | 3 / 5 | 5.47:1 | 0 | 0 | 0 (untagged) |
| **Gen 1 (Skill v1)** (`cohort-beta/`) | 86.2 / 100 | 0 / 5 | 2,116 | 5 / 5 | 14.61:1 | 0 | 5 | 6 |
| **Gen 2 (Skill v2)** (`cohort-gamma/`) | 98.3 / 100 | 5 / 5 | 2,180 | **5 hex / 1 hue (all teal)** | 5.98:1 | 1 | 1 | 5 |
| **Gen 3 (Skill v3)** (`cohort-delta/`) | **100.0 / 100** | **5 / 5** | **2,116** | **5 / 5 distinct** | **7.09:1 (AAA)** | **0** | **0** | **0** |

*Palette anti-anchoring verification:* Every Gen 3 file adopted its exact discipline palette from the 6-Domain WCAG Matrix (`#1d4e89` Blueprint Navy for Electronics, `#881337` Arterial Burgundy for Medicine, `#5b21b6` Plum Indigo for Psychology, `#312e81` Cobalt for Distributed Systems, `#1e3a5f` Editorial Navy for Finance), eliminating the Gen 2 teal monoculture completely while cutting mean word count slightly below Gen 2 (`2,116` vs `2,180` words).

### 1.2 Dual-Pass Blinded Comparative Review (Gen 2 vs. Gen 3, `Gemini Carbon (High)`)

Pairs were anonymized in `scratch/review-g3/` with randomized `docA`/`docB` assignments. Pass 1 (`ea67564c`) read `docA` before `docB`; Pass 2 (`fa2151c0`) read `docB` before `docA`. Neither critic accessed any file in the skill repo.

| Topic | Blinding Key | Pass 1 (Gen 2 vs Gen 3) | Pass 2 Swapped (Gen 2 vs Gen 3) | Consensus Mean (Gen 2 vs Gen 3) | Delta | Outcome |
|---|---|---:|---:|---:|---:|---|
| 1. Electronics (`buck-converter`) | `docA`=G3, `docB`=G2 | 18 vs **25** | 20 vs **26** | 19.0 vs **25.5** | **+6.5** | **Gen 3 WIN** |
| 2. Medicine (`raas-blood-pressure`) | `docA`=G2, `docB`=G3 | 21 vs **24** | 21 vs **24** | 21.0 vs **24.0** | **+3.0** | **Gen 3 WIN** |
| 3. Psychology (`signal-detection-theory`) | `docA`=G3, `docB`=G2 | 18 vs **27** | 23 vs **28** | 20.5 vs **27.5** | **+7.0** | **Gen 3 WIN** |
| 4. Distributed Systems (`raft-split-brain`) | `docA`=G2, `docB`=G3 | 20 vs **24** | 19 vs **28** | 19.5 vs **26.0** | **+6.5** | **Gen 3 WIN** |
| 5. Finance (`accrual-vs-cashflow`) | `docA`=G3, `docB`=G2 | 22 vs **27** | 24 vs **27** | 23.0 vs **27.0** | **+4.0** | **Gen 3 WIN** |
| **Overall (5 topics, max 30)** | — | **19.8 vs 25.4** | **21.4 vs 26.6** | **20.6 vs 26.0** | **+5.4** | **5 Wins, 0 Ties, 0 Losses** |

**Key takeaway:** Second straight 5–0 blinded sweep with **zero order flips** (`Gemini Helium (Medium)` reaching **27.5/30** on Psychology, **27.0/30** on Finance, **26.0/30** on Distributed Systems, **25.5/30** on Electronics, and **24.0/30** on Medicine).

---

## 2. Generation 3 Defect Clusters (Final Polish Targets for v4)

1. **Cluster 1 — Multiple-Choice "Option B" Position Bias, 3-Option Shortcuts & Missing Free-Recall Commit Boxes**
   - Across all 13 MC items in the 5 Gen 3 winners, **9 of 13 (69%)** placed the correct key at option `b`, 3 at `a`, 1 at `c`, and **0 at `d`** (`raft-split-brain`: `b, b, b`; `raas-blood-pressure`: `b, b` with only 3 options).
   - `buck-converter.html` omitted `<textarea>` boxes on both `[data-quiz="recall"]` prompts so learners clicked "Show model answer" without committing an answer first.
   - Several MC stems reused the exact anchor numbers from the table/example directly above instead of fresh transfer inputs.

2. **Cluster 2 — Missing Human-Operator State Transitions & Daemon-vs-Human Mixing in Recovery Checklists**
   - `buck-converter.html` Phase 1 energizes the 12 V supply, then Phase 2 immediately instructs `"replace R_bot / R_top / shorted switch"` without an explicit numbered power-off + capacitor-discharge step inside the `<ol>` (power-off sat only inside the `CAUTION` banner).
   - `signal-detection-theory.html` Step 6 uses `midpoint` and `σ` in Step 7 without an earlier numbered step recording `midpoint` and `σ`.
   - `raft-split-brain.html` Step 6 line 931 tells a human operator to `"send an AppendEntries heartbeat"` (an internal daemon RPC rather than a human verification/network-restore action).

3. **Cluster 3 — Synchronized SVG Coordinates, Stacked-Bar Occlusion, KVL Consistency & Pixel-Coordinate Caption Leaks**
   - `signal-detection-theory.html` hardcoded static x-axis tick labels (`-2, 0, 1, 2, 3` skipping `-1`) that drifted 37–42 px off the JS `mapX()` curve peaks.
   - `accrual-vs-cashflow.html` shifted narrow `DIO` bar text horizontally right onto the opaque adjacent `DSO` bar on the same `y` row (`1.3:1` contrast / occlusion).
   - `buck-converter.html` mixed a real `-0.3 V` Schottky drop (`V_sw = -0.3 V`) with an ideal `-5.0 V` inductor label (`V_L` should be `-5.3 V` if `V_sw = -0.3 V`, or `0.0 V` if ideal) and omitted the Load/Comparator promised in Figure 4's `<desc>`.
   - `raft-split-brain.html` leaked raw pixel math (`x = 410 > 404`, `x = 384 > 378`) into learner-facing `<figcaption>` text.

4. **Cluster 4 — Premature POE Spoiler Timing & Remaining Containment/Acronym Slips**
   - `raft-split-brain.html` answered Step 1's prediction inside Step 2's worked example one step *before* Step 3 echoed the learner's prediction in `[data-prediction-echo="true"]`.
   - `raas-blood-pressure.html` left `DBP`, `SBP`, and `QRS` unexpanded, showed `ECG` in Step 4's simulator banner before Step 5 defined `ECG`, used `IV` in Step 5 before Step 6 expanded it, and asked `"why?"` about pulmonary edema without explaining lung air-sac fluid mechanics in prose.
   - `accrual-vs-cashflow.html` placed `"Non-cash expenses"` under the `"Direct Cash Ledger"` column instead of `"Indirect Reconciliation"`.

5. **Cluster 5 — Strict ASD-STE100 Gerund Ban (`Before <verb>ing`), Warning Sentence Budget (`<= 20w` + Atomic) & Concise Definitions/Recall Answers**
   - `accrual-vs-cashflow.html` opened STE warnings/steps with non-STE gerunds (`"Before approving..."`, `"Before accepting..."`).
   - `buck-converter.html` (`"turn input power off and discharge C_out"`) and `raft-split-brain.html` (`"Never force-promote ... or edit ..."`) packed compound actions or `> 20` words into `WARNING`/`CAUTION` commands.
   - Bundled multi-term definitions inside one `<p>` (47–68 words) and multi-clause recall feedback strings (33–41 words) drifted above concise STE rhythm.

---

## 3. Mandatory Critique-Resolution Research Synthesis (Real-World Standards)

1. **Haladyna's Multiple-Choice Item-Writing Guidelines & LLM Option-B Position Bias**
   - *Phenomenon:* Psychometric item-writing guidelines (Haladyna, Downing & Rodriguez) require randomized, balanced answer-key distribution across A, B, C, and D to eliminate construct-irrelevant guessing. Instruction-tuned LLMs exhibit pronounced **Option B position bias** when authoring MCQs unless explicitly constrained.
   - *Standard Solution:* Mandate 4 options (`a, b, c, d`) per MC item, explicitly require key rotation across `a`, `b`, `c`, and `d` (never repeating the same letter on `> 50%` of items), test fresh transfer numbers rather than anchor-table reuse, and check key balance deterministically in the validator.

2. **Roediger & Karpicke (2006) — Overt Commitment Before Corrective Feedback**
   - *Phenomenon:* Retrieval practice beats passive re-reading only when the learner commits to an effortful retrieval attempt *before* seeing feedback. A reveal button without an input box encourages passive peeking ("fluency illusion"); revealing the answer one step before a POE echo box collapses conceptual conflict.
   - *Standard Solution:* Require an overt `<textarea>` or `<input>` inside every `[data-quiz="recall"]` block above its reveal button, and place `[data-prediction-echo="true"]` on the **very first step** that resolves Step 1's prediction.

3. **Degani & Wiener (NASA) Human-Factors Checklist Design & Lockout/Tagout (LOTO) State Transitions**
   - *Phenomenon:* Degani & Wiener's aviation, surgical, and industrial LOTO checklist research shows that checklists govern **system state transitions** (e.g., *Energized* -> *Zero-Energy Maintenance*). Relying on a pre-procedure CAUTION banner instead of an explicit numbered transition step causes skipped isolation under real workload. Equally, operator checklists must contain only **human-executable actions** (never daemon internals) and must gather every input variable before a later calculation step uses it.
   - *Standard Solution:* Audit every recovery `<ol>` as a closed human finite-state checklist: every safety isolation/state transition, every measurement input used by later steps, and only human-executable checks/commands appear in numbered sequence.

4. **ASD-STE100 Gerund Ban (`-ing`) & Safety-Block Conciseness (Section 7)**
   - *Phenomenon:* ASD-STE100 forbids verb `-ing` gerunds/participles in procedural clauses (`Before removing...` -> `Before you remove...`, `Before approving...` -> `Before you approve...`), enforces `<= 20 words` and single-action clarity on WARNING/CAUTION imperative sentences, and keeps definitions and feedback strictly atomic (`<= 25 words` per sentence, one defined term per concise `<p>`).
   - *Standard Solution:* Explicitly show `Before <verb>ing` -> `Before you <verb>` in `references/language-registers.md` and enforce both the gerund check and warning `<= 20w` + single-action check in Validator v4.

---

## 4. Ablation & Anti-Overfitting Audit (Skill v3 -> v4 Trim)

Before authoring v4, every line of Skill v3 (`497` lines across 5 files) was audited for (a) dead/redundant rules, (b) benchmark overfitting to our 5 dev topics, and (c) validator false positives:

1. **Removed dev-topic overfitting in `SKILL.md` and `references/pedagogy-and-triage.md`:**
   - Replaced topic-specific worked solutions (`open R_bot -> V_ref = 0.8 V`, `Raft Fig. 8 Terms 2->3->4->5`, `pulmonary edema`) with **domain-general first-principles invariants** (closed-loop equilibrium & Kirchhoff consistency; multi-step protocol quorum/ordering proofs; clinical contraindication gating; formula parameter & boundary guards) so unseen domains (such as `holdout-materials`: Metal Fatigue & Crack Propagation) generalize naturally without memorized hints.
2. **Removed draft residue in `references/language-registers.md`:** Deleted accidental meta-note `*(Wait—even better, split!)*` from Section 3.
3. **Fixed Validator v3 false positive on JS comments:** Two Gen 3 authors wrote comments `// never use innerText` and were flagged by the `.innerText` regex! Validator v4 strips `//` and `/* */` JS comments before scanning for `\.innerText\b`.
4. **Kept lean size budget:** `SKILL.md` stays `<= 120` lines; total skill corpus stays `<= 500` lines.

---

## 5. Concrete Action Plan for Final Skill v4 & Validator v4

### 5.1 Upgrade `scripts/validate_lesson.py` to v4
1. **Strip JS comments before checking `\.innerText\b`** (eliminates false positive on explanatory comments).
2. **Enforce Haladyna MC quality:** Flag MC items with `< 4` options (info/penalty) and flag severe key clustering when `>= 3` MCs exist and all share the same correct option (or > 70% share one letter).
3. **Enforce Roediger-Karpicke overt recall:** Flag `[data-quiz="recall"]` blocks missing a `<textarea>` or `<input>` commit field.
4. **Enforce ASD-STE100 `-ing` gerund ban & strict WARNING/CAUTION rules:**
   - Flag `Before|When|After|While <verb>ing` gerund openers inside STE `procedure`, `recovery`, and `warning` blocks.
   - Check `warning` sentences against `max_words=20` and compound `and`/`or` commands.
5. **Expand acronym coverage:** Add `DBP`, `SBP`, `QRS`, `SCF` / `Kt` (keeping exact-case matching `>= 2` uses to avoid false positives).
6. **Guard against internal pixel-coordinate leaks in captions:** Flag raw pixel comparisons (`x = 410 > 404`) inside `<figcaption>` / `.svg-caption` prose.

### 5.2 Polish `SKILL.md` and `references/` to Final v4
1. **`SKILL.md` (<= 120 lines):** Generalize Stage 7 audit items (remove dev-topic specifics), add Haladyna 4-option balanced key rule, overt recall `<textarea>` + first-resolution POE timing, Degani-Wiener human state-transition checklist audit, and finite-verb STE warnings.
2. **`references/pedagogy-and-triage.md`:** Generalize Section 6 SME audit to universal invariants (equilibrium/conservation consistency, complete proof comparison rules, clinical/safety contraindications, table-column semantics, working every displayed equation); add Haladyna MC key balance + transfer-number rule + first-resolution POE timing.
3. **`references/language-registers.md`:** Remove draft residue; add Degani-Wiener human-operator state-transition & input-completeness rule; add ASD-STE100 `-ing` gerund ban (`Before you <verb>`) and strict `<= 20w` atomic WARNING/CAUTION rule; keep one defined term per `<p>` (`<= 25w`/sentence).
4. **`references/visual-and-html.md`:** Add 3 concise rules in Sections 3–4: (a) single shared `mapX()`/`mapY()` for static ticks AND dynamic curves, (b) stacked-bar narrow labels placed above/below row (never horizontally onto adjacent bars), (c) verify `<desc>` matches drawn elements and never leak pixel coordinates (`x = 410 > 404`) into captions.
5. **`references/checklists-and-examples.md`:** Update skeleton recall example to include `<textarea>`, show balanced `data-option` note, remove any `innerText` word from JS comments, and tighten the 6-point Stage 7 audit checklist.
