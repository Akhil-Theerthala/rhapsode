# Phase 2 Iteration 2 (H2) Blinded Critique, Real-World Research, Ablation Audit, and Final Skill v7 Action Plan

## 1. H1 vs. H2 Evaluation Summary (Validator v6 + Dual-Pass Blinded `Gemini Carbon (High)`)

All 5 H2 lessons (`studio/hard-h2/`) and 2 H0 repair trials (`studio/hard-h0-edited/`) were generated independently on `Gemini Helium (Medium)` using Skill v6 (explicitly decoupled from `how-to-teach-me.md`). Two independent blinded `Gemini Carbon (High)` review passes scored all 10 anonymized H1 vs. H2 files in normal order (`Pass 1`) and swapped order (`Pass 2`) on the 35-point 7-criterion Hard-Topic Rubric.

### Scoreboard (Unblinded Consensus)

| Topic (Requested Depth) | Validator v6 (H1 -> H2) | Pass 1 (`H1` vs `H2`) | Pass 2 Swapped (`H1` vs `H2`) | Consensus Mean (`H1` vs `H2`) | Margin | Consensus Winner |
|---|---:|---:|---:|---:|---:|---|
| **H-T1:** Transformer Circuits (`high`) | `100.0` -> **`100.0`** | 21 vs **30** | 25 vs **31** | 23.0 vs **30.5** | **+7.5** | **H2** |
| **H-T2:** SpanUQ NeurIPS (`medium`) | `93.0` -> **`100.0`** | 29 vs **30** | 27 vs **31** | 28.0 vs **30.5** | **+2.5** | **H2** |
| **H-T3:** Riemann Hypothesis (`low`) | `97.0` -> **`100.0`** | 22 vs **28** | 22 vs **30** | 22.0 vs **29.0** | **+7.0** | **H2** |
| **H-T4:** PostgreSQL SSI (`medium`) | `98.5` -> **`100.0`** | 28 vs **32** | 30 vs **32** | 29.0 vs **32.0** | **+3.0** | **H2** |
| **H-T5:** Compiler SSA (`high`) | `94.5` -> **`100.0`** | 27 vs **31** | 30 vs **32** | 28.5 vs **31.5** | **+3.0** | **H2** |
| **Mean (5 Hard Topics)** | **`96.60` -> `100.00`** | **25.4 vs 30.2** | **26.8 vs 31.2** | **26.1 vs 30.7** | **+4.6 / 35** | **5W - 0T - 0L** |

**Editing/Repair Trial Verification (`studio/hard-h0-edited/`):** Both flawed H0 drafts repaired with Skill v6 improved from `24.5` -> **`100.0`** (`transformer-circuits.html`, keeping all 6 interactive labs) and `27.5` -> **`100.0`** (`spanuq-neurips.html`, keeping all 6 interactive labs) on Validator v6 with zero critical failures.

Zero order flips occurred across all 5 pairs (10/10 individual pair verdicts favored H2 over H1). Skill v6's micro-explorables, subgoal-labeled derivations, Step-1 stepper boots, dynamic Y-axis auto-scaling, wired scroll-spy TOC, and 5-layer SVG painter's order produced unanimous gains across every topic and depth level.

---

## 2. Four Remaining H2 Defect Clusters (Converged Across Both Blinded Passes)

1. **Universal Verbless Noun-Phrase Fragment STE Definitions (all 5 H2 winners):**
   - Every H2 lesson formatted `data-ste-type="definition"` entries as colon-separated dictionary fragments lacking a finite main-clause verb (for example, `<strong>Circuit:</strong> A subgraph of model weights...`, `<strong>Basic block:</strong> A maximal straight-line sequence...`).
   - *Root cause traced directly to our own skeleton:* `references/checklists-and-examples.md` line 114 modeled `<p><strong>Formal term:</strong> Concise active-voice definition in <= 25 words.</p>`, teaching smaller models to emit verbless noun phrases.

2. **Worked-Example Arithmetic & Interactive Boundary-Input Inconsistencies (all 5 H2 winners):**
   - `H-T1`: Lab 2 set cross-pairing `b1 = l2IsFactored ? w2 : 0` even when `w1 = 0` (zero QK attention); checklist Step 5 omitted restricting the copying-eigenvalue check to *non-zero* eigenvalues (missing the `N_vocab - d_head` rank-deficiency zeros) and omitted positional input for `i - 1` attention.
   - `H-T2`: Worked Trace Step C stated `E[u₃] = 0.82` for Step B parameters whose exact mixture mean is `0.15(2/12) + 0.85(9/10.5) = 0.754`.
   - `H-T3`: Wave explorer caption claimed `σ₁ > 0.5` `"breaks past the dashed ±√x bound"` even though `2 x^{0.85} / 14.16 = 4.58 < √60 = 7.75` stays inside `±√x` across the plotted domain `[2, 60]`, and shifted `σ₁` without its symmetric `1 - σ₁` twin.
   - `H-T4`: Widget 2's relation-lock mode had concurrent `T2` and `T3` both update the exact same row `account_z` (triggering a `ww` row lock instead of an `rw` conflict), and omitted PostgreSQL's read-only `T_in` optimization caveat.
   - `H-T5`: Renaming Subgoal 1 restricted use-rewriting to `"ordinary assignments"`, omitting non-assignment reads (`return x`, `print(x)`, branch conditions).

3. **Empty Pre-JS Interactive SVG Paths & Layer-4 Edge-Pill Overlaps onto Node Boxes (`H-T1`, `H-T2`, `H-T3`, `H-T5`):**
   - `H-T2` (`#mob-comp1`, `#mob-mix`) and `H-T3` (`#zeta-wave-path`, `#env-upper`) declared `<path>` elements with no static `d="..."` attribute, leaving empty frames before JavaScript runs.
   - `H-T5` Fig 3 (`DF(B3)` pill `<rect x="438" y="64" width="90" height="20"/>`) cut 22 px into node `B3` (`<rect x="392" y="54" width="68" height="44"/>`); `H-T1` Fig 3 (`L1 copy [A]` pill) overlapped Pos 1's node rectangle.

4. **Residual Forward References (SVG Acronym Leaks & Intervening Bridge Spoilers) + Preserving Production Failure-Boundary Tables (`H-T2`, `H-T3`, `H-T4`, `H-T5`):**
   - `H-T2` rendered `SLUE` inside Figure 1 `<text>` before prose expansion, and Bridge 2 partially spoiled Section 1's POE before Section 3 echoed it.
   - `H-T4` left `SIREAD` unexpanded and used error code `40001` three sections before introducing `SQLSTATE 40001`.
   - H1's strongest preserved elements (production failure-boundary tables contrasting toy assumptions against real systems, `O(N²)` worst-case bounds, `undef` stack guards, external I/O side-effect cautions in retry loops) should remain explicitly prompted at `medium`/`high` depth.

---

## 3. Mandatory Critique-Resolution Research Synthesis

1. **ASD-STE100 Descriptive Complete-Sentence Rule (Section 3 & Section 6):**
   - ASD-STE100 prohibits dropping subjects or finite verbs to shorten definitions; every descriptive sentence must contain a complete subject and active finite main verb (`<= 25` words, noun clusters `<= 3` words, avoiding nominalizations and `-ing` participles).
   - **Action:** Replace dictionary fragments (`"Term: A noun phrase..."`) with finite-verb definitions (`"<strong>Circuit:</strong> A circuit connects weight matrices to compute one identifiable input-to-output operation."`) and enforce deterministically in Validator v7.

2. **Computational Essay Ground-Truth & Boundary Verification:**
   - In computational essays, worked examples act as golden ground-truth fixtures and interactive simulations must preserve algebraic/conservation invariants at extreme boundary inputs (`param = 0`, `min`/`max`, symmetric pairs, disjoint writes).
   - **Action:** Require a quick Python verification command during Stage 7 checking (a) every worked-example calculation against its displayed formula, (b) boundary-input invariants of interactive JS equations, and (c) that every live caption claim holds numerically on the plotted axis range.

3. **Prompt Ablation & Anti-Instruction-Dilution for Smaller Models (`Gemini Helium`):**
   - Empirical prompt-ablation literature shows that iterative accretion adds 30–50% redundant or domain-specific clauses that cause **instruction dilution** in smaller models, reducing schema and constraint adherence.
   - **Action (Ablation Audit):** Before freezing Final Skill v7, audit `SKILL.md` and all 4 `references/*.md` files to strip topic-specific dev-suite leakage (removing hard-coded hints about `Transformer Circuits`, `SpanUQ`, `Riemann`, `SSI`, `SSA`, `RAAS`, `ESR`, `P&L` wherever a general principle suffices), merge duplicate clauses across `SKILL.md` and `references/`, and keep `SKILL.md <= 110` lines.

---

## 4. Ablation Audit & Final Skill v7 / Validator v7 Action Plan

### A. Ablation & Anti-Overfitting Trim
- **Cut / Generalize:** Remove dev-topic-specific enumerations from `SKILL.md` and `references/pedagogy-and-triage.md` (replace topic lists like `attention-only without MLP/LayerNorm, Re(s) > 1, open interval (0, 1) clamping` with general domain-agnostic rules: *"state idealization assumptions, convergence/domain bounds, and scale/rank boundaries"*). Keep only 1–2 concise illustrative examples in `references/` where needed for clarity.
- **Deduplicate:** Remove repeated word-count/SVG-count listings duplicated verbatim between `SKILL.md` and `references/pedagogy-and-triage.md` while preserving `SKILL.md` as a crisp, self-contained 105-line workflow spine.

### B. Surgical v7 Additions to `SKILL.md` & `references/`
1. **Complete Finite-Verb STE Definitions (`SKILL.md` Step 5, `language-registers.md`, `checklists-and-examples.md`):** Require `"<strong>Term:</strong> <Subject> <finite active verb> ..."` (no verbless noun-phrase fragments, no `-ing` participles).
2. **Executable Python Parity & Edge-Input Check (`SKILL.md` Step 7, `pedagogy-and-triage.md`):** Before finalizing, run a short Python calculation verifying all worked-example numbers, testing simulator boundary inputs (`w = 0`, `min/max`, symmetry/disjointness invariants), and verifying live caption claims on the plotted range.
3. **Pre-Seeded Static SVG Curves & Clear Edge-Pill Whitespace (`SKILL.md` Step 4, `visual-and-html.md`):** Every `<path>`/`<polyline>` in static/interactive SVGs MUST carry non-empty initial `d`/`points` coordinates in HTML; place Layer-4 edge-label pills in clear whitespace with `>= 8px` clearance from every Layer-3 node box.
4. **Unspoiled Adjacent POE & Compact Failure-Boundary Table (`SKILL.md` Step 6, `pedagogy-and-triage.md`):** Place any POE immediately before its resolution section (never put a spoiling prerequisite bridge between the POE and its echo); include a compact **Scope & Failure Boundaries** table at `medium`/`high` depth (and an optional 4-step STE misconception-audit checklist at `low` depth).

### C. Final Validator v7 Upgrades (`scripts/validate_lesson.py`)
Add 4 general, topic-agnostic deterministic checks (verified with positive & negative asserts in `--self-test`):
1. **Empty pre-JS `<path>` / `<polyline>` check:** Flag any `<path>` without non-empty `d` or `<polyline>` without non-empty `points` inside `<svg>` (excluding `<defs>`).
2. **Layer-4 edge-pill overlapping Layer-3 node `<rect>`:** Flag any small opaque label pill `<rect>` (`h <= 26px`) drawn *after* a node `<rect>` (`h >= 28px`) that partially overlaps it (`ox > 4px, oy > 2px`) without being nested strictly inside it.
3. **Verbless noun-phrase STE definition check:** On `data-ste-type="definition"` `<p>` elements, strip leading `Term:` prefix and flag verbless fragments (`^(A|An|The|One|Two|Three|Any)\b` lacking a main-clause finite verb before `that`/`which`/`where`).
4. **SVG `<text>` in acronym-order check + `SIREAD`/`QK`/`OV`:** Include inline SVG `<text>` in visible document-order text so premature acronyms inside diagrams (like `SLUE` in Figure 1) are caught automatically.
