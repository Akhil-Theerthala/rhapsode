# Verify the lesson

Use the selected depth profile as the acceptance criteria. Check the finished file, including any changes made during repairs.

## Check the claims

1. Run a short independent Python calculation for every number in each worked trace.
2. Compare the results with the displayed formulas, tables, and diagrams.
3. Check each model at its defaults, extrema, and applicable boundary cases.
4. Compare every live caption with the values and range the model actually displays.
5. Test each checklist rule on one normal case and one boundary case from the trace.

Choose boundary cases that distinguish correct behavior from a plausible mistake. Examples include zero weight, equal inputs, disjoint updates, and a value exactly at a threshold. Check direction, units, domain limits, error codes, and configuration names where relevant.

## Check the reading order

Read from the navigation through the final answer. Include diagram labels, controls, captions, predictions, distractors, and hidden feedback. Flag any idea that needs an explanation the learner has yet to see. Confirm that a learner can solve the final case using only the lesson.

## Interpret the validator

The validator reports `[PASS]` at 95 points with no critical failures. Review every reported issue, including deductions on passing files. Use `--json` for detailed measurements. When a language heuristic misreads a valid technical phrase, preserve the meaning and explain any remaining deduction.

The validator uses `node --check` for inline JavaScript when Node.js is available. A static score cannot establish that controls work or that a claim is true. Distinguish executed checks from inspection in the delivery note.
