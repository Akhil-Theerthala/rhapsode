# Verify the lesson

Use the lesson plan, concept and symbol ledger, and reference model as the acceptance criteria. Run three gates against the built lesson and record the evidence.

## Gate 1. Reference model and quantified claims

Execute the saved model or truth table from its initial state. Simulate forward. Keep training, evaluation, and inference paths in separate functions or branches.

- Every worked number, table value, diagram value, control preset, accessible description, caption, and answer must match an output from the model.
- Assert shapes, units, domain limits, thresholds, conservation relations, and boundary cases.
- Test every claim containing **always**, **never**, **only**, **equals**, or **all** across every regime where the lesson applies it. If a boundary regime changes the result, narrow the claim or show the limit.
- For a non-executable subject, use a checked state table with independently calculated entries. Record how each calculation was verified.

If a number or state in the lesson cannot be produced by the model, remove it or recompute the model and every dependent surface.

## Gate 2. Ledger and explanation

Read from the start through the final answer, including figure labels, captions, feedback, and answer keys.

- Every taught concept has a worked case and a boundary before any use or check. A concept introduced only in a table, figure, or list must receive a grounding passage or leave the taught scope.
- One name and one symbol identify one quantity throughout. Every symbol and metric is defined before use, and metrics connect to the mechanism they measure.
- Every claim about which layer, component, or operation produces a value is traced from its named inputs. Check the direction of each implication. Keep training, evaluation, and inference separate.
- A table keeps the same entities and stage across its columns. A summary retains the conditions of its rule. A contrast uses a case that actually distinguishes the two rules.
- Prediction prompts rely only on preceding concepts and are not resolved in the same view or immediately adjacent prose. Every exercise state is reachable under the lesson's rules. A model answer covers every part of its prompt and all valid alternatives.
- Every diagram shows the states the text asks the learner to compare. Labels name the signal or action an arrow carries. Every failure mode names a remedy that addresses it.
- An illustrative shortcut or non-standard case is marked and its stated result is recomputed.

## Gate 3. Rendered state and access

Sweep every preset, slider, toggle, and named mode across its full range. Compute each expected state from the reference model and compare it with every visible caption, live-region message, output, and accessible description. A live message must come from the rendered state, not a parallel conditional branch.

Confirm that every control updates every dependent output, that limits keep a meaningful state, and that no stale or duplicate state can survive an input change. Check that plot domains and ticks match the plotted data and that any display cap is labeled.

Ask the invoked design and diagram skills to check layout, responsive behavior, keyboard access, focus, contrast, motion, and no-script fallbacks. Confirm that essential content, explanations, and answer disclosures remain reachable without a script. Test the page offline and check for console errors.

Record each executed check and its result. A failed hard gate blocks completion even when the rest of the lesson is strong.
