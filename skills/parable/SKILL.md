---
name: parable
description: >-
  Run an iterative, critique-driven version of a Rhapsode lesson at low,
  medium, high, or ultra effort. Use when the user asks for Parable, repeated
  lesson critique and refinement, an advisor model, a council of reviewer
  models, or an exam-focused, mastery, or expert-level lesson loop. It
  generates a lesson, scores it with the ten-dimension lesson rubric, and
  refines it until it passes the effort gate or reaches the round limit.
---

# Parable

Parable is the iterative companion to Rhapsode. Rhapsode creates one verified lesson. Parable generates that lesson at the chosen effort, obtains a critique against the lesson rubric, sends accepted findings back to the author for refinement, and repeats until the lesson passes the effort gate or the round budget ends. Every effort gates reader load, so repeated points and late orientation block a pass.

Load the `rhapsode` skill for every generation and refinement pass. If skill discovery is unavailable, read [`../rhapsode/SKILL.md`](../rhapsode/SKILL.md). Parable owns the effort levels, review loop, scoring, checkpoints, and iteration record. Rhapsode owns the lesson plan, concept model, explanation, and verification.

If Rhapsode is not installed, ask the user to install it with `npx skills add Akhil-Theerthala/rhapsode --skill rhapsode`. Do not replace Rhapsode with a shorter lesson workflow.

## Set the run options

Resolve these choices before generation. At invocation, state the resolved effort and depth. State the reviewer models once the user names them. If the user named no effort, say that `medium` is the default. If the host supports reasoning-effort variants and a named reviewer model has none, say that `medium` reasoning effort is the default. Ask for any missing reviewer model and wait before generation.

1. **Effort:** Use `low`, `medium`, `high`, or `ultra`. Default to `medium` when the user names no effort. Read [Effort](references/effort.md) for scope, research allowance, default depth, council size, plan reviews, refinement budget, and pass gate.
2. **Depth:** Pass the effort's default depth to Rhapsode. An explicit user depth wins. Raise depth when the requested capability needs it and record the change.
3. **Review strategy and reviewer models:** Use `self-critique`, `advisor`, or `council`. Effort expects a council sized as [Effort](references/effort.md) states. Explicit user choices win. The user must explicitly name every advisor, council, and confirmation reviewer model. Do not use host defaults, the author model, or another fallback model. If the user has not named enough models, ask for them and wait before generation. When the host supports reasoning-effort variants and the user names no reasoning effort, use `medium`. If the host cannot provide that council, disclose the limit and ask the user before a weaker setup. Label the result provisional. Advisor and council reviewers must differ from the author model.
4. **Round budget and gate:** Use the effort's refinement budget and pass gate unless the user overrides them. Record every override. Always critique the final version after the last refinement.
5. **Run folder:** Use `.parable/<slug>/` in the task workspace unless the user gives another path. Use the same `<slug>` for both hidden folders, and add a numeric suffix when the run folder already exists. Save each complete version under `versions/v<N>/`. Save raw reviews under `critiques/`. Write the running record as `iteration-log.md` with [the log template](assets/iteration-log.md). Write the checkpoint as `checkpoint.md` with [the checkpoint template](assets/checkpoint.md). Store each version's Rhapsode working files under `.rhapsode/<slug>/v<N>/`. Write the selected final lesson to `lessons/<slug>.<ext>` unless the user names a lesson file. Keep all other files inside `.parable/` and `.rhapsode/`.

## 1. Plan and generate the first version

Build the Rhapsode lesson plan and reference model for the selected scope, depth, and research allowance. Run the staged plan reviews in [the loop protocol](references/protocol.md) with the effort's council. Revise the plan before generation.

Run Rhapsode as a single pass to generate a complete lesson. Save it under `.parable/<slug>/versions/v0/` with its Rhapsode working files under `.rhapsode/<slug>/v0/`. Complete Rhapsode's model, claim, prose, and browser verification before review. Record the effort, depth, sources, plan and model files, plan-review results, and verification evidence in the log. Fix any failed Rhapsode gate before review. Do not send an incomplete draft to a reviewer.

## 2. Critique the current version

Brief reviewers with [the loop protocol](references/protocol.md). Give each reviewer [the rubric](references/rubric.md), the original request, the supplied sources, the agreed scope and deferred list, and the current lesson. Reviewers do not edit the lesson. Do not give them author reasoning, plan-review findings, prior reviews, or scores.

- For self-critique, start a fresh reviewer context with the author model when the host supports it. Otherwise record same-context self-critique as a limitation.
- For the advisor review strategy, run one fresh reviewer with the named model.
- For the council review strategy, run each named model in a separate fresh reviewer. Keep the reviewers independent until all reports are complete.
- For ultra, use the novice-reader brief when the effort assigns that role, and run the confirmation council when a candidate passes the loop gate.

## 3. Check the gate and triage findings

Record every reviewer score and finding. Verify each reported hard fault against the lesson, source, or model. A confirmed hard fault blocks the gate. A dismissed hard fault needs concrete evidence in the log. Mark each other finding as accepted, rejected, or deferred with a short reason. Build the refinement brief from the triage decisions with [the loop protocol](references/protocol.md).

Apply the effort's pass gate. For ultra, a passing version goes to the confirmation council before it is selected. Stop on a pass or a plateau stop. Otherwise continue while refinement rounds remain.

## 4. Refine the lesson

Send the author model the current version, the refinement brief, and the rubric. Follow [the refinement rules](references/protocol.md) within the effort's refinement budget. Fix the cause of each accepted finding and preserve verified content, the agreed scope, and the deferred list. Reject a finding only with evidence. Update the Rhapsode plan, model, claim records, and verification when a change affects them.

Save the refined lesson under `.parable/<slug>/versions/v<N>/` with its Rhapsode working files under `.rhapsode/<slug>/v<N>/`. Complete Rhapsode verification before the next critique. Parable records each change and its linked finding in the log.

## 5. Repeat or stop

Repeat steps 2 through 4 until the effort's gate passes or its budget ends. After the final refinement, run one final critique on the latest version. For ultra, any edit after a confirmation resets that confirmation. Apply the effort's plateau stop. If no version passes, choose the best verified version by the protocol and state that the threshold was not met. Never describe an unpassed version as satisfactory.

## 6. Deliver the result and record

Write the selected lesson to `lessons/<slug>.<ext>` in the task workspace, or to the path the user names. Write `checkpoint.md` with covered concepts, deferred concepts and weights, demonstrated capabilities, open findings, the next recommended task, and assessment evidence. Keep every version and review inside `.parable/<slug>/` and every Rhapsode working file inside `.rhapsode/<slug>/`. Complete the iteration log and report the effort, depth, review strategy, models, reasoning effort, plan-review results, round count, score history, hard faults, accepted changes, rejected findings, deferred concepts, remaining gaps, verification evidence, and paths to the versions, raw reviews, and checkpoint.

## Continue from a checkpoint

When the user asks to continue an existing lesson, read `.parable/<slug>/checkpoint.md` and the selected lesson. Use the requested effort or depth. Otherwise keep the checkpoint's effort and depth. Ask the user to name reviewer models for the new run unless they already named them. Load the selected lesson as the new `v0`, reuse verified content and the concept map, and plan-review the deferred concepts and deeper treatment. Save the new version under the same run folder without overwriting earlier versions. If the user wants a separate lesson, start a new slug and cite the old checkpoint.
