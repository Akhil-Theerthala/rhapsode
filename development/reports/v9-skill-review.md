# Lesson-making v9 final review

v9 keeps the concept-first scope and design-skill routing of v8.2 and adds one operational loop for conceptual accuracy.

## Revision passes

- **v9.0:** Merged the source audit and concept map into a concept-and-symbol ledger. Added a reference model or checked state table, forward simulation, quantified-claim tests, and three verification gates.
- **v9.1:** Required model exports to drive figures, widgets, traces, and answers without manual copying. Added a fresh-context domain audit, a browser sweep with state-by-state comparison, stem-to-option leakage checks, domain and unit columns, and explicit separation of execution phases. Removed duplicate language guidance and pruned the verification list.
- **v9.2:** Required build-time injection of fixed and preset exports into offline HTML. Continuous widgets must share the model equations and match the reference model in the DOM. Added own browser/visual checks, print and no-script checks, linter use on extracted strict blocks, and model-simulated exercise states.
- **v9.3:** Clarified fixed versus continuous model wiring; strengthened exercise reachability from legal initial states; sampled both sides of control transition thresholds; required non-default preset screenshots and print checks; and added a fallback source citation rule for solo audits.

## Gemini reviews

1. Plan review rejected adding more prose rules without executable verification. It recommended the executable reference model and merged ledger.
2. v9.0 review found the model was not wired into the page and design skills cannot verify runtime behavior. It led to exports, browser checks, and a fresh-context audit.
3. v9.1 review found a conflict between static exports, continuous widgets, and offline access without scripts. It also found circular exercise planning and orphaned visual checks. It led to build-time injection, shared model scripts, Stage 3 to 4 exercise simulation, and owned browser verification.
4. v9.2 review confirmed coherence and identified five last contradictions. v9.3 resolves them.

## Final files

- `SKILL.md`: six stages from source audit through verification.
- `references/depth.md`: depth selection and prerequisite connections.
- `references/pedagogy.md`: concept grounding and worked examples.
- `references/assessment.md`: checks, prediction, and transfer.
- `references/verification.md`: three gates for model, prose, and browser state.
- `references/design-routing.md`: installed skills for design, diagrams, writing, and output formats.
- `assets/lesson-plan.md`: source position, concept and symbol ledger, reference model, sequence, and verification record.

## Independent lesson test

DeepSeek generated one lesson per task with v9.3. Gemini Neon XHigh scored each independently.

| Task | Score /50 | Hard faults |
|---|---:|---:|
| Raft | 37 | 0 |
| SpanUQ | 35 | 1 |
| Transformer circuits | 33 | 1 |
| **Mean** | **35.0** | **2 total** |

v9.3 slightly exceeds v8.2's 34.7 mean, with Raft matching its best result. Two lessons still contain hard conceptual faults: a prose claim contradicting a worked mixture calculation, and a Q/V-composition example that misstates residual addition. The reference model and browser checks work best when the prose is generated from the model; hand-written claims can still contradict it.

## Final v9.4 and v9.5 check

Astra reviewed both v9.3 and v9.4 with the same rubric.

| Task | v9.3 | v9.4 |
|---|---:|---:|
| Raft | 36 | 36 |
| SpanUQ | 38 | 37 |
| Transformer circuits | 36 | 37 |
| Mean | 36.7 | 36.7 |

v9.5 added per-option assessment records and reverse claim coverage. Astra scored v9.5 at 35, 35, and 38 (mean 36.0), so it was archived but not adopted.

## Status

**v9.4** is the final production skill. It has the best mean and fewer hard faults than earlier versions. The final comparison is in [Refinement results](v8-refinement.md).
