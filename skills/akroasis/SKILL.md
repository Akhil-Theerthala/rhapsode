---
name: akroasis
description: >-
  Write or edit spoken narration for a lesson script, Mimesis episode, or Epos
  series. Use for presenter voice, screen-off listening checks, pronunciation,
  breath, pauses, rhythm, and caption-safe lines.
---

# Akroasis

Akroasis owns presenter voice, listener adaptation, `Delivery` cues, and spoken-line review. Mimesis owns screenplay format, production, TTS, captions, and video verification. Epos owns scope and continuity. Episteme owns facts and terms. Load no other authoring guide.

## Frame the brief

Controls: **learner goal**, **entry_profile** (`novice`, `practitioner`, `advanced` plus one concrete known or fuzzy thing), **depth** (`low`, `medium`, `high`), and the **gap** to close.

**STOP and ask before drafting.** Find the goal, listener background, and depth in the prompt, prior turn, spine, Mimesis brief, or Epos manifest. For a new script or major audience rewrite, if any is missing, ask in one short turn and wait for the reply:

1. What should the listener be able to explain or do after listening or watching?
2. What is their background: beginner, practitioner, or advanced? Name one related thing they know or find fuzzy. For other viewers, describe them.
3. Which depth: overview and apply, trace mechanisms, derive and diagnose?

Ask only what is missing (at most 3 questions). Reuse answers once. Never double-ask. Never infer prior knowledge from topic difficulty alone.

**Skip** if: (a) those sources already answer the questions, (b) narrow line or TTS polish keeps the audience unchanged, or (c) the user asks to skip or draft now, or interaction is unavailable. In (c), state two explicit provisional assumption lines, easy to correct, and proceed.

Pass only the active passage, controls, terms (glossary preferred and spoken forms, `symbols[].spokenForm`, notation limits), and factual constraints. For Epos, add prerequisite recap, `recallConceptIds`, pronunciation continuity. Exclude full sources, spine, exports, rationale, rejected alternatives, and critique history.

## Choose the branch

- **Plain speech or voice-over:** read [Listening pass](references/listening-pass.md).
- **Mimesis episode** (`script.md` or `plan.json` spoken beats): read [Episodes and series](references/episodes-and-series.md) and keep its interface.
- **Epos series:** read [Episodes and series](references/episodes-and-series.md) and check shared conventions, recall, and continuity.
- **Concrete model needed:** read [Worked examples](references/worked-examples.md) on demand.

## Edit or author

1. Name the branch, controls, listener gap, and passage.
2. Apply reference checks. Preserve facts, numbers, qualifications, and scope.
3. Teach to the listener's goal and gap. Do not recite facts or summaries. Anchor new ideas in what they know, trace why the mechanism works, and name where the analogy or rule breaks. Build a short fresh-case prediction or explanation pause before the payoff. Never claim comprehension without a listener check.
4. Run the owning tool. If absent, use manual checks.
   - Mimesis: `python3 "<mimesis-dir>/scripts/check_plan.py" --script-prose script.md --extract-prose script-prose.md`
   - Plain speech: `python3 "<lexis-dir>/scripts/lint_style.py" spoken.md --register spoken --no-directives`
5. Fix hard errors. Judge advisories by ear. Linters cannot judge rhythm, meaning, or delivery.
6. Read aloud without the screen. Confirm terms, numbers, and takeaways survive a fresh retell.

**Done when:** hard errors are zero, a screen-off listener recovers subject and takeaways, and changed numbers and qualifications match the source.

## Hand off

Return edited lines, preservation note, and open listening notes. Send facts to Episteme, script and plan edits to Mimesis, convention changes to Epos. Leave format, synthesis, captions, renders, manifests to owners.
