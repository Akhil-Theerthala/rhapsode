# Next steps

## 1. Extract core-insight analysis into a standalone skill

Core-insight extraction currently lives inside Rhapsode, Parable, and Mimesis in three different forms. Rhapsode audits supplied material, Parable applies source weights and Pareto cutoffs, and Mimesis builds a coverage matrix from whatever scope it receives. The video comparison exposed the cost. The skill-generated video covered only 35 to 40 percent of the ER and EER exam scope, while the baseline covered far more.

Move source analysis into one standalone skill or shared principle that all three skills reference. The skill should own how to read every supplied resource, extract core insights, close prerequisites, weigh assessment evidence, record contradictions, and prove coverage. Rhapsode, Parable, and Mimesis should consume its source packet and stop redefining scope independently.

### Responsibilities

- Accept the topic, learner context, intended use, rubric or exam evidence, and all supplied resources.
- Inventory every resource section and list every core insight, procedure, relationship, prerequisite, and boundary.
- Separate core insights from non-core extensions using explicit source weights and assessment evidence.
- Record contradictions, dated claims, missing prerequisites, and unresolved gaps.
- Produce a source coverage matrix with insight IDs, prerequisite links, emphasis weights, and evidence paths.
- Define what counts as essential when no assessment evidence exists, without silently applying a percentage cutoff.
- Return a clean scope packet to Rhapsode, Parable, and Mimesis. The skill does not write lesson prose, screenplays, or visuals.

### Integration

- **Rhapsode** uses the packet in Stage 1 and does not select scope from scratch.
- **Parable** uses the packet for low, medium, and high scope, research allowance, and the pass gate.
- **Mimesis** already carries `insights` and `promises` in `plan.json` with checker gates. Populate those insight IDs directly from the standalone packet and map them through chapters.
- Effort remains content scope. Low effort still covers every core insight the packet marks as required.
- Keep one source of truth for core-insight IDs so every later artifact can trace coverage back to it.

### Acceptance checks

- One ER and EER source packet identifies every exam-critical module, including EER hierarchies, aggregation, ternaries, recursive relationships, composite and derived attributes, and numeric bounds.
- Every supplied resource section maps to at least one insight, prerequisite, boundary, or explicit non-core exclusion.
- Low, medium, and high scope differ by depth and added work, never by silently dropping a core insight.
- Rhapsode, Parable, and Mimesis reference the same insight IDs without copying extraction rules.
- A generated video's coverage matrix accounts for every required insight before delivery.

## 2. Re-run the video comparison after the Mimesis revision

Use the same ER and EER sources and evaluation prompt. Confirm that Mimesis covers at least as much as the baseline, includes the promised practice, and swaps no notation labels. Compare effort levels at the same production standard.
