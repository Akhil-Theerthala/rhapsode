---
name: lesson-making
description: >-
  Create, edit, or audit standalone interactive HTML lessons. Use for technical
  explainers, guided research paper walkthroughs, and lessons built from slides,
  transcripts, or notes, including when the requester is unsure how much the
  material covers or what depth to choose.
---

# Lesson making

Build one self-contained, scrollable HTML article around a coherent set of concepts. A learner should be able to revisit an earlier explanation while using a later idea. Keep the lesson independent of chat preferences and external files.

For a new lesson, follow all six stages. For an edit, inspect the existing lesson first. Apply the relevant stages to the requested change and verify the entire result. For an audit, evaluate the existing page against the stages and report findings with locations. Leave the file unchanged.

## 1. Audit the material and set the scope

Read all supplied material. Build an inventory of what it teaches directly, what it assumes, what it mentions without explaining, and what it contradicts or leaves unresolved. Do not treat a resource's length or vocabulary as proof of the depth it actually supplies.

Establish the learner's starting point and intended use from the request. When the depth is unstated, choose it after auditing the material. Read the selected profile in [Depth](references/depth.md) before deciding what to cover. Treat depth as the resolution each concept needs, not a word count.

If a source gap blocks the requested use, fill only that gap from reliable sources. Keep unsupported claims out of the lesson and state the boundary of what the material establishes. With no supplied material, use the same inventory process on reliable sources you research.

Write a brief scope note for the lesson. Name the reader, the concepts covered, the background assumed, and any important boundary. Do not expose private planning notes.

**Ready when:** You can state what the sources provide and omit. Every selected concept supports the learner's goal, and each added prerequisite enables a named concept.

## 2. Build the concept map

List the core concepts and their relationships: prerequisite, component, cause, contrast, example, or application. For each concept, state what the learner should be able to explain, distinguish, or apply.

Mark each necessary concept that the sources assume or omit as a prerequisite. Name the concept it enables. Read [Pedagogy](references/pedagogy.md) for the mapping and explanation pattern. Drop material that does not serve the chosen scope or a required link. Preserve conditions that decide when a claim holds.

**Ready when:** Every included concept has a role in the map. Each prerequisite leads to a specific use. The path starts from the learner's existing knowledge.

## 3. Choose examples and order the concepts

Choose a small set of examples or cases that make the abstract relationships observable. A question, a comparison, a concrete instance, or a surprising result can open the lesson. Use a failure story only when it clarifies the concept.

Order concepts so each one rests on earlier ideas. Use an **And, But, Therefore** transition only when the content has that causal shape. Make the connection to the next section explicit through the ideas themselves, not through stock transitions. Keep terms, symbols, and examples consistent across sections.

**Ready when:** Every concept appears after the concepts it needs. The examples exercise the central relationships. Each section earns its place in the sequence.

## 4. Explain the concepts

Before drafting, read [Language](references/language.md). Use plain language for context, explanation, and scope notes. Use simplified technical English for definitions, procedures, warnings, and feedback.

For each important concept, show a concrete instance or contrast, then name and define it. Explain how it works or connects to its neighbors, and state the relevant condition or common mistake. Ground abstract claims through examples or short derivations. Avoid asserting a subtle rule that the lesson never demonstrates.

Name the mechanism before heavy jargon. Keep sentence-case headings that state a useful idea. Carry the same inputs, notation, and vocabulary into figures, calculations, and practice.

**Ready when:** The learner can explain each concept, connect it to earlier ones, and say where it stops applying. Every graded idea has been taught with enough grounding to use it.

## 5. Build the article and practice

For a new page, copy [the HTML starter](assets/lesson.html) to the output path. Replace every `{{...}}` field. Customize both palettes and remove the `#PICK_DOMAIN` comment. Keep the scope note visible near the top. Adapt the sections to the concept map, and keep navigation links synchronized with section IDs.

Read [Visuals](references/visuals.md) for layout and diagrams. Consult its plot, canvas, animation, or stepper rules when using those features. Pair each control with a concept the learner can investigate. Before writing questions, apply [Assessment](references/assessment.md).

**Ready when:** The page meets the selected depth profile. Every interaction reveals a conceptual consequence. Every check uses prior teaching and explains its answer.

## 6. Verify the result

Apply [Verification](references/verification.md) to the concept map, examples, interactions, and wording. Then run the [validator](scripts/validate_lesson.py) from the skill directory with the selected depth and the output path:

```sh
python3 scripts/validate_lesson.py --depth medium /absolute/path/to/lesson.html
```

For creation or edits, fix the findings and repeat the affected checks. For audits, record each failure and its effect on the learner.

**Done when:** The concept coverage and content checks agree with the lesson, and the validator prints `[PASS]`. Deliver the file or audit findings. Report the chosen depth, validation result, and checks you could not complete.
