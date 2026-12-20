---
name: lesson-making
description: >-
  Create, edit, or audit standalone interactive lessons in computer science,
  machine learning, statistics, and adjacent technical fields. Use for paper
  walkthroughs and lessons built from slides, transcripts, notes, or sparse
  resources, including when the scope or depth is unclear.
---

# Lesson making

Plan and direct the lesson around a coherent set of concepts. The lesson should help a learner understand the material, connect its ideas, and use them on fresh cases. Keep the result independent of chat preferences and external files.

For a new lesson, follow all six stages. For an edit, inspect the existing lesson first. Apply the relevant stages to the requested change and verify the entire result. For an audit, evaluate the existing page against the stages and report findings with locations. Leave the file unchanged.

This skill owns the lesson plan, explanation, sequence, practice, and accuracy. It does not own visual design. Route presentation work to the installed design skills named in [Design routing](references/design-routing.md) and follow their instructions.

## 1. Audit the material and set the scope

Read all supplied material. Build an inventory of what it teaches directly, what it assumes, what it mentions without explaining, and what it contradicts or leaves unresolved. Do not treat a resource's length or vocabulary as proof of the depth it actually supplies.

Establish the learner's starting point and intended use from the request. When the depth is unstated, choose it after auditing the material. Read the selected profile in [Depth](references/depth.md) before deciding what to cover. Treat depth as the resolution each concept needs, not a word count.

If a source gap blocks the requested use, fill only that gap from reliable sources. Keep unsupported claims out of the lesson and state the boundary of what the material establishes. With no supplied material, use the same inventory process on reliable sources you research.

**Ready when:** You can state what the sources provide and omit. Every selected concept supports the learner's goal, and each added prerequisite enables a named concept.

## 2. Build the concept map

List the core concepts and their relationships: prerequisite, component, cause, contrast, example, or application. For each concept, state what the learner should be able to explain, distinguish, or apply.

Mark each necessary concept that the sources assume or omit as a prerequisite. Name the concept it enables. Read [Pedagogy](references/pedagogy.md) for the mapping and explanation pattern. Drop material that does not serve the chosen scope or a required link. Preserve conditions that decide when a claim holds.

**Ready when:** Every included concept has a role in the map. Each prerequisite leads to a specific use. The path starts from the learner's existing knowledge.

## 3. Choose examples and order the concepts

Choose a small set of examples or cases that make the abstract relationships observable. A question, a comparison, a concrete instance, or a surprising result can open the lesson. Use a failure story only when it clarifies the concept.

Order concepts so each one rests on earlier ideas. Use an And, But, Therefore transition only when the content has that causal shape. Make the connection to the next section explicit through the ideas themselves, not through stock transitions. Keep terms, symbols, and examples consistent across sections.

**Ready when:** Every concept appears after the concepts it needs. The examples exercise the central relationships. Each section earns its place in the sequence.

## 4. Plan the explanations and checks

Read [Language](references/language.md) and load the installed `clear-guide-writing` skill for the writing rules. Use its plain language mode for context and explanation. Use its strict technical mode for definitions, procedures, warnings, and feedback.

For each important concept, plan a concrete instance or contrast, a definition, an explanation of how it works or connects to its neighbors, and any condition or common mistake. Ground abstract claims through examples or short derivations. Avoid asserting a subtle rule that the lesson never demonstrates.

Before planning questions, apply [Assessment](references/assessment.md). Place the prediction before its resolution. Check the full concept map for coverage, and give every answer a useful explanation.

**Ready when:** The learner can explain each concept, connect it to earlier ones, and say where it stops applying. Every graded idea has enough grounding to use it.

## 5. Write the plan and direct the build

Fill [the lesson plan](assets/lesson-plan.md). Use it to define the scope, concept map, sequence, examples, checks, and verification targets. Then route presentation work through [Design routing](references/design-routing.md). Give each skill the relevant part of the plan instead of designing its output here.

For an HTML lesson, load `frontend-design` for page identity, layout, typography, and interaction states. Load `diagram-design` for explanatory diagrams and `anatomy` for a physical interactive model when it serves the concept. Direct the builder to follow the lesson plan and report any content tension it finds. For another requested format, use the matching installed skill.

**Ready when:** The plan links every core concept to an explanation, an example, and a check. Each display and interaction has a named concept and the responsible skill knows what it must show.

## 6. Verify the result

Apply [Verification](references/verification.md) to the concept map, examples, interactions, and wording after the build. Ask the invoked design skills to check their visual and accessibility requirements. Verify that the built lesson still teaches the intended concept.

For creation or edits, fix the findings and repeat the affected checks. For audits, record each failure and its effect on the learner.

**Done when:** The coverage and content checks agree with the lesson, and the built experience passes the relevant design checks. Deliver the file or audit findings. Report the chosen depth, skills used, checks completed, and any checks you could not complete.
