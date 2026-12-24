---
name: Clear Guide Writing
description: Use this skill whenever writing, rewriting, editing, or reviewing explanatory prose such as guides, tutorials, study guides, handbooks, READMEs, documentation pages, HTML learning pages, or any text that mixes narrative explanation with procedures, definitions, scripts, or checkpoint answers. Applies the standing two-mode rule: ASD-STE100 or STE-lite for procedures, recovery scripts, definitions, and checkpoint answers; ISO 24495-1:2023 Plain language for the broader guide voice in scenes and motivations. Includes a deterministic style linter.
---

# Clear Guide Writing

Write and edit explanatory documents in two modes. The split keeps procedures unambiguous without flattening the narrative voice that makes a guide worth reading.

## The rule

> Follow ASD-STE100 or STE-lite rules for procedures, recovery scripts, definitions, and checkpoint answers. Use ISO 24495-1:2023 (Plain language) for the broader guide voice in scenes and motivations.

Read `references/style-guide.md` for the full rules, examples, and lint mapping.

## Workflow

1. **Read the source and its audience.** Identify what the reader is trying to do. They may follow a step, check an answer, understand a concept, or stay calm under pressure.
2. **Assign a mode to each block.**
   - **Strict technical mode (STE-lite):** procedures, ordered steps, recovery scripts, worst-case moves, definitions, schema or query explanations that must be exact, checkpoint answers, mutation drills, can-do lists, source annotations.
   - **Guide voice (ISO 24495-1:2023 plain language):** chapter openings, scenes, motivation, transitions, worked stories, reflections, hero and section copy.
3. **Rewrite in the block's mode.** Do not run narrative scenes through a controlled vocabulary, and do not leave a checkpoint answer in loose conversational prose.
4. **Run the linter before finishing.**

   ```bash
   python3 scripts/lint_style.py path/to/source-directory
   ```

   - With no arguments, the linter checks `./source/*.md`.
   - Exit code 1 means hard errors remain in strict or step blocks. Fix every error there.
   - Guide-voice checks are advisory: `--pedantic` lists them, including long sentences, sentence-initial pronouns, punctuation, filler words, lede length, paragraphs over six sentences and question-then-fragment patterns. Review these by hand. Keep an advisory only when the guide voice needs it and the referent is clear.
   - Block conventions in the linter: lines inside `:::script`, `:::worst`, and `:::can-do` are strict, plus the `A:` answer part of `:::checkpoint`. Ordered list items are steps. Checkpoint `Q:` prompts, ordinary prose and the frontmatter `lede` are guide voice. For other Markdown formats, pass files and treat the same line types as strict.

5. **Rebuild and test the deliverable** if the document feeds an HTML page, PDF, or site. Recheck anchors, interactions, and the final rendered layout.

## Hard rules at a glance

- Main fact first. No rhetorical question before the answer.
- One idea or instruction per sentence.
- Maximum 25 words per descriptive sentence. Maximum 20 words per ordered step or procedure instruction.
- Strict mode: active voice, imperative steps, explicit subject. Never start a strict sentence with an unclear `This`, `That`, `It`, `These`, `Those`, or `They`.
- Guide voice: warm second person and scenes are welcome. Name the actor when a pronoun's referent is not obvious.
- No semicolons, em dashes, spaced en dashes, or prose slashes. Use periods, commas, `and`, or `or`.
- One name for one thing. Use plain verbs: `use`, not `utilize` or `leverage`.
- Put a condition before the command it guards.
- Each paragraph adds a new idea. Do not restate the previous paragraph or repeat a point in a summary.
- Keep reference-like paragraphs to six sentences or fewer. Narrative scenes may run longer when they need room.

## Why this works

- STE's short sentences, active voice, and explicit subjects remove the two main sources of ambiguity in technical answers: unclear actors and overloaded clauses.
- ISO 24495-1 puts the reader's purpose first: relevant, findable, understandable, usable. It allows a guide to motivate, reassure, and tell a story while keeping the main point easy to find.
- A linter catches mechanical drift across revisions. It cannot judge whether the explanation is ordered well, whether a metaphor lands, or whether a claim matches the code. Read key passages aloud and check facts against the project files.

## Limits

- This is STE-lite, not full ASD-STE100 compliance. It does not apply the controlled dictionary, because a narrative guide needs ordinary descriptive words.
- Do not turn the guide voice into a manual. If a strict rule would make a scene sound like a specification, move the fact into a strict block (a callout, script, or answer) and let the scene stay human.
- Do not hide uncertainty behind short sentences. Keep technical precision and honest limitations.
