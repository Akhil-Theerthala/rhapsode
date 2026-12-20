# Pedagogy, content triage, dependency auditing, constructive alignment, and SME accuracy

Use this reference during Stages 1 to 4 and Stage 7 of `SKILL.md`.

## 1. The three-bucket Content Triage Table

Before writing HTML, sort every candidate fact from user sources or research into three buckets:

1. **CORE (Keep):** Directly needed to perform the target capability or explain its causal chain.
2. **PREREQUISITE (Inline Once):** Assumed baseline fact needed to grasp a CORE step. State briefly inline right before first use. Never tell the learner to open slides, transcripts, briefs, or external files (including inside quiz feedback attributes!).
3. **CUT (Contain and Discard):**
   - Logistics and speaker filler ("Lab 3 is due Friday", "the brief states", "the lecturer said").
   - Historical trivia and tangential namedrops of unrelated systems.
   - Off-scope edge cases that cannot be properly traced within the lesson.
   - Decorative analogies that smuggle false physics or biology.

**Containment test:** If deleting a paragraph does not hurt the learner's ability to pass the checkpoints and execute the recovery procedure, delete it.

## 2. Concept Inventory and Dependency Matrix (Zero Forward References)

Before writing Step 1, list every technical term, symbol, component, and acronym beside the step that introduces it:

- **Per-step term budget:** Introduce at most **3 to 4 new domain terms** per content step. Split dense cascades (such as RAAS or multi-stage converters) across two focused steps.
- **Dependency rule (`used_step >= introduced_step`):** Audit prose, tables, SVG labels, interactive sliders, quiz stems, and recovery steps against your table. Never label `"Leader (T1)"` in Step 2's SVG before Step 3 teaches terms; never display `matchIndex` in a Step 5 simulator before Step 6 defines it; never test `"IV calcium"` in a table before expanding `Intravenous (IV)`.
- **Acronym expansion rule:** Spell out EVERY domain acronym on its first visible use (`Renin-Angiotensin-Aldosterone System (RAAS)`, `Alternating Current (AC)`, `Direct Current (DC)`, `Intravenous (IV)`, `Profit and Loss (P&L)`, `Receiver Operating Characteristic (ROC)`, `Standard Deviation (SD)`, `Computed Tomography (CT)`, `Electrocardiogram (ECG)`). Do not leave abbreviations like `10 aa` unexpanded inside SVGs (`10 amino acids`).

## 3. Biggs' Constructive Alignment & Self-Contained Assessment Traceability

Intended Learning Outcomes (ILOs), Teaching/Learning Activities (TLAs), and Assessment Tasks (ATs) must trace 1-to-1 inside a self-contained module (Biggs, 1996):

1. **Zero untaught quiz mechanisms:** Every MC option, distractor explanation, and recall model answer MUST be answerable using only mechanisms explicitly taught in earlier steps. Never ask a recall question whose model answer introduces an untaught cause (such as tourniquet-induced red-blood-cell hemolysis when hemolysis was never explained in Steps 1–5). Test higher-order transfer by changing *numbers or scenarios* on taught principles.
2. **Inline required reference tables:** If a worked example or STE procedure tells the learner to look up a value (such as converting `H` or `FA` via a normal `z`-score table), include a compact 5-to-7-row lookup table directly inside that step so the learner can execute the procedure offline.
3. **Non-leaky checkpoints:** Never ask a checkpoint question whose exact numeric answer sits directly visible in the default simulator readout immediately above it. Change the test numbers so the learner must apply the mechanism.
4. **Cross-block consistency:** Ensure summary tables, narrative prose, worked examples, and recovery steps agree on every condition and threshold (never show unconditional `"IV calcium"` in a summary table when Procedure B conditions IV calcium on ECG changes).

## 4. Detail calibration and worked-example continuity

| Lesson part | Target depth | What to include | What to omit |
|---|---|---|---|
| **Intro** | Sharp (80 to 160 words) | Real problem with concrete numbers/symptoms; end capability; 1-sentence "watch for" cue; wired POE prediction prompt. | Definitions, equations, history, generic hype. |
| **Content step** | Complete for ONE idea (180 to 320 words + figure/example) | Observable cause -> mechanism -> formal name/formula + scope guard -> worked trace -> verified real-geometry SVG. | Second unrelated mechanism; > 4 new terms; bolded mechanical `**but**` / `**Therefore**` tags. |
| **Worked example** | Concrete, continuous, zero-magic | Reuse the SAME core scenario numbers across steps (compute both baseline and post-change values, e.g., both Day-0 and Day-10 MAP, or both `x_c*` and resulting `H`/`FA`). Show intermediate steps and *why* each transition happens. | Abstract symbols only; skipped derivations; uncalculated claims. |
| **Recovery / procedure** | Atomic, urgency-first STE commands | Pre-procedure condition-first warning, `<= 7` single-action `<li>` steps per named phase (`<= 20` words each), explicit `If` guards, clinical/hardware contraindication guards, exact thresholds. | Multi-sentence `<li>`; compound `and`/`or` actions; count mismatch with heading. |
| **Summary** | High-signal anchor (4 to 6 bullets) | What the learner can now predict, calculate, or fix. | New un-taught concepts; meta-rubric boilerplate; unsolicited wellness reminders. |

## 5. Closing the Predict-Observe-Explain (POE) loop

A Step 1 prediction only produces conceptual change when the learner compares their original belief against the real mechanism (White & Gunstone, 1992):

1. **Predict (Step 1):** Ask one crisp core-concept prediction question with an `<input>` or `<textarea>` (`id="pred-input"`). Never add a spoiler button that reveals the answer inside Step 1.
2. **Observe & Explain (Resolution step):** Display a live comparison box (`data-prediction-echo="true"`) showing the learner's exact typed text beside the real causal answer so they explicitly resolve any misconception.

## 6. SME Technical Accuracy & Formula Scope-Guard Audit

Simplification must never plant a misconception the learner later has to unlearn:

1. **Attach explicit scope/parameter guards to every formula:** Never present a specialized equation as universal. Either include every governing parameter (`x_c* = midpoint + σ · ln(β_opt) / d'`, `Operating Cash Flow = Net Income - ΔAR - ΔInventory + ΔAP + Non-cash expenses`) OR state the exact simplifying condition immediately beneath it (`Valid when σ = 1.0`, `Valid in CCM`, `Assuming ΔAP = 0 and zero depreciation under Q1 Net-0 supplier terms`), plus boundary guards (`H = 0` or `1` -> `0.5/N` correction; `d' = 0` -> do not divide by zero).
2. **Verify closed-loop and equilibrium physics:** Trace actual feedback laws rather than guessing intuition (for example, in a buck converter with an open bottom feedback resistor `R_bot`, `R_top` connects `V_out` directly to the high-impedance `FB` pin, so the loop regulates `V_out` down to `V_ref = 0.8 V`—it does NOT sag to `0 V` while `V_FB > 0.8 V`; a shorted high-side switch drives `V_out` toward `V_in` even with `V_FB > V_ref`).
3. **Verify clinical/safety contraindications:** In medical recovery steps, check for contraindications before ordering interventions (for example, check for volume overload or pulmonary edema before starting intravenous fluid resuscitation for hypotension).
4. **Trace subtle protocol edge cases faithfully or cut them cleanly:** If you include Raft's Figure 8 indirect-commit rule, verify the exact causal sequence: an entry written in Term 2 sits on only 2 of 5 servers when Term 2 crashes -> a Term 3 leader writes locally -> the Term 2 entry reaches 3 of 5 servers *later* in Term 4 -> a Term 5 leader holding the Term 3 entry overwrites it (an entry already on 3 of 5 servers *during* Term 2 cannot be overwritten by Term 3 due to quorum overlap).
