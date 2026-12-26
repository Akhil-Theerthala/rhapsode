# Editorial guide

Use this reference when choosing a form or register, adapting support, checking meaning and boundaries, resolving craft questions, or reviewing examples. The linter covers local mechanics. The later sections cover choices that need author judgment.

## 1. Match form to reader need

Match the document's job to what the reader needs (Diátaxis):

| Form | Reader need | Main movement |
|---|---|---|
| Tutorial | Build skill through action | Concrete steps to a result |
| How-to guide | Complete a task | Goal, conditions, ordered moves |
| Reference | Look up exact behavior | Neutral description of machinery |
| Explanation | Understand why or how | Mechanism, context, trade-offs |

`guide` is a prose register used across forms, not a synonym for tutorial. Tag blocks by function, so a reference page can contain a `step` procedure and a short `guide` rationale.

Treat Diátaxis and Google developer style as practitioner frameworks, not empirical proof. Google calls its guide house style that does not claim objective correctness and invites departures that improve the content. ISO 24495-1 organizes plain language around relevant, findable, understandable, usable content. ASD-STE100 is a controlled-language standard. Lexis borrows selected STE rules as house conventions without the controlled dictionary.

## 2. Registers in detail

Assign a register to each block by its function. One page can mix all three written registers.

### `guide`

Use `guide` for motivation, framing, transitions, conceptual explanation, worked stories, checkpoint prompts (`Q:`), and frontmatter `lede` copy.

Lead with the main point, then give context. Keep one idea per sentence. Aim for at most 25 words per sentence and six sentences per paragraph as house editing targets. Break those targets deliberately when narrative flow or a precise technical statement needs room.

Warm second person, contractions, and `This <noun>` openings are welcome when the referent is clear. Each paragraph should add a fact, contrast, or step. Use a rhetorical question only when the next sentence answers it directly. Headings should tell the reader what the section covers.

### `spec` and `step`

Use `spec` for definitions, invariants, preconditions, scope limits, warnings, schema and API rules, checkpoint answers (`A:`), and other exact reference text.

- State the main fact first and keep one idea per sentence.
- Use active voice and name the actor, especially when a pronoun could be unclear.
- Cap descriptive sentences at 25 words and paragraphs at six sentences.
- Keep one term for one concept. Keep legitimate technical nouns such as `normalization` or `loss landscape`.
- Avoid semicolons, em dashes, spaced en dashes, and ambiguous prose slashes. Use periods, commas, `and`, or `or`.
- Use a vertical list for three or more parallel steps or conditions.

Use `step` for ordered procedures. Start each instruction with an imperative verb, put conditions before the command, and cap each instruction at 20 words. Use a condition and command in one step when the reader must check the condition first.

The length and punctuation limits are house rules for strict text, not universal English thresholds or proof of comprehension. If a precise invariant needs more space, split it into shorter statements without dropping conditions. Vague pronouns and isolated style words are advisory checks, not proof of a writing fault.

### `spoken` compatibility

Spoken narration, screenplays, presenter voice, and TTS wording belong to Akroasis. The `spoken` register remains in the linter for existing narration pipelines and compatibility. Do not load Akroasis for a written task.

## 3. Adapt support by profile and depth

Take `entry_profile` and `depth` from the user or the verified spine. Profile and depth are independent. When expectations or concrete background are missing before new teaching content or a major audience rewrite, stop and ask. Use the intake questions in Section 3.1 once, then wait for the reply. Infer background from the reader's stated goal and knowledge, never from topic difficulty alone.

Use provisional assumptions only when the user declines questions, wants output now, or interaction is unavailable. State those assumptions in two lines and make them easy to correct. Normalize legacy aliases `course_baseline` to `practitioner` and `researcher` to `advanced`. `review_effort` controls review budget only and never sets learner background or target depth.

| `entry_profile` | Assumed baseline | Prose support | Avoid |
|---|---|---|---|
| `novice` | Literacy and basic arithmetic, no subject jargon | Concrete anchor before formalism, connected prerequisite ramp, worked-to-faded examples, labeled simplifications | Unexplained symbols, jargon before an anchor, open-ended failure before basic schemas |
| `practitioner` | Adjacent vocabulary, missing the target mechanism or edge cases | One or two sentence refreshers only for blocking gaps, compact faded traces, contrasting cases | A beginner lecture or routine elementary ramp |
| `advanced` | Domain-fluent | Formal terms and assumptions, derivation, contrasting cases, failure diagnosis | Elementary notation ramps and routine full worked traces |

| `depth` | Target rigor | Prose and example emphasis |
|---|---|---|
| `low` | Explain concepts and apply them to straightforward cases (DOK 1–2) | Two or three concrete numbers or a visual, with derivations omitted |
| `medium` | Trace mechanisms, distinguish confusable cases, and apply methods to fresh problems (DOK 2–3) | Concrete trace and backward-faded steps before a general statement |
| `high` | Derive results, implement procedures, evaluate trade-offs, or diagnose non-routine failures (DOK 3–4) | Formal notation, assumptions, derivations, checks, and failure limits |

Higher depth adds mechanism, derivation, or diagnosis and never adds another pass over the same point. A novice reader can target high depth, and an advanced reader can request high depth without elementary ramps.

Adapt to prior knowledge and task, not supposed learning styles. Coherent explanation helps novices, while advanced readers sometimes do better with a productive gap on inference or open-ended questions. Effects depend on prior knowledge, outcome measure, and skill. Reserve deliberate gaps for advanced readers and non-safety-critical material.

Conversational address can help in short and medium lessons. Scale back chatty framing for long material and advanced readers. Put one concept under a descriptive heading and add a checkpoint or recall prompt where the task calls for one. Treat segment lengths and word caps as editorial choices, not findings.

### 3.1 Learner intake and deep understanding

Before new teaching content or a major audience rewrite, ask for any missing expectations and background in one short turn. Wait for the reply. Ask only what the prompt, prior turns, or spine does not already answer. Use at most three questions:

1. What should you or your reader be able to explain, solve, build, or decide after using these files, and how will you use them?
2. Where should I start: beginner, practitioner, or advanced, plus one concrete thing you or your reader already know or can do in this topic?
3. What feels fuzzy, or how deep should the explanation go?

When writing for others, ask about those readers. Never infer experience from topic difficulty alone. Skip the questions for mechanical lint, verification, or a narrow edit that keeps the audience unchanged. Skip them when prior answers already cover expectations and background, and reuse those answers without asking again. If the user declines, wants output now, or cannot interact, state two lines of provisional assumptions that are easy to correct, then proceed.

Turn each answer into a concrete move:

- **Goal and use: examples and fresh-case checks.** Build examples around the stated task. For instruction, add a fresh-case check where the reader predicts, explains why, or diagnoses. Give feedback after the attempt.
- **Known background: concrete anchor.** Connect new ideas to the concrete thing the reader already knows or can do. Skip re-teaching it.
- **Fuzzy point: causal mechanism and breaking point.** Explain why the mechanism works with a concrete trace or contrasting case, then state where the rule or analogy fails.
- **Depth: cognitive work.** Add tracing, derivation, or diagnosis at higher depth, never another pass over the same point. Do not claim comprehension without a learner response.

Match these moves to the form. Tutorials, how-tos, and explanations use the anchor, mechanism, breaking point, and check that fit the task. Pure reference docs stay concise. Keep exact behavior and definitions and skip motivation. Add a brief boundary note or example only where a common mistake needs it.

## 4. Preserve meaning and epistemic boundaries

When a verified spine exists, Episteme owns source review, learner settings, glossary terms, symbols, claims, the reference model, and fact changes. Request a spine change with evidence. Do not edit spine files during a prose pass or invent a number to fill a gap.

Preserve numbers, units, thresholds, names, scope conditions, quantifiers, negation, uncertainty, and causal claims. Check that `may` and `will`, `some` and `all`, a threshold and an approximation, or a correlation and a cause still say what the source says. Rewriting for plain language must keep the same truth conditions and hedge strength.

Keep assumptions, preconditions, counterexamples, `hedgeNote` text, and non-verified status visible. Never promote an assumption or a gap to a verified claim. When sources conflict, show the conflict or send it to the owner. Label where a simplification stops holding. Do not let a useful analogy become a literal guarantee.

Worked numbers, units, tolerances, rounding, and states should match the verified model or `exports.json`. If a value disagrees with the model, report the mismatch to its owner. Without a spine, trace each claim to a supplied source or show the reasoning that supports it.

## 5. Craft, cohesion, and terms

- **Old before new.** Open with familiar context in the topic position. Put the new or emphatic point near the end. Keep the actor and action close. For example, replace `The schema validator reads the headers. This validates it.` with `The schema validator checks each header before the parser reads the body.` This is an editorial choice, not a mechanical substitution.
- **Recoverable referents.** Every `this`, `it`, `they`, and omitted phrase needs a clear antecedent. Repeat the noun when distance or competing terms create ambiguity. Add a transition only when the relation actually holds. Cohesive ties help, but they do not by themselves guarantee comprehension.
- **Paragraph and heading roles.** Give each paragraph one job and a new idea. Delete recaps that add no synthesis, decision rule, or recall. Headings should orient the reader, not act as decoration. Use lists for true parallel items, not to avoid explaining a causal relation.
- **Natural rhythm.** Vary sentence length by the needs of the explanation. Never optimize a sentence-length variance score, readability formula, or nominalization count. Legitimate technical nouns belong in technical prose.
- **Terms.** Use the spine's preferred term for each concept. Respect intentional synonyms and domain-specific senses. A flagged glossary alias prompts review and is not automatically an error. Never replace technical terms in batches. `symbols[].spokenForm` stays authoritative for notation in narration contexts, and `--spine` supplies context for review, not proof of factual accuracy.
- **Tone.** Prefer direct address when it helps the reader. Contractions fit `guide`. Cut motivational filler and repeated summary. Preserve uncertainty and agency instead of polishing them away.

For links, headings, tables, images, and accessibility, use [HTML writing](html.md).

## 6. Evidence boundaries

House rules (`spec` and `step` caps, STE-lite punctuation) and practitioner frameworks (Diátaxis, Google developer style, ISO 24495-1) are editing conventions, not empirical proof. Learning and cohesion findings vary with prior knowledge, task, skill, and outcome measure, and they do not justify universal sentence caps or guarantee comprehension. Match prose to prior knowledge and task rather than supposed learning styles, and read [Worked examples](worked-examples.md) when you need a concrete model.
