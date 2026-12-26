# Sources, scope, and learner settings

Read this reference in Episteme Stage 1 and whenever a source, scope, or learner setting changes.

## Source review

1. Read every supplied source before planning. Record its kind: `file`, `url`, `citation`, or `inline`.
2. Compute a lowercase SHA-256 digest for each local file and store it in `spine.sources[].sha256`. Keep the workspace-relative path. Remote and citation sources use `uri`, `locator`, and `sha256: null`.
3. Inventory each source for taught claims, assumed background, omissions, contradictions, and unresolved questions.
4. Mark each concept with `sourceStatus`: `explicit`, `assumed`, `added`, or `boundary_only`.
5. Fill blocking gaps from reliable primary sources only. Add the gap-fill source to `sources` and keep the research ceiling from the active review tier.
6. State source gaps and contradictions in the concept `boundary` or claim `hedgeNote`. Never hide a contradiction.

Do not teach from memory when a source is available. When the supplied material is wrong, record the correction and its source.

## Scope and deferrals

Cover every essential concept in the supplied scope at every depth. Apply zero silent Pareto cuts.

Defer a concept only when the user explicitly requests a time-boxed subset or exam triage, or approves a deferral. In that case:

- Set `status: "deferred"` and a non-empty `deferReason` in `spine.json`.
- Do not let a core or prerequisite concept depend on a deferred concept.
- Do not test a deferred concept in a lesson or video.
- List the deferred concept visibly in the lesson boundary and the video coverage record.
- For a video, record a deferred insight with `status: "deferred"`, a reason, and `userApproved: true` linked to the concept ID.

A core concept cannot be dropped by a downstream skill. Rhapsode and Mimesis must teach it, or carry the user-approved deferral.

## Learner intake (ask once)

Before authoring a new spine or a major audience rewrite, check the request and prior turn for:

1. **Expected outcome and intended use:** what the learner should explain or do, and how they will use the result.
2. **Current status and concrete background:** what the learner already knows or can do, what feels fuzzy, and one concrete topic example.

If either input is missing, STOP and ask only the missing items in one short turn. Use up to 4 crisp questions (include missing source files if needed), then wait for the reply before drafting. For other learners, ask about those learners. Never infer prior knowledge from topic difficulty alone. For example: "What should the learner explain or do afterward, and how will they use it?" and "What can they already do here, and what still feels fuzzy?"

Skip the questions when both inputs are already answered, when reusing a matching verified spine, or on a narrow factual or model fix. If the user asks to skip questions or interaction is unavailable, proceed with explicit provisional assumptions in `review.json` notes so they are easy to correct.

Record answers in existing fields only. Map the stated baseline to `entry_profile` and intended use to `depth`. Record the concrete baseline, remaining gap, and intake notes in `entryState` and `review.json` notes. Keep expected outcome, intended use, and provisional assumptions in `review.json` notes. Add no new keys to `spine.json`.

## Learner settings

Three controls are independent:

| Control | Values | Meaning | Default when the user leaves it open |
|---|---|---|---|
| `entry_profile` | `novice`, `practitioner`, `advanced` | Starting knowledge and needed scaffolding | Use learner intake and the stated baseline. Record a provisional choice in `review.json` notes only when intake is skipped |
| `depth` | `low`, `medium`, `high` | Target cognitive rigor and learner action | Set from the expected outcome and intended use. Choose the smallest level that supports the stated use |
| `review_effort` | `low`, `medium`, `high`, `ultra` | Parable review seats, budget, and pass gate | `medium` |

A stricter review effort never makes the learner a novice and never raises content depth. A request for a harder lesson raises `depth`, not `review_effort`.

### Legacy aliases and migration

- `course_baseline` means `practitioner`.
- `researcher` means `advanced`.
- Older version 1 spines can omit `entry_profile` and `revision`. Migration preserves concept IDs, sets missing learner settings, and assigns revision 1 when absent. For legacy models, it also records the export path, revision, and updated digest.

## Target rigor by `depth`

| Decision | `low` (DOK 1–2) | `medium` (DOK 2–3) | `high` (DOK 3–4) |
|---|---|---|---|
| **Learner action** | Explain each concept and apply it to straightforward cases | Trace mechanisms, distinguish confusable cases, and apply methods to fresh problems | Derive results, implement procedures, evaluate trade-offs, or diagnose non-routine failures |
| **Math and algorithms** | Show behavior with 2–3 numbers or a concrete visual; omit derivations | Concrete trace plus backward-faded step completion before general statements | Formal notation, assumptions, traces, faded derivations, and failure limits |
| **Practice and interleaving** | Targeted constructive checks; Two-Tier for `REFUTATION_POE` | Fresh-case checks, diagnostic checklist, and an interleaved set | Verification checklist, spaced retrieval, and fault-diagnosis checks |
| **Constructive widgets** | One widget with a Constructive Wrapper | Two focused widgets or one linked workbench | Two or three widgets including a boundary or fault case |
| **Minimum figures** | 2 | 2 | 3 |
| **Minimum MCQ / Two-Tier checks** | 2 | 2 | 3 |
| **Minimum written recalls / faded tasks** | 1 | 1 | 2 |

Treat counts as minimum coverage rather than quotas for filler.

## Calibrate scaffolding to `entry_profile`

| `entry_profile` | Assumed baseline | Prerequisite ramp | Grounding and pacing |
|---|---|---|---|
| **`novice`** | Literacy plus basic arithmetic; no assumed subject jargon | Connected prerequisite ramp for blocking ideas; a concrete anchor before every formalism; label every simplification | Full `WORKED_TO_FADED` progression; guided `REFUTATION_POE` or `DIRECT_GROUNDING`; postpone open-ended failure until basic schemas exist |
| **`practitioner`** | Familiar with adjacent vocabulary and notation; missing the target mechanism or edge cases | Inline 1–2 sentence refreshers only for blocking gaps | Favor `CONTRASTING_CASES`, genuine `REFUTATION_POE`, and compact faded traces |
| **`advanced`** | Domain-fluent; wants formal precision, derivations, and failure diagnosis | Omit elementary notation and arithmetic ramps; state assumptions concisely | Open with formal invariants, `CONTRASTING_CASES` or bounded failure, and DOK 3–4 diagnosis; skip routine worked traces to avoid expertise reversal |

A `novice` learner can target `low` or `high` depth. An `advanced` learner can request `high` depth without elementary ramps.

## Connect prerequisites cleanly

Record every missing prerequisite in `spine.json` with a `requires` edge to the concept it unlocks. Explain a brief prerequisite inline, or group related prerequisites into a tight ramp when `entry_profile` is `novice`. Return to the main concept as soon as the prerequisite does its job. Delete any prerequisite that no taught concept depends on; `validate_spine.py` flags unused prerequisites. Keep textbook chapter numbers and source filenames in spine metadata rather than learner-facing prose.

## Stage 1 record

Write `review.json` with the trigger, learner settings, intake answers or provisional assumptions, source hashes checked, scope decisions, and any open checks. Keep open checks visible until they close.
