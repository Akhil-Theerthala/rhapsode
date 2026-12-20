# Verify the lesson

Use the lesson plan, concept and symbol ledger, and reference model as acceptance criteria. Run three gates and record the evidence.

## Gate 1. Reference model and domain claims

Execute the saved model from its initial state and simulate forward. Keep training, evaluation, and inference paths in separate functions or branches.

- Every worked number, table value, diagram value, control preset, caption, accessible description, and answer must come from a model export. Inline script calculations and labels must consume the same exported values.
- Assert shapes, units, spaces, domain limits, normalization, thresholds, conservation relations, and boundary regimes. Check every claim containing **always**, **never**, **only**, **equals**, or **all** in every regime where the lesson applies it.
- Check that each operation's inputs and outputs stay in the declared domain or vector space. A weighted logit is not a probability; a token-space vector is not a residual-stream vector.
- If no executable model fits the subject, use a checked state table with independently calculated entries and record how each was verified.
- When another agent or person is available, have a fresh-context reviewer check the model rules and scope against the source and the plan. Record the review or its absence.

If a displayed number or state has no model source, remove it or fix the model and every dependent surface.

## Gate 2. Ledger and explanation

Read from the start through the final answer, including figure labels, captions, feedback, and answer keys.

- Every taught concept has a worked case and a boundary before any use or check. A concept introduced only in a table, figure, or list must receive a grounding passage or leave the taught scope.
- One name and one symbol identify one quantity throughout. Every symbol and metric is defined before use. Check that each metric connects to the mechanism it measures.
- Every claim about which layer, component, or operation produces a value is traced from its named inputs. Check each implication's direction. Keep training, evaluation, and inference separate.
- A table keeps the same entities and stage across its columns. A summary retains its rule's conditions. A contrast uses a case that distinguishes both rules.
- Prediction prompts rely only on preceding concepts and are not resolved in the same view or adjacent prose. Every exercise state is reachable under the rules. A model answer covers every part of its prompt and all valid alternatives.
- Every diagram shows the states the text asks the learner to compare. Each arrow label names the signal or action it carries. Each failure mode names a remedy that addresses it.
- Mark any illustrative shortcut or non-standard case and recompute its stated result.

## Gate 3. Browser state and access

Open the built lesson in a real browser. Sweep every preset, slider, toggle, and named mode across its full range. Compute the expected state from the reference model. Compare every rendered output, visible caption, live-region message, and accessible description with that state.

- A live message must come from the rendered state, not a parallel conditional branch. Every control must update every dependent output. Limits must keep a meaningful state. No stale or duplicate state may survive an input change.
- Plot domains and ticks must match the plotted data. Label any display cap, clamp, or approximation.
- Check a narrow phone viewport and keyboard-only navigation. Toggle buttons must expose their current pressed state. Focus must remain visible and move to a sensible control when a control becomes disabled. Scrollable regions that hide content need keyboard access or no hidden content.
- Disable JavaScript and repeat the reading path. Essential content, explanations, and answer disclosures must remain reachable. Check print media with JavaScript enabled as well.
- Check offline loading and console errors. Report executed checks and their results. A failed gate blocks completion.
