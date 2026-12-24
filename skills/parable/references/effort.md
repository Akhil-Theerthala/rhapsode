# Choose the effort

Parable effort sets the process for a run: scope, research allowance, default depth, council size, plan reviews, refinement budget, and pass gate. Depth stays Rhapsode's per-concept setting. Review strategy names who reviews the lesson: self-critique, advisor, or council.

Use `medium` when the user names no effort, and state that default when the run starts. An explicit user choice wins and is recorded in the run log.

## Effort levels

| Control | `low` | `medium` | `high` | `ultra` |
|---|---|---|---|---|
| Identity | Exam checkpoint | Understanding pass | Mastery pass | Zero-background to expert |
| Default depth | `low` | `medium` | `high` | `high` |
| Scope | Assessed essentials and prerequisites; Pareto weight sets emphasis and practice | All essentials plus commonly missed distinctions, cases, and missing steps | Full capability plus connected prerequisite ramp, derivations, implementation, and diagnosis | Full high scope rebuilt from zero assumed background |
| Research | Up to 3 targeted sources for blocking gaps | Up to 6 sources for missing mechanisms and misconceptions | Uncapped, question-driven | Uncapped; 2 independent reliable sources for disputed, consequential, or externally introduced central claims |
| Council | 2 technical reviewers | 2 technical reviewers | 3 technical reviewers | 3 technical reviewers; confirmation adds a novice reader and a held-out confirmer |
| Plan reviews | Stage 1 | Stages 1 and 2 | Stages 1 to 4 | Stages 1 to 4, repeated until every stage is clean |
| Refinement budget | 1 round, plus 1 more only if a hard fault remains | 3 rounds | 5 rounds | Batches of 5 while progress continues |
| Pass gate | Mean at least 3.8, every dimension at least 3, A, B, D, G, and I at least 4 | Mean at least 4.0, every dimension at least 3, A, B, D, F, G, and I at least 4 | Every dimension at least 4, mean at least 4.4 | Every reviewer at least 48 out of 50, every dimension at least 4, D = 5 |

Research counts and round budgets are ceilings, not quotas. Stop at the first pass. For `ultra`, any edit after a confirmation resets the confirmation.

## Rules that hold at every effort

- Audit every supplied source and keep Rhapsode's verification gates.
- A failed Rhapsode gate blocks the next critique.
- No unresolved hard fault and no missing essential capability may remain.
- Dimensions A, B, D, G, and I must each score at least 4.
- Minimise reader load: give the overall frame before a case study applies it, and teach each point once in its best place.
- Depth changes the explanatory work, not the number of times a point is repeated.
- Never drop a concept silently. Every deferred concept appears in the lesson's visible `Next checkpoint` boundary section with one line each.
- Preserve the agreed scope, deferred list, and verified content across refinements.

## Low: exam checkpoint

Use `low` for a learner with a hard deadline, such as an exam within a week. Keep the lesson terse. State each mandatory concept once with one concrete anchor and one check. Do not add a recap or a second introduction that restates the same point.

1. Audit all supplied material and list every concept, prerequisite, and assessment evidence item.
2. Make every concept with direct assessment evidence mandatory. Direct evidence includes objectives, marking schemes, past questions, and assessed assignments. Include its prerequisite closure with no percentage cutoff.
3. Teach every mandatory concept at low depth. Rank concepts by Pareto weight for emphasis and practice placement:
   - 3 if it appears in objectives, marking schemes, past questions, or assessed assignments.
   - 2 if the sources emphasize it repeatedly or use it as a central example.
   - 1 if a source mentions it once.
   - Add 1 if two or more essential concepts depend on it.
4. Place worked examples and exam-format practice on the highest-weight concepts.
5. Put optional concepts with no direct assessment evidence behind the mandatory scope. Name syllabus topics missing from the materials as "not in your materials" and do not research them.
6. When assessment evidence is absent, select concepts by Pareto weight until the selected weight reaches 80 percent of the total. Add prerequisites. Label the coverage as source-based and state the uncertainty.

When all five supplied lessons contain assessed concepts, cover all five at low depth and place practice on the highest-weight ones. Do not cut an assessed concept to meet the 80 percent threshold.

## Medium: understanding pass

Use `medium` by default. Cover every essential concept in the requested scope and explain the relationships. Add distinctions that change an answer, commonly confused cases, missing steps in the main mechanism, and one fresh application that exposes each major misconception.

## High: mastery pass

Use `high` when the learner must derive results, implement procedures, or diagnose failures. Build a connected prerequisite ramp, use Rhapsode high depth, and run the four-stage plan review. The four plan reviews, first generation, and up to five refinements give the 5 to 10 iteration build. Stop after three consecutive critiques with no improvement in hard faults, lowest dimension, or mean.

## Ultra: zero-background to expert

Use `ultra` to build an expert-level lesson that assumes no subject knowledge.

- **Zero-background floor.** The learner can read and do arithmetic only. Introduce every concept through a concrete, jargon-free example before its formal statement. Label each simplification and never state a false one. Expertise comes from climbing to high depth, not from skipping steps.
- **Novice-reader review.** One reviewer reads with literacy and arithmetic only and flags every unexplained term, symbol, or step. The novice reader must report zero Blocker or Major findings.
- **Confirmation.** When a candidate passes the loop gate, freeze it and run a fresh confirmation council in new contexts. Include at least one held-out confirmer: a model never used in the review loop. Every confirmation reviewer must score at least 48 out of 50, every dimension at least 4, and D = 5. The novice reader also checks the frozen candidate. Any edit resets confirmation.
- **Stopping.** Refine in batches of 5. Ask before the next batch unless the user granted unlimited rounds. Stop when confirmation passes, at a user or host limit, or after a batch with no gain in the lowest reviewer total or hard faults.

## Research and depth

Effort sets the default Rhapsode depth: `low` to `low`, `medium` to `medium`, `high` to `high`, and `ultra` to `high`. An explicit user depth wins. Raise depth when the requested capability needs it and record the change.

Every source count is a ceiling. Each added source must answer a named gap in the concept and symbol ledger. The supplied materials stay primary. Under `low`, quick gap-filling research replaces broad topic research. High and ultra research follows unresolved technical questions. Verified calculations and routine definitions do not need two sources under `ultra`.

Rhapsode verification still runs on everything the lesson claims at every effort. Lower effort trims scope and iteration cost, never accuracy.

## Reviewer setup

Effort sets the expected council size. User-named reviewer models or review strategy override the default.

Every advisor, council, and confirmation reviewer model must be named explicitly by the user. Ask for any missing model and wait before generation. Do not use host defaults, the author model, or another fallback. When the host supports reasoning-effort variants and the user names no reasoning effort, use `medium` reasoning effort for that reviewer. State the effort, reviewer models, and reasoning effort when the run starts. If the host cannot provide the required council or held-out confirmer, disclose the limit and get the user's agreement before using a weaker setup. Label the result provisional. Run self-critique only when the user asks for it or agrees to the fallback.

## Checkpoint and resume

Every run writes `.parable/<slug>/checkpoint.md` from [the checkpoint template](../assets/checkpoint.md). The checkpoint records effort, depth, covered and deferred concepts, demonstrated capabilities, open findings, and the next recommended task. The checkpoint also records paths to the concept map and assessment evidence.

To continue, use `continue <slug> at <effort or depth>`. Ask the user to name reviewer models for the new run unless they already named them. Load the selected lesson as the new `v0`, reuse verified content and the concept map, and plan-review the deferred concepts and deeper treatment. Keep earlier versions. If the user wants a separate lesson, start a new slug and cite the old checkpoint.
