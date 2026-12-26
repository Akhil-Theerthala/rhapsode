---
name: lexis
description: >-
  Write, edit, or lint technical prose, Markdown, and HTML. Ask learner goals
  and background.
---

# Lexis

Narration or TTS: use Akroasis, off the written path. `spoken` stays for lint compatibility.

## Brief

### Step 0: Learner intake (before drafting)

STOP and ask in one short turn (wait for the reply) before new teaching content or a major audience rewrite. Ask if the prompt, prior turns, spine, or brief lacks either:
- **Expectations and use:** what the reader wants to explain, solve, build, or decide from the files, and how they will use them.
- **Current status, background:** beginner, practitioner, or advanced. Add one concrete topic-specific thing they already know or can do (or the target audience if writing for others). What is fuzzy, or how deep if unclear?

Ask only missing items (at most 3 questions). Never infer experience from topic difficulty alone.

Skip if: (a) the prompt, spine, or handoff answers both (reuse once, no double-ask). (b) mechanical lint, verification, or a narrow edit keeps the audience unchanged. (c) the user declines, wants output now, or cannot interact. In (c), state two lines of explicit provisional assumptions, easy to correct, then proceed.

Read `entry_profile`, `depth`, `glossary`, symbols, claims, boundaries from a verified spine. Episteme owns facts, models, and learner settings. Without a spine, use supplied sources. Apply intake above. Adapt support to profile and depth (Editorial guide). `review_effort` sets neither.

Forms: tutorial (action), how-to (task), reference (machinery), explanation (why). `guide` is a register.

## Draft

- `guide`: motivation, transitions, explanation, `Q:` prompts. Point first, clear referents, old to new. Aim 25 words, 6 sentences.
- `spec`: definitions, invariants, conditions, warnings, API rules, `A:` answers. Explicit actors, active voice, one term. At most 25 words, 6 sentences.
- `step`: ordered procedures. Imperatives, conditions first, at most 20 words.

**Deep understanding.** Tailor to the goal and gap, beyond definitions. Anchor to prior knowledge and show why the mechanism works with a concrete trace or contrasting case. State where the rule or analogy breaks. For instruction, add a fresh-case check (predict, explain why, or diagnose) and post-attempt feedback. Never claim comprehension without a learner response.

Preserve numbers, names, conditions, quantifiers, negation, uncertainty, and causes. Keep assumptions, limits, and claim status visible. Never turn a gap into a claim.

Recover `This`, `It`, and omitted referents. Repeat nouns when ambiguous.

HTML: semantic headings, descriptive links, table headers, alt text, `data-register` (`guide`, `spec`, `step`) on prose.

## Lint and review

`<lexis-dir>` is the installed skill directory:

```bash
python3 <lexis-dir>/scripts/lint_style.py lesson.html --pedantic --summary
python3 <lexis-dir>/scripts/lint_style.py docs/ --register auto --pedantic --suggest
python3 <lexis-dir>/scripts/lint_style.py --changed --spine spine.json
python3 <lexis-dir>/scripts/lint_style.py --explain tier1-slop
python3 <lexis-dir>/scripts/lint_style.py script.md --register spoken --no-directives
```

Exit `0`: clean (`--pedantic` adds advisories). `1`: hard errors. `2`: bad input. Fix hard errors. Review advisories in context.

Lint checks mechanics, not truth, source fit, order, coherence, comprehension, or example fit. Verify against sources and the task. `--spine` is context, not proof.

**Ready when:** blocks fit task and register, meaning and uncertainty match sources, no hard errors.

## References

Read by branch:

- [Editorial guide](references/style-guide.md): forms, profile, depth, intake, cohesion.
- [Worked examples](references/worked-examples.md): softmax register and profile models on demand.
- [HTML writing](references/html.md): semantics, links, tables, images, accessibility.
- [Lint reference](references/linting.md): CLI, glossary, JSON, directives.
