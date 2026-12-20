# Pedagogy, content triage, dependency auditing, and SME accuracy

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

- **Per-step term budget:** Introduce at most **3 to 4 new domain terms** per content step. If a cascade (such as RAAS or a multi-stage circuit) has 8 to 12 terms, split it cleanly across two steps (for example, Step 2 = kidney pressure sensors + renin release; Step 3 = liver/lung cleavage chain into angiotensin II).
- **Dependency rule (`used_step >= introduced_step`):** Audit prose, SVG labels, interactive sliders, quiz stems, and recovery steps against your table. Never draw "Diode off" in Step 2 before Step 3 teaches the diode, never put `d'` on a Step 3 slider before Step 4 defines `d'`, and never instruct "check the feedback divider" in Step 6 if Steps 1 to 5 omitted the feedback loop.
- **Acronym expansion rule:** Spell out every domain acronym on its first occurrence (`Renin-Angiotensin-Aldosterone System (RAAS)`, `Profit and Loss (P&L)`, `Receiver Operating Characteristic (ROC)`, `Pulse-Width Modulation (PWM)`, `Electrocardiogram (ECG)`).

## 3. Detail calibration and worked-example continuity

| Lesson part | Target depth | What to include | What to omit |
|---|---|---|---|
| **Intro** | Sharp (80 to 160 words) | Real problem with concrete numbers/symptoms; end capability; 1-sentence "watch for" cue; wired POE prediction prompt. | Definitions, equations, history, generic hype. |
| **Content step** | Complete for ONE idea (180 to 320 words + figure/example) | Observable cause -> mechanism -> formal name/formula -> boundary assumption -> concrete worked trace -> real-geometry SVG. | Second unrelated mechanism; > 4 new terms; bolded mechanical "**but** / **Therefore**" tags. |
| **Worked example** | Concrete, continuous, zero-magic | Reuse the SAME core scenario numbers across steps (do not randomly switch `12 V` to `15 V`). Show intermediate arithmetic and *why* each step occurs. | Abstract symbols only; skipped derivations ("it follows that..."); asserting a number (`DIO = 30d`) without showing how it relates to the ledger. |
| **Recovery / procedure** | Urgency-first STE commands | Pre-procedure hazard warning, <= 7 steps per named phase (`<= 20 words` each), explicit `If` guards on conditional branches, exact thresholds. | Narrative commentary inside steps; unguarded acute steps; count mismatch with heading. |
| **Summary** | High-signal anchor (4 to 6 bullets) | What the learner can now predict, calculate, or fix. | New un-taught concepts; meta-rubric boilerplate ("All figures are self-contained..."); unsolicited wellness reminders. |

## 4. Closing the Predict-Observe-Explain (POE) loop

A Step 1 prediction only produces conceptual change when the learner compares their original belief against the real mechanism (White & Gunstone, 1992):

1. **Predict (Step 1):** Ask one crisp core-concept prediction question with an `<input>` or `<textarea>` (`id="pred-input"`).
2. **Observe & Explain (Resolution step):** Display a live comparison box (`data-prediction-echo="true"`) showing the learner's exact typed text beside the real causal answer so they explicitly resolve any misconception.

## 5. SME technical accuracy audit (preventing pedagogical lies)

Simplification must never plant a misconception the learner later has to unlearn:

- **Physical & domain precision:** Verify definitions against ground truth (an inductor stores energy in its *magnetic field*, not "as current"; Accounts Receivable is uncollected *revenue*, not pure profit; an open *top* feedback resistor spikes `V_out`, while an open *bottom* resistor sags `V_out`).
- **Signed math precision:** Clearly state sign direction whenever negative numbers appear (for example, `z(FA)` is negative when the cutoff sits right of the noise mean, which is why `z(H) - z(FA)` adds their magnitudes).
- **Non-leaky checkpoints:** Never ask a checkpoint question whose exact numeric answer sits directly visible in the default slider readout immediately above it! Change the test numbers so the learner must apply the mechanism.
- **No hand-waved edge cases:** Either give a clean 3-line concrete counterexample (such as Raft Figure 8 with Term 2 vs Term 3 vs Term 4) or cut the edge case cleanly.
