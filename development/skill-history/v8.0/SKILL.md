---
name: lesson-making
description: >-
  Create, edit, or audit standalone interactive HTML lessons.
  Use for technical explainers, guided research paper walkthroughs,
  and lessons built from slides, transcripts, or notes.
---

# Lesson making

Build one self-contained, scrollable HTML article. A learner should be able to revisit an earlier explanation while solving a later problem. Keep the lesson independent of chat preferences and external files.

For a new lesson, follow all six stages. For an edit, inspect the existing lesson first. Apply the relevant stages to the requested change and verify the entire result. For an audit, evaluate the existing page against the stages and report findings with locations. Leave the file unchanged.

## 1. Understand the problem

Read all supplied material before planning. When the user supplies only a topic, establish the core mechanism from reliable sources. When the user supplies material, keep its central problem in focus. Limit outside research to missing prerequisites.

Choose the requested depth. For an existing lesson, preserve its declared depth unless the user requests a change. Otherwise, default to `medium`. Read the selected profile in [Depth](references/depth.md) before deciding what to cover.

**Ready when:** You can state who the learner is, what they already know, and why the obvious approach fails. Name one action they will perform at this depth and a fresh case that will demonstrate it.

## 2. Map the dependencies

Work backward from that action. For each major term, equation, theorem, module, or algorithm step, ask: **What breaks if we remove it?** Record the specific failure or lost guarantee in your plan.

Classify each candidate idea as core, prerequisite, or unnecessary. For each prerequisite, name the exact core element it enables. Follow the depth budget and cut detours. Preserve assumptions that determine whether a claim holds.

**Ready when:** Every core element has a purpose. Every prerequisite leads to a specific use. The learner can reach the target action from their starting knowledge.

## 3. Sequence the explanation

Choose one running example that exposes the original problem. Apply [Pedagogy](references/pedagogy.md) to outline the example and order its dependencies.

Use an **And, But, Therefore** arc. Establish normal behavior, show the breakdown, then introduce the mechanism that resolves it. Let the events carry the transitions. End each section with a consequence that motivates the next one.

**Ready when:** The opening shows the failure before the formalism. Each later section answers a need the example has already exposed.

## 4. Teach the mechanism

Before drafting, read [Language](references/language.md). Use plain language for the story and intuition. Use simplified technical English for definitions, procedures, warnings, and feedback.

Show the learner what changes in the example before naming the mechanism. Explain why the source includes each piece. Use sentence-case headings that state the takeaway. Carry the same inputs and notation into the diagrams, calculations, and practice.

**Ready when:** The learner can explain each piece from observable behavior. The example demonstrates the target action and states where the explanation stops applying.

## 5. Build the article and practice

For a new page, copy [the HTML starter](assets/lesson.html) to the output path. Replace every `{{...}}` field. Customize both palettes and remove the `#PICK_DOMAIN` comment. Adapt the sections to the argument. Keep the navigation links synchronized with the section IDs.

Read [Visuals](references/visuals.md) for layout and diagrams. Consult its plot, canvas, or stepper rules only when using those features. Pair each control with a claim the learner can investigate.

Before writing questions, apply [Assessment](references/assessment.md). Place the prediction at the point of uncertainty. Use the fresh case from stage 1 to check transfer.

**Ready when:** The page meets the selected depth profile. Every interaction reveals a consequence. Every scored question uses prior teaching and explains the answer.

## 6. Verify the result

Run the worked examples, boundary cases, and dependency checks in [Verification](references/verification.md). Then run the [validator](scripts/validate_lesson.py) from the skill directory with the selected depth and the actual output path:

```sh
python3 scripts/validate_lesson.py --depth medium /absolute/path/to/lesson.html
```

For creation or edits, fix the findings and repeat the affected checks. For audits, record each failure and its effect on the learner.

**Done when:** The content checks agree with the lesson and the validator prints `[PASS]`. Deliver the file or audit findings. Report the depth, validation result, and any checks you could not complete.
