# Generation 1 critique, resolution research, and v2 action plan

## 1. Gen 0 vs. Gen 1 blinded and deterministic results

Blinded comparative judging was executed by `Gemini Carbon (High)` across two independent passes (Pass 1: `docA -> docB`; Pass 2: `docB -> docA`, with order flips scored as ties).

| Topic | Gen 0 Det. (/100) | Gen 1 Det. (/100) | Gen 0 Blind (/30, P1/P2) | Gen 1 Blind (/30, P1/P2) | Verdict |
|---|---:|---:|---:|---:|---|
| 1. Electronics (`buck-converter`) | 72.5 | 100.0 | 22 / 21 (21.5) | 19 / 24 (21.5) | **Tie** (order flip) |
| 2. Medicine (`raas-blood-pressure`) | 77.0 | 100.0 | 17 / 19 (18.0) | 23 / 24 (23.5) | **Gen 1 (+5.5)** |
| 3. Psychology (`signal-detection-theory`) | 68.0 | 100.0 | 21 / 22 (21.5) | 26 / 27 (26.5) | **Gen 1 (+5.0)** |
| 4. Distributed Systems (`raft-split-brain`) | 76.0 | 100.0 | 18 / 19 (18.5) | 25 / 25 (25.0) | **Gen 1 (+6.5)** |
| 5. Finance (`accrual-vs-cashflow`) | 68.0 | 100.0 | 18 / 20 (19.0) | 25 / 25 (25.0) | **Gen 1 (+6.0)** |
| **Mean** | **72.3** | **100.0** | **19.7** | **24.3** | **4 Wins, 1 Tie, 0 Losses (+4.6)** |

Verbosity check: Gen 1 was shorter in file size than Gen 0 on 4 of 5 topics (mean 2,116 words vs. Gen 0 mean 2,446 words, a 13.5% word reduction). Gen 1 won on precision and register discipline, not length.

However, the validator v1 hit a **100.0/100.0 ceiling** while real instructional, safety, visual, and technical defects remained in Gen 1.

## 2. Gen 1 defect clusters (direct inspection + dual-pass blinded review)

1. **Prerequisite violations, forward references, and single-step term bursts:**
   - `buck-converter`: Step 2 Fig 2 showed "Diode off" before Step 3 taught the diode; Step 6 instructed "check the feedback divider resistors" when Steps 1–5 never introduced a feedback loop.
   - `raas-blood-pressure`: Step 2 introduced 11–12 new terms in one step and never expanded `RAAS` across the entire lesson.
   - `signal-detection-theory`: Step 3 displayed and tested `d' = 2.00` before Step 4 defined `d'`; Step 4 plotted `ROC` curves without explaining `ROC` in prose.
   - `raft-split-brain`: Step 4 trace used `matchIndex` and Step 5 used `commitIndex` before Step 6 defined them.
   - `accrual-vs-cashflow`: Used `P&L` without expanding *Profit and Loss*.
2. **Unclosed prediction loops:**
   - `buck-converter` and `raas-blood-pressure` placed Step 1 `<textarea>` predictions with zero JS listener or later reveal.
   - `accrual-vs-cashflow` confirmed "Prediction saved" on Step 1 without ever re-displaying the learner's guess beside the real mechanism later.
3. **Visual directionality, schematic poverty, dark-mode contrast failures, and interactive math bugs:**
   - 4 of 5 Gen 1 lessons omitted `<marker>` arrowheads across flow, current, and RPC diagrams (leaving opposite-direction RPC arrows in `raft-split-brain` Fig 2 visually undirected).
   - `buck-converter` drew the inductor as a plain `<rect>` and had a waveform y-axis bug (`yHi` at half height while label read `12V`).
   - `signal-detection-theory` drew a 2×2 text table inside `<svg>` and had a static fallback path offset on `#hit-area`.
   - `buck-converter` and `raas-blood-pressure` hardcoded `#ffffff` text onto bright dark-mode `--fb-accent` / `--fb-teal` / `--fb-warn` fills (`~2.0:1` WCAG contrast failure).
   - `accrual-vs-cashflow` clamped its CCC timeline at 120 days while sliders allowed 150 days.
4. **Procedural safety ordering, unguarded branches, trailing conditions, and count drift:**
   - `raas-blood-pressure` Procedure B put `Repeat the blood draw` BEFORE `If ECG shows changes, give IV calcium`, and left acute insulin/binder steps unguarded by an `If` condition.
   - `buck-converter`, `raas-blood-pressure`, `signal-detection-theory`, and `raft-split-brain` placed conditions at the *end* (`...before resistance tests`, `...when potassium is 6.0 mEq/L or higher`, `...unless you restore...`) inside STE warnings and recovery steps.
   - `accrual-vs-cashflow` heading and diagram promised a "five-step" procedure while the `<ol>` listed 7 steps.
   - `signal-detection-theory` placed 12 ungrouped numbered steps in one flat `<ol>`.
5. **Technical precision slips under simplification:**
   - `buck-converter`: defined inductor as "stores energy as current" (energy is stored in the magnetic field), omitted DCM boundary assumption, mapped open flyback diode under DC overvoltage > 5.25 V instead of switch-node breakdown spike, and omitted shorted high-side switch.
   - `accrual-vs-cashflow`: called AR "profit earned" instead of uncollected revenue (asset).
   - `raft-split-brain`: muddled Raft Figure 8's rival-term overwrite scenario without a concrete worked trace.
   - `signal-detection-theory`: called signed `z(FA)` a positive "distance" and asserted `β_opt` without showing marginal loss balance.
6. **Worked-example and retrieval disconnects:**
   - `buck-converter` Checkpoint 2 asked for `D` at `12 V -> 5 V` right under the default simulator displaying `0.42` and `5.04 V`, and jumped `V_in` from `12 V` to `15 V` mid-lesson.

## 3. Critique-resolution research (real-world methods)

Before changing `SKILL.md`, we researched how real-world instructional designers, safety-critical writers, accessibility engineers, and STEM editors prevent each defect class:

1. **Concept Inventory + Dependency Matrix (Preventing forward references & term overload):**
   - Instructional designers build a private **Concept Inventory** mapping every technical term, symbol, and acronym to the exact step that introduces it, then audit usage against introduction via a **Dependency Matrix** (`used_step >= introduced_step`).
   - Working-memory chunking limits each content step to **at most 3 to 4 new domain terms** (split dense cascades like RAAS across 2 focused steps or limit terms to strictly essential actors).
   - Expand every domain acronym on its first occurrence (`Renin-Angiotensin-Aldosterone System (RAAS)`, `Profit and Loss (P&L)`, `Receiver Operating Characteristic (ROC)`).
2. **Predict-Observe-Explain (POE — White & Gunstone, 1992):**
   - An open prediction textarea creates zero conceptual change unless the loop closes. Closing the POE loop requires storing the learner's Step 1 text in JS state and **re-displaying it verbatim in the revelation step** beside the causal explanation so the learner actively reconciles their prior belief against evidence.
3. **WCAG 2.2 Semantic Contrast Pairing & Accessible SVG Schematics:**
   - WCAG 1.4.3 (4.5:1 normal text) and 1.4.11 (3:1 non-text strokes/arrowheads) require paired **on-fill foreground tokens** (`--fb-on-accent`, `--fb-on-warn`, `--fb-on-ok`) that switch to dark ink (`#0f172a` / `#11161b`) in `@media (prefers-color-scheme: dark)` whenever `--fb-accent` lightens. Hardcoding `#ffffff` on accent fills guarantees dark-mode contrast failures.
   - Every directional schematic connector MUST reference a `<defs><marker>` arrowhead whose fill shares the connector's CSS variable token. Never encode a 2×2 text table as an SVG; draw real domain geometry (inductor coils, vessel lumens, probability curves).
4. **Human-Factors Emergency Checklists & Condition-Action STE Design:**
   - Aerospace and clinical safety procedures separate **life/hardware-critical triage FIRST** from diagnostic confirmation, limit ungrouped lists to **5 to 7 steps** (group longer procedures into labeled phases), and enforce strict **Condition-Action (`If [measurable trigger], [imperative action].`)** on *every* conditional branch and *every* `WARNING`/`CAUTION` — never trailing conditions after the verb.
5. **Pedagogical Content Knowledge (PCK) & SME Technical Accuracy Audit:**
   - Simplification must remain structurally honest so learners never have to unlearn a falsehood later. Adding a mandatory pre-validation **SME Accuracy & Boundary Audit** catches sign errors (`z(FA)` sign), asset vs. profit errors (`AR`), fault-mechanism mismatches (shorted switch vs. open diode), and simulator-gives-away-quiz collisions.

## 4. Action plan for Skill v2 and Validator v2

| # | Target defect cluster | Concrete change in `SKILL.md` / `references/` | Mechanical gate in `validate_lesson.py` v2 |
|---|---|---|---|
| 1 | Forward references, unexpanded acronyms, term overload | Add mandatory private **Dependency & Term Budget Check** in Stage 2: max 3–4 new domain terms per content step; zero forward references in text, SVGs, sliders, or procedures; expand every acronym on first use. | Detect common unexpanded acronyms; check SVG labels and prose consistency; warn on step term bloat. |
| 2 | Unclosed prediction loops | Require a **Closed POE Loop** in Stage 6: capture Step 1 prediction in JS and re-display it inside a dedicated comparison box on the resolution step (or summary) beside the causal explanation. | Verify `data-quiz="prediction"` input ID is read in `<script>` and rendered into a target comparison element (`data-prediction-echo`). |
| 3 | Dark-mode contrast, missing arrowheads, SVG tables, simulator bugs | Mandate `--fb-on-accent` / `--fb-on-warn` tokens (dark ink in dark mode; NEVER hardcode `#ffffff` on accent fills). Mandate `<defs><marker>` arrowheads on directional SVGs. Ban redrawing tables as SVGs and require real domain symbols (coil path for inductors, curves/lumens for physics/bio). Verify simulator axis range covers slider max and never gives away a quiz answer. | Fail `#fff`/`#ffffff` on accent/teal/warn buttons or SVG text without `--fb-on-*` token; check `<marker>` presence across SVGs; run `node --check` on inline `<script>` blocks. |
| 4 | Safety ordering, unguarded branches, trailing STE conditions, count drift | Require **Urgency-First Ordering** (life/hardware safety before confirmation), explicit `If` guards on every conditional branch, **condition-first** inside `WARNING`/`CAUTION` blocks too (no trailing `before/when/unless`), max 7 ungrouped steps per `<ol>` (split into named phases above 7), and exact heading-to-list step count parity. | Flag trailing conditions (`before `, `when `, `unless `) inside `ste:warning` / `ste:procedure` / `ste:recovery`; flag heading count mismatch (`five-step` vs 7 `<li>`); flag ungrouped `<ol>` > 8 items in STE blocks. |
| 5 | Technical accuracy slips & worked-example continuity | Add a mandatory **Stage 6.5: SME Technical & Math Accuracy Audit** before running the script: check formula signs, domain definitions, fault-to-symptom physics, worked-example variable continuity, and quiz non-leakage from simulator defaults. | Check `node --check` JS syntax + static SVG geometry sanity. |
| 6 | Hands-on verification before Skill v2 rollout | Manually edit and correct Gen 1 `buck-converter.html` and `raas-blood-pressure.html` into `studio/cohort-beta-edited/` and prove both pass Validator v2. | Run `validate_lesson.py` v2 on both `cohort-beta` (proving v2 catches Gen 1 bugs) and `cohort-beta-edited` (proving fixes pass cleanly). |
