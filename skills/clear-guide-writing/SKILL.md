---
name: clear-guide-writing
description: Write, edit, or lint technical prose across three registers: spec (STE-lite procedures, definitions, answers), guide (ISO 24495-1 plain-language narrative), and spoken (presenter scripts). Use for guides, docs, READMEs, or prose linting.
---

# Clear Guide Writing

Write and lint technical prose across **three registers**. Separating exact specifications, plain-language explanations, and spoken narration keeps procedures unambiguous without flattening narrative flow or presenter cadence.

Read [Style Guide](references/style-guide.md) for the complete register matrix, curated lexical lists, craft principles, and worked examples.

## The three registers

Assign one register to every block before writing or editing:

- **`spec` (`step` sub-register), ASD-STE100 Issue 9 (STE-lite):** Definitions, invariants, preconditions, recovery scripts, schema or API rules, checkpoint answers (`A:`), and ordered procedures (`step`). Use explicit actors, active voice, imperative steps, a 25-word descriptive cap, a 20-word procedural cap, and a 6-sentence paragraph cap.
- **`guide`, ISO 24495-1:2023 plus Williams and Pinker:** Lesson narrative, conceptual framing, motivation, worked stories, analogies, transitions, checkpoint prompts (`Q:`), and frontmatter `lede`. Write warm, reader-centered prose with cohesive transitions. Mechanical checks are advisory (`--pedantic`), while Tier-1 editorial slop remains a hard error.
- **`spoken`, Mayer Personalization and Voice Principles:** Video screenplays and TTS voiceover (**presenter voice**). Contractions, conversational pronouns, em-dash (`—`) micro-pauses, and short punches are welcome. Semicolons, all slashes, raw SSML, leaked `[audio tags]`, Tier-1 slop, and formal essay transitions (`furthermore`, `moreover`, `in conclusion`) are hard errors.

## Workflow

1. **Identify the audience and task.** Determine whether the block directs action (`step`), states an exact rule (`spec`), builds understanding (`guide`), or is delivered aloud (`spoken`).
2. **Tag blocks with their register.**
   - **HTML lessons (Rhapsode):** Add `data-register="spec|step|guide|spoken"` on semantic containers (`<section>`, `<div>`, `<ol>`, `<p>`, `<aside>`). Mark interactive controls or UI chrome with `data-lint="ignore"`.
   - **Markdown docs:** Wrap strict or spoken blocks in `:::spec`, `:::step`, `:::guide`, `:::spoken`, or `:::checkpoint` (`Q:` -> `guide`, `A:` -> `spec`). Legacy fences (`:::script`, `:::worst`, `:::can-do`, `:::strict`) map to `spec`.
3. **Draft or revise in the block's register.** Keep each register in its own lane. Move exact invariants or steps into `spec` or `step` blocks so narrative scenes stay human and spoken lines sound natural aloud.
4. **Run the deterministic linter.** Here `<clear-guide-writing-dir>` is the installed `clear-guide-writing` skill directory (for example `~/.agents/skills/clear-guide-writing`).

   ```bash
   python3 <clear-guide-writing-dir>/scripts/lint_style.py lesson.html --pedantic
   python3 <clear-guide-writing-dir>/scripts/lint_style.py path/to/docs --register auto --pedantic
   python3 <clear-guide-writing-dir>/scripts/lint_style.py script-prose.md --register spoken --no-directives
   python3 <clear-guide-writing-dir>/scripts/lint_style.py lesson.html --format json
   ```

   - **Exit `0`:** Zero hard errors (`--pedantic` prints advisories without failing).
   - **Exit `1`:** Fix every hard error before finishing.
   - **Exit `2`:** Missing input files or invalid CLI arguments.
   - Run `python3 <clear-guide-writing-dir>/scripts/lint_style.py --self-test` to verify the linter in isolation.

5. **Review human craft separately.** Check ordering, main-fact-first openings, old-before-new cohesion, active characters and verbs, and factual accuracy against project sources. Read key passages aloud.

## Hard errors vs. craft guidance

| Layer | Enforced by | Scope |
|---|---|---|
| **Hard Python errors (Exit `1`)** | `<clear-guide-writing-dir>/scripts/lint_style.py` | Zero-false-positive mechanical invariants: `spec` (>25w, >6 sentences, bare vague pronouns, `;`, `—`, non-allowlisted slashes), `step` (>20w), `spoken` (`;`, all slashes, SSML/`[tag]` leaks, formal essay transitions), and Tier-1 editorial slop across all registers. |
| **Advisory notices (`--pedantic`)** | `<clear-guide-writing-dir>/scripts/lint_style.py` | High-signal heuristics for 2-second author judgment: `guide` (>25w, >6 sentences, bare pronouns, `;`, `—`, slashes, question-fragments, lede >25w), `spoken` (>30w), and Tier-2 context-dependent LLM excess words (`landscape`, `enhance`, `leverage`, `underscore`, `pivotal`, `crucial`). |
| **Craft & critic only (never regex-gated)** | Author & reviewer | Sentence-length rhythm (burstiness CV), nominalizations, clause depth, readability scores, old-before-new cohesion, Curse of Knowledge, and conceptual structure. Automating these produces false positives and reward hacking. |

## Limits

- `spec` uses STE-lite rules without the aerospace controlled dictionary. Domain technical nouns (`CPU utilization`, `loss landscape`, `leading underscore`, `high-leverage point`) are always permitted.
- Keep technical precision and honest boundaries. Short sentences never justify dropping conditions or uncertainty.
