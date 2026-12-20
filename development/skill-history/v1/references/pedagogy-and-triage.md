# Pedagogy, content triage, and narrative engineering

Use this reference during Stages 1 to 4 of `SKILL.md` to decide *what* enters the lesson, *what* gets cut, *what order* ideas appear in, and *how deep* each step goes.

## 1. The three-bucket Content Triage Table

Before writing HTML, list every candidate fact from user materials (transcripts, slides, papers, briefs) or research in a private scratch note with three columns:

1. **CORE (Keep):** Directly needed to perform the target capability or explain the causal chain behind it.
2. **PREREQUISITE (Inline Once):** Assumed baseline fact needed to grasp a CORE step. Write it in 1 to 2 plain sentences right before it is used. Never ask the learner to open slides, transcripts, textbooks, or external files.
3. **CUT (Contain and Discard):**
   - Logistics and speaker filler ("Lab 3 is due Friday", "can you hear me", "as the brief states").
   - Historical trivia and biographical anecdotes that do not explain the mechanism.
   - Alternative systems or edge cases explicitly out of scope (mention at most in one boundary sentence if needed to state hidden assumptions, never as a side-track paragraph).
   - Decorative analogies that break under scrutiny.

**Containment test:** For every paragraph you draft, ask: *If I delete this paragraph, can the learner still pass the final diagnostic check and run the recovery script?* If yes, delete it.

## 2. Detail calibration (no fluff, no hand-waving)

Models fail in two opposite ways: textbook dumps (overwhelming walls of definitions) or hand-wavy summaries (skipping the causal link). Calibrate detail by role:

| Lesson part | Target depth | What to include | What to omit |
|---|---|---|---|
| **Intro** | Brief and sharp (80 to 160 words) | Real problem with concrete numbers/symptoms; end capability; 1-sentence "watch for" cue; optional core prediction. | Definitions, equations, history, generic hype ("In modern engineering..."). |
| **Content step** | Complete for ONE idea (180 to 350 words + figure/example) | Observable cause -> mechanism -> formal name/formula -> hidden assumption -> concrete worked numbers/trace -> causal figure. | A second unrelated mechanism; tangential edge cases; repeated recap of already-known steps unless needed as a 1-line legend. |
| **Worked example** | Concrete and zero-magic | Real numbers, explicit intermediate arithmetic or state transitions, and the *reason* behind each step. | Abstract placeholder letters only; skipping intermediate steps ("it follows that..."). |
| **Recovery / procedure** | Strict atomic commands | Ordered STE steps (`<= 20 words` each), hazard warnings first, measurable thresholds, exact recovery actions. | Narrative commentary inside steps; vague advice ("monitor carefully", "consider checking"). |
| **Summary** | High-signal anchor (4 to 6 bullets) | What the learner can now predict, compute, or fix, each in 1 to 2 concise sentences. | New concepts never taught in the lesson. |

## 3. Macro sequencing: Epitome and zoom-lens

Follow Reigeluth's Elaboration Theory and Fyfe & McNeil's Concreteness Fading:

1. **Epitome first (wide view):** Open with the simplest working whole-system situation (for example, one 5-node cluster split into 2 and 3, or one 12 V supply switched onto a 5 V load).
2. **Zoom in one mechanism at a time:** Isolate one variable or component per step in strict prerequisite order. Never reference a term or equation that is introduced in a later step.
3. **Concrete -> Iconic -> Symbolic inside each step:**
   - *Concrete:* Observable physical, biological, numerical, or behavioral event.
   - *Iconic:* Inline SVG showing forces, state change, or flow with labels on elements.
   - *Symbolic:* Formal technical name, formula, or rule mapped directly back to the visual.
4. **Zoom out (synthesis):** Connect the newly learned piece back to the opening problem and transition causally to the next gap it leaves open.

## 4. Narrative spine: replace AAA with ABT

Dry textbooks use **AAA** ("Fact 1, and Fact 2, and Fact 3"). Good technical lessons use **ABT** (**And, But, Therefore**):

- **Opening ABT:** "[System works normally in state X] **AND** [we need outcome Y], **BUT** [real failure/constraint Z breaks naive approach], **THEREFORE** [this lesson traces mechanisms 1..N to solve and recover from Z]."
- **Step-to-step causal bridges:** End or open each step by naming the exact remaining problem the previous mechanism did *not* solve yet. Example: "Quorums stop the 2-node side from committing, **but** the 3-node side still has no leader. **Therefore**, Raft slices time into increasing term numbers."

## 5. Craft habits from master technical educators

- **Karpathy (zero-magic & real faults):** Show real intermediate numbers or state tables and explicitly teach what breaks when one part fails.
- **Alammar (progressive visual encoding):** Reuse identical colors and positions across consecutive SVGs so the learner sees one evolving system rather than five unrelated charts.
- **Raschka (text-to-example parity):** Never leave an abstract paragraph stranded; follow every key mechanism with a worked trace that uses the exact same labels.
- **Ciechanowski (mechanism as visual):** Every arrow or curve in a figure encodes a real physical or logical relationship. Delete boxes that only hold bulleted text.
- **Matuschak (interleaved retrieval):** Place checks immediately after the mechanism they test, not only in a distant end-of-lesson quiz.
