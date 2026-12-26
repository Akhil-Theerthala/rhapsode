# Episodes and series: Mimesis and Epos narration

Read this reference for a Mimesis episode screenplay or an Epos series. Mimesis owns the screenplay format, production, TTS, captions, and video verification. Epos owns series scope, episode order, concept assignment, shared conventions, and the manifest. Edit the spoken words and delivery notes within those contracts.

## Mimesis episode interface

Current interface: Mimesis plan version 3, six-column `script.md`, and `check_plan.py --script-prose`.

### Files and screenplay format

- `.lesson/<slug>/video/` holds `script.md`, `plan.json`, and `record.md`.
- `script.md` uses scene sections such as `## S01: Title` and this six-column table:

```markdown
| Line | Spoken line | Delivery | Visual action | On-screen text | Tags |
|---|---|---|---|---|---|
```

- One table row is one spoken beat of 1 to 3 connected sentences. Use `cues[]` in `plan.json` for several visual beats inside one fluid line.
- `Spoken line` is exact display and caption text (`text`). Escape a literal pipe as `\|`.
- Put audio tags and expanded readings in `ttsText` only. Keep display `text` clean.
- Leave On-screen text empty (`-` in the table, `""` in `plan.json`) when animation carries the beat. Reserve anchor labels of six words or fewer.
- Supply a free-form `Delivery` cue on every line. Mimesis owns the other columns, tags, and clean-frame labels.
- Tag factual lines with `claim:<id>`, `ledger:<id>`, or `source:<id>`. Tag non-claim lines with `narrative`, `analogy`, or `boundary`. Keep tags unchanged on wording edits. Send factual changes to Episteme.
- In `plan.json`, every line needs `text`, `kind`, `evidence`, `visual`, `leadInMs`, and `holdAfterMs`. Optional `ttsText` overrides what the engine speaks.
- When `ttsText` differs from `text` and both contain digits, every digit in `ttsText` must appear in `text`.
- Cue words in `cue` and `cues[].word` must occur as whole words in `ttsText`.
- For an Epos episode, `plan.json.spinePath` is `../../<series-slug>/spine/spine.json` and `seriesPath` is `../../<series-slug>/series.json`. Required coverage is `primaryConceptIds`. Earlier concepts support recall only.

### Validate spoken prose

Run the Mimesis check from the episode folder. The check extracts the Spoken column and lints it before `plan.json` exists:

```bash
python3 "<mimesis-dir>/scripts/check_plan.py" --script-prose script.md \
  --spine ../spine/spine.json --extract-prose script-prose.md
```

- `--spine` adds glossary and spoken-form review. The mechanical spoken check runs on every invocation. Omit `--spine` on a waived Tier C run.
- For an Epos episode, use `--spine ../../<series-slug>/spine/spine.json`.
- `check_plan.py` delegates to the shared spoken linter from trusted skill roots and falls back to built-in spoken checks when that linter is absent. Use `--lint-style PATH` to name a linter explicitly.

For plain speech, or one passage outside a screenplay, run the shared linter when it is installed:

```bash
python3 "<lexis-dir>/scripts/lint_style.py" spoken.md --register spoken --no-directives
```

- `--no-directives` ignores `:::` fences, frontmatter, and HTML register attributes.
- Add `--pedantic` to list advisory notices. Exit code 1 means hard errors remain.
- Hard errors cover raw SSML, display audio tags, semicolons, slash tokens, Tier-1 slop, and formal written transitions such as "furthermore" and "in conclusion".
- Advisories cover sentences over 30 words and context-sensitive style words.
- The linter does not judge breath, coherence, emphasis, pronunciation, pauses, or visual sync. Judge those by ear.

### Stage 2 readiness

Mimesis Stage 2 is ready when these conditions hold. `--script-prose` passes with zero errors, and every factual value is evidence-tagged. `Delivery` varies across lines, and reading aloud has clear vocal contrast. A fresh reader recovers the hook, through-line, and core takeaways from the `Spoken line` column alone, and that retell is logged in `record.md`. Akroasis supplies the editorial work for delivery variety, vocal contrast, and the retell.

### Delivery palette and timing

`delivery` is a free-form string coached by Akroasis on every line. Start from these seven guided beats and add modifiers when they help.

| Canonical beat | Use for | Typical timing |
|---|---|---|
| `hook/curious` | Brisk opening question or paradox | 80–150 ms lead-in |
| `build/energetic` | Rising explanation or build | Tight gaps of 80–200 ms |
| `lean-in/quiet` | Low-volume reveal or pivot | Pause before the reveal |
| `twist/crisp` | A 2 to 5 word turn | 200–350 ms settle |
| `explain/warm` | Coach-like explanation | Fluid multi-cue beat |
| `payoff/grounded` | Land the point and reset energy | 300–600 ms absorb, 1.2 s at the end |
| `check/inviting` | Shared prediction prompt | 1200–3500 ms thinking hold |

- Append modifiers for specific words when useful, for example "lean-in/quiet, slow on the middle index".
- `check_plan.py` warns when more than half of narrated lines have blank delivery or six or more consecutive lines repeat one delivery.
- Keep `leadInMs` and `holdAfterMs` at 80–250 ms between connected beats. Use 1200–3500 ms holds for reveals and predictions.
- A line with `role: "check"` needs `holdAfterMs` of at least 1200 ms.
- Check the transition overlap rule in Mimesis when you change holds. Do not raise dead air to fix weak wording.

### Captions and wording edits

- Mimesis derives `captions.json` and `captions.srt` at lock from display text. Captions match display text verbatim.
- Narrated default is `sidecar` captions. Silent default is `burned` captions that carry all sound.
- Caption lines hold at most 42 characters, with two lines per cue. Caption reading rate warns above 195 WPM and errors above 240 WPM. Locked sidecar captions that match real voice pace warn instead.
- Wording edit: update display `text` and `ttsText` together, rerun `--script-prose`, then hand the files to Mimesis. A wording change invalidates affected narration lines and captions.
- Timing or hold edit: change timing only, keep audio untouched, and hand it to Mimesis.
- Voice, model, or language change: hand it to Mimesis Stage 4.
- Do not run synthesis, caption writes, or renders from Akroasis.

## Epos series continuity

### Series manifest and shared conventions

`.lesson/<series-slug>/series.json` holds `finalLearningGoal`, `entry_profile`, `depth`, `reviewEffort`, and `sharedConventions`. Epos validates the manifest with `check_series.py`.

`sharedConventions` holds these nonempty fields and `appliesTo: "series"`:

| Key | Narration content Akroasis supplies |
|---|---|
| `notation` | Variable names and spoken symbol forms |
| `recurringExamples` | Anchor examples, names, and numbers that stay fixed |
| `visual` | Palette roles and metaphor tokens that recall examples |
| `pronunciation` | Fixed spoken treatment for terms and names |
| `narrator` | `voiceId`, `voiceName`, and delivery `notes` |
| `appliesTo` | Always `"series"` |

- Write these values for Epos to record in the manifest. Do not edit the manifest from Akroasis.
- Record an episode-only departure in that episode's `record.md` with its reason. Confirm that the departure does not confuse continuity.

### Episode boundary and assistance fade

Each episode has `centralQuestion`, `learningOutcome`, `workedExample`, `primaryConceptIds`, `prerequisiteEpisodeSlugs`, and `recallConceptIds`.

- Each core concept is taught first in one primary episode. Later episodes use a short recall prompt and a fresh application, never a full retelling.
- A later episode may assume only the entry profile baseline, concepts from prerequisite episodes, and listed recall concepts. Flag any untaught concept to Epos.
- Teach a concept once with full scaffolding in its primary episode. Reduce assistance in later episodes through brief recall, fewer prompts, and fresh cases.
- Adapt scaffolding to prior knowledge and depth, not to learning style.

### Continuity checklist across episodes

Compare scripts from the first and latest episodes. Pass when they sound like one presenter following one set of conventions and one scope.

| Check | Pass when |
|---|---|
| Narrator | Same voice, tone range, direct-address level, and opening and closing habits |
| Pronunciation | One spoken treatment per term, symbol, acronym, and name |
| Notation | Same variable names, spoken symbol forms, and units |
| Terms | Same glossary preferred term in display text and same spoken form in speech |
| Anchors | Same names, numbers, and outcomes for recurring examples |
| Recall | Recall lines quote the established term and add a new case |
| Promises | Forward bridges point to the episode that pays them off |
| Titles | Episode titles and chapter labels follow one pattern |

### Series change impact

Hand these changes to Epos so it can schedule revisits.

| Change | Episodes to revisit |
|---|---|
| Shared narrator or pronunciation choice | All narrated episodes not yet final, or final episodes needing a new voice |
| Notation or glossary spoken form | Episodes that speak the term or symbol, plus later recall episodes |
| Anchor example or recurring metaphor | Episodes that show or reference it |
| Recall line or forward promise | The opening episode and the paying episode |
| Episode scope or concept assignment | That episode and later episodes that recall it |

After a shared spine or convention change, Epos marks affected episodes `stale` until reverified. Keep narration edits inside the episode scope Epos assigned.
