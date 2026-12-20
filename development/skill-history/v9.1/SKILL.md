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

## 2. Build the concept and symbol ledger

Start the concept and symbol ledger in [the lesson plan](assets/lesson-plan.md). Give every domain concept and symbol one row: source status, domain and units, role and links, and boundary or misconception. Include the prerequisite concepts that the sources assume or omit. Leave the worked case and first section blank until Stage 3 supplies them.

Use one name and one symbol for each quantity. Rename a symbol that would carry two meanings. Read [Pedagogy](references/pedagogy.md) for the grounding pattern. A concept that cannot be grounded within the chosen scope stays out of the lesson or appears only as an explicit boundary.

**Ready when:** Every taught concept has a row and a role. Each prerequisite enables a named concept. The path starts from the learner's existing knowledge.

## 3. Build the reference model and order the lesson

Choose a small set of examples that make the abstract relationships observable. A question, a comparison, a concrete instance, or a surprising result can open the lesson.

Before drafting, build the smallest executable model or truth table that produces every worked number, scenario state, diagram value, control preset, and answer. Start from the initial state and simulate forward. Keep training, evaluation, and inference paths in separate functions or branches. Assert vector and matrix shapes, domain limits, invariants, and boundary cases. For a non-executable subject, use a checked state table with independently calculated entries. Record the model path in the lesson plan.

Have the model export the values used by the lesson as JSON or a checked table. Diagrams, interactive widgets, worked traces, and question answers must consume those exports directly. Do not copy model values into the page by hand.

Order concepts so each one rests on earlier ideas. Use an And, But, Therefore transition only when the content has that causal shape. Complete the worked case and first section columns in the ledger for each concept.

**Ready when:** The reference model runs and passes its assertions. Every example and answer comes from its exports. Every concept appears after the concepts it needs.

## 4. Plan the explanations and checks

Load the installed `clear-guide-writing` skill for the writing rules. Use its plain language mode for context and explanation. Use its strict technical mode for definitions, procedures, warnings, and feedback. Run its linter on the lesson prose and strict blocks before delivery.

For each important concept, plan a concrete instance or contrast, a definition, an explanation of how it works or connects to its neighbors, and any condition or common mistake. Ground abstract claims through examples or short derivations. A concept that appears only in a table, figure, or list is named rather than taught. Give it a grounding passage or remove it from scope.

Before planning questions, apply [Assessment](references/assessment.md). Place the prediction before its resolution. Check the full concept and symbol ledger for coverage, and give every answer a useful explanation.

**Ready when:** The learner can explain each concept, connect it to earlier ones, and say where it stops applying. Every graded idea has enough grounding to use it.

## 5. Write the plan and direct the build

Fill [the lesson plan](assets/lesson-plan.md). Use it to define the scope, concept and symbol ledger, reference model, sequence, examples, checks, and verification targets. Then route presentation work through [Design routing](references/design-routing.md). Give each skill the relevant part of the plan instead of designing its output here.

For an HTML lesson, load `frontend-design` for page identity, layout, typography, and interaction states. Load `diagram-design` for explanatory diagrams and `anatomy` for a physical interactive model when it serves the concept. Direct the builder to follow the lesson plan and report any content tension it finds. For another requested format, use the matching installed skill.

**Ready when:** The plan links every core concept to an explanation, a worked case, a boundary, and a check. Every value comes from the reference model. Each display and interaction has a named concept and the responsible skill knows what it must show.

## 6. Verify the result

Apply [Verification](references/verification.md) to the ledger, reference model, examples, interactions, and wording after the build. Run the browser sweep against the exported model values. Have a fresh-context reviewer audit the model rules against the supplied sources when another agent or person is available; record that audit or its absence. Verify that the built lesson still teaches the intended concept.

For creation or edits, fix the findings and repeat the affected checks. For audits, record each failure and its effect on the learner.

**Done when:** The coverage and content checks agree with the lesson, and the built experience passes the relevant design checks. Deliver the file or audit findings. Report the chosen depth, skills used, checks completed, and any checks you could not complete.
