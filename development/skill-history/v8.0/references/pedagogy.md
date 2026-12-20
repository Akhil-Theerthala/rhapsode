# Order the running example

Choose a case small enough to trace by hand. A useful case makes the obvious approach look reasonable until one input exposes its limit.

## From observation to explanation

1. Give the learner the inputs and the desired result.
2. Run the obvious approach until the learner can see the first wrong result.
3. Change one thing and show what the change fixes.
4. Name the mechanism and explain which failure each part prevents.
5. State the assumptions and valid input range beside the general claim.

For example, two buses take the same route. One carries ten people and the other carries fifty. Pick a bus at random and the chance of choosing the crowded one is one half. Pick a passenger at random and the chance rises to five sixths. The change in sampling explains why passenger counts become weights.

## Introduce vocabulary in reading order

Limit a section to three or four new domain terms. Define each symbol, technical term, and error code before the learner needs it. Expand each domain acronym at its first visible use. Keep navigation labels understandable before the first paragraph.

Remove speaker logistics, historical detours, and references to external slides or files. Bring any required lookup values into an inline table.

## Worked traces at medium and high depth

Mark each worked trace with `data-block="worked-example"`. Use every displayed equation in at least one concrete calculation. Show intermediate values, units, and the result. Include a compact table of assumptions, limits, and observable failure cases.

At high depth, group each nontrivial derivation or algorithm into three or four named subgoals. Use action verbs for the labels. Explain the operation that connects each pair of lines. Show how the symbolic steps correspond to the concrete trace.

At any depth, preserve the distinction between a model, an approximation, and a guarantee. When omitting a proof, state the conditions the result requires.
