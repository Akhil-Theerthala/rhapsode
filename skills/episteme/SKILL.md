---
name: episteme
description: >-
  Verify sources, concepts, prerequisites, claims, and executable models into
  one canonical Knowledge Spine with exports, learner settings, and revision
  history. Use before Rhapsode, Mimesis, Epos, or Parable review.
---

# Episteme

Episteme prepares and protects the **verified spine** for every Paideia deliverable. It owns source review, learner settings, prerequisite order, concept coverage, symbols, claims, optional glossary terms, the reference model, `exports.json`, revisions, and spine validation. Rhapsode, Lexis, Mimesis, Akroasis, and Epos read this spine. Parable requests changes through Episteme.

In commands below, `<episteme-dir>` is this skill's installed directory, for example `~/.agents/skills/episteme`. Keep all spine artifacts inside `.lesson/<slug>/spine/`:

- `spine.json` — canonical Knowledge Spine, matching [spine.example.json](assets/spine.example.json).
- `exports.json` — generated values, bound claims, and `test_vectors`, matching [exports.example.json](assets/exports.example.json).
- `model.*` — executable reference model or truth table when applicable.
- `review.json` — checks passed, checks open, and the reason for the current revision, matching [review.example.json](assets/review.example.json).

If a valid `spine.json` already exists, reuse it after validation. Do not re-author it unless the request or a review changes its meaning.

## Learner intake (ask once)

Before authoring a new spine or a major audience rewrite, check the request and prior turn for two inputs:

1. **Expected outcome and intended use:** what the learner should explain or do, and how they will use the result.
2. **Current status and concrete background:** what the learner already knows or can do, what feels fuzzy, and one concrete topic example.

If either input is missing, STOP and ask only the missing items in one short turn. Use up to 4 crisp questions (include missing source files if needed), then wait for the answer before authoring. For learners other than the user, ask about those learners. Never infer prior knowledge from topic difficulty alone.

Skip asking when both inputs are already answered, when reusing a matching verified spine, or on a narrow factual or model fix. If the user asks to skip questions or interaction is unavailable, proceed with explicit provisional assumptions in `review.json` `notes`. Make them easy to correct.

Record answers in existing fields only. Set `entry_profile` from the stated baseline and `depth` from the intended outcome. Store the concrete baseline, remaining gap, and intake notes in `entryState` and `review.json` `notes`. Add no new keys to `spine.json`. Pass expected outcome, intended use, known baseline, remaining gap, and `depth` downstream so later skills reuse them without asking again.

## 1. Review sources, scope, and learner settings

Read all supplied material. Inventory what it teaches, assumes, omits, contradicts, or leaves unresolved. Compute lowercase SHA-256 digests for every local source file. Fill blocking gaps from reliable primary sources only.

Record these controls separately in `spine.json`, `review.json`, and downstream plans:

- **`entry_profile`** — `novice`, `practitioner`, or `advanced`. It sets the starting floor and scaffolding. Set it from the learner's stated background and intake answers. A user instruction wins. Accept `course_baseline` only as a legacy alias for `practitioner`, and `researcher` as a legacy alias for `advanced`.
- **`depth`** — `low`, `medium`, or `high`. It sets target cognitive rigor. Set it from the expected outcome and intended use. It does not set review effort.
- **`review_effort`** — resolved by Parable when it runs, from `low` to `ultra`. It changes review rigor and budget only. It never changes learner background or target depth.
- **Scope** — cover every essential concept in the supplied scope. Defer a concept only when the user explicitly requests a time-boxed subset or approves a deferral. Record its `deferReason` in `spine.json`.

Use [Sources and scope](references/sources-and-scope.md) for the source audit, depth table, and `entry_profile` calibration. Set `entry_profile` and `depth` from user intent, not from a review tier.

**Ready when:** intake answers or provisional assumptions are recorded in `review.json` notes. Source digests, `depth`, `entry_profile`, concept scope, and every user-approved deferral are recorded in `spine.json` with explicit source boundaries.

## 2. Author the spine and prerequisite order

Write `.lesson/<slug>/spine/spine.json` with schema version `1`, a positive `revision`, and `entry_profile`. Include:

- `entryState`, `sources`, and `concepts` with `groundingPattern`, `summary`, `boundary`, and `status` (`core`, `prereq`, `boundary`, or `deferred`).
- `edges` forming an acyclic `requires`/`causes` DAG plus `contrasts_with`/`example_of` relations.
- `symbols` with a strict 1:1 symbol-to-quantity bijection and TTS-safe `spokenForm` and `onScreen`.
- Optional `glossary` entries with `conceptId`, `preferred`, and optional `aliases`, `spoken`, and `definition`.
- Atomic hedged `claims` with scope, predicate, export key, counterexample, concept links, and source links.
- `model` metadata and optional `visualHandoff`.

Validate structure, source hashes, DAG acyclicity, entry-state grounding, symbol bijection, glossary names, and claim links before export:

```bash
python3 <episteme-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json --pre-export
```

Use [Spine and model](references/spine-and-model.md) for the full schema and edge rules. Older spines can omit learner settings. If legacy exports lack required evidence, regenerate and verify them before migration. Migration preserves concept IDs:

```bash
python3 <episteme-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json --migrate-legacy --entry-profile practitioner
```

**Ready when:** `--pre-export` exits `0` and every non-deferred taught concept traces back to `entryState` or an explicit assumption.

## 3. Build the reference model and exports

Build the smallest executable model (`.lesson/<slug>/spine/model.py`, or a checked truth table when non-executable) that generates every worked number, diagram value, control preset, exercise state, and test vector. Apply all applicable adaptive model oracle regimes in [Spine and model](references/spine-and-model.md): `R1_NOMINAL` through `R6_METAMORPHIC_INVARIANT`, plus `P1_CROSS_RUNTIME_PARITY` when a JavaScript widget exists. Have a fresh reviewer with source access audit model rules against the supplied material when available; otherwise cite each rule and record the gap in `review.json`.

Export `.lesson/<slug>/spine/exports.json` using the [export contract](references/spine-and-model.md). Include `test_vectors` for JavaScript widgets. For `model.mode: "none"`, omit exports and computed claims.

A changed model makes old exports stale. Regenerate `exports.json` after every model edit. Then sync hashes and validate:

```bash
python3 <episteme-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json --sync-hashes
python3 <episteme-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json
```

`--sync-hashes` refuses to write when exports are stale, when `spineRevision` does not match, or when the model digest changed. When the spine changed, it updates `.lesson/<slug>/manifest.json` and flags affected deliverables `stale: true`.

**Ready when:** all applicable model checks pass, `validate_spine.py` exits `0`, and `manifest.json` records the current spine hash and revision. For models with exports, confirm that every planned example appears in `exports.json` and `exports.spineRevision` matches `spine.revision`.

## 4. Review changes and protect the spine

Episteme owns the spine, including `glossary`, learner settings, sources, and revisions. Episteme is the only skill that edits `spine.json`, `exports.json`, or `model.*`. Rhapsode, Lexis, Mimesis, Akroasis, Epos, and Parable treat them as read-only. Written and spoken task owners request factual, term, learner, or model changes through Episteme. When Parable selects an earlier revision for rollback, Episteme restores the spine files and records a new revision.

Use [Change review](references/change-review.md) for spine changes and its [Bounded handoff](references/change-review.md#bounded-handoff-to-written-and-spoken-tasks) section for routine handoffs. For a written or spoken task, hand off only the active passage plus relevant terms, notation, and factual conditions. Include expected outcome, intended use, known baseline, remaining gap, `depth`, and `entry_profile`. For every accepted change:

1. Increment `revision`. For a rollback, assign the new revision number to the restored snapshot.
2. Update `review.json` with the trigger, checks passed, and checks still open.
3. Regenerate any exports for the new revision. Re-run the required model regimes and validation.
4. Sync hashes so the manifest records the new revision and flags affected deliverables stale.
5. Tell each owner which outputs need verification. Epos updates `series.json` and tracks stale episodes separately.

Inspect an existing consumer binding without editing it:

```bash
python3 <episteme-dir>/scripts/validate_spine.py .lesson/<slug>/spine/spine.json \
  --html .lesson/<slug>/html/lesson.html \
  --plan .lesson/<slug>/video/plan.json
```

**Manual review gate:** Compare `review.json` with the current slug, revision, depth, and learner profile. Record the result in the handoff. The validator checks the spine and exports. The reviewer decides whether open checks block use.

**Done when:** the spine passes validation, its review and manifest match the revision, and affected deliverables are verified or flagged stale.

## Required-skill boundary

If Episteme is not installed when a consumer needs a verified spine, stop and ask the user to install it:

```sh
npx skills add Akhil-Theerthala/rhapsode --skill episteme
```

Do not invent a spine or substitute a shortened review. A standalone Mimesis Tier C video may run with `spinePath: null` only when the user explicitly waives Episteme, and its deliverables stay marked unverified.
