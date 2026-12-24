# Parable review protocol

Parable keeps lesson generation and refinement with the author model. Reviewers inspect the current candidate and return evidence. The author model resolves findings and builds the next version.

## Review strategies

| Review strategy | When to use | Reviewer setup |
|---|---|---|
| `self-critique` | The user asks for self-review, or agrees to it as a fallback when the host cannot select another model | The author model runs the review in a fresh context when available. Record the context limit when unavailable. |
| `advisor` | The user names one reviewer model | One fresh reviewer uses the named model. The model must differ from the author model. |
| `council` | The user names every reviewer model | Each named model runs in its own fresh reviewer. Gather reviews independently before reading any of them. |

Effort sets the expected council size in [effort.md](effort.md). User-named reviewer models or review strategy override the default. Every advisor, council, and confirmation reviewer model must be named explicitly by the user. If any model is missing, ask for it and wait before planning or generation. Do not select a model from host defaults or the author model. If the host cannot provide the required council or held-out confirmer, disclose the limit and get the user's agreement before using a weaker setup. Label the result provisional.

Use exact model identifiers that the host accepts. When the host supports reasoning-effort variants and the user names no reasoning effort, use `medium` reasoning effort for that reviewer. Ask for missing model identifiers instead of guessing. If a council reviewer fails or is unavailable, record the failure. Continue with at least two completed reviewers only when the user agrees. Do not replace a named reviewer with the author model silently.

## Plan reviews

Run plan reviews before generating the first version. The effort sets the stages:

1. **Scope and assessment coverage.** Check the selected concepts, exclusions, assessment evidence, and deferred list.
2. **Prerequisites and misconceptions.** Check the prerequisite order, assumed background, and likely misconceptions.
3. **Model and boundaries.** Check the reference model, assumptions, invariants, and boundary cases.
4. **Explanation and practice.** Check the explanation sequence, orientation before case studies, reader load, worked examples, visuals, practice, and transfer.

`low` runs stage 1. `medium` runs stages 1 and 2. `high` runs stages 1 to 4. `ultra` repeats stages 1 to 4 until every stage passes.

Give each plan reviewer the lesson plan, the original request, the supplied sources, the agreed scope and deferred list, and the effort's pass gate. Do not give them author reasoning or later scores. Ask for findings only, with a stable ID, severity, stage, location, evidence, learner consequence, and required change. A stage passes when no Blocker or Major finding remains. Fix accepted findings and rerun a failing stage before generation. Keep plan-review reports in `critiques/` and their outcomes in the iteration log. Lesson reviewers never see plan-review reports.

If a stage still has a Blocker or Major finding at the user or host limit, record the finding and stop for user direction.

## Reviewer brief

Give every reviewer the same frozen candidate and the same package:

- The original lesson request and learner context.
- The effort, depth, agreed scope, deferred concepts, and pass gate.
- Supplied source files or paths.
- The candidate lesson path or URL, with open or build instructions when needed.
- The rubric in `references/rubric.md`.
- The instruction: "Review only. Do not edit the lesson or any project file."
- For an ultra novice-reader reviewer, the instruction to read with literacy and arithmetic only and flag every unexplained term, symbol, or step.

Do not include the author's lesson plan, self-assessment, verification notes, plan-review reports, prior scores, or other reviewer reports. The reviewer builds a private reference map from the request and sources, as the rubric directs.

Ask each reviewer to follow these steps:

1. Read the complete lesson and the supplied materials.
2. Build the private reference map described in the rubric.
3. Check reader load. Flag definitions, distinctions, rationale, or previews repeated without new work, and case studies that depend on a frame given later.
4. Test claims, calculations, controls, and states where access permits. Use a real browser when available. Record any check that could not run.
5. Score each dimension A through J from 0 to 5 in whole numbers.
6. Record hard faults separately from numeric scores. Give each hard fault a finding ID and repeat that ID in the Hard faults line.
7. Report findings with a stable ID, severity, dimension, location, evidence, learner consequence, and required change.
8. Report the lesson's strongest qualities and any generalizable improvement.

Use this report shape:

```text
Reviewer model:
Candidate version and path:
Scores: A=__ B=__ C=__ D=__ E=__ F=__ G=__ H=__ I=__ J=__
Total: __/50
Mean: __/5
Minimum dimension: __
Hard faults: none | <finding IDs>
Findings:
- [F1] [Blocker|Major|Minor|Polish] Dimension X, location, evidence, consequence, required change
Strengths:
Checks completed:
Checks not completed:
```

Give each finding's full evidence once in Findings. Use the same IDs in the Hard faults line.

## Score aggregation and gate

For a single reviewer, use the reported dimension scores.

For a council, keep every reviewer score. Compute the mean and minimum across reviewers for each dimension. Compute the run mean from all dimension scores across all reviewers. Record each dimension where reviewers differ by two or more points.

Use the pass gate for the run's effort in [effort.md](effort.md) unless the user overrides it. Every gate keeps the universal rules: no unresolved hard fault, no missing essential capability, and dimensions A, B, D, G, and I at least 4. For `ultra`, judge each reviewer's total separately, require every dimension at least 4 and D = 5, and require the zero-background novice-reader check.

When an `ultra` candidate passes the loop gate, freeze it and run a fresh confirmation council in new contexts. Include at least one held-out confirmer that was never used in the loop. Every confirmation reviewer must score at least 48 out of 50, every dimension at least 4, and D = 5. The novice reader reports zero Blocker or Major findings. Any edit to the candidate resets confirmation.

## Adjudicate findings

Treat a reported hard fault as unresolved until the author verifies it. A confirmed hard fault blocks the gate. A dismissed hard fault needs concrete evidence in the log, such as a model export, source quotation, or browser result. Keep the reviewer's original report unchanged and add a resolution note beside it.

For every other finding, record one decision: accepted, rejected, or deferred.

- Accept a real defect even when the reviewer described its cause imperfectly.
- Reject a preference-only or factually wrong finding with evidence.
- Defer low-severity polish when it does not affect the gate. List deferred items in the final report.

## Refinement brief

Send the author model one refinement brief instead of the raw reviewer reports. Include:

- The current version path.
- Each confirmed hard fault and accepted finding, deduplicated across reviewers. Give its ID, severity, dimension, location, evidence, learner consequence, required change, and the reviewers that reported it.
- Each rejected finding only when it protects verified content or agreed scope. Give the dismissing evidence.
- Verified scope, deferred concepts, and content that must stay unchanged.

Leave raw scores, reviewer preferences, deferred polish, and duplicate reports in `critiques/` and the iteration log.

## Refine the lesson

The author model receives the current version, the refinement brief, and the rubric.

1. Read the current lesson and confirm the cause of each accepted finding.
2. Fix the underlying concept, model, explanation, display, or interaction. Check related places for the same defect instead of patching only the quoted clause. For a reader-load finding, merge duplicate explanations into the best location and delete the rest instead of adding another summary.
3. Update the lesson plan, concept and symbol ledger, and claim records when a fact, symbol, or computed claim changes. Regenerate exports and displayed values from the model.
4. Preserve verified content, the agreed scope, and the deferred list. Expand scope only when an accepted finding requires it, such as a missing essential capability, and record the reason.
5. Rerun the Rhapsode verification gates for affected work and for the assembled lesson. A failed Rhapsode gate blocks the next critique until the author fixes it.
6. Save the complete next version without overwriting earlier versions.
7. Return a change record that links each change to its finding ID. Parable adds the change record and any triage reasons to the iteration log.

Respect the effort's refinement budget. Stop at the first pass unless the effort requires ultra confirmation. Apply the effort's plateau stop when it applies.

If a refinement cannot pass Rhapsode verification, restore the previous verified version and record the failed attempt. Do not send an unverified lesson to a reviewer.

## Stop and select the final version

Check the gate after every critique, including the final critique after the refinement budget. Apply the effort's plateau stop and ultra confirmation rules from [effort.md](effort.md).

- Stop immediately when a version passes the gate, except that `ultra` waits for confirmation on the frozen candidate.
- If the budget ends without a pass, select from complete versions that passed Rhapsode verification. Prefer fewer unresolved hard faults, then a higher lowest dimension score, then a higher mean, then the later version. For `ultra`, also apply the confirmation result when available.
- State clearly that the threshold was not met. List the remaining hard faults, low-scoring dimensions, and deferred findings.

## Final report

Complete `.parable/<slug>/iteration-log.md` from `assets/iteration-log.md`, write `.parable/<slug>/checkpoint.md` from `assets/checkpoint.md`, and report in chat:

- The selected lesson path and whether the gate passed.
- The effort, depth, review strategy, author model, reviewer models, reasoning effort, plan-review results, and rounds used.
- The score history and hard faults across rounds.
- Accepted changes, rejected findings, deferred concepts, and remaining gaps.
- Rhapsode verification evidence.
- Limits such as self-critique bias, same-context review, a reduced council, provisional fallback, or checks that could not run.
