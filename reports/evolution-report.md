# Lesson-Making Skill (`lesson-making`) — Full Evolution Report (v1 to v7)

This report records the complete empirical development, critique-resolution research, iterative editing, ablation, and blinded validation of the standalone `lesson-making` AI agent skill across **seven versions (`v1`–`v7`)** and **two evaluation phases**, tested primarily on **`Gemini Helium (Medium)`** (smaller, faster author model) and audited by **`Gemini Carbon (High)`** (dual-pass blinded critic, normal + swapped order, order flips scored as ties).

---

## 1. Executive Summary

### Production Skill v7 Footprint (Post-Ablation, Domain-General)

| File | Lines | Role |
|---|---:|---|
| [SKILL.md](../SKILL.md) | 109 | Core 7-stage pipeline: Source Intake & Depth Scoping -> Triage & Bounded Gap-Bridging -> Causal Spine -> Mechanism-First + Visuals -> Dual Registers -> Retention & Micro-Explorables -> Executable Parity & Validator Gate |
| [references/pedagogy-and-triage.md](../references/pedagogy-and-triage.md) | 62 | Three depth levels (`low`/`medium`/`high`), forward-unlock bridge stop rule, Catrambone subgoal derivations, lies of omission vs. commission, Biggs constructive alignment, Haladyna MC balance, Python parity verification |
| [references/language-registers.md](../references/language-registers.md) | 89 | ISO 24495-1:2023 Plain language vs. ASD-STE100 rules, finite-verb formal definitions, Degani-Wiener human state transitions, condition-first warnings, BAD vs. GOOD rewrites |
| [references/visual-and-html.md](../references/visual-and-html.md) | 64 | Standalone Distill-style navigable HTML (zero locked pagination), companion skill routing (`frontend-design`, `diagram-design`, `anatomy`, `canvas-design`, `generative_ui`), 6-Domain WCAG Palette Matrix, micro-explorables, dynamic Y-axis scaling, 5-layer SVG painter's order |
| [references/checklists-and-examples.md](../references/checklists-and-examples.md) | 233 | Anti-anchoring standalone HTML v7 skeleton (`body`-scoped CSS tokens, wired scroll-spy TOC, `<g>`-grouped moving labels, finite-verb STE, overt recall `<textarea>`) + Stage 7 audit checklist |
| [scripts/validate_lesson.py](../scripts/validate_lesson.py) | 1,770 | Zero-dependency Python standard-library deterministic validator (hardened v7, `--self-test` verified with positive high/low fixtures + 15 regression traps) |
| **Total Skill Markdown Corpus** | **557** | Lean, ablated, domain-general (zero topic-specific benchmark hints; zero coupling to personal learning files) |

### Headline Empirical Results (Phase 2 — Hard Multi-Concept Topics on `Gemini Helium (Medium)`)

- **Deterministic Quality (Hardened Unified Validator v7, pass bar `>= 95.0/100` & `0` criticals):**
  - Unassisted Baseline **H0**: **`30.50 / 100`** (`0/5` pass, `11` critical failures, `0.0%` STE compliance)
  - Skill v5 (**H1**): **`93.84 / 100`** (`1/5` pass under hardened v7; `5/5` `100.0` under v5)
  - Skill v6 (**H2**): **`95.46 / 100`** (`3/5` pass under hardened v7; `5/5` `100.0` under v6)
  - Flawed H0 Drafts Edited with Skill v6 (**H0-Edited**, 2 topics): **`98.80 / 100`** (`2/2` pass under hardened v7; `2/2` `100.0` under v6, preserving all 6 interactive labs per draft)
  - Final Ablated Skill v7 (**H3 Core**, 5 hard topics): **`99.68 / 100`** unmodified `Gemini Helium` output (`5/5` pass, `0` criticals, `97.7%` STE including `data-feedback` attributes; **`100.00 / 100`** & `100.0%` STE after a 5-line post-audit active-voice `data-feedback` hotfix), WCAG `>= 7.09:1` AAA
  - Final Ablated Skill v7 (**H3 Unseen Holdout + Depth-Contrast Pair**, 2 lessons): **`99.00 / 100`** unmodified `Gemini Helium` output (`2/2` pass, `0` criticals; `zk-snarks-qap.html` `100.0`, `transformer-circuits-low.html` `98.0` due to 1 unescaped inner quote on `L774`; **`100.00 / 100`** after escaping `&quot;` in post-audit hotfix), WCAG `>= 7.27:1` AAA
- **Dual-Pass Blinded `Gemini Carbon (High)` Progression (35-point 7-criterion Hard-Topic Rubric):**
  - **H1 vs. H0:** Unanimous **`5W - 0T - 0L`** sweep (`22.3 -> 31.8 / 35`, **`+9.5 pts`**, 0 flips)
  - **H2 vs. H1:** Unanimous **`5W - 0T - 0L`** sweep (`26.1 -> 30.7 / 35`, **`+4.6 pts`**, 0 flips)
  - **H3 vs. H2 (Post-Ablation):** **`4W - 1T - 0L`** (`29.7 -> 31.5 / 35`, **`+1.8 pts`**, zero losses, zero ablation regressions; `C5` Dual-Register mean jumped from `3.0/5` to `4.8/5`)
  - **End-to-End H3 vs. H0:** Unanimous **`5W - 0T - 0L`** sweep (`20.3 -> 33.2 / 35`, **`+12.9 pts`**, `94.9%`, 0 flips)
  - **Unseen Hard Holdout (`zk-snarks-qap.html`, `medium`):** **`32.0 / 35`** (`91.4%`; Pass 1: `32`, Pass 2: `32`; `5/5` on Problem Demystification, Depth Calibration, Dual Register, Retention)
  - **Same-Source Depth Contrast (`transformer-circuits-low.html` [`low`] vs. `transformer-circuits.html` [`high`]):** **`33.0 / 35`** (`low`, `1,763` words, `0` bridge ramps, zero matrix derivations) vs. **`32.5 / 35`** (`high`, `4,039` words, `3` bounded bridges, full Kronecker/QK/OV derivations) — **unanimous PASS** across both blinded passes on structural depth calibration with zero lies of commission.

---

## 2. Phase 1 Evolution Archive (Broad Multi-Domain Suite, Skill v1 to v4)

Phase 1 built and validated `v1` through `v4` across five diverse domains (`buck-converter`, `raas-blood-pressure`, `signal-detection-theory`, `raft-split-brain`, `accrual-vs-cashflow`) plus an unseen holdout (`metal-fatigue` at both `medium` and `low` depth), proving iterative improvement and editing capability before the Phase 2 hard-topic pivot.

### 2.1 Phase 1 Deterministic Progression (Unified Validator v4 — `reports/audit-metrics.json`)

| Cohort | Skill / Mode | Files | Validator v4 Mean | Pass Rate (`>=95`, 0 crit) | Critical Failures | Mean Words | Distinct Light Accents |
|---|---|---:|---:|---:|---:|---:|---:|
| **Gen 0** (`studio/cohort-alpha/`) | Baseline (no skill) | 5 | `64.10 / 100` | `0 / 5` | 1 | 2,445.8 | 3 / 5 |
| **Gen 1** (`studio/cohort-beta/`) | Skill v1 | 5 | `85.04 / 100` | `0 / 5` | 0 | 2,116.4 | 5 / 5 |
| **Gen 1 Edited** (`studio/cohort-beta-edited/`) | Gen 1 repaired w/ v2 | 2 | `96.05 / 100` | `2 / 2` | 0 | 2,474.5 | 2 / 2 |
| **Gen 2** (`studio/cohort-gamma/`) | Skill v2 | 5 | `96.96 / 100` | `5 / 5` | 0 | 2,179.6 | 5 hex / 1 hue *(teal anchor bug)* |
| **Gen 3** (`studio/cohort-delta/`) | Skill v3 | 5 | `97.94 / 100` | `5 / 5` | 0 | 2,116.2 | 5 / 5 *(WCAG AAA)* |
| **Gen 4 Core** (`studio/cohort-epsilon/`) | Skill v4 (ablated) | 5 | **`100.00 / 100`** | **`5 / 5`** | **0** | 2,297.8 | 5 / 5 |
| **Gen 4 Holdout** (`studio/cohort-epsilon/metal-fatigue*.html`) | Skill v4 (`metal-fatigue` med & low) | 2 | **`100.00 / 100`** | **`2 / 2`** | **0** | 2,173.5 | 1 / 2 *(same domain)* |

### 2.2 Phase 1 Dual-Pass Blinded Reviews (`Gemini Carbon (High)`, 30-Point Rubric)

| Comparison | Pass 1 Mean | Pass 2 Swapped Mean | Consensus Mean | Delta | Record (W-T-L) | Research Log |
|---|---:|---:|---:|---:|---|---|
| **Gen 1 (v1) vs. Gen 0** | `23.6` vs `19.2` | `25.0` vs `20.2` | **`24.3`** vs `19.7` | **+4.6** | **4W - 1T - 0L** | [02-gen1-critique-and-research.md](../research/02-gen1-critique-and-research.md) |
| **Gen 2 (v2) vs. Gen 1 (v1)** | `24.2` vs `18.6` | `25.2` vs `19.0` | **`24.7`** vs `18.8` | **+5.9** | **5W - 0T - 0L** | [03-gen2-critique-and-research.md](../research/03-gen2-critique-and-research.md) |
| **Gen 3 (v3) vs. Gen 2 (v2)** | `25.4` vs `19.8` | `26.6` vs `21.4` | **`26.0`** vs `20.6` | **+5.4** | **5W - 0T - 0L** | [04-gen3-critique-and-research.md](../research/04-gen3-critique-and-research.md) |
| **Gen 4 (v4 ablated) vs. Gen 3 (v3)** | — | — | Parity maintained | Post-ablation | **2W - 2T - 1L** | Phase 1 final audit |

---

## 3. Phase 2 Pivot & Hard-Topic Evaluation (Skill v5 to v7)

Following user direction, Phase 2 decoupled the skill 100% from personal learning-profile rules (`how-to-teach-me.md`), moved to standalone Distill.pub-style scrollable interactive articles, introduced the **Three-Depth Architecture (`low`, `medium`, `high`)** with bounded source-centered gap-bridging, and switched to genuinely difficult, multi-concept benchmark topics ([research/05-hard-topics-and-depth-protocol.md](../research/05-hard-topics-and-depth-protocol.md)):

- **H-T1 (`high`):** Anthropic's *A Mathematical Framework for Transformer Circuits* (dense paper excerpt `studio/sources/transformer-circuits-excerpt.md`, weak linear algebra, missing Distill circuits primer)
- **H-T2 (`medium`):** *SpanUQ* NeurIPS 2026 (dense paper brief `studio/sources/spanuq-paper-brief.md`, missing DETR span queries & Mixture of Beta primers)
- **H-T3 (`low`):** *The Riemann Hypothesis* (reader does not yet know what the problem statement is; weak math; zero heavy proofs)
- **H-T4 (`medium`):** *PostgreSQL Serializable Snapshot Isolation (SSI) & Write Skew* (MVCC failure, Cahill `rw`-antidependency cycles, `SIREAD` locks, `SQLSTATE 40001` retry protocol)
- **H-T5 (`high`):** *Compiler SSA Form, Dominator Trees & Dominance Frontiers* (Cytron's `idom`, `DF(X)`, `DF+(S)`, stack-based renaming, SSA verifier pass)
- **H-Holdout (`medium`, H3 only):** *zk-SNARKs: Arithmetic Circuits -> R1CS -> QAP -> Schwartz-Zippel Check* (unseen cryptography/algebra/compiler pipeline)
- **H-DepthLow (`low`, H3 only):** *Anthropic's Transformer Circuits* at **`low` depth** from the exact same source excerpt as H-T1 (`high`)

### 3.1 Unified Cross-Cohort Validator v7 Progression (`reports/audit-metrics-unified.json`)

Every Phase 2 cohort was retroactively scored with the exact same **Hardened Validator v7** (`scripts/validate_lesson.py`, which scores `data-feedback` attributes in Band F, checks quote truncation, enforces depth-calibrated recall counts, verifies SVG `role="img"`/`aria-labelledby`, and accumulates `<g transform>` offsets):

| Cohort | Skill / Mode | Files | Hardened Validator v7 Mean | Pass Rate (`>=95`, 0 crit) | Critical Failures | Mean Words | Min WCAG Ratio | Mean STE Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **H0 Baseline** (`studio/hard-h0/`) | Unassisted `Gemini Helium` | 5 | `30.50 / 100` | `0 / 5` | 11 | 2,261.8 | N/A (`:root` bugs) | `0.0%` |
| **H1** (`studio/hard-h1/`) | Skill v5 | 5 | `93.84 / 100` | `1 / 5` *(5/5 on v5)* | 0 | 2,847.2 | `7.09:1` (AAA) | `91.6%` |
| **H2** (`studio/hard-h2/`) | Skill v6 | 5 | `95.46 / 100` | `3 / 5` *(5/5 on v6)* | 0 | 2,637.4 | `7.09:1` (AAA) | `83.9%` *(v7 verbless def catch)* |
| **H0 Edited** (`studio/hard-h0-edited/`) | Flawed H0 repaired w/ Skill v6 | 2 | `98.80 / 100` | `2 / 2` *(2/2 on v6)* | 0 | 2,740.5 | `7.27:1` (AAA) | `91.5%` |
| **H3 Core — Frozen** *(pre-hotfix `Gemini Helium`)* | **Final Skill v7 (ablated)** | 5 | **`99.68 / 100`** | **`5 / 5`** | **0** | 2,732.6 | **`7.09:1` (AAA)** | `97.7%` *(5 passive `data-feedback` lines)* |
| **H3 Core — Shipped** (`studio/hard-h3/`, post-audit hotfix) | **Final Skill v7 + 5-line active-voice hotfix** | 5 | **`100.00 / 100`** | **`5 / 5`** | **0** | 2,732.6 | **`7.09:1` (AAA)** | **`100.0%`** |
| **H3 Specials — Frozen** *(pre-hotfix `Gemini Helium`)* | **Final Skill v7 (ablated)** | 2 | **`99.00 / 100`** | **`2 / 2`** | **0** | 2,228.5 | **`7.27:1` (AAA)** | `100.0%` *(1 unescaped quote on `L774`)* |
| **H3 Specials — Shipped** (`zk-snarks-qap` + `circuits-low`) | **Final Skill v7 + 1-line `&quot;` hotfix** | 2 | **`100.00 / 100`** | **`2 / 2`** | **0** | 2,228.5 | **`7.27:1` (AAA)** | **`100.0%`** |

*(Transparency note: The blinded `Gemini Carbon (High)` evaluations in Section 3.3 judged the **frozen, unmodified** `Gemini Helium (Medium)` H3 outputs prior to the 6-line post-audit showcase hotfix.)*

### 3.2 Per-Topic Breakdown of Final H3 Validation Suite (`reports/hard-h3-metrics.json`)

| File | Depth | Validator v7 | Words | Prereq Bridges | SVGs (All Accessible) | MC Correct Keys | Min WCAG | STE Compliance |
|---|---|---:|---:|---:|---:|---|---:|---:|
| `studio/hard-h3/transformer-circuits.html` | `high` | `100.0` | 4,039 | 3 | 5 / 5 | `b, d, a, c` | `7.27:1` | `100.0%` |
| `studio/hard-h3/spanuq-neurips.html` | `medium` | `100.0` | 2,383 | 2 | 3 / 3 | `b, d, a` | `7.27:1` | `100.0%` |
| `studio/hard-h3/riemann-hypothesis.html` | `low` | `100.0` | 1,624 | 0 | 3 / 3 | `b, d, a` | `7.88:1` | `100.0%` |
| `studio/hard-h3/ssi-write-skew.html` | `medium` | `100.0` | 2,158 | 2 | 3 / 3 | `b, d, a` | `7.09:1` | `100.0%` |
| `studio/hard-h3/ssa-dominance-frontiers.html` | `high` | `100.0` | 3,459 | 2 | 4 / 4 | `c, a, d, b` | `7.13:1` | `100.0%` |
| `studio/hard-h3/zk-snarks-qap.html` *(Unseen Holdout)* | `medium` | `100.0` | 2,694 | 2 | 3 / 3 | `c, a, d, b` | `7.88:1` | `100.0%` |
| `studio/hard-h3/transformer-circuits-low.html` *(Depth Pair)* | `low` | `100.0` | 1,763 | 0 | 4 / 4 | `b, d, a` | `7.27:1` | `100.0%` |

### 3.3 Phase 2 Dual-Pass Blinded Scoreboards (`Gemini Carbon (High)`, 35-Point Rubric)

#### A. Generation-over-Generation Pairwise Progression

| Comparison | Pass 1 Mean | Pass 2 Swapped Mean | Consensus Mean | Margin | Consensus Record | Key Driver |
|---|---:|---:|---:|---:|---|---|
| **H1 (v5) vs. H0 (Baseline)** | `31.6` vs `20.6` | `32.0` vs `24.0` | **`31.8`** vs `22.3` | **+9.5** | **5W - 0T - 0L** | Decoupled Distill layout, bounded `Unlocks:` bridges, dual registers, WCAG AAA, Haladyna checks |
| **H2 (v6) vs. H1 (v5)** | `30.2` vs `25.4` | `31.2` vs `26.8` | **`30.7`** vs `26.1` | **+4.6** | **5W - 0T - 0L** | Multi-stage micro-explorables, subgoal derivations, Step-1 boot, dynamic Y-axis, 5-layer SVG |
| **H3 (v7) vs. H2 (v6)** | `31.0` vs `29.8` | `32.0` vs `29.6` | **`31.5`** vs `29.7` | **+1.8** | **4W - 1T - 0L** | Complete finite-verb STE (`C5: 3.0 -> 4.8/5`), pre-seeded static SVG paths/tables, zero ablation regression |
| **End-to-End H3 (v7) vs. H0** | `33.0` vs `19.8` | `33.4` vs `20.8` | **`33.2`** vs `20.3` | **+12.9** | **5W - 0T - 0L** | Full end-to-end gain on hard topics (`58.0% -> 94.9%`) |

*(Note: Individual pairwise judge scales recalibrate slightly across separate blinded batches when comparing against stronger vs. weaker opponents—for example, H3 scored `33.2/35` beside H0 and `31.5/35` beside strong H2. Within every single head-to-head batch, the newer skill won decisively with zero losses.)*

#### B. Final Head-to-Head Details: End-to-End H0 vs. H3 (Batch A)

| Topic (Depth) | Pass 1 (`H0` vs `H3`) | Pass 2 Swapped (`H0` vs `H3`) | Consensus (`H0` vs `H3`) | Delta | Winner |
|---|---:|---:|---:|---:|---|
| **H-T1:** Transformer Circuits (`high`) | `20` vs **`32`** | `20` vs **`33`** | `20.0` vs **`32.5`** | **+12.5** | **H3** |
| **H-T2:** SpanUQ NeurIPS (`medium`) | `17` vs **`33`** | `20` vs **`33`** | `18.5` vs **`33.0`** | **+14.5** | **H3** |
| **H-T3:** Riemann Hypothesis (`low`) | `20` vs **`34`** | `22` vs **`34`** | `21.0` vs **`34.0`** | **+13.0** | **H3** |
| **H-T4:** PostgreSQL SSI (`medium`) | `20` vs **`33`** | `20` vs **`34`** | `20.0` vs **`33.5`** | **+13.5** | **H3** |
| **H-T5:** Compiler SSA (`high`) | `22` vs **`33`** | `22` vs **`33`** | `22.0` vs **`33.0`** | **+11.0** | **H3** |
| **Mean (5 Hard Topics)** | **`19.8` vs `33.0`** | **`20.8` vs `33.4`** | **`20.3` vs `33.2`** | **+12.9** | **5W - 0T - 0L** |

#### C. Final Head-to-Head Details: H2 (Skill v6) vs. H3 (Ablated Skill v7) (Batch B)

| Topic (Depth) | Blinding Key | Pass 1 (`H2` vs `H3`) | Pass 2 Swapped (`H2` vs `H3`) | Consensus (`H2` vs `H3`) | Delta | Consensus Winner |
|---|---|---:|---:|---:|---:|---|
| **H-T1:** Transformer Circuits (`high`) | `docA`=H2, `docB`=H3 | `31` vs `28` | `27` vs **`31`** | `29.0` vs **`29.5`** | **+0.5** | **TIE** *(order flip)* |
| **H-T2:** SpanUQ NeurIPS (`medium`) | `docA`=H3, `docB`=H2 | `28` vs **`31`** | `30` vs **`32`** | `29.0` vs **`31.5`** | **+2.5** | **H3 WIN** |
| **H-T3:** Riemann Hypothesis (`low`) | `docA`=H2, `docB`=H3 | `28` vs **`31`** | `29` vs **`32`** | `28.5` vs **`31.5`** | **+3.0** | **H3 WIN** |
| **H-T4:** PostgreSQL SSI (`medium`) | `docA`=H3, `docB`=H2 | `31` vs **`33`** | `32` vs **`33`** | `31.5` vs **`33.0`** | **+1.5** | **H3 WIN** |
| **H-T5:** Compiler SSA (`high`) | `docA`=H2, `docB`=H3 | `31` vs **`32`** | `30` vs **`32`** | `30.5` vs **`32.0`** | **+1.5** | **H3 WIN** |
| **Mean (5 Hard Topics)** | — | **`29.8` vs `31.0`** | **`29.6` vs `32.0`** | **`29.7` vs `31.5`** | **+1.8** | **4W - 1T - 0L** |

#### D. Unseen Hard Holdout & Same-Source Depth Contrast (Batch A Parts 2 & 3)

| Special Evaluation | Pass 1 (/35) | Pass 2 (/35) | Consensus (/35) | Blinded Verdict |
|---|---:|---:|---:|---|
| **Unseen Holdout:** `zk-snarks-qap.html` (`medium`) | **`32`** | **`32`** | **`32.0 / 35` (`91.4%`)** | **5/5** on C1 (Problem Demystification), C2 (Depth Calibration), C5 (Dual Register), C7 (Retention); Python-verified exact `fractions.Fraction` QAP arithmetic |
| **Same-Source Depth Contrast:** `transformer-circuits-low.html` (`low`) vs. `transformer-circuits.html` (`high`) | **`32`** (`low`) vs **`32`** (`high`) | **`34`** (`low`) vs **`33`** (`high`) | **`33.0 / 35`** (`low`) vs **`32.5 / 35`** (`high`) | **Unanimous PASS** on structural depth differentiation: `1,763w` / `0` bridge ramps / conceptual SVGs / 4-step claim-reading checklist vs. `4,039w` / `3` linear-algebra bridges / full matrix derivations / 6-step ablation checklist, with zero lies of commission |

---

## 4. Generation-by-Generation Evolution Ledger (Critique -> Research -> Skill & Validator Delta)

Every upgrade followed the strict loop: **Test on `Gemini Helium (Medium)` -> Dual-Pass Blinded `Gemini Carbon (High)` Critique -> Dedicated Real-World Literature Research -> Action Plan -> Upgrade `SKILL.md` + `references/` + `validate_lesson.py` -> Snapshot**.

| Version | Snapshot | Primary Defect Clusters Observed | Pre-Action Research Applied | Key Skill & Validator Additions |
|---|---|---|---|---|
| **v1** | `skill-history/v1/` | Baseline Gen 0 leaked source phrases, used 46 em dashes, 28.3% procedural STE, JS-blank SVGs, generic AI card templates. | Mayer Multimedia/Cognitive Load, ABT Narrative, ISO 24495-1:2023, ASD-STE100, Ciechanowski/Distill visual journalism ([01-foundational-research.md](../research/01-foundational-research.md)). | 7-stage pipeline, 3-bucket triage, dual `data-register="plain"` / `data-register="ste"` blocks, companion visual skill routing, Validator v1. |
| **v2** | `skill-history/v2/` | Gen 1 had forward references, unexpanded acronyms, unwired Step-1 predictions, dark-mode white-on-bright contrast bugs, missing SVG arrowheads, trailing STE conditions (`before/when/unless`), and unsafe clinical step order. | Concept Inventory & Dependency Matrix, White & Gunstone POE Echo Loop, WCAG 2.2 on-fill tokens, Aerospace/Clinical urgency-first condition-action checklists ([02-gen1-critique-and-research.md](../research/02-gen1-critique-and-research.md)). | Dependency/Term budget, closed `data-prediction-echo`, `--fb-on-accent`/`--fb-on-warn`, `<defs><marker>` arrowheads, urgency-first STE, SME accuracy audit, Validator v2 (`node --check`). |
| **v3** | `skill-history/v3/` | Gen 2 cloned one teal/rust palette across all 5 topics (template anchoring), desynced interactive widget geometry from text, hid arrowheads behind circles, tested untaught recall items, used `.innerText` on hidden steps, and bundled 2 actions per `<li>`. | LLM First-Anchor Bias mitigation, CU Boulder PhET Linked-Representation Fidelity, SVG topology invariants, Biggs' Constructive Alignment, ASD-STE100 1-action atomicity ([03-gen2-critique-and-research.md](../research/03-gen2-critique-and-research.md)). | Anti-anchoring 6-Domain WCAG Palette Matrix (placeholders in skeleton), programmatic WCAG sRGB contrast `>= 4.5:1`, static SVG text/circle overlap checks, atomic 1-sentence/1-action `<li>`, `.innerText` trap check. |
| **v4** | `skill-history/v4/` | Gen 3 showed 69% Option-B MC key bias, omitted recall `<textarea>`, omitted human power-off state transition inside `<ol>`, drifted static SVG ticks from JS `mapX()`, leaked pixel math in captions, and used STE gerunds (`Before approving...`). | Haladyna MC Item-Writing Guidelines, Roediger & Karpicke Overt Commitment, Degani & Wiener NASA LOTO State Transitions, ASD-STE100 `-ing` gerund ban + ablation audit ([04-gen3-critique-and-research.md](../research/04-gen3-critique-and-research.md)). | Haladyna 4-option key balance, overt recall `<textarea>`, human state-transition checklist audit, shared `mapX()`/`mapY()`, gerund ban (`Before you <verb>`), first anti-overfitting trim. |
| **v5** | `skill-history/v5/` | Phase 2 pivot + H0 hard-topic baseline: 5/5 `:root` overrides, 27 micro-fonts, 3 source leaks, 0/10 accessible SVGs, 0% STE, unbridged math jargon walls, and locked 7-step wizards unsuitable for dense research papers. | Distill.pub / Karpathy scrollable interactive essays, 3-depth bounded prerequisite scoping with forward-unlock stop rule, problem-first demystification & design rationale ([05-hard-topics-and-depth-protocol.md](../research/05-hard-topics-and-depth-protocol.md)). | Complete decoupling from `how-to-teach-me.md`; sticky plain-word `<nav>` TOC layout; explicit `low`/`medium`/`high` depth rules & `data-bridge-unlocks`; Validator v5 (`--depth`). |
| **v6** | `skill-history/v6/` | H1 played it safe with single thin widgets, skipped high-depth derivations, clipped fixed-ceiling plots, buried arrowheads under later `<rect>` nodes, rendered raw `^{...}` LaTeX in SVG, committed subtle lies of commission, and left dead `.active` TOC CSS. | Bret Victor / Distill Micro-Explorables, Catrambone Subgoal Labeling, White & Gunstone POE Vocabulary Readiness, Cohen & Stewart Lies of Omission vs. Commission, Heckbert Nice-Number Auto-Scaling & 5-Layer SVG Painter's Order ([06-hard-h1-critique-and-research.md](../research/06-hard-h1-critique-and-research.md)). | Depth-calibrated micro-explorable budget, Step-1 stepper boot, subgoal-labeled derivations, zero lies of commission, two-case verifier audit, 5-layer SVG painter's order, Validator v6 (6 new checks: rect-covered arrows, shape-covered text, raw SVG LaTeX, dead `.active` TOC, `<canvas>` DPR, acronym order). |
| **v7** | `skill-history/v7/` | H2 had universal verbless noun-phrase STE definition fragments (caused by our own v6 skeleton!), occasional worked-trace arithmetic / `w = 0` boundary slips, empty pre-JS `<path>` elements, Layer-4 edge-pill node overlaps, and premature SVG acronyms. | ASD-STE100 §3/§6 Complete Finite-Verb Descriptive Clauses, Computational Essay Executable Python Parity & Boundary Testing, Prompt Ablation / Anti-Instruction-Dilution ([07-hard-h2-critique-and-research.md](../research/07-hard-h2-critique-and-research.md)). | Complete finite-verb STE definitions, mandatory Python worked-trace & edge-input check, pre-seeded static `<path d="...">` curves, Layer-4 pill clearance (`>= 8px`), adjacent unspoiled POE, failure-boundary tables, second domain-general ablation trim (`SKILL.md` = 109 lines), Validator v7 (4 new checks). |

---

## 5. Concrete Before vs. After Evidence (Verbatim On-Disk Excerpts)

### 5.1 Unassisted Baseline H0 vs. Final Skill v7 (H3) on `transformer-circuits.html` (`high` depth)

- **H0 Baseline (`studio/hard-h0/transformer-circuits.html`, Validator v7: `21.5/100`, Blinded: `20.0/35`):**
  - Overrides host CSS root on line 8 (`:root {`), uses `0` accessible SVGs, `0%` STE compliance, `0` overt recall fields, and leaks source framing on line 803:
    > `"Following the source paper, we make two deliberate simplifications..."`
- **H3 Final (`studio/hard-h3/transformer-circuits.html`, Validator v7: `100.0/100`, Blinded: `32.5/35` vs H0):**
  - Scopes light/dark WCAG AAA (`7.27:1`) tokens strictly on `body[data-depth="high"]`, provides `5` accessible pre-seeded SVGs, and bounds every missing linear-algebra prerequisite with an explicit forward-unlock tag (lines 621, 630, 652):
    ```html
    <div class="bridge-card" data-block="prereq-bridge"
         data-bridge-unlocks="h(x) = (A^h ⊗ W_O^h W_V^h) · x"
         data-register="plain">
    ```

### 5.2 Skill v6 (H2) Verbless STE Fragments vs. Final Skill v7 (H3) Finite-Verb STE Definitions

- **H2 (`studio/hard-h2/transformer-circuits.html`, line 423 — verbless noun-phrase fragment, `C5 = 3/5`):**
  > `<p><strong>Autoregressive transformer:</strong> A sequence model that predicts the next token from current and earlier tokens only.</p>`
- **H3 (`studio/hard-h3/transformer-circuits.html`, line 750 — complete finite-verb ASD-STE100 sentence, `C5 = 4–5/5`):**
  > `<p><strong>Residual stream:</strong> The residual stream stores the cumulative sum of token embeddings and all prior head outputs at every sequence position.</p>`

### 5.3 Same-Source Depth Calibration (`low` vs. `high` on Identical Source Excerpt)

| Dimension | `transformer-circuits-low.html` (`low`) | `transformer-circuits.html` (`high`) |
|---|---|---|
| Word Count | `1,763` words | `4,039` words (`2.29×`) |
| Prerequisite Bridge Ramps | `0` (inline intuition only) | `3` explicit `prereq-bridge` cards (vectors/matrices, Kronecker product, eigenvalues) |
| Formal Matrix Derivations | `0` (conceptual causal flow + toy numbers) | Full Kronecker mixed-product & K-composition derivations with numerical trace (`80.1%`) |
| STE Operational Checklist | 4-step claim-reading audit checklist | 6-step weight-inspection & Layer-1 ablation verification checklist |
| Blinded `Gemini Carbon (High)` Score | **`33.0 / 35`** | **`32.5 / 35`** |

---

## 6. Honest Residual Limitations & Unverified Boundaries

Even at `100.0/100` on Validator v7 and `31.5–33.2/35` in blinded review, `Gemini Carbon (High)` surfaced real residual boundaries when `Gemini Helium (Medium)` authors dense 2,000–4,000 word interactive HTML lessons:

1. **No Headless Browser Visual/Click Execution (Not Checked):** All HTML/JS validation ran via static DOM/SVG geometry heuristics (`validate_lesson.py` v7) and `node --check`. No headless browser (Playwright/Chromium) rendered live pixels, tested slider drag physics, or executed real DOM click paths.
2. **Subtle Deep-Domain SME Edge Slips Still Require Domain Review:** Static validators cannot verify deep semantic inversions inside domain prose or JS:
   - `studio/hard-h3/ssa-dominance-frontiers.html`: Phase 2 Step 6 (`L1243`) inverted `φ`-operand dominance wording (`predecessor dominates def_block` instead of `def_block dominates predecessor`, contradicting `L1137`), and `L1241` overstated intra-block strict dominance.
   - `studio/hard-h3/ssi-write-skew.html`: Phase 1 Step 2 (`L952`) pointed operators to `pg_stat_database.conflicts` (which tracks Hot Standby replica recovery cancellations, not primary `40001` SSI aborts).
   - `studio/hard-h3/spanuq-neurips.html`: Interactive greedy trace caption (`L1015`) said `"throws away s₂"` while its own JS table matched `q1 -> s₂` (`3/3`), and interior-mode bimodal Beta curves (`α, β > 1`) were labeled `"U-shape"`.
   - `studio/hard-h3/riemann-hypothesis.html`: `L528–529` conflated `1 - s` with vertical-line mirror `1 - s̄`, and `#t-slider` `step="0.01"` snapped `14.134725` to `14.13`.
   - `studio/hard-h3/zk-snarks-qap.html`: Mixed decimal `ℚ` numbers (`0.5`, `1.5`) beside finite-field `𝔽_101` notation and wrote `"p = 10,000 (assuming a nearby prime)"`.
3. **Static Validator Blind Spots Caught & Hardened After Cross-Model Audit:**
   - **Unescaped inner double quotes & passive `data-feedback` attributes (NOW FIXED):** Blinded review caught unescaped quotes on `studio/hard-h3/transformer-circuits-low.html:774` and the cross-model `Gemini Carbon (High)` audit caught that `<button data-feedback="...">` passive-voice strings were excluded from Band F scoring. Both are now enforced deterministically in hardened `scripts/validate_lesson.py` (with regression traps in `--self-test`), and the 6 affected lines across `studio/hard-h3/` were hotfixed post-audit (keeping frozen pre-hotfix scores `99.68` / `99.00` documented transparently in Section 3.1).
   - **Floating short arrows & dynamic JS-rendered SVG geometry (REMAINING):** `transformer-circuits.html` Figure 2 (`L833`) stopped an arrow `49px` short of its target box (static checks catch covered endpoints, not disconnected gaps); `ssa-dominance-frontiers.html` routed a dashed back-edge behind exit node `B6`; `ssi-write-skew.html` had a `4–6px` dynamic corner overlap in JS-generated `chain3` mode.
   - **Validator `FINITE_DEF_VERB_SG_RE` vocabulary coverage (REMAINING):** Closed finite-verb allowlists can still miss valid rare verbs not enumerated in the regex (expanded with `carries`, `guarantees`, `means` plus determiner-aware noun filtering during post-audit hardening).

---

## 7. Artifact Index

- **Production Skill v7:** [SKILL.md](../SKILL.md), [pedagogy-and-triage.md](../references/pedagogy-and-triage.md), [language-registers.md](../references/language-registers.md), [visual-and-html.md](../references/visual-and-html.md), [checklists-and-examples.md](../references/checklists-and-examples.md)
- **Deterministic Validator v7:** [validate_lesson.py](../scripts/validate_lesson.py)
- **Archived Snapshots:** `skill-history/v1/` through `skill-history/v7/`
- **Research & Action-Plan Logs:** `research/01-foundational-research.md` through `research/07-hard-h2-critique-and-research.md`
- **Unified Metrics & Ledger:** [audit-metrics-unified.json](audit-metrics-unified.json), [hard-h3-metrics.json](hard-h3-metrics.json), [decisions.tsv](../decisions.tsv)
- **Generated & Edited Lessons:** `studio/cohort-alpha/` through `studio/cohort-epsilon/` (including `metal-fatigue*.html` holdouts), and `studio/hard-h0/` through `studio/hard-h3/`
