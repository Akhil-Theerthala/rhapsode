# Teach concepts through grounded patterns

Teach each concept through use, contrast, and connection so learners can explain, trace, and transfer ideas to fresh cases.

## Minimise reader load

Reader load is the working memory a learner spends holding earlier context while parsing the next sentence. Keep it light without stripping necessary grounding.

- **Orient before detail.** Give the overall frame before any case study or detailed example applies it. For a method or design practice, state what it is, what it covers, its process, and what it excludes in a compact frame.
- **Give each point a single teaching home.** Teach every definition, distinction, rationale, and caution once, where the learner needs it most. Later sections apply or retrieve it without re-explaining it.
- **Separate explanatory redundancy from retrieval callbacks.** Remove paragraphs that merely rephrase prior text, duplicate a self-explanatory diagram in adjacent prose, or restate the lesson in a recap (Sweller's redundancy effect). Build long-term retention through *zero-re-explanation callbacks* instead: cue the learner in later sections or capstones to retrieve an earlier concept or discriminate among confusable ideas on a fresh case, linking back to its **single teaching home** only inside post-attempt feedback.
- **Let depth add new cognitive work.** Higher depth adds mechanism, derivation, or failure diagnosis—never another pass over the same point.

## Choose the grounding pattern per concept

Select one primary grounding pattern per core concept based on the learner's obstacle. If the spine needs a change, ask Episteme to record it.

1. **`REFUTATION_POE` (Predict-Observe-Explain + Refutation):** Use only for genuine misconceptions.
   - *Use only when:* Target learners hold an empirically documented or structurally predictable intuitive error *and* possess enough background to parse the anomaly (Posner's intelligibility condition). Test: would a bright learner who has not read this section confidently predict the wrong outcome using an intuitive heuristic?
   - *Structure:* (a) **Predict**—present a concrete scenario and ask for a committed prediction plus brief causal reason (keep the reveal out of the viewport); (b) **Observe**—show unambiguous counter-evidence from the reference model; (c) **Refute & Explain**—explicitly name *why* the naive intuition fails and build the causal replacement model (co-activation + causal integration, never bare negation); (d) **Verify**—follow with a Two-Tier diagnostic check.
   - *Guardrail:* Reserve this pattern for real misconceptions; for neutral syntax, novel definitions, or unfamiliar algorithms where learners hold no prior intuitive theory, route to patterns 2–4 instead of inventing a strawman.
2. **`CONTRASTING_CASES`:** Use for confusable distinctions, trade-offs, and hidden invariants.
   - *Use when:* The learner must distinguish closely related ideas, choose among methods, or notice a structural invariant.
   - *Structure:* Present 2–3 minimal cases differing on the critical feature before stating the formal rule (a "time for telling"). Prompt the learner to spot what changed or propose a rule, then immediately consolidate those observations into the canonical definition and decision boundary. Keep unguided Productive Failure out of `novice` runs on high-interactivity formalisms.
3. **`WORKED_TO_FADED`:** Use for multi-step procedures, derivations, and algorithms.
   - *Use when:* High element interactivity makes unguided problem solving overload working memory.
   - *Structure:* (a) Orient once (goal, inputs, validity conditions); (b) show a concrete worked trace with intermediate values, units, and named subgoals; (c) transition via **backward fading** (omit the final step first, then progressively earlier steps); (d) close with an independent fresh case or boundary condition. For `entry_profile: advanced`, skip routine full worked traces to prevent expertise reversal.
4. **`DIRECT_GROUNDING`:** Use for foundational definitions, notation, and low-interactivity concepts.
   - *Structure:* Show one concrete anchor that makes the concept necessary, state the plain definition alongside its formal domain and units, demonstrate its mechanism or links, and give one boundary or non-example.

Every taught concept needs a grounded passage; a concept appearing only in a table, figure, or list is named rather than taught. Pair contrasting rules with a case that satisfies one and violates the other.

## Bind conclusions and harmonize registers

- **Bind every computed claim.** Generate the smallest factual clause carrying each computed comparison, change, direction, algebraic factor, or guard inside `exports.json`. Embed that **bound claim** verbatim via `data-claim="<id>"` across worked text, captions, feedback, answers, and accessible text so narrative never strengthens or drifts from the model.
- **Keep prose in the written web registers (`lexis`).** Write motivation, framing, transitions, and conceptual grounding in **`guide`** register (ISO 24495-1 plain language, `data-register="guide"`). Write formal definitions, step procedures, warnings, boundary conditions, and checkpoint answers in **`spec`** / **`step`** registers (STE-lite exactness, `data-register="spec"` or `"step"`). HTML lessons use these three written registers only.
- **Test every intuition against the model.** Plug every story's numbers and boundary values into the exact rule or control. Revise the explanation or state the validity limit whenever an intuition hits a hidden edge.

## Symbols, vocabulary, and worked traces

- Enforce a strict 1:1 bijection between symbols and quantities in `spine.json`, defining each symbol, unit, and domain before any prose, figure, formula, or widget uses it.
- Introduce at most 3–4 new domain terms per section. Define acronyms operationally—explain what each metric or loss measures and how it connects to the mechanism.
- Remove speaker logistics, historical detours, and source-file names from learner-facing prose; keep primary citations when deeper proofs remain out of scope.
- At `medium` and `high` depth, pair every displayed equation or rule with a concrete worked trace showing intermediate values and units. At `high` depth, group nontrivial derivations into named subgoals paired with concrete checks and explicit validity conditions.
