# Phase 2 Iteration 1 (H1) Blinded Critique, Real-World Research, and Skill v6 Action Plan

## 1. H0 vs. H1 Evaluation Summary (Deterministic Validator v5 + Dual-Pass Blinded `Gemini Carbon (High)`)

Every H0 (baseline, no skill) and H1 (Skill v5) lesson was generated independently on `Gemini Helium (Medium)` using the frozen organic prompts in `research/05-hard-topics-and-depth-protocol.md` (explicitly decoupled from personal `how-to-teach-me.md` rules). Two independent blinded review passes (`Gemini Carbon (High)`) scored all 10 anonymized files in normal order (`Pass 1`: `docA` before `docB`) and swapped order (`Pass 2`: `docB` before `docA`) on the 35-point 7-criterion Hard-Topic Rubric.

### Scoreboard (Unblinded Consensus)

| Topic (Requested Depth) | Validator v5 (H0 -> H1) | Pass 1 (`H0` vs `H1`) | Pass 2 Swapped (`H0` vs `H1`) | Consensus Mean (`H0` vs `H1`) | Margin | Consensus Winner |
|---|---:|---:|---:|---:|---:|---|
| **H-T1:** Transformer Circuits (`high`) | `24.5` -> **`100.0`** | 20 vs **29** | 24 vs **31** | 22.0 vs **30.0** | **+8.0** | **H1** |
| **H-T2:** SpanUQ NeurIPS (`medium`) | `29.0` -> **`100.0`** | 19 vs **32** | 23 vs **33** | 21.0 vs **32.5** | **+11.5** | **H1** |
| **H-T3:** Riemann Hypothesis (`low`) | `36.0` -> **`100.0`** | 24 vs **32** | 23 vs **30** | 23.5 vs **31.0** | **+7.5** | **H1** |
| **H-T4:** PostgreSQL SSI (`medium`) | `39.0` -> **`100.0`** | 18 vs **34** | 24 vs **34** | 21.0 vs **34.0** | **+13.0** | **H1** |
| **H-T5:** Compiler SSA (`high`) | `37.5` -> **`100.0`** | 22 vs **31** | 26 vs **32** | 24.0 vs **31.5** | **+7.5** | **H1** |
| **Mean (5 Hard Topics)** | **`33.2` -> `100.0`** | **20.6 vs 31.6** | **24.0 vs 32.0** | **22.3 vs 31.8** | **+9.5 / 35** | **5W - 0T - 0L** |

Zero order flips occurred across all 5 pairs (10/10 individual pair verdicts favored H1). Skill v5 eliminated all H0 critical defects (zero `:root` overrides, zero source leaks, full WCAG AAA light/dark contrast, 100% ASD-STE100 procedural compliance, balanced 4-option Haladyna MCs, unspoiled POE echoes, and bounded `Unlocks:` prerequisite bridges).

---

## 2. Five Remaining H1 Defect Clusters & Losing-Document Strengths to Adopt

Both blinded passes independently converged on the exact same 5 remaining H1 weaknesses—and highlighted valuable strengths in H0 that H1 left behind:

1. **Thin Single-Widget Interactivity & Skipped High-Depth Derivations/Algorithms (`H-T1`, `H-T5`, `H-T2`, `H-T3`):**
   - H1 authors played it safe with one minimal interactive widget per lesson, often leaving the climax mechanism static (`H-T1` had only a 2x2 button bar chart with hardcoded `attnWeight = 0.98` and no interactive 2-layer induction-head ablation; `H-T5` toggled `DF+(S)` over a hardcoded table with no live Dominator-Tree renaming stack stepper or SSA bug-hunt verifier; `H-T2` hid Component 2's `α₂, β₂` sliders and had no Hungarian-vs-greedy matching lab).
   - At `high` depth, `H-T1` skipped step-by-step algebraic derivations (`(W_Q x)^T = x^T W_Q^T`, vectorization `vec(X)`, and 2-layer path expansion) and `H-T5` omitted production algorithm listings (Cooper-Harvey-Kennedy RPO `idom`, Pruned SSA `LiveIn` filtering).
   - *H0 strengths to adopt:* multi-stage micro-labs covering intermediate + climax stages, live ablation/comparison toggles (`SERIALIZABLE` vs `REPEATABLE READ`, Layer-1 ablation, Hungarian vs greedy, Minimal vs Pruned SSA), and step-by-step derivation boxes—while retaining H1's static-first accessible SVG fallbacks and dark mode.

2. **Plot Auto-Scaling, Dynamic SVG Sync, Painter's-Order & Notation Hygiene (`H-T2`, `H-T3`, `H-T5`, `H-T1`):**
   - `H-T2`: `#mob-svg` hardcoded `pMax = 3.0`, flat-top clipping presets `s1` (`p = 7.525`) and `s3` (`p = 5.949`) at `y = 28`, causing `#target-dot` to touch `#target-label`, and moved `<text id="target-label">` without moving its backing `<rect x="486">`. Figure 2 also rendered raw ASCII LaTeX `H in R^{T x d}` and `(pi_k, alpha_k, beta_k)` inside SVG `<text>`.
   - `H-T3`: `#error-canvas` fixed `yMax = 10000^0.90 = 3981` with no `devicePixelRatio` scaling, squashing default `σ = 0.50` (`√x`) into `3.8 px` (`2.5%` of plot height).
   - `H-T5`: In Figure 1, arrows into `B5` ended inside `B5`'s `<rect>` painted *after* the arrows (covering arrowheads); in Figure 3, `<text>DF_local(B3)={B5}</text>` was painted *before* circle `B4`, clipping its top 4 px; in `#sim-svg`, the orange back-edge curved behind `B3` and used a gray arrowhead marker.
   - `H-T1`: Used `.mat-2` with empty `<span></span>` cells for a 1-column vector; Figure 2 miswired `x -> W_OV^h -> ⊗` without showing `(A^h ⊗ W_OV^h) · x` and wrote `(n₀×n₀)` instead of `(n_ctx × n_ctx)`; Figure 4 omitted the rightward OV value-copying arrow.

3. **Technical Precision & Operational Verifier Edge-Case Gaps ("Lies of Commission") (`H-T1`, `H-T3`, `H-T4`, `H-T5`, `H-T2`):**
   - `H-T3` (`low`): Defined the error gap as `π(x) − x/ln(x)` in Section 1 and applied the `√x` error bound before mentioning `Li(x)` in Section 4—conflating `|π(x) − x/ln(x)| = Θ(x / (ln x)²)` with `|π(x) − Li(x)| = O(√x ln x)`.
   - `H-T1` (`high`): Defined `x₀ = W_E t` purely by token identity while assuming Layer-1 `i − 1` attention without stating positional information as a hidden assumption; checklist used scale-sensitive unnormalized `||W_K W_OV||` instead of Frobenius-normalized composition score `||W_K W_OV||_F / (||W_K||_F ||W_OV||_F)`.
   - `H-T5` (`high`): Phase B Step 3 stated `"Verify that every variable read occurs inside a block dominated by its defining instruction"`, which falsely rejects valid `φ`-operands (whose definitions must dominate the *predecessor* block) and misses intra-block def-before-use ordering.
   - `H-T4` (`medium`): Conflated `max_pred_locks_per_transaction` (`64` shared pool slots) with per-relation/per-page escalation thresholds (`max_pred_locks_per_relation = -2`, `max_pred_locks_per_page = 2`); retry wrapper omitted `40P01` deadlock handling and `BEGIN`/`ROLLBACK` try-guards; `SCENARIOS.pivot` omitted a closing `T3 -> T1` edge.
   - `H-T2` (`medium`): Labeled interior-mode `Beta(2, 14) + Beta(14, 2)` (`α, β ≥ 1`) `"U-shaped"` instead of `"Bimodal"`.

4. **Forward References in POE Prompts, Recall Checks, TOC Labels, and Bridge Headers (`H-T3`, `H-T4`, `H-T5`, `H-T2`, `H-T1`):**
   - `H-T3`: Section 1's POE asked about `"a special 'zero' of the zeta function sitting to the right of Re(s) = 1/2"` before Section 2 defined `ζ(s)` or `Re(s)`.
   - `H-T4`: Section 4 Recall 2 tested full-transaction `40001` rollback/restart before Section 5 taught retries.
   - `H-T5`: Bridge 2 header used `DFS` 391 lines before Section 5 expanded `Depth-First Search (DFS)`.
   - `H-T2`: Sticky TOC used `UQ` and `DETR` before body expansion, and body used `CPU` unexpanded; `H-T4` left `RAM` and `I/O` unexpanded.
   - `H-T1`: Bridge 3 prose wrote `M = W_U W_OV W_E` before Sections 3–4 defined those matrices.

5. **Dead Scroll-Spy CSS & Inverted Stepper Boot State (`H-T3`, `H-T4`):**
   - `H-T3` styled `.toc-bar a.active` in CSS with zero scroll-spy JavaScript and no scroll progress bar.
   - `H-T4` booted its timeline stepper at Step 5/5 (`steps.length - 1`) instead of Step 1/5 and labeled `T2 (pivot)` on Step 1 before `T2` became a pivot.

---

## 3. Mandatory Critique-Resolution Research Synthesis

Before editing `SKILL.md`, four targeted research queries investigated how these exact failure modes are solved in real-world technical communication, educational psychology, and scientific web engineering:

1. **Explorable Explanations & Micro-Explorables (Bret Victor, 2011; Distill.pub):**
   - Effective interactive articles avoid both extremes: static text with one token toggle *and* giant unguided parameter sandboxes that overload working memory.
   - **Real-world pattern:** Embed **2–3 compact, single-viewport micro-explorables** at the exact point where each major mechanism appears (intermediate building block + climax/ablation workbench), lead each widget with a concrete prose claim, expose every active parameter transparently, and provide step/scrub controls starting at **Step 1** (initial state) so the learner traces forward without rewinding.

2. **Subgoal Labeling in Mathematical Derivations & Algorithms (Catrambone, 1998; Margulieux, Guzdial & Morrison):**
   - Skipping algebraic steps at high depth leaves weak-math learners stranded, while dumping 12 ungrouped lines causes cookbook memorization without transfer.
   - **Real-world pattern:** At `high` depth, present non-obvious algebraic transitions and algorithm listings in **3–4 action-oriented subgoal blocks** (e.g., *Subgoal 1: Expand transpose reversal*, *Subgoal 2: Factor position and feature matrices*, *Subgoal 3: State vectorization/shape contract*) so learners see *why* each algebraic move happens rather than memorizing symbols.

3. **POE Prerequisite Readiness (White & Gunstone, 1992, *Probing Understanding*):**
   - White & Gunstone explicitly caution that a Predict-Observe-Explain task requires learners to already possess the vocabulary of the prediction prompt; asking about undefined symbols produces blind guessing rather than reasoned mental-model commitment.
   - **Real-world pattern:** Either anchor an opening Section 1 POE strictly in observable phenomena/terms already defined in Section 1, *or* place the POE immediately after the section that defines its symbols and right before the section that resolves the paradox. Likewise, every MC and free-recall prompt must strictly obey backward topological dependency (testing only already-taught material).

4. **Lies of Omission vs. Lies of Commission (Cohen & Stewart; Levins; Mathematical Communication):**
   - Effective low- and medium-depth explanations use honest **lies of omission** (deferring proofs or higher-order corrections while framing the model as a bounded lens) and NEVER **lies of commission** (attaching a theorem or error bound to the wrong mathematical object, omitting a required enabling mechanism such as positional information, or overgeneralizing a verifier invariant so it rejects valid cases).
   - **Real-world pattern:** State idealization boundaries explicitly up front, distinguish coarse vs. refined approximations cleanly when stating bounds, and test every operational verifier rule against both a typical case and a known boundary case from the lesson's own worked example.

5. **Interactive Scientific Plot Integrity (Heckbert Nice-Number Scaling, SVG `<clipPath>`, `devicePixelRatio` HiDPI, Painter's Order):**
   - Never hardcode a fixed Y-axis max that either flat-clips sharp peaks or squashes default states below ~15% of plot height; auto-rescale `yMax` dynamically with ~10% headroom and update nice tick labels (or offer a log/auto-fit scale).
   - Prefer static-first `<svg>` for plots `< 5,000` points (crisp at all DPRs, natively accessible); if `<canvas>` is used, always apply `devicePixelRatio` buffer scaling (`canvas.width = w * dpr; ctx.scale(dpr, dpr)`).
   - Enforce strict SVG painter's order `(1) background/grid -> (2) edges terminating at shape outer perimeter -> (3) node shapes -> (4) edge/arrow labels with backing pills -> (5) node text`, group moving labels + backing `<rect>` in a single `<g transform>`, match marker colors to edge strokes, and render math with Unicode + `<tspan baseline-shift>` instead of raw LaTeX `^{...}`.

---

## 4. Concrete Action Plan for Skill v6 & Validator v6

### A. Updates to `SKILL.md` (keep `<= 120` lines, crisp and generalizable)
1. **Step 2 (Triage & Dependency Check):** Strengthen **Zero Forward References** to explicitly cover **POE prompts, recall/MC checks, sticky `<nav>` TOC labels, and bridge headers/prose** (plain terms in TOC; `data-bridge-unlocks` holds forward target names while bridge prose uses only defined concepts; every acronym expanded before ANY visible use).
2. **Step 4 (Mechanism-First + High-Depth Subgoal Derivations):** Add **Subgoal-labeled derivations** at `high` depth (3–4 functional subgoals for non-obvious algebraic/algorithmic transitions, never skipping key steps) and **Zero-Lies-of-Commission** (omit proofs at `low` depth, never misattribute a bound or hide an enabling assumption).
3. **Step 6 (Micro-Explorables, POE Readiness, Dynamic Plot Craft):**
   - Add **Depth-Calibrated Micro-Explorable Budget** (`low`: 1 high-impact widget; `medium`: 2 widgets or 1 dual-view workbench exposing all active parameters; `high`: 2–3 micro-labs including an ablation/bug-injection toggle; steppers boot cleanly at Step 1).
   - Add **White & Gunstone POE Vocabulary Rule** (phrase POE strictly in already-defined terms, or place it after symbol setup and right before the paradox resolution).
   - Add **Varied Haladyna Key Rotation** (vary starting key across lessons instead of repeating one fixed sequence).
4. **Step 7 (Adversarial SME Audit + Validator v6):** Require testing every STE checklist/verifier rule against both a normal case and a boundary case from the lesson's own worked example, verifying config parameter semantics/error codes, and passing `validate_lesson.py` v6.

### B. Updates to Reference Files
1. `references/pedagogy-and-triage.md`: Add **Subgoal-Labeled Derivations** (`high` depth), **Lies of Omission vs. Lies of Commission**, **White & Gunstone POE Vocabulary Placement**, **Strict Backward-Only Assessment Ordering**, and **Boundary-Case Operational Verifier Audit**.
2. `references/visual-and-html.md`: Add **Micro-Explorable Workbench Budget by Depth**, **Dynamic Plot Auto-Scaling & `<canvas>` HiDPI `devicePixelRatio` Rule**, **Strict 5-Layer SVG Painter's Order**, **Grouped Moving Label Backdrops (`<g transform>`)**, **Marker Color Parity**, **Zero Raw LaTeX in SVG `<text>`**, and **Stepper Step-1 Boot Rule** + active scroll-spy TOC requirement.
3. `references/checklists-and-examples.md`: Update v6 skeleton to include active scroll-spy + progress bar, `<g>`-grouped moving labels, varied MC key reminder, and expanded Stage 7 SME & SVG verification checklist.

### C. Deterministic Upgrades to `scripts/validate_lesson.py` (v5 -> v6)
Add 6 general, topic-agnostic deterministic checks directly encoding the H1 defects (keeping `--self-test` passing with assert-based tests):
1. **Rect-covered arrow endpoints:** Detect `<line>`/`<path>` with `marker-end` whose endpoint lies strictly inside a later-painted opaque `<rect>` (catches hidden arrowheads like `H-T5` Fig 1).
2. **Shape-covered SVG `<text>`:** Detect `<circle>` or opaque `<rect>` painted *after* `<text>` whose geometry covers the text's bounding box (catches clipped text like `H-T5` Fig 3).
3. **Raw ASCII LaTeX in SVG `<text>`:** Flag `^{` or `_{` inside SVG `<text>` elements (catches `H-T2` Fig 2).
4. **Dead `.active` TOC CSS without scroll-spy JS:** Flag `.toc-bar ... .active` CSS when `<script>` has no scroll/IntersectionObserver toggle for `'active'` (catches `H-T3`).
5. **`<canvas>` HiDPI `devicePixelRatio` check:** Flag `<canvas>` elements when `<script>` lacks `devicePixelRatio` scaling (catches `H-T3`).
6. **Acronym ordering check (visible text before expansion):** Extend domain acronym list (`DFS`, `CPU`, `RAM`, `SLRU`, `OLTP`, `GVN`, `RPO`, `DAG`, `BOS`) and warn when an acronym appears in visible headings/TOC/prose *before* its `Full Name (ACRONYM)` expansion (catches `H-T2` TOC and `H-T5` Bridge 2).
