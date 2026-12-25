# Narrative decisions and spoken screenplay

Read this reference in Stage 1 and Stage 2. The method turns verified content into a narrative brief and a speakable screenplay. Feynman is a source of teaching discipline, not a persona to copy.

## Narrative is the causal spine

Make narrative carry the causal structure of the explanation. Apply the removal test to every story detail: if it does not return in the explanation, cut it. Story wrapping adds little when the exposition already carries the causality.

- State the objective as one outcome sentence.
- Let the opening puzzle, each complication, and the payoff share one causal chain.
- Prefer the lightest spine that serves the objective.
- Label simplifications, analogies, and open questions where they appear.
- End with a prediction or explanation task, not recognition.

## Decide backward before writing the script

Fill the narrative record in this order. Later decisions must serve earlier ones.

| Decision | Question |
|---|---|
| Learner | Who watches, and what do they already know? |
| Objective | What can the learner explain, predict, or do afterward? |
| Central question | What one answerable question drives the video? |
| Promise and payoff | What does the opening promise, and where is it delivered? |
| Stakes | What changes when the learner answers correctly? |
| Starting misconception | What wrong model does the learner likely hold? |
| Narrative spine | Which causal shape fits the objective best? |
| Discovery and definition order | What must be experienced before a term is named? |
| Scope and segment map | Which beats and claims fit the runtime, and what is cut? |
| Emotional arc and fidelity | Where do curiosity, tension, and resolution come from? |

Choose one spine and record one rejected alternative.

| Spine | Best for | Watch for |
|---|---|---|
| Contrasting cases | Definitions, categories, algorithms, statistics | Cases must differ in one relevant way. |
| Failure and repair | Debugging, systems, misconceptions | The failure must follow from the naive model. |
| Worked example with comparison | Procedures, proofs, calculations | The example must expose the structure, not just produce an answer. |
| Invent before telling | Mechanisms and rules with a plausible guess | The guess must be testable on screen. |
| Historical discovery | Ideas whose old explanation was wrong | Keep dates accurate and skip hero worship. |
| Design challenge | Systems and engineering tradeoffs | Constraints must be real and visible. |
| Mystery or puzzle | Surprising results | The answer must not depend on withheld definitions. |
| Formal derivation | Advanced mathematics and proofs | Motivation is limited, so use direct instruction when it wins. |

Ground tension in a real discrimination, constraint, or failed prediction. Use a puzzle to delay the name of an idea, never a definition the learner needs to reason.

## Feynman checks

Feynman's usable tone is prepared informality. The lectures were carefully structured and edited, then delivered in direct, conversational language. Use your own voice with the same structure, direct address, and respect for the learner.

The encodable cycle runs in eight beats:

1. State the one idea as an outcome.
2. Show a concrete phenomenon or anomaly.
3. Ask one answerable question and invite a guess.
4. Present one candidate model with its mapping and limits.
5. Test the model against a contrast, trace, or prediction.
6. State the formal rule and mark what it assumes.
7. Check the learner with prediction or explanation without the new term.
8. Return to the opening and name what remains open.

Use these checks before drafting:

- One load-bearing idea owns the video.
- Every term is grounded before it carries reasoning.
- Every analogy states what maps and where it breaks.
- Every derived claim traces back to a premise or observation.
- Uncertainty appears only at a real fault line.
- The ending asks for an explanation or prediction without the new label.
- A recap adds a link or decision rule and never repeats a sentence.
- An assumptions card appears when a temporary model is false and breaks later.
- Every adapted explanation is labeled as stable principle, dated illustration, simplified model, or contested claim.

Feynman's style fits mechanisms, algorithms, programming, systems, and statistical paradoxes when a concrete contrast exists. The style fits proofs and formal definitions as a motivating lens. For advanced mathematics, wide reference coverage, and exam procedures, use direct formal instruction and worked practice.

A full Feynman treatment needs at least four yes answers to these questions. Is there a phenomenon or surprising contrast? Is there one traceable mechanism or invariant? Does the learner have enough background for a concrete anchor? Is there an honest failure case or boundary?

Does the lesson have bounded uncertainty to state? Can a wrong first guess be corrected on screen? If two prerequisites are missing, split the lesson or bridge them first.

If a source explanation is wrong or dated, do not copy its authority. Use a correction card: state the old claim, the evidence that changed it, the current explanation, and what remains uncertain.

## Screenplay format

Write `script.md` as scene sections with a five-column table. The checker reads this exact shape. Each table row is one line ID. A line is one to three spoken sentences and one visible state change.

```markdown
## S01: A sorted row

| Line | Spoken line | Visual action | On-screen text | Tags |
|---|---|---|---|---|
| S01-L01 | Suppose sixteen sorted numbers sit in one row. | Reveal the sorted row and keep it fixed. | 16 sorted numbers | claim:C01 |
| S01-L02 | That ordering is the only promise we need. | Hold the row and mark its left and right ends. | sorted order | narrative |
```

Rules for the table:

- The scene heading must be `## <scene-id>: <title>` and match a plan scene.
- Use one row per spoken line with a stable ID such as `S01-L02`.
- Put exact spoken words in the Spoken line column. Do not add SSML, markup, or stage directions.
- Put visual action and visible text in their own columns. Use `-` for no on-screen text.
- Tag factual lines with `claim:<id>`. Tag other lines with one of `narrative`, `analogy`, or `boundary`.
- Put holds and timing in `plan.json`, never inside the spoken text.
- Avoid raw `|` characters inside table cells.

Every number, direction, qualifier, and symbol in script and on-screen text must match the ledger, model export, or a recorded calculation.

## Write for one pass through the ear

Write by speaking, not by rewriting lesson prose.

1. State the through-line in one sentence.
2. Build a facts box of agreed spoken forms.
3. Scale the beat count to runtime. Start with six to ten beats for three to six minutes.
4. Link each beat with because, but, or so.
5. Explain each beat aloud in two or three sentences, then transcribe it.
6. Check the facts, then shape one sentence per line.

Spoken syntax is shorter than written prose.

- Aim for 10 to 14 words per narration sentence. Most sentences should hold 8 to 15 words.
- Put known information first and the new claim near the end.
- Use active verbs and name the agent.
- Keep one term per concept. Give every it and this a clear antecedent.
- Keep spoken lists to four items or fewer.
- Name a misconception in the learner's words before refuting it.
- Ask at most one real question per beat and answer it within two sentences.
- Use we for shared reasoning and you for what the learner sees or tries.
- Cut chatty openers and empty signposting such as "now let's dive in".

Give every technical element one spoken form before drafting.

| Element | Spoken treatment |
|---|---|
| Definition | Concrete case, name, spoken definition, symbol if needed, boundary, one-line restatement |
| Equation | State the meaning first and the symbols second. Read grouping words such as "the fraction with numerator x plus one". Pause for 1 to 2 seconds after the formula. |
| Derivation | Narrate the move between lines and the reason for it. Do not read every symbol. |
| Number and unit | Round in speech and keep the exact value on screen. Say units one way and match the on-screen symbol. |
| Code | Name what a line does, read only important tokens, and pronounce identifiers the same way every time. Trace loops one pass at a time. |
| Diagram | Narrate the change and its meaning, not the layout. Use the same words on screen and in speech. |
| Edge case | State it in a short boundary sentence after the main case and keep it visible. |

## Timing and revision

Plan speech first, then add holds.

`runtime in seconds = 60 * words / speaking rate + holds`

Use 140 words per minute as a configurable default. Use 130 to 150 for technical speech. Dense notation needs 115 to 125 or longer holds. A diagram-heavy lesson spends about 15 to 20 percent of runtime not speaking.

At 140 words per minute, a 3-minute lesson has about 345 words and a 5-minute lesson about 574 words. Expect plus or minus 5 percent after a cold read. Label all timings estimated until narration is measured. Keep the planned pace for an overlong lesson and cut a beat or split the lesson.

Plan holds at these points. Treat the values as starting budgets.

- 1 to 2 seconds at the cold open.
- 1.5 to 3 seconds after a formula or definition.
- 1 to 2 seconds per visual build step.
- 3 to 5 seconds for a final comparison or result.
- 0.6 to 1.2 seconds between beats.
- 3 to 5 seconds on the end card.

Run a cold table read. Ask a narrator to read without stopping while a visuals reader speaks cues and a timekeeper tracks each beat. Log stumbles, rushed points, unclear references, and visual lag. Ask the narrator to retell the main argument. For a solo check, record the script, listen with eyes closed, and mark every sentence that makes you want to rewind.

Revise in six passes: argument, spoken syntax aloud, facts and notation, timing, visual sync, and accessibility. The audio-only listen is the strongest diagnostic.

## Narration, on-screen text, and captions

Keep three layers separate.

- Narration carries the argument.
- On-screen text carries labels, key terms, equations, units, and step markers beside the thing it names.
- Captions carry the words.

Place only short labels, terms, and values beside a diagram. Full narration sentences beside the same diagram split attention. Captions must be verbatim or lightly edited and must meet the chosen reading-rate limit. Add a text alternative with equations in MathML or LaTeX. Use `clear-guide-writing` in guide voice for motivation and transitions, and strict technical mode for definitions and procedures.
