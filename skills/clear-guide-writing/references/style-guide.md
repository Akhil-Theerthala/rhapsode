# House style: two modes for clear guides

A guide using this house style uses two writing modes. The split is deliberate: procedures need strict, unambiguous sentences, while scenes and motivations need a human guide voice.

> Follow ASD-STE100 or STE-lite rules for procedures, recovery scripts, definitions and checkpoint answers. Use ISO 24495-1:2023 (Plain language) for the broader guide voice in scenes and motivations.

This is an STE-lite adaptation. It borrows ASD-STE100 Issue 9 (January 2025) writing rules and ISO 24495-1:2023 principles. It does not claim full ASD-STE100 compliance and does not impose the controlled dictionary on narrative prose.

## Mode 1: Strict technical mode (STE-lite)

Use this for:
- procedures and ordered steps.
- recovery scripts and worst-case moves.
- definitions and schema or query explanations that must be exact.
- checkpoint answers, mutation drills and can-do lists.
- source annotations and verification notes.

Rules:
1. State the fact first. Never open with a rhetorical question or suspense hook.
2. One idea or instruction per sentence.
3. Limit descriptive sentences to 25 words. Limit procedural sentences and ordered steps to 20 words.
4. Use active voice. Name the actor, especially at the start of a sentence. Write `The PRAGMA in db.py...`, not `It...` when the referent could be unclear.
5. Write instructions in the imperative. Put a condition before the command.
6. Use one name for one thing. Do not alternate between `message`, `post` and `row` when the referent is the same.
7. Do not use semicolons, em dashes or prose slashes. Use periods, commas, `and`, or `or`.
8. Use a vertical list for three or more parallel steps or conditions.
9. Keep a paragraph to six sentences or fewer when the text is reference-like.
10. State each fact once. Do not repeat it in a later paragraph or summary.

## Mode 2: Guide voice (plain-language narrative)

Use this for:
- chapter openings and scenes in the viva room.
- motivation and the "why this matters" passages.
- transitions, worked stories and "Enough for now" reflections.
- the front page, hero copy and part blurbs.

Rules:
1. Put the reader first (ISO 24495-1: relevant, findable, understandable, usable).
2. Lead with the main point, then give context.
3. Keep descriptive sentences to 25 words. Break long chains into separate sentences.
4. One idea per sentence. Vary sentence length for rhythm.
5. Name the actor when a sentence opens with `This`, `That`, `It`, `These` or `They`. Do this when the referent is not obvious from the previous sentence.
6. A rhetorical question is allowed only when the next sentence answers it directly and completely. Never use a question as a detour before the point.
7. Active voice by default. Warm second person (`you`) and contractions are welcome.
8. No semicolons, em dashes or prose slashes. Use periods or commas.
9. Headings tell the reader what the section will do.
10. Paragraphs longer than six sentences are allowed when a scene needs room. Split them when a tired reader would lose the thread.
11. Each paragraph adds a new idea. Do not restate the previous paragraph in new words.

## How the linter maps modes

`lint_style.py` reads Markdown source and assigns each line a mode:

- `strict`: lines inside `:::script`, `:::worst` and `:::can-do` blocks, plus the `A:` answer part of `:::checkpoint` blocks.
- `step`: ordered list items (`1.`, `2.`, ...) anywhere, including inside strict blocks.
- `guide`: ordinary prose, `Q:` checkpoint prompts and frontmatter `lede`.
- Code blocks, tables, headings and frontmatter fields other than `lede` are skipped.

Hard errors (strict and step blocks, exit code 1):
- sentence over 25 words in strict mode.
- sentence over 20 words in an ordered step.
- semicolon, em dash, spaced en dash or prose slash.
- filler vocabulary such as `leverage`, `utilize`, `delve` or `in order to`.
- strict-mode sentence starting with a vague `This`, `That`, `It`, `These`, `Those` or `They`.

Advisory notices (`--pedantic`, needing human judgement):
- guide-voice sentence over 25 words or a guide-voice sentence starting with a vague pronoun.
- guide-voice punctuation or filler-word hit.
- frontmatter `lede` sentence over 25 words.
- guide paragraph over six sentences.
- a question followed by a short fragment answer.

The linter treats narrative guide voice as advisory because scenes often need a
sentence-initial pronoun or a longer rhythm. Strict procedures, scripts and
checkpoint answers remain hard failures.

The linter catches mechanics. It cannot judge whether the explanation is ordered well or whether the facts match the code. Read the result aloud and check the first sentence of every paragraph: does it carry the main fact?

## Before and after

Before (roundabout, 89 words):

> You have it at the top of `schema.sql`, so it must be active, right? Only in the terminal session where you ran `sqlite3 board.db < schema.sql`. SQLite disables foreign-key enforcement by default on every new connection and does not store that setting inside the database file. When Flask opens a connection through `db.connect()`, that PRAGMA runs again on every request. Remove it from `db.py`, and all those foreign keys in `schema.sql` become decorative.

After (fact first, 68 words, all sentences under 25 words):

> That line is not saved inside `board.db`. It switches foreign-key enforcement on only for the connection that executes it. The setup command `sqlite3 board.db < schema.sql` opens one connection, turns enforcement on, creates the tables, and exits. Every later connection starts with enforcement off again, so each call to `db.connect()` must run `PRAGMA foreign_keys = ON` itself.

## Quick checklist

- What mode is this paragraph: strict or guide?
- Is the main fact in the first sentence?
- Does every sentence carry one idea and stay under the word limit?
- Does every paragraph add something not already said?
- Does every `this`, `that` or `it` have an obvious noun?
- Any rhetorical question left unanswered or answered by a fragment?
- Any semicolon, em dash or slash in prose?
- Does the result still sound like a person guiding a reader?

## Standards

- ASD-STE100 Simplified Technical English, Issue 9 (January 2025): <https://www.asd-ste100.org/>. Rules borrowed: 20-word procedural limit, 25-word descriptive limit, active voice, one word one meaning, consistent technical nouns, no semicolons, short paragraphs.
- ISO 24495-1:2023 Plain language, Part 1: <https://www.iso.org/standard/78907.html>. Principles: relevant, findable, understandable, usable. Put the main message first and evaluate with readers.
