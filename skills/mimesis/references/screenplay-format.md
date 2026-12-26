# Screenplay format and Akroasis handoff

Read this reference in Stage 2. Mimesis owns the screenplay format, provenance, visual and text columns, and checks. `akroasis` owns presenter voice, listener adaptation, and editorial review of spoken lines.

## Handoff to Akroasis

Request narration and listener adaptation from `akroasis` with one packet per active passage. Pass only what the passage needs:

- The active passage, scene, or learner-facing screenplay rows.
- Learner goal, `entry_profile`, and `depth`.
- Relevant terms: glossary `preferred` and `spoken` forms, `symbols[].spokenForm`, and notation limits.
- Factual constraints: the spine claim values, numbers, and limits that apply to the passage.
- For an Epos episode, the episode recap from prerequisite episodes and `recallConceptIds`, plus pronunciation continuity from the series manifest and shared spine.

Keep full sources, the whole `spine.json`, `exports.json`, author rationale, rejected alternatives, and critique history out of the packet. Ask `akroasis` for spoken-line editorial review when wording or listener fit needs a second pass.

Record returned lines in `script.md`. Mimesis keeps visual action and on-screen text aligned to the clean frame and tags every factual line with provenance (`claim:<id>`, `ledger:<id>`, or `source:<id>`) or kind (`narrative`, `analogy`, or `boundary`).

## Screenplay format (`script.md`)

Write `script.md` as scene sections (`## <scene-id>: <title>`) with a six-column table matching `check_plan.py --write-script`. Each row is one **spoken beat** (1–3 connected sentences); use `cues[]` in `plan.json` for multiple visual beats inside one fluid line. Copy the structure from [script.example.md](../assets/script.example.md).

| Column | Content |
|---|---|
| `Line` | Stable line ID such as `S01-L01`. |
| `Spoken line` | Exact display and caption text (`text`); escape literal pipes as `\|`. |
| `Delivery` | Free-form guided vocal cue from `akroasis` on every line. |
| `Visual action` | What the clean-frame visual does on this beat. |
| `On-screen text` | Anchor label of 6 words or fewer, or `-` for empty (`""` in `plan.json`). |
| `Tags` | Provenance (`claim:<id>`, `ledger:<id>`, `source:<id>`) or kind (`narrative`, `analogy`, `boundary`). |

- Put `[audio tags]` and expanded math or code pronunciations in `ttsText` only. Never put them in display `text`.
- `Delivery` is never blank across a run: `check_plan.py` warns when more than 50% of narrated lines are blank or six consecutive lines repeat identically.

## Spoken checks and technical forms

Run the mechanical `spoken` check through `check_plan.py`. It delegates to `lexis/scripts/lint_style.py` when installed, keeps the legacy `clear-guide-writing` fallback, and uses built-in spoken checks otherwise. Never load the Lexis or `clear-guide-writing` authoring guide to write or lint narration.

For linked screenplays, pass the optional `--spine` check. Omit it on waived Tier C runs:

```bash
python3 "<mimesis-dir>/scripts/check_plan.py" --script-prose script.md \
  --spine ../spine/spine.json --extract-prose script-prose.md
```

For an Epos episode, use `--spine ../../<series-slug>/spine/spine.json`. The `--spine` flag adds glossary and spoken-form review. The mechanical spoken check runs on every invocation.

- **Hard errors:** semicolons, slash tokens (`foo/bar` or `foo / bar`, with URLs and inline LaTeX masked), raw SSML, display `[audio tags]`, Tier-1 editorial slop, and formal essay transitions (`furthermore`, `moreover`, `additionally`, `in conclusion`, `to summarize`).
- **Warnings and advisories:** sentences over 30 words, monotone `Delivery` runs, dead-air ratio, and contextual term or style advisories. Review them and fix real problems.
- **Technical forms:** follow `akroasis` for spoken treatment of definitions, equations, derivations, numbers and units, code, diagrams, and edge cases. Hold timing and visual reveals for equations belong to Stage 3 cues.

## Retell and Stage 2 gate

Ask a fresh context to retell the through-line and key takeaways from the `Spoken line` column alone, and log the retell in `record.md`.

**Stage 2 is ready when:** `--script-prose` passes with zero errors, every factual line carries valid provenance, every promise and notation item is tagged, `Delivery` varies across lines, reading aloud has clear vocal contrast, and a fresh reader recovers the hook, through-line, and core takeaways from the `Spoken line` column alone.
