---
name: rhapsode
description: >-
  Create, edit, or audit standalone interactive lessons in computer science,
  machine learning, statistics, and adjacent technical fields. Use for paper
  walkthroughs and lessons built from slides, transcripts, notes, or sparse
  resources, including when the scope or depth is unclear.
---

# Rhapsode

Plan and direct the lesson around a coherent set of concepts. Minimise the load on the reader: give the overall idea before a case study applies it, and teach each point once in its best place. A learner should understand the material, connect its ideas, and apply them to fresh cases. Keep the result independent of chat preferences and external files.

For a new lesson, follow all six stages. For an edit, inspect the existing lesson first, apply the relevant stages, and verify the whole result. For an audit, evaluate the existing page against the stages and report findings with locations. Leave the file unchanged.

This skill owns the lesson plan, concept and symbol ledger, explanation, practice, and accuracy. It does not own visual design. Route presentation work through [Design routing](references/design-routing.md) and follow the installed skills it names.

## Workspace layout

Store working files in `.rhapsode/<slug>/`. Use the work folder a caller names, such as Parable's `.rhapsode/<slug>/v<N>/`. Choose a new suffix when the folder already exists. This folder holds the lesson plan, reference model, exports, draft lesson, build files, and verification evidence.

Write the completed lesson to `lessons/<slug>.<ext>`, or to the file the user names. Keep every other file inside `.rhapsode/`. Do not create other visible files or folders in the workspace.

## 1. Audit the material and set the scope

Read all supplied material. Inventory what it teaches, assumes, mentions without explaining, contradicts, or leaves unresolved. Length or vocabulary does not establish the depth it supplies.

Establish the learner's starting point and intended use. When depth is unstated, choose it after auditing the material and read [Depth](references/depth.md). Treat depth as the resolution each concept needs, not a word count. Fill a blocking gap from reliable sources only. State the boundary of what the material establishes.

**Ready when:** Every selected concept supports the goal and every added prerequisite enables a named concept. You can state what the sources provide and omit.

## 2. Build the concept and symbol ledger

Copy [the lesson plan template](assets/lesson-plan.md) to `.rhapsode/<slug>/lesson-plan.md` and start the ledger there. Give each domain concept and symbol one row: source status, domain and units, role and links, and boundary or misconception. Include prerequisites the sources assume or omit. Leave the worked case and first section for Stage 3.

Use one name and one symbol per quantity. A concept that cannot be grounded in scope stays out of the lesson or appears only as an explicit boundary.

**Ready when:** Every taught concept has a row and a role, and the path starts from the learner's existing knowledge.

## 3. Build and audit the reference model, then order the lesson

Choose a small set of examples that expose the relationships. Build the smallest executable model or truth table that produces every worked number, scenario state, diagram value, and control preset. Simulate forward from the initial state. Keep distinct execution phases or branches separate. Assert shapes, spaces, units, domain limits, invariants, and boundary cases.

Audit the model rules against the sources now, with a fresh reviewer when one is available. Fix wrong rules before planning the lesson.

Have the model export fixed and preset values as JSON or a checked table. Also export a claim record for each distinct essential computational conclusion: a comparison, change, cancellation, direction, algebraic factor, or procedural guard. Evaluate claims on unrounded operands and record their domain, tolerance, tie rule, and counterexample in the ledger. Plan to inject exports at build time into static HTML and embedded data so figures and worked traces consume the same values without a runtime fetch. Do not copy values by hand. For a continuous widget, inline a shared script implementing the same equations and assert its DOM output against the reference model. For a non-executable subject, use a checked state table with independently calculated entries.

Order concepts so each rests on earlier ideas, and place the overall frame before a case study applies it. Complete the worked case and first section columns in the ledger.

**Ready when:** The model or table passes assertions and source audit. Every planned example comes from its exports. Every concept appears after the concepts it needs.

## 4. Plan explanations and checks

Load `clear-guide-writing` for the writing rules. Use its plain language mode for context and explanation, and its strict technical mode for definitions, procedures, warnings, and feedback. Read [Pedagogy](references/pedagogy.md) for the grounding pattern and the reader-load rules.

For each concept, plan a concrete instance or contrast, a definition, a mechanism or relation, and a condition or common mistake. A concept that appears only in a table, figure, or list is named rather than taught. Give it a grounding passage or remove it from scope. Give each definition, distinction, rationale, and caution one teaching home. Later sections refer back or apply it without re-teaching it. Remove restatement instead of adding a recap.

Before planning questions, apply [Assessment](references/assessment.md). Derive each exercise from a legal origin or assert its initial state invariants. Then feed that state into the reference model and simulate forward. Re-export the checked states and model answers for the lesson text, diagrams, and answers. If an initial state is unreachable, fix the state or the model first.

**Ready when:** Every graded idea has grounding, one teaching home, and a reachable, model-derived state. The overall frame precedes any case study that applies it. Every question has a unique answer and plausible distractors.

## 5. Write the plan and direct the build

Complete `.rhapsode/<slug>/lesson-plan.md`. Route presentation work with [Design routing](references/design-routing.md), loading the needed skills sequentially. Give each skill the part of the plan it owns instead of designing its output here. For an HTML lesson, load `frontend-design` for page identity and interaction states, then `diagram-design` or `anatomy` for explanatory visuals. For another format, use the matching installed skill.

Inject verified model exports into the built page. For continuous widgets, inline the shared model script and use its state for visible text, controls, live-region messages, and accessible descriptions. Bind each exported claim to the factual clause that expresses it in prose, captions, feedback, and accessible text. Keep motivation, transitions, and intuition handwritten. Apply claim clauses after design labels are settled. Regenerate and reverify affected clauses whenever labels or explanations change. Keep a useful static state and native disclosures for essential content when scripts are unavailable.

**Ready when:** Every concept links to an explanation, worked case, boundary, and check. Each display has a named concept and the builder knows what it must show.

## 6. Verify the result

Apply [Verification](references/verification.md) after the build. Run its model audit, claim and prose check, and real-browser sweep. Check the extracted lesson prose and strict blocks with the `clear-guide-writing` linter. Fix findings and repeat affected checks.

For audits, record each failure and its effect on the learner. In the delivery note, report the depth, skills used, verification evidence, and any check you could not complete.

**Done when:** The model, explanatory text, interactions, and rendered display agree. Coverage, type, boundary, and browser checks pass. A failed gate blocks completion.

After every gate passes, write the completed lesson to `lessons/<slug>.<ext>` unless the user names another path. Keep drafts and verification evidence in `.rhapsode/<slug>/`.
