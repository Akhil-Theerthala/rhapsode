# Pedagogy, content triage, dependency auditing, constructive alignment, and SME accuracy

Use this reference during Stages 1 to 4, Stage 6, and Stage 7 of `SKILL.md`.

## 1. The three-bucket Content Triage Table

Before writing HTML, sort every candidate fact from user sources or research into three buckets:

1. **CORE (Keep):** Directly needed to perform the target capability or explain its causal chain.
2. **PREREQUISITE (Inline Once):** Assumed baseline fact needed to grasp a CORE step. State briefly inline right before first use. Never tell the learner to open slides, transcripts, briefs, or external files (including inside quiz feedback attributes).
3. **CUT (Contain and Discard):**
   - Logistics and speaker filler ("Lab 3 is due Friday", "the brief states", "the lecturer said").
   - Historical trivia and tangential namedrops of unrelated systems.
   - Off-scope edge cases that cannot be properly traced within the lesson.
   - Decorative analogies that smuggle false physics or biology.

**Containment test:** If deleting a paragraph does not hurt the learner's ability to pass the checkpoints and execute the recovery procedure, delete it.

## 2. Concept Inventory and Dependency Matrix (Zero Forward References)

Before writing Step 1, list every technical term, symbol, component, and acronym beside the step that introduces it:

- **Per-step term budget:** Introduce at most **3 to 4 new domain terms** per content step. Split dense cascades across two focused steps.
- **Introduce the title concept early:** Name and ground the lesson's flagship term in Step 1 or Step 2 prose before any later quiz uses it.
- **Dependency rule (`used_step >= introduced_step`):** Audit prose, tables, SVG labels, simulator banners, quiz stems, and recovery steps against your table. Never show a symbol, status banner term, or diagnostic component before the step that explains it.
- **Acronym expansion rule:** Spell out EVERY domain acronym on its first visible use (including short symbols like `AC`, `DC`, `IV`, `SBP`, `DBP`, `QRS`, `CT`, `SD`, `P&L`, `ROC`). Spell out shorthand units inside SVGs (`10 amino acids`, not `10 aa`).

## 3. Biggs' Constructive Alignment & Haladyna Assessment Design

Intended Learning Outcomes (ILOs), Teaching/Learning Activities (TLAs), and Assessment Tasks (ATs) must trace 1-to-1 inside a self-contained module (Biggs, 1996):

1. **Zero untaught quiz mechanisms:** Every MC option, distractor explanation, and recall model answer MUST be answerable strictly from mechanisms taught in earlier steps. Never ask *"and why?"* about a mechanism (such as cellular rupture or alveolar fluid physics) unless earlier prose explicitly explained it. Test higher-order transfer by changing *numbers or scenarios* on taught principles.
2. **Haladyna 4-option key balance & fresh transfer numbers:**
   - Give every `[data-quiz="mc"]` **4 balanced options (`a, b, c, d`)** within 5 words of each other.
   - **Rotate correct keys across `a`, `b`, `c`, and `d`** so no single letter (especially `b`) dominates (`<= 50%` on any single option across the lesson).
   - **Use fresh transfer numbers** in applied MC stems—never copy the exact anchor numbers or table row immediately above, and never let a default simulator readout give away the adjacent quiz answer.
3. **Roediger & Karpicke overt retrieval before feedback:** Every `[data-quiz="recall"]` MUST include a `<textarea>` (or `<input>`) above its reveal button so the learner commits to an answer before viewing the STE model answer.
4. **Inline required reference tables:** If a worked example or STE procedure instructs the learner to look up a standard value (such as normal `z`-scores or material factors), include a compact 5-to-7-row lookup table directly inside that step so the lesson stays 100% executable offline.
5. **Cross-block consistency:** Ensure summary tables, narrative prose, worked examples, and recovery steps agree on every threshold, column definition, and decision condition.

## 4. Detail calibration and worked-example continuity

| Lesson part | Target depth | What to include | What to omit |
|---|---|---|---|
| **Intro** | Sharp (80 to 160 words) | Real problem with concrete numbers/symptoms; end capability; 1-sentence "watch for" cue; wired POE prediction prompt. | Definitions, equations, history, generic hype. |
| **Content step** | Complete for ONE idea (180 to 320 words + figure/example) | Observable cause -> mechanism -> formal name/formula + scope guard -> worked trace -> verified real-geometry SVG. | Second unrelated mechanism; > 4 new terms; bolded mechanical `**but**` / `**Therefore**` tags. |
| **Worked example** | Concrete, continuous, zero-magic | Reuse the SAME core scenario numbers across steps; work every displayed equation at least once numerically (both baseline and post-change states). | Abstract symbols only; unworked secondary formulas; skipped derivations. |
| **Recovery / procedure** | Atomic, closed human checklist | Condition-first warning (`<= 20w`), `<= 7` atomic `<li>` steps per named phase (`<= 20w` each), explicit state transitions, input-collection steps before formulas, contraindication guards. | Multi-sentence `<li>`; compound `and`/`or` actions; daemon-only steps; count mismatch with heading. |
| **Summary** | High-signal anchor (4 to 6 bullets) | What the learner can now predict, calculate, or fix. | New un-taught concepts; meta-rubric boilerplate; unsolicited wellness reminders. |

## 5. Closing the Predict-Observe-Explain (POE) loop without spoilers

A Step 1 prediction triggers conceptual change only when the learner compares their original belief against the real mechanism at the exact moment of resolution (White & Gunstone, 1992):

1. **Predict (Step 1):** Ask one crisp core-concept prediction question with `<textarea id="pred-input">`. Never add a reveal button inside Step 1.
2. **Observe & Explain (First resolution step):** Place `<div data-prediction-echo="true">` on the **very first step** that reveals the predicted outcome (never one step after an earlier worked example already spoiled the answer!).

## 6. Universal SME Technical Accuracy & Formula Scope-Guard Audit

Simplification must never plant a misconception the learner later has to unlearn:

1. **Explicit scope/parameter guards on every formula:** Never present a specialized equation as universal. Either include all governing terms (such as scale factors, balance terms, or non-cash adjustments) OR state the exact simplifying assumption immediately beneath the equation (for example, constant spread `σ = 1`, steady-state operating regime, zero supplier credit, or resting baseline), plus division-by-zero / boundary-value guards.
2. **Single-model conservation & equilibrium consistency:** Check every numerical label on a schematic, table, or simulator against governing conservation/loop laws (for example, Kirchhoff loop voltage sums, closed-loop feedback setpoints, mass/flux balance, or double-entry cash reconciliation). Never mix an ideal `0 V` assumption on one label with a non-ideal `-0.3 V` drop on the adjacent node of the same diagram.
3. **Complete causal proof rules:** Whenever a step proves a subtle edge case or multi-step failure (such as protocol consensus safety, fracture propagation, or physiological compensation), state every comparison rule or threshold needed for the reader to verify the proof without guessing.
4. **Domain table semantics & contraindications:** Verify every item sits in the correct conceptual column (e.g., non-cash adjustments belong in indirect reconciliation, never in a direct bank-cash ledger), and verify every clinical or hardware intervention checks safety contraindications before acting.
