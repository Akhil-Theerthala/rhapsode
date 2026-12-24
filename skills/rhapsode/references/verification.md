# Verify the lesson

Use the lesson plan, concept and symbol ledger, and reference model as acceptance criteria. Run three gates and record the evidence.

## Gate 1. Model, exports, and quantified claims

Execute the saved model from its initial state. Simulate forward. Keep distinct execution phases or branches separate.

- Every worked number, table value, diagram value, control preset, caption, accessible description, and answer must come from a model export. Fixed states must arrive through build-time exports. Continuous widgets must inline a shared script implementing the same equations and produce DOM output that matches the reference model.
- Assert shapes, spaces, units, domain limits, normalization, thresholds, conservation relations, and boundary cases. Check every claim containing **always**, **never**, **only**, **equals**, or **all** across every regime where the lesson applies it.
- Check that each operation's inputs and outputs stay in the declared domain or space. Do not treat a score as a probability or one vector space as another.
- If no executable model fits the subject, use a checked state table with independently calculated entries and record how each was verified.
- Have a fresh subagent or reviewer with source access audit the model rules against the supplied material and cite every rule to its source. Record the review and any unresolved disagreement. If no reviewer is available, cite each rule to its source yourself and record that gap.
- Derive every exercise state from a legal origin or assert its state invariants before simulating forward. An unreachable state, impossible option, or model mismatch blocks completion until fixed.
- Evaluate each exported claim predicate on unrounded operands. Check its declared domain, numerical tolerance, tie semantics, and undefined outcomes. Test discriminating counterexamples that reverse the relation, omit a factor, or remove a guard. Increase display precision when rounding hides a real distinction.

## Gate 2. Ledger, explanation, and prose

Extract the final lesson prose, wrap each strict block in the fence the `clear-guide-writing` linter expects, and run `lint_style.py --pedantic`. Then read the whole lesson from start through final answer.

- Every taught concept has a grounded passage, worked case, and boundary before any use or check. A concept appearing only in a table, figure, or list must receive a grounding passage or leave the taught scope.
- The overall frame arrives before a case study applies it. For a method or design practice, the frame states what it is, what it covers, the process for developing it, and what it excludes.
- Every point has one teaching home. A definition, distinction, rationale, or caution appears once where the learner needs it. Later mentions refer back or apply it without re-explaining. Higher depth adds new explanatory work, not another pass over the same point.
- Apply the delete test to every paragraph. Each paragraph adds a fact, contrast, consequence, example, or step. Delete a paragraph that only rephrases the previous one. A recap must add a new link, decision rule, or retrieval task.
- One name and one symbol identify one quantity throughout. Every symbol and metric is defined before use, and each metric connects to what it measures.
- Every claim about which component or operation produces a value is traced from its named inputs. Check the direction of each implication. Keep distinct execution phases separate.
- Match every claim record's consumers to the clause bound to it in the lesson, such as a `data-claim` element. Reject missing, unknown, stale, or mismatched bindings. Check the rendered clause against the export. Inspect unbound comparisons and qualifiers by hand; keyword searches only produce review leads.
- A table uses the same entities and stage across columns. A summary retains its rule's conditions. A contrast uses a case that distinguishes both rules.
- Prediction prompts rely only on preceding concepts and are not resolved in the same view or adjacent prose. A model answer covers every part of its prompt. Check that no correct option repeats a unique phrase from its stem.
- Every diagram shows the states the text asks the learner to compare. Each arrow label names the signal or action it carries. Each failure mode names a remedy that addresses it.
- Mark any illustrative shortcut or non-standard case and recompute its result.

## Gate 3. Real-browser sweep and access

Open the built lesson in a real browser. For every interactive widget, visit each preset, named mode, and samples on both sides of each transition threshold as well as minimum, maximum, and representative interior values. Compare the rendered state with the model export.

- Every control must update every dependent output. Visible captions, live-region messages, accessible descriptions, and bound claim clauses must all come from the rendered state. A parallel conditional message must not disagree with the display. No stale or duplicate state may survive an input change.
- Plot domains and ticks must match the plotted data. Label display caps, clamps, or approximations.
- Take desktop and phone-width screenshots of default and non-default presets. Check clipping, text overlap, captions, diagram labels, control contrast, and visible pressed or disabled states. Check that focus remains visible and moves to a sensible control after a rerender or when a control becomes disabled.
- Check keyboard navigation and narrow scrolling. Disable JavaScript and repeat the reading path: essential content, explanations, and answer disclosures must remain reachable. Check print media with JavaScript enabled.
- Check offline loading and console errors. Record screenshots, commands, and results. A failed gate blocks completion.
