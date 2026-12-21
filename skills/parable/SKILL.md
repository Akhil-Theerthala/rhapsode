---
name: parable
description: >-
  Run an iterative, critique-driven version of a Rhapsode lesson. Use when the
  user asks for Parable, repeated lesson critique and refinement, an advisor
  model, or a council of reviewer models. It generates a lesson, scores it with
  the ten-dimension lesson rubric, and refines it until it passes the quality
  gate or reaches the round limit.
---

# Parable

Parable is the iterative companion to Rhapsode. Rhapsode creates one verified lesson. Parable generates that lesson, obtains a critique against the lesson rubric, sends accepted findings back to the author for refinement, and repeats until the lesson passes the quality gate or the round budget ends.

Load the `rhapsode` skill for every generation and refinement pass. If skill discovery is unavailable, read [`../rhapsode/SKILL.md`](../rhapsode/SKILL.md). Parable owns the review loop, scoring, and iteration record. Rhapsode owns the lesson plan, concept model, explanation, and verification.

If Rhapsode is not installed, ask the user to install it with `npx skills add Akhil-Theerthala/rhapsode --skill rhapsode`. Do not replace Rhapsode with a shorter lesson workflow.

## Set the run options

Resolve these choices before generation. Ask only when a missing choice changes the result.

1. **Mode:** Use `self-critique` when the user names no reviewer model. Use `advisor` when the user names one reviewer model. Use `council` when the user names two or more reviewer models. A council needs at least two distinct models.
2. **Reviewer models:** Use the exact model identifiers supported by the host. Advisor and council reviewers must differ from the author model. If the user names the author model, run self-critique and state that choice. If the host cannot select reviewer models, run self-critique and report the host limit for advisor or council runs.
3. **Round budget:** Use three refinement rounds by default. Use the user's number when given. Always critique the last version after the last refinement.
4. **Quality gate:** Pass with no unresolved hard fault, every dimension at least 3, and a mean at least 4.0. For a council, use the lowest reviewer score per dimension and average all reviewer scores. Record any user override.
5. **Run folder:** Use `.parable/<slug>/` in the task workspace unless the user gives another path. Use the same `<slug>` for both hidden folders, and add a numeric suffix when the run folder already exists. Save each complete version under `versions/v<N>/`. Save raw reviews under `critiques/`. Write the running record as `iteration-log.md` with [the log template](assets/iteration-log.md). Store each version's Rhapsode working files under `.rhapsode/<slug>/v<N>/`. Write the selected final lesson to `lessons/<slug>.<ext>` unless the user names a lesson file. Keep all other files inside `.parable/` and `.rhapsode/`.

## 1. Generate the first version

Run Rhapsode as a single pass to generate a complete lesson. Save it under `.parable/<slug>/versions/v0/` with its Rhapsode working files under `.rhapsode/<slug>/v0/`. Complete Rhapsode's model, claim, prose, and browser verification before review. Record the author model, sources, plan and model files, and verification evidence in the log. Fix any failed Rhapsode gate before review. Do not send an incomplete draft to a reviewer.

## 2. Critique the current version

Brief reviewers with [the loop protocol](references/protocol.md). Give each reviewer [the rubric](references/rubric.md), the original request, the supplied sources, and the current lesson. Reviewers do not edit the lesson. Do not give them author reasoning, prior reviews, or scores.

- For self-critique, start a fresh reviewer context with the author model when the host supports it. Otherwise record same-context self-critique as a limitation.
- For advisor mode, run one fresh reviewer with the named model.
- For council mode, run each named model in a separate fresh reviewer. Keep the reviewers independent until all reports are complete.

## 3. Check the gate and triage findings

Record every reviewer score and finding. Verify each reported hard fault against the lesson, source, or model. A confirmed hard fault blocks the gate. A dismissed hard fault needs concrete evidence in the log. Mark each other finding as accepted, rejected, or deferred with a short reason. Build the refinement brief from the triage decisions with [the loop protocol](references/protocol.md).

Stop when the gate passes. Otherwise continue while refinement rounds remain.

## 4. Refine the lesson

Send the author model the current version, the refinement brief, and the rubric. Follow [the refinement rules](references/protocol.md). Fix the cause of each accepted finding and preserve verified content. Reject a finding only with evidence. Update the Rhapsode plan, model, claim records, and verification when a change affects them.

Save the refined lesson under `.parable/<slug>/versions/v<N>/` with its Rhapsode working files under `.rhapsode/<slug>/v<N>/`. Complete Rhapsode verification before the next critique. Parable records each change and its linked finding in the log.

## 5. Repeat or stop

Repeat steps 2 through 4 until the gate passes or the refinement budget is spent. After the final refinement, run one final critique on the latest version. If no version passes, choose the best verified version by the protocol and state that the threshold was not met. Never describe an unpassed version as satisfactory.

## 6. Deliver the result and record

Write the selected lesson to `lessons/<slug>.<ext>` in the task workspace, or to the path the user names. Keep every version and review inside `.parable/<slug>/` and every Rhapsode working file inside `.rhapsode/<slug>/`. Complete the iteration log and report the mode, models, round count, score history, hard faults, accepted changes, rejected findings, remaining gaps, and verification evidence. Include paths to the versions and raw reviews.
