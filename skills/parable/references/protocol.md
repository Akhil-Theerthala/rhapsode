# Parable review protocol

Parable keeps lesson generation and refinement with the author model. Reviewers inspect the current candidate and return evidence. The author model resolves findings and builds the next version.

## Modes

| Mode | When to use | Reviewer setup |
|---|---|---|
| `self-critique` | No reviewer model is named, or the host cannot select another model | The author model runs the review in a fresh context when available. Record the context limit when unavailable. |
| `advisor` | The user names one reviewer model | One fresh reviewer uses the named model. The model must differ from the author model. |
| `council` | The user names at least two reviewer models | Each named model runs in its own fresh reviewer. Gather reviews independently before reading any of them. |

Use exact model identifiers that the host accepts. Ask for missing model identifiers instead of guessing. If a council reviewer fails or is unavailable, record the failure. Continue with at least two completed reviewers only when the user agrees. Do not replace a named reviewer with the author model silently.

## Reviewer brief

Give every reviewer the same frozen candidate and the same package:

- The original lesson request and learner context.
- Supplied source files or paths.
- The candidate lesson path or URL, with open or build instructions when needed.
- The rubric in `references/rubric.md`.
- The instruction: "Review only. Do not edit the lesson or any project file."

Do not include the author's lesson plan, self-assessment, verification notes, prior scores, or other reviewer reports. The reviewer builds a private reference map from the request and sources, as the rubric directs.

Ask each reviewer to follow these steps:

1. Read the complete lesson and the supplied materials.
2. Build the private reference map described in the rubric.
3. Test claims, calculations, controls, and states where access permits. Use a real browser when available. Record any check that could not run.
4. Score each dimension A through J from 0 to 5 in whole numbers.
5. Record hard faults separately from numeric scores. Give each hard fault a finding ID and repeat that ID in the Hard faults line.
6. Report findings with a stable ID, severity, dimension, location, evidence, learner consequence, and required change.
7. Report the lesson's strongest qualities and any generalizable improvement.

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

Use the default pass gate unless the user overrides it:

- No unresolved hard fault.
- Every dimension scores at least 3. For a council, use the lowest reviewer score for each dimension.
- The mean is at least 4.0 out of 5.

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
- Verified scope and content that must stay unchanged.

Leave raw scores, reviewer preferences, deferred polish, and duplicate reports in `critiques/` and the iteration log.

## Refine the lesson

The author model receives the current version, the refinement brief, and the rubric.

1. Read the current lesson and confirm the cause of each accepted finding.
2. Fix the underlying concept, model, explanation, display, or interaction. Check related places for the same defect instead of patching only the quoted clause.
3. Update the lesson plan, concept and symbol ledger, and claim records when a fact, symbol, or computed claim changes. Regenerate exports and displayed values from the model.
4. Preserve verified content and the agreed scope. Expand scope only when an accepted finding requires it, and record the reason.
5. Rerun the Rhapsode verification gates for affected work and for the assembled lesson. A failed Rhapsode gate blocks the next critique until the author fixes it.
6. Save the complete next version without overwriting earlier versions.
7. Return a change record that links each change to its finding ID. Parable adds the change record and any triage reasons to the iteration log.

If a refinement cannot pass Rhapsode verification, restore the previous verified version and record the failed attempt. Do not send an unverified lesson to a reviewer.

## Stop and select the final version

Check the gate after every critique, including the final critique after the refinement budget.

- Stop immediately when a version passes the gate. Select that version.
- If the budget ends without a pass, select from complete versions that passed Rhapsode verification. Prefer fewer unresolved hard faults, then a higher lowest dimension score, then a higher mean, then the later version.
- State clearly that the threshold was not met. List the remaining hard faults, low-scoring dimensions, and deferred findings.

## Final report

Complete `assets/iteration-log.md` and report in chat:

- The selected lesson path and whether the gate passed.
- The mode, author model, reviewer models, and rounds used.
- The score history and hard faults across rounds.
- Accepted changes, rejected findings, and remaining gaps.
- Rhapsode verification evidence.
- Limits such as self-critique bias, same-context review, a reduced council, or checks that could not run.
