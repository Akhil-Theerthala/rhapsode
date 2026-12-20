# Choose the depth

Apply one column. A hop is one dependency step upstream from the target. Treat the hop budget as a limit. Stop as soon as the learner can use the next core idea.

| Decision | `low` | `medium` | `high` |
|---|---|---|---|
| Learner action | Explain the problem and the purpose of each piece | Trace the real mechanism by hand and apply it | Derive, implement, or diagnose the mechanism |
| Prerequisites | 0–1 hop, inline only | 1–2 hops, prioritize the two or three most useful explanations | 2–3 hops, a compact prerequisite section before the main mechanism |
| Math and algorithms | Show behavior with two or three numbers or a visual. Omit derivations and proofs. | Trace small inputs before the general equation or algorithm. | Build notation from first principles. Include concrete and symbolic traces, derivations, and edge cases. |
| Practice | Add a misconception check when useful. Procedures are optional. | Include an application or diagnostic checklist. | Include a verification checklist that also detects failure cases. |
| Interactive models | One directly adjustable visual | Two focused models or one workbench with two linked views. Cover an intermediate step and the final mechanism. | Two or three models across key stages. Include a toggle that removes a component or introduces a fault. |
| Minimum inline SVG figures | 2 | 2 | 3 |
| Minimum multiple-choice checks | 2 | 2 | 3 |
| Minimum written recalls | 1 | 1 | 2 |
| Target words | 1,100–2,000. Hard ceiling: 2,600. | 1,800–3,200 | 2,600–4,600 |

Set `data-depth` on `<body>` and show the same depth in the header.

## Connect prerequisites to the lesson

Mark each prerequisite explanation with `data-block="prereq-bridge"` and `data-bridge-unlocks="..."`. Use a span for a brief inline explanation. At high depth, include at least one explicit bridge in the prerequisite section.

Put the exact target symbol, equation, or design choice in the metadata. In the visible text, explain the need with familiar words. Return to the running example as soon as the prerequisite does its job.
