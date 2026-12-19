# Generation 2 Critique, Real-World Research Synthesis, and Skill v3 Action Plan

## 1. Generation 1 vs. Generation 2 Evaluation Results

### 1.1 Deterministic Metrics (Validator v2, Pass Threshold >= 95.0, Zero Criticals)

| Cohort | Validator v2 Mean | Pass Rate (>=95, 0 crit) | Mean Words | Dark Contrast Bugs | Arrowhead Coverage | Closed POE Loop | Unexpanded Acronyms | Heading Count Mismatches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gen 0 (Baseline)** (`studio/cohort-alpha/`) | 65.3 / 100 | 0 / 5 | 2,446 | 14 | 5 / 26 SVGs | 0 / 5 | 6 | 0 |
| **Gen 1 (Skill v1)** (`studio/cohort-beta/`) | 89.1 / 100 | 0 / 5 | 2,116 | 11 | 0 / 26 SVGs | 0 / 5 | 5 | 1 |
| **Gen 1 Edited w/ Skill v2** (`studio/cohort-beta-edited/`, 2 topics) | **100.0 / 100** | **2 / 2** | 2,475 | **0** | **10 / 11 SVGs** | **2 / 2** | **0** | **0** |
| **Gen 2 Fresh w/ Skill v2** (`studio/cohort-gamma/`) | **100.0 / 100** | **5 / 5** | 2,140 | **0** | **18 / 18 SVGs** | **5 / 5** | **0** | **0** |

*Note on validator instrumentation:* Direct inspection caught one bug in Validator v2 (`scripts/validate_lesson.py` line 348): `raft-split-brain.html` reported `step_count: 13` because interactive simulator `<button data-step="...">` controls matched the step-container detector alongside the 7 `<section data-step="...">` elements. This is fixed in Validator v3.

### 1.2 Dual-Pass Blinded Comparative Review (Gen 1 vs. Gen 2, `Gemini Carbon (High)`)

Pairs were anonymized in `scratch/review-g2/` with randomized `docA`/`docB` slots. Pass 1 (`14f3dfc7`) read `docA` before `docB`; Pass 2 (`8c1a6ec8`) read `docB` before `docA`. Neither reviewer knew which file belonged to which generation.

| Topic | Blinding Key | Pass 1 (Gen 1 vs Gen 2) | Pass 2 Swapped (Gen 1 vs Gen 2) | Consensus Mean (Gen 1 vs Gen 2) | Delta | Outcome |
|---|---|---:|---:|---:|---:|---|
| 1. Electronics (`buck-converter`) | `docA`=G1, `docB`=G2 | 17 vs **23** | 17 vs **24** | 17.0 vs **23.5** | **+6.5** | **Gen 2 WIN** |
| 2. Medicine (`raas-blood-pressure`) | `docA`=G2, `docB`=G1 | 16 vs **22** | 19 vs **24** | 17.5 vs **23.0** | **+5.5** | **Gen 2 WIN** |
| 3. Psychology (`signal-detection-theory`) | `docA`=G1, `docB`=G2 | 22 vs **25** | 19 vs **28** | 20.5 vs **26.5** | **+6.0** | **Gen 2 WIN** |
| 4. Distributed Systems (`raft-split-brain`) | `docA`=G2, `docB`=G1 | 18 vs **24** | 20 vs **24** | 19.0 vs **24.0** | **+5.0** | **Gen 2 WIN** |
| 5. Finance (`accrual-vs-cashflow`) | `docA`=G1, `docB`=G2 | 20 vs **27** | 20 vs **26** | 20.0 vs **26.5** | **+6.5** | **Gen 2 WIN** |
| **Overall (5 topics, max 30)** | — | **18.6 vs 24.2** | **19.0 vs 25.2** | **18.8 vs 24.7** | **+5.9** | **5 Wins, 0 Ties, 0 Losses** |

**Key takeaway:** Zero order flips across all 5 topics. Every v2 intervention (paired `--fb-on-*` contrast tokens, `<marker>` arrowheads, closed POE prediction echo, urgency-first clinical checklists, condition-first STE warnings, acronym expansion, exact step-count parity, and SME precision on AR and magnetic-field energy) transferred cleanly to `Gemini Helium (Medium)` both in fresh generation (`cohort-gamma`) and in editing/repairing existing Gen 1 lessons (`cohort-beta-edited`).

---

## 2. Generation 2 Defect Clusters (Converged Across Direct Inspection + Both Critics)

Even with 5/5 wins and 100.0/100 on Validator v2, both independent critics and direct code inspection uncovered **five real, high-leverage defect clusters** still holding `Gemini Helium` lessons back from true publication quality:

### Cluster A — Template Palette Anchoring / Visual Monoculture (5 / 5 Gen 2 files)
- **Observed evidence:** All five Gen 2 lessons cloned virtually identical warm-cream, deep-teal, and rust palettes (`--fb-accent: #0d5a54` to `#0f5c6e`; `--fb-warn: #9c3518` to `#a8441e`; `--fb-ok: #1a6539` to `#1c6b43`) across power electronics, clinical nephrology, psychophysics, distributed consensus, and corporate finance.
- **Root cause in Skill v2:** `references/visual-and-html.md` (lines 22–39) and `references/checklists-and-examples.md` (lines 14–51) both hardcoded ONE concrete CSS palette (`#0f5f5c` / `#a63d17` / `#1b6b3a`). Despite prose saying "Choose a domain-authentic palette", `Gemini Helium` anchored verbatim on the single concrete hex block.

### Cluster B — Interactive Simulator State-Geometry Desync, Dead Branches & `.innerText` Read-Time Bug
- **Observed evidence:**
  - `raft-split-brain.html` (`#svg-quorum`): clicking `Split {A} vs {B,C,D,E}` (`1-4`) or `Healthy` (`0-5`) updates text labels only (`"Minority: 1 of 5"`, `"HEALTHY"`) while leaving `#q-left-box` drawn around **both** Node A and Node B and leaving the red dashed `LINK CUT` wall visible.
  - `raas-blood-pressure.html`: the linear single-slider simulator cannot reproduce the lesson's own patient case (`108/64, Cr 1.2, K 5.6`)—at `BP 108/64` it forces `Cr = 1.33 (+33%)`, contradicting the prose rule that `>30%` signals dehydration or renal artery stenosis.
  - `buck-converter.html`: `.mode-badge.dcm` (`isDCM = (Iload - halfRipple) <= 0`) is unreachable dead code (`Imin >= 0.70 A` across all slider positions), and if triggered, its `Vout = D * Vin` equation would be physically wrong in DCM.
  - `accrual-vs-cashflow.html`: `updateReadTime()` reads `document.body.innerText` while Steps 2–7 have `display: none`, computing reading time on Step 1 alone (`11 min` instead of `16 min`). Also at `CCC = 35d`, centered white text `#lbl-ccc` (`~161px`) overflows its `133px` red bar by `14px` on each side onto a white background.
  - `signal-detection-theory.html`: hardcodes `12 min` for a ~2,187-word, 4-SVG, 5-check lesson (~20 min) and leaves dead `.preset-row` CSS.

### Cluster C — SVG Micro-Geometry Defects (Open Wire Gaps, Covered Arrowheads, Line-Through-Text, Causal Axis Inversions)
- **Observed evidence:**
  - `buck-converter.html`: 28 px open-circuit break in both ON and OFF schematics (`<line x1="376" y1="54" x2="492" y2="54"/>` while load resistor starts at `M 520 54`), plus 8 px return gaps, and omits output capacitor `C` and feedback divider diagram.
  - `raft-split-brain.html`: Figure 2 starts Node C's `"Leader (T2, 3/5)"` bar at `x=466`, **28 px left (earlier)** than its `RequestVote(T2)` arrow arrives at Node E (`x=494`)—a causal inversion on a horizontal time axis.
  - `raas-blood-pressure.html`: Figure 1 draws `<circle cx="448" cy="102" r="6"/>` directly over the arrowhead tip at `(448, 102)`; Figure 2 aldosterone ion arrows omit `blood` vs. `urine` labels.
  - `signal-detection-theory.html`: Figure 2 Chance diagonal cuts straight through text labels `"5.5 (H=0.50, FA=0.07)"` and `"5.0 (H=0.69, FA=0.16)"`; in `sim2-svg`, extreme slider values drag `#s2-cut-line` directly over static `"Noise height f_N"` / `"Signal height f_S"` labels.
  - `accrual-vs-cashflow.html`: Figure 3 places `Op. Cash (-$85k)`, `Start Cash (+$50k)`, and `End Cash (-$35k)` on the same baseline without a divider or bridge arrow showing `-$85k + $50k = -$35k`.

### Cluster D — Constructive Alignment Leaks, Formula Domain Guards & Subtle SME Physics/Protocol Errors
- **Observed evidence:**
  - **Untaught assessment item:** `raas-blood-pressure.html` Recall 2 tests tourniquet-induced red-blood-cell hemolysis / pseudohyperkalemia—a mechanism never taught anywhere in Steps 1–5. Also `IV` appears unexpanded in Step 5's table before expansion in Procedure B, and Procedure A step 3 orders `"emergency fluid resuscitation"` for `SBP < 90` without checking for volume overload/heart failure.
  - **Omitted formula parameters & assumptions:**
    - `signal-detection-theory.html`: writes general optimal cutoff as `midpoint + ln(β_opt) / d'`, omitting the `σ` scale factor (`midpoint + σ · ln(β_opt) / d'`), omitting `H=0/1` (`0.5/N`) and `d'=0` guards, and instructing learners to use a normal `z`-table without providing a compact inline `z`-table.
    - `accrual-vs-cashflow.html`: writes general `Operating Cash Flow = Net Income - AR increase - Inventory increase`, omitting `+ Accounts Payable increase` (and non-cash expenses) without stating the `ΔAP = 0` (Net-0) assumption, even though Step 5 teaches `DPO > 0`.
  - **Deep mechanism edge errors:**
    - `buck-converter.html`: states open `R_bot` makes `"Output sags near 0 V"` while `"V_FB pulls up near V_out (> 0.8 V)"`—physically contradictory because `R_top` connects `V_out` directly to high-impedance `FB`, so the loop regulates `V_out` down to `V_ref = 0.8 V` (not `0 V` with `V_FB > 0.8 V`). Also omits shorted high-side switch in overvoltage triage and leaves `AC` unexpanded.
    - `raft-split-brain.html`: Step 5 claims `"If a Term 2 entry is copied to 3 of 5 servers before a crash, a later Term 3 leader could overwrite it"`—impossible by quorum overlap unless Term 3 won *before* Term 2 reached 3 of 5 servers (real Raft Fig. 8 spans Terms 2, 3, 4, 5). Also Fig 1 uses `T1` / `New leader` before Step 3 teaches terms/elections, and Step 5 simulator shows `matchIndex` before Step 6 defines it.

### Cluster E — Compound Procedural `<li>` Items & Multi-Action STE Slips
- **Observed evidence:**
  - `buck-converter.html` lines 962, 964: packs two conditional sentences into a single `<li>` (`If V_FB reads near 0 V, measure R_top resistance unpowered. If R_top is open, replace it.`).
  - `raas-blood-pressure.html` lines 864, 887: packs two commands joined by `and` into one `<li>` (`Hold the next ACE inhibitor dose and check for dehydration...`).
  - `accrual-vs-cashflow.html` line 975: packs two alternative commands joined by `or` into one `<li>` without a decision condition (`Negotiate Net-30 supplier terms to raise DPO, or match inventory buys to confirmed deposits.`).
  - Occasional short unexpanded acronyms (`AC`, `IV`, `aa`) and non-STE participles (`using`, `creating`).

---

## 3. Mandatory Critique-Resolution Research Synthesis (Real-World Literature & Practice)

Before designing Skill v3 edits, five targeted research lookups investigated how these exact failure classes are named and prevented in real-world engineering, pedagogy, and LLM systems:

1. **LLM Anchoring Bias & Exemplar Copying in Smaller Models**
   - *Phenomenon:* Smaller LLMs exhibit strong **first-anchor bias** and **few-shot exemplar overfitting**—when a prompt or skill reference provides a single concrete style/palette example, the model copies that literal template across unrelated domains even when prose asks it to vary style.
   - *Standard Solution:* (a) Remove the single concrete default from the skeleton and replace it with **abstract placeholder tokens** (`/* Choose one WCAG-verified domain palette from references/visual-and-html.md */`), (b) supply a **diverse multi-domain pool** of contrasting palettes and typographic pairings (forcing an explicit discipline choice), and (c) verify palette contrast **programmatically** (WCAG sRGB relative luminance `>= 4.5:1`) rather than relying on one safe hardcoded teal hex.

2. **PhET Interactive Simulations — Functional Visual Fidelity & Linked Representations (CU Boulder)**
   - *Phenomenon:* Educational simulations fail when linked representations (diagram geometry, text labels, numeric readouts) desynchronize across control states or contradict the lesson's own real-world anchor case.
   - *Standard Solution:* Enforce **linked-representation fidelity**: (a) every state control must update *both* geometry (node containers, cut walls, arrows, curve positions) and text readouts together, (b) anchor simulator equations so the lesson's flagship numerical case is directly reproducible on the controls, (c) eliminate dead/unreachable mode branches whose math is untested, and (d) calculate dynamic SVG bar-label fit using conservative pixel width (`chars * 8px + 16px`) before centering inverted text inside colored bars.

3. **Automated SVG Diagram & Schematic Topology Verification**
   - *Phenomenon:* Hand-authored SVGs commonly exhibit dangling wire endpoints (open gaps), marker-covered arrowheads (`<circle>` drawn at arrow endpoint `(x2, y2)`), text-on-text or line-through-text collisions, and causal inversions on sequence/timeline axes.
   - *Standard Solution:* Apply schematic/diagram layout invariants: (a) snap connected pins and wires to shared coordinates (zero mid-air gaps), (b) stop lines at node perimeter (`endpoint - radius`) so arrowheads never get buried under `<circle>` nodes, (c) enforce a 10–20 px clearance zone or white/surface `<rect>` halo behind labels crossing curves/diagonals, (d) verify horizontal time-axis monotonicity (`x_effect >= x_cause` on every sequence diagram), and (e) verify static `<text>` bounding boxes against `viewBox` limits and sibling `<text>` boxes programmatically in the validator.

4. **Biggs' Constructive Alignment (1996) & Self-Contained Assessment Traceability**
   - *Phenomenon:* Testing facts or mechanisms never taught inside a self-contained unit (such as tourniquet hemolysis in Recall 2) shatters constructive alignment between Intended Learning Outcomes (ILOs), Teaching/Learning Activities (TLAs), and Assessment Tasks (ATs). Similarly, presenting specialized formulas (`ΔAP = 0`, `σ = 1`) as universal formulas plants transfer errors.
   - *Standard Solution:* (a) Run a **Traceability Audit**: every quiz stem, distractor explanation, and recall answer must trace directly to a mechanism taught in earlier steps (higher-order transfer changes the *numbers or scenario*, never introduces an untaught physical/biological mechanism), (b) inline any small lookup table (such as a 5-row normal `z`-table) referenced by a procedure so the lesson remains 100% executable offline, and (c) attach an explicit **Scope / Assumption tag** immediately below every simplified formula (`Valid when σ = 1.0`, `Valid in CCM`, `Assuming ΔAP = 0 under Net-0 supplier terms`).

5. **ASD-STE100 Single-Action Atomicity & Conditional `or` Splitting**
   - *Phenomenon:* In ASD-STE100 Part 1 Section 5 (Procedural Writing), bundling two commands with `and`, offering an unguarded `or` choice, or writing two sentences inside one numbered `<li>` increases step-skipping errors under operational stress.
   - *Standard Solution:* Strictly enforce **1 `<li>` = 1 sentence = 1 atomic imperative action (`<= 20 words`)**. Split `"Do X and check Y"` into two sequential `<li>` steps. Split `"Do X, or do Y"` into two explicit condition-first steps (`If [condition A], do X.` / `If [condition B], do Y.`).

---

## 4. Concrete Action Plan for Skill v3 & Validator v3

### 4.1 Upgrade `scripts/validate_lesson.py` to v3 (New Deterministic Gates + Bug Fix)
1. **Fix `step_count` false positive:** Count only block containers (`<section>`, `<div>`, `<article>`) carrying `data-step-type` or step classes (never `<button data-step="...">`).
2. **Real WCAG 2.2 sRGB contrast calculator (`>= 4.5:1`):** Parse hex values of `--fb-bg`/`--fb-fg`, `--fb-accent`/`--fb-on-accent`, `--fb-warn`/`--fb-on-warn`, and `--fb-ok`/`--fb-on-ok` in both light and `@media (prefers-color-scheme: dark)` blocks; fail on any pair `< 4.5:1`.
3. **Catch `.innerText` read-time trap:** Flag `innerText` inside inline `<script>` when `.step` uses `display: none` (must use `.textContent` across all `.step` nodes or a static formula value).
4. **Enforce ASD-STE100 single-action atomicity inside `procedure`/`recovery` `<ol><li>`:**
   - Flag any `<li>` containing `> 1` sentence.
   - Flag compound commands inside `<li>` (`and <imperative_verb>` or `, or <imperative_verb>`).
5. **Deterministic SVG static geometry checks:**
   - Flag static `<text>` elements whose estimated bounding box clips outside `viewBox` (`x < minX - 4` or `x + w > minX + width + 4`).
   - Flag direct static `<text>`-to-`<text>` bounding-box overlaps within the same SVG (with safe margin for intentional multi-line labels).
   - Flag `<circle>` elements painted directly over an arrow's `<line marker-end>` endpoint (`dist(center, (x2,y2)) < r * 0.65`).
6. **Expanded acronym coverage:** Add `AC`, `DC`, `IV`, `MOSFET`, `IC`, `CT`, `SD`, `AR`, `AP`, `COGS`, `OpEx` to the first-use expansion checker (when used `>= 2` times as standalone uppercase tokens).
7. **Palette fingerprinting telemetry:** Emit `palette_accent_light`, `palette_accent_dark`, and computed WCAG ratios in JSON output to track cross-domain visual diversity across cohorts (zero bonus/penalty for a specific hue; rejects placeholder comments left unfilled).
8. **Keep `--self-test` comprehensive** covering every new v3 rule, and re-score Gen 0, Gen 1, Gen 1-edited, and Gen 2 under v3 for apples-to-apples longitudinal tracking.

### 4.2 Upgrade `SKILL.md` and `references/` to v3
1. **`references/visual-and-html.md`:**
   - Replace the single teal/rust CSS snippet with a **6-Domain WCAG-Verified Palette & Typography Matrix** (Electronics Bench Copper & Blueprint Navy; Medicine Arterial Burgundy & Clinical Slate; Finance Editorial Navy & Ledger Ochre; Distributed Systems Cobalt & Terminal Graphite; Psychology/Stats Indigo & Amber-Plum; Materials/Science Pine & Terracotta) + explicit **Anti-Anchoring Rule** (select the domain's visual identity; never reuse one stock palette across different disciplines; read installed companion skills `frontend-design` / `diagram-design` / `anatomy` when relevant).
   - Add **PhET Linked-Representation Fidelity Rules**: update both geometry and text on every control change, reproduce the lesson's anchor case on controls, zero dead mode branches, dynamic SVG bar-label width check (`width >= chars * 8 + 16`), never read `innerText` for hidden-step reading time.
   - Add **4 SVG Micro-Geometry Invariants**: shared-coordinate wire continuity (no gaps), stop arrow lines at `endpoint - circleRadius`, clear text/line collisions with background halos or offsets, monotonic time-axis ordering (`x_effect >= x_cause`).
2. **`references/checklists-and-examples.md`:**
   - Replace hardcoded `#0f5f5c` / `#a63d17` in the HTML skeleton with **placeholder CSS tokens** (`#PICK_DOMAIN_ACCENT` comments pointing to the 6-domain table in `visual-and-html.md`) so smaller models cannot copy-anchor onto teal/rust.
   - Fix the skeleton's `updateReadTime()` snippet (use `.step` `.textContent` sum, never `document.body.innerText`) and ensure `showStep(0)` runs on init.
   - Update the pre-validation defect checklist with the 5 new v3 checks.
3. **`references/language-registers.md`:**
   - Add **Single-Action Atomicity & Conditional `or` Splitting** (`1 <li> = 1 sentence = 1 verb <= 20 words`; split `Hold X and check Y` and `Negotiate X, or match Y` into separate steps with BAD vs. GOOD examples).
4. **`references/pedagogy-and-triage.md`:**
   - Add **Biggs' Constructive Alignment Traceability Audit** (every checkpoint question and recall model answer must be 100% answerable from taught steps; include compact inline lookup tables whenever a procedure references a table).
   - Strengthen **Formula Scope & Edge-Case Audit**: explicitly state simplifying parameters/assumptions (`for σ = 1.0`, `assuming ΔAP = 0 under Net-0`, `in CCM`) right below any formula, verify physical loop/equilibrium laws (`open R_bot -> V_out regulates to V_ref`, never `0 V with V_FB > V_ref`), and either trace multi-term protocol edge cases accurately (e.g., Raft Fig. 8 Terms 2->3->4->5) or keep scope cleanly bounded without hand-waving.
5. **`SKILL.md`:**
   - Keep concise (`<= 125 lines`), updating Stages 4, 5, 6, and 7 pointers cleanly so every v3 invariant is encoded directly into the workflow without bloating context.
