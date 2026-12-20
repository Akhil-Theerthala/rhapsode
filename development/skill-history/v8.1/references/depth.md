# Choose the depth

Apply one column as the overall profile. Depth is the resolution each concept needs, not the amount of text. Some concepts can receive a lighter treatment inside a deeper lesson.

When the request does not name a depth, infer the smallest level that supports the stated use and learner. If that use remains unclear, choose a defensible level and state its boundary in the lesson. Do not default to a level without considering the materials.

| Decision | `low` | `medium` | `high` |
|---|---|---|---|
| Learner action | Explain what each concept means, how concepts relate, and why they matter | Trace mechanisms by hand, distinguish cases, and apply the ideas | Derive results, implement procedures, or diagnose failures |
| Prerequisite concepts | Only what is needed for the core idea, explained inline | The missing concepts that block the main mechanism | A connected prerequisite ramp for the assumptions behind the result |
| Math and algorithms | Show behavior with two or three numbers or a visual. Omit derivations and proofs. | Trace small inputs before the general statement. | Build notation and assumptions. Include concrete and symbolic traces, derivations, and limits. |
| Practice | Use a misconception check when useful. Procedures are optional. | Include an application or diagnostic checklist. | Include a verification checklist that detects failure cases. |
| Interactive models | One directly adjustable visual | Two focused models or one workbench with linked views | Two or three models across key stages, including a fault or boundary case |
| Minimum inline SVG figures | 2 | 2 | 3 |
| Minimum multiple-choice checks | 2 | 2 | 3 |
| Minimum written recalls | 1 | 1 | 2 |
| Target words | 1,100–2,000. Hard ceiling: 2,600. | 1,800–3,200 | 2,600–4,600 |

Set `data-depth` on `<body>` and show the same depth in the header. Treat these counts as minimum coverage, not a quota to fill with filler.

## Connect prerequisites to the lesson

Mark each prerequisite explanation with `data-block="prereq-bridge"` and `data-bridge-unlocks="..."`. Use an inline span for a brief explanation. At high depth, include at least one explicit bridge in the prerequisite section.

Put the concept, equation, or mechanism that the bridge unlocks in the metadata. In visible text, explain the need with familiar words. Return to the main material as soon as the prerequisite does its job. Remove a prerequisite that the lesson never uses.
