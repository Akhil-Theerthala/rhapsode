# Narrative decisions and spoken screenplay

Read this reference in Stage 1 and Stage 2. The method turns verified content into a coverage-backed chapter plan and a speakable screenplay. Feynman is a source of teaching discipline, not a persona to copy.

## Narrative is the causal spine

Make narrative carry the causal structure of the explanation. Apply the removal test to every story detail: if it does not return in the explanation, cut it. Story wrapping adds little when the exposition already carries the causality.

- State the objective as one outcome sentence.
- Let one through-line connect every chapter.
- Cover all core insights at every effort.
- Give each chapter one main idea, one Feynman cycle, and one check.
- Label simplifications, analogies, and open questions where they appear.
- End each chapter with a prediction, explanation, or transfer check.

## Build the source coverage matrix

Before choosing a story spine, inventory every supplied resource. For each resource section, list each core insight and its prerequisite closure.

Define a core insight as a concept, procedure, relationship, or boundary that the resource treats as essential, central, or directly assessed. Include prerequisites required to understand it. Use Parable's source weights when assessment evidence exists: direct assessment evidence first, then repeated emphasis and central examples, then single mentions. Source weight sets emphasis and check placement. Source weight never grants permission to drop a core insight at low effort.

Give every core insight an ID. Copy core insights into `plan.json.insights`, then map them through `chapters[].insightIds`. The checker fails any core insight that no chapter maps. Map every core insight to a chapter, scene or line range, and check line in the coverage matrix. Record non-core deferrals with a reason. If a whole module from the source is missing, the matrix fails.

## Choose chapters before beats

Plan the chapter map before line-level beats. Each chapter is a complete teaching unit inside the video's one through-line. A lesson may have as many chapters as the content needs.

| Chapter field | Meaning |
|---|---|
| Question | The one answerable question this chapter resolves |
| Main idea | The single load-bearing idea of the chapter |
| Feynman cycle | Concrete case, model, test, formal rule, and check |
| Scenes | Scenes assigned to the chapter |
| Check line IDs | At least one line with role `check` and a hold of 3 to 5 seconds |

A chapter check must test the chapter's main idea. The check can ask for a prediction, an explanation without the new term, a trace, or a transfer to a fresh case. Follow the check line with an answer or reveal line, or open the next chapter by resolving it. A final check without an answer leaves the learner hanging.

## Decide backward before writing

Fill the narrative record in this order. Later decisions must serve earlier ones.

| Decision | Question |
|---|---|
| Learner | Who watches, and what do they already know? |
| Objective | What can the learner explain, predict, or do afterward? |
| Central question | What one answerable question drives the video? |
| Promise and payoff | What does the opening promise, and which line IDs deliver it? |
| Stakes | What changes when the learner answers correctly? |
| Starting misconception | What wrong model does the learner likely hold? |
| Narrative spine | Which causal shape fits the chapters best? |
| Chapter map | Which main idea and check does each chapter own? |
| Definition order | What must be experienced before a term is named? |
| Emotional arc and fidelity | Where do curiosity, tension, and resolution come from? |

Choose one spine and record one rejected alternative.

| Spine | Best for | Watch for |
|---|---|---|
| Contrasting cases | Definitions, categories, algorithms, statistics | Cases must differ in one relevant way. |
| Failure and repair | Debugging, systems, misconceptions | The failure must follow from the naive model. |
| Worked example with comparison | Procedures, proofs, calculations | The example must expose structure, not just produce an answer. |
| Invent before telling | Mechanisms and rules with a plausible guess | The guess must be testable on screen. |
| Historical discovery | Ideas whose old explanation was wrong | Keep dates accurate and skip hero worship. |
| Design challenge | Systems and engineering tradeoffs | Constraints must be real and visible. |
| Mystery or puzzle | Surprising results | The answer must not depend on withheld definitions. |
| Formal derivation | Advanced mathematics and proofs | Use direct instruction when motivation adds little. |

Ground tension in a real discrimination, constraint, or failed prediction. Use a puzzle to delay the name of an idea, never a definition the learner needs to reason. Avoid riddle hooks that withhold definitions, wait-for-it delays, mystery-box teasing, and invented villains.

## Opening frame

Open with a concrete puzzle or case, then state the one-sentence through-line immediately. Run all later cases inside that frame. The opening satisfies two needs at once: a concrete entry point and an overall frame before any case applies it. Discovery-style lessons may delay a formal name, never the operational meaning or the scope of the video.

## Feynman checks

Feynman's usable tone is prepared informality. The lectures were carefully structured and edited, then delivered in direct, conversational language. Use your own voice with the same structure, direct address, and respect for the learner. Avoid copied catchphrases, faux-naivety, accent coaching, and appeals to authority.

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

- One load-bearing idea owns each chapter.
- Every term is grounded before it carries reasoning.
- Every analogy states what maps and where it breaks.
- Every derived claim traces to a premise or observation.
- Uncertainty appears only at a real fault line.
- Every check asks for explanation or prediction without relying on recognition alone.
- A recap adds a link or decision rule and never repeats a sentence.
- An assumptions card appears when a temporary model is false and breaks later.
- Every adapted explanation is labeled as stable principle, dated illustration, simplified model, or contested claim.

A full Feynman treatment needs at least four yes answers to these six questions. Is there a phenomenon or surprising contrast? Is there one traceable mechanism or invariant? Does the learner have enough background for a concrete anchor?

Is there an honest failure case or boundary? Is there bounded uncertainty to state? Can a wrong first guess be corrected on screen?

Feynman's style fits mechanisms, algorithms, programming, systems, and statistical paradoxes when a concrete contrast exists. The style fits proofs and formal definitions as a motivating lens. For advanced mathematics, wide reference coverage, and exam procedures, use direct formal instruction and worked practice. The fit test chooses the treatment for each chapter. Effort does not override the fit test.

If a source explanation is wrong or dated, do not copy its authority. Use a correction card: state the old claim, the evidence that changed it, the current explanation, and what remains uncertain.

## Procedures, reference panels, and notation

Procedural and exam-facing lessons need reusable tools, not only examples.

- **Procedure card:** Give the repeatable method a short name, ordered steps, one full worked trace, and a decision rule for when it applies. For binary search, for example, fix the active window, check its middle item, and keep the half that can still hold the target.
- **Persistent reference panel:** Keep recurring rules, a notation matrix, or a mapping formula visible as concise labels in a panel. Register the panel as a continuity entity and reserve its screen space. Do not fill it with narration sentences.
- **Notation contract:** When one idea appears in more than one notation, list each symbol, formal meaning, spoken wording, on-screen label, and evidence ID in `record.md`. Check rendered labels against the contract. The contract covers function notation, matrix order, quantifier order, graph labels, formulas, and similar mappings.
- **Promise ledger:** Every spoken or on-screen promise names the line IDs that deliver it. Record the promise in `plan.json.promises` with `spokenBy` and later `deliveredBy` line IDs. A promised self-test or derivation must appear as real lines with roles and holds.

## Screenplay format

Write `script.md` as scene sections with a five-column table. The checker reads this exact shape. Each row is one line ID. A line is one to three spoken sentences and one visible state change.

```markdown
## S01: A sorted row

| Line | Spoken line | Visual action | On-screen text | Tags |
|---|---|---|---|---|
| S01-L01 | Suppose sixteen sorted numbers sit in one row. | Reveal the sorted row and keep it fixed. | 16 sorted numbers | claim:C01 |
| S01-L02 | That ordering is the only promise we need. | Hold the row and mark its ends. | sorted order | narrative |
| S01-L03 | Why does order change the search? | Hold the question for three seconds. | Why does order matter? | narrative |
```

Rules for the table:

- The scene heading must be `## <scene-id>: <title>` and match a plan scene.
- Use one row per spoken line with a stable ID such as `S01-L02`.
- Put display wording in the Spoken line column. The Spoken column is the caption text.
- Use `ttsText` in `plan.json` when the voice needs a different spoken expansion, such as numbers or symbols read as words.
- Put visual action and on-screen text in their own columns. Use `-` for no on-screen text.
- Tag factual lines with `claim:<id>`, `ledger:<id>`, or `source:<id>`.
- Tag non-claim lines with one of `narrative`, `analogy`, or `boundary`. Non-claim lines may also carry evidence tags.
- Escape a literal pipe inside a cell as `\|`, as in `P(A\|B)`.
- Put holds and timing in `plan.json`, never inside the spoken text.

Visual action wording may be refined in `plan.json` without copying it back to `script.md`. Spoken text, on-screen text, evidence tags, and kind tags must agree.

## Write for one pass through the ear

Write by speaking, not by rewriting lesson prose.

1. State the through-line in one sentence.
2. Build a facts box of agreed spoken forms.
3. Cut one chapter for each main idea in the coverage matrix.
4. Link each chapter and beat with because, but, or so.
5. Explain each beat aloud in two or three sentences, then transcribe it.
6. Check the facts, then shape one sentence per line.

Spoken syntax is shorter than written prose.

- Aim for 10 to 14 words per narration sentence. Keep every sentence under 26 words for the checker.
- Put known information first and the new claim near the end.
- Use active verbs and name the agent.
- Keep one term per concept. Give every it and this a clear antecedent.
- Keep spoken lists to four items or fewer.
- Name a misconception in the learner's words before refuting it.
- Ask at most one real question per beat and answer it within two sentences unless the line is a check with a hold.
- Use we for shared reasoning and you for what the learner sees or tries.
- Remove chatty openers, filler words, semicolons, and em dashes from spoken text.

Give every technical element one spoken form before drafting.

| Element | Spoken treatment |
|---|---|
| Definition | Concrete case, name, spoken definition, symbol if needed, boundary, one-line restatement |
| Equation | State the meaning first and the symbols second. Read grouping words such as "the fraction with numerator x plus one". Pause for 1 to 2 seconds after the formula. |
| Derivation | Narrate the move between lines and the reason for it. Do not read every symbol. |
| Number and unit | Round in speech and keep the exact value on screen. Say units one way and match the on-screen symbol. |
| Code | Name what a line does, read only important tokens, and pronounce identifiers the same way every time. Trace loops one pass at a time. |
| Diagram | Narrate the change and its meaning, not the layout. Use the same words on screen and in the spoken line. |
| Edge case | State it in a short boundary sentence after the main case and keep it visible. |

## Timing follows content

Plan the full content scope first, then estimate runtime.

`runtime in seconds = 60 * words / speaking rate + holds`

Use 140 words per minute as a configurable default. Use 130 to 150 for technical speech. Dense notation needs 115 to 125 or longer holds. Label all timings estimated until narration is measured. Record the provisional total in `record.md`. Derive exact timing in `timeline.json`.

Plan holds at these points. Treat the values as starting budgets.

- 1 to 2 seconds at the cold open.
- 1.5 to 3 seconds after a formula or definition.
- 1 to 2 seconds per visual build step.
- 3 to 5 seconds after a prediction or check question. A check line needs at least 3 seconds in the plan.
- 3 to 5 seconds for a final comparison or result.
- 0.6 to 1.2 seconds between beats.
- 3 to 5 seconds on the end card.

Never cut a core insight to hit a runtime. Remove restatement, then split the lesson into complete parts when comprehension benefits.

## Checks before Stage 3

- From the run folder, run `"$MIMESIS/scripts/check_plan.py" --script-prose script.md --extract-prose script-prose.md`.
- Run the `clear-guide-writing` linter on `script-prose.md` with `--pedantic`.
- Ask a fresh context to retell the through-line and each chapter check from the Spoken column alone.
- When audio exists, listen to the narration without the picture and mark every rewind point.

Revise in four passes: argument and coverage, spoken syntax aloud, facts and notation, timing and checks. The audio-only listen remains the strongest diagnostic once narration exists.

## Narration, on-screen text, and captions

Keep three layers separate.

- Narration carries the argument.
- On-screen text carries labels, key terms, equations, units, and step markers beside the thing it names.
- Captions carry the spoken display text verbatim.

Place only short labels, terms, and values beside a diagram. Full narration sentences beside the same diagram split attention. Captions must be verbatim and meet the caption limits in [Narration, timing, and captions](narration-and-timing.md). When narration is off, burned-in captions and the SRT sidecar carry the explanation.
