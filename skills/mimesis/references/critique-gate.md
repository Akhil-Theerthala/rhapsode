# Critique gate (Stage 3.5)

Read this reference in Stage 3.5 before Stage 4 locks voice or builds video. This reference covers the pre-TTS review only. Read [Final render audit](final-render-audit.md) only in Stage 6 for `final` renders. A failed gate blocks the next stage and delivery.

Mimesis aligns with Parable's **Core-7 (`C1–C7`) + Video-Plan Pack (`V1–V3`)** rubric, severities (`HARD_FAULT | MUST_FIX | POLISH`), and defect vocabulary (`FACT`, `SCOPE`, `ORDER`, `GROUND`, `LOAD`, `PRACTICE`, `VISUAL`, `ACCESS`, `PACING`, `AUDIO_SPEC`).

Review the planning package while edits cost seconds instead of credits or render time.

## Blind-review packet

Send each reviewer only:

- Supplied sources, or the verified `spine.json` and `exports.json`.
- Agreed scope and deferrals, learner profile, depth, and review effort.
- Current `script.md`, `plan.json`, and `timeline.json`.
- Deterministic check results.

Do **not** send author reasoning, `record.md` critique history, rejected alternatives, earlier drafts, previous scores, or prior review reports. The narrative record stays coordinator-only.

## Reviewers

- **Technical reviewer (all efforts):** Fresh-context blind review, or Parable Core-7 + `V1–V3` council when Parable is invoked. Evaluate sources, script, plan, timeline, and check results.
- **Comprehension check (`entry_profile == "novice"`, every effort):** Dispatch one separate fresh-context reviewer with only the learner-facing screenplay (`Spoken line`, `Visual action`, `On-screen text`) and the one-line goal. Brief it to use general literacy and everyday arithmetic only. Every unexplained term, unintroduced symbol, skipped prerequisite, or analogy without a breaking point is a `MUST_FIX`. If Parable runs the review and its novice-reader seat receives these columns, that report satisfies this check; attach it to `record.md`. If no fresh context is available, log the limit and mark delivery `PROVISIONAL`.

Ask for evidence-first findings only: `[ID] [HARD_FAULT|MUST_FIX|POLISH] [CODE]`, dimension (`C1–C7`, `V1–V3`, or Series check), one target ID, concrete evidence, learner consequence, and one proposed fix. Separate mandatory accuracy and accessibility checks from creative pacing or composition defaults. A reviewer must explain how a departure from a default affects learning before calling it a defect.

## Stage 3.5 checklist (Core-7 + `V1–V3`)

| Area | Defect codes | Pass standard | Blocking triggers |
|---|---|---|---|
| **Verified spine and rigor (`C1–C4`, `C6`)** | `FACT`, `SCOPE`, `GROUND` | Every core concept coverage or user-approved deferral is linked to spine concept IDs; examples, numbers, notation, and limits match sources and spine; analogies stay truthful with boundaries | Wrong claim or calculation, omitted core concept, notation drift, unlabeled misleading simplification |
| **Story, hook, delivery (`C5`, `C7`, `V1`)** | `ORDER`, `LOAD`, `PACING`, `PRACTICE` | Clear opening reason, varied presenter delivery, natural voice, direct ending; pacing defaults serve the learner | Syllabus opening with no hook, monotone delivery that harms comprehension, broken promise, lingering summary ending |
| **Clean frame and motion (`V2`)** | `VISUAL`, `LOAD` | `chrome: "none"`, purposeful visual changes, no HUD or text wall, accessible type floor, readable composition | HUD chrome, text wall duplicating speech, inaccessible type, clipped or overlapping labels, broken transition |
| **Telemetry and sound (`V3`)** | `ACCESS`, `AUDIO_SPEC` | `check_plan.py --stage plan` passes; narrated plans specify room tone and restrained SFX; silent plans mark audio checks `N/A` | `check_plan.py` failure, SFX clutter, missing room tone when narrated |

## Round ownership and triage

1. Resolve every `HARD_FAULT` and `MUST_FIX` finding, or reject it with written source or deterministic evidence in `record.md`.
2. Edit narrative, coverage, and analogies in Stage 1. Send wording, delivery, and listener-adaptation fixes to `akroasis` through Stage 2. Fix scenes, cues, and continuity in Stage 3.
3. Rerun `python3 "<mimesis-dir>/scripts/check_plan.py" plan.json --stage plan --write-timeline timeline.json`.
4. When Parable runs the review, Parable's budget controls review rounds and Parable's single acceptance rule decides the result. Mimesis checks still run before narration.
5. For standalone reviews, repeat only if the first round changed claims, examples, chapters, or many lines. Stop after two rounds and escalate open disagreements to the user.
6. For factual or model corrections, send a request to Episteme. Do not edit the spine in Mimesis.

**Critique gate is ready when:** zero open `HARD_FAULT` or `MUST_FIX` remain, the comprehension check passes when `entry_profile == "novice"`, and `check_plan.py --stage plan` passes cleanly.
