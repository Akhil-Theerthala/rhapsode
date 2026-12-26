# Parable Coordinator Protocol

> **Coordinator-only reference.** Do not send this file into blind reviewer contexts. Send reviewers only [reviewer-brief.md](reviewer-brief.md) plus the active rubric slice.

## Workspace, manifest, and spine ownership

Every lesson workspace `.lesson/<slug>/` shares one `.lesson/<slug>/manifest.json`:

```json
{
  "schemaVersion": "1.0",
  "slug": "<slug>",
  "updatedAt": "2026-01-01T00:00:00Z",
  "spine": {
    "path": "spine/spine.json",
    "exportsPath": "spine/exports.json",
    "sha256": "<sha256-of-spine.json>",
    "revision": 1
  },
  "modalities": {
    "html": {
      "activeVersion": "v1",
      "artifactPath": "html/lesson.html",
      "deliveredPath": "lessons/<slug>.html",
      "parableDir": "parable/html",
      "spineRevision": 1,
      "spineSha256": "<sha256>",
      "stale": false,
      "completion": "final"
    },
    "video": {
      "activeVersion": "v1",
      "planPath": "video/plan.json",
      "deliveredPath": "videos/<slug>.mp4",
      "captionsPath": "videos/<slug>.srt",
      "parableDir": "parable/video",
      "spineRevision": 1,
      "spineSha256": "<sha256>",
      "stale": false,
      "completion": "final"
    }
  }
}
```

- **Canonical live paths:** `.lesson/<slug>/spine/` (`spine.json`, `exports.json`, `model.*`, `review.json`), `.lesson/<slug>/html/lesson.html`, `.lesson/<slug>/video/plan.json` (+ `script.md`).
- **Episodes:** Resolve `seriesPath` and `spinePath` from the episode plan folder. Archive the assignment with the shared spine snapshot. Keep the episode's review files under its own slug.
- **Waived standalone videos:** With an explicit Tier C waiver, omit the spine snapshot and leave the spine fields null. Mark the output unverified at every effort.
- **Immutable Parable copies:** `.lesson/<slug>/parable/<modality>/versions/v<N>/` stores `spine/spine.json`, `spine/exports.json`, `spine/model.*` when present, and the modality artifact. The live HTML file stays `html/lesson.html`; the live plan stays `video/plan.json`.
- **Record only outputs that exist.** Set `completion` to `plan`, `preview`, or `final`. For a plan or preview, leave render-only paths null and omit the MP4 from the delivery report.
- **Spine ownership:** Episteme alone edits `.lesson/<slug>/spine/`. Parable sends correction requests with evidence. For rollback, Parable selects the revision and asks Episteme to restore it. Episteme writes a new revision, validates, syncs hashes, and flags affected deliverables `stale: true`.
- **Stale deliverables:** A modality with `stale: true` cannot be promoted or delivered until its owner rebuilds it, re-runs affected checks, records the current `spineRevision` and `spineSha256`, and clears `stale`.

## Review strategies and model availability

Use exact host-accepted model identifiers. Default model reasoning effort to `medium` when the user leaves it open.

Count **eligible reviewer models** after reserving the author model and any held-out confirmer. Never require more distinct models than remain. When fresh independent contexts are unavailable, log `independent_review: unavailable`, run one sequential blind-brief self-critique, cap status at `Provisional`, and do not close `ultra` as `Verified`.

| Total distinct models | Loop seats | `ultra` confirmation | Diversity flag and status |
|---|---|---|---|
| **5 or more** | `low`/`medium`: 2 models distinct from author. `high`/`ultra`: 3 distinct models distinct from author. | `N = 2`, including at least 1 held-out model never used in the loop and 1 fresh seat. | `degraded_diversity: false`; full `Verified` eligible |
| **4 models** | Reserve 1 non-author model as held-out confirmer. Use the remaining 2 distinct loop models with 3 persona briefs at `high`/`ultra`; 2 seats at `low`/`medium`. | 2 fresh held-out/fresh-context seats on the reserved model and a fresh loop model. | `degraded_diversity: true`; `Verified` eligible at `low`/`medium`; `high`/`ultra` `Provisional` |
| **3 models** | Author plus 2 non-author models. Use 2 distinct models across the loop seats with distinct adversarial personas. | 2 fresh isolated seats on the 2 non-author models; no model is held out. | `degraded_diversity: true`; `high`/`ultra` `Provisional` |
| **2 models** | Author plus 1 reviewer model. Use fresh isolated subagents on that model with distinct adversarial personas. | 2 fresh isolated seats on the reviewer model with adversarial confirmation prompts. | `degraded_diversity: true`; `high`/`ultra` `Provisional` |
| **1 model** | Operator model only. Use fresh isolated subagents on that model with distinct personas. | 2 fresh isolated seats on that model. | `degraded_diversity: true`; `high`/`ultra` `Provisional` |

- **Persona focuses for reused models:** A = factual and spine accuracy plus boundaries; B = conceptual grounding, transfer, and cognitive load; C = modality mechanics and accessibility.
- **Novice-reader seat:** Active for every `novice` video at every effort, and for `novice` Web at `high`/`ultra`. For a novice video, this check satisfies Mimesis's mandatory comprehension check. Always run it in its own fresh context with the lightweight brief. Use a distinct model when available; otherwise use an isolated subagent on an eligible model.
- **Mid-run failure:** Log the failure, retry once in a fresh context, or continue with at least 2 completed blind seats and record the degradation in `iteration-log.md`.

## Staged plan reviews

Run plan reviews before generating `v0`: `low` reviews Stage 1; `medium` Stages 1–2; `high` and `ultra` Stages 1–4.

1. **Scope and coverage:** Verify concepts, user-approved deferrals, assessment alignment, and source hashes.
2. **Prerequisites, `entry_profile`, and misconceptions:** Check DAG order, learner floor, genuine misconceptions, and justification for any topic with no `REFUTATION_POE` concept.
3. **Model and boundaries:** Check the executable model or truth table, invariants, counterexamples, test vectors, and claim predicates in exports.
4. **Explanation, practice, and modality plan:** Check one teaching home, constructive checks, or the video story and clean-frame plan.

Give plan reviewers the plan, spine, request, sources, scope, and gate. Withhold author rationale. Ask for coded findings (`HARD_FAULT | MUST_FIX | POLISH` plus rubric codes). A stage passes at zero `HARD_FAULT` and zero `MUST_FIX`. Save reports under `parable/<modality>/critiques/` and keep them out of later blind candidate review.

## Blind-review packet

Send each candidate reviewer only:

- Original request, supplied sources, agreed scope and deferrals, `entry_profile`, depth, pass gate.
- Deterministic pre-check summary and relevant verification evidence.
- Frozen candidate artifact, plus learner-facing script and plan for video.
- The matching reviewer brief and rubric slice.

Do not send author rationale, rejected alternatives, earlier drafts, previous scores, critique history, plan-review logs, or sibling reports. For a series review, include the series manifest, shared spine, and all episode plans, but still exclude author reasoning and prior judgments. Reviewers work from the packet and their rubric slice without loading target skills, authoring guides, or both modality packs.

## Council aggregation and adjudication

Preserve every raw report unaltered. Compute per-dimension mean and minimum across technical seats. Exclude `novice-reader` from `/50` totals and record it separately as pass/fail.

Trigger 3-step adjudication when any of these occurs:

- Spread `>= 2 pt` on a dimension.
- Gate-crossing split: reviewers straddle a required pass floor or `C4 = 5` at `ultra`.
- Unilateral `HARD_FAULT`: one reviewer reports it and others miss it.

Resolve in strict order and log post-adjudication ceiling-recomputed scores next to raw scores:

1. **Deterministic oracle first:** Verify facts, math, code, exports, DOM or WCAG checks, `check_lesson.py`, `check_plan.py`, `ffprobe`, `ebur128`, and sampled pixels directly. Confirmed defects stand. Refuted findings are dismissed with logged counter-evidence.
2. **Evidence audit:** Compare binary checks, cited locations, and concrete learning impact. Accept accurate overlooked `MUST_FIX` evidence and lower the high seat's ceiling. Dismiss ungrounded preferences or misreadings with counter-evidence. For deviations from pacing or composition defaults, require an explanation of how the deviation affects learning.
3. **Blind tie-break:** Use a fresh reviewer only when competing valid teaching arguments block acceptance. Send only the candidate, the disputed rubric entry, and two anonymized evidence excerpts. Escalate remaining scope or taste disputes to the user.

## Refinement brief and execution

Send the author model one deduplicated brief:

- Active canonical candidate path and confirmed `HARD_FAULT` plus open `MUST_FIX` findings with ID, severity, code, dimension, location, evidence, consequence, required fix, and reporting seats.
- Rejected findings only where needed to protect verified content or agreed scope, with evidence.
- Protected regions: `Strengths`, dimensions scoring `>= 4`, agreed scope, visible deferrals, and `C4 = 5` at `ultra`.

Author rules:

1. Fix root causes across related locations and merge duplicate exposition into one teaching home.
2. Keep the spine byte-immutable on presentation-only edits. Send factual or model corrections to Episteme. Do not edit the spine directly.
3. For prose changes, load only the owning authoring guide: `lexis` for Web written registers or `akroasis` for spoken narration.
4. Pass every deterministic gate on the canonical path before freezing `v<N>`. Return a change list mapping edits to finding IDs.

## Regression guard and rollback

Every snapshot under `parable/<modality>/versions/v<N>/` archives `spine/spine.json`, `spine/exports.json`, `spine/model.*` when present, and the modality artifact.

Every refinement transition passes four guards:

1. **Pre-critique deterministic gate:** A failed candidate is discarded before review. Canonical spine, artifact, and manifest remain on `v*`.
2. **Protected-region preservation:** Check that protected strengths and dimensions stayed intact.
3. **Post-critique regression check:** Flag a regression against the best verified `v*` when:
   - Confirmed `HARD_FAULT` count increases; or
   - Any dimension scoring `>= 4` drops to `<= 3`; or
   - At `ultra`, any required floor drops (`C4: 5 -> 4` or lower, any dimension below `4`, or any technical seat below `48/50`); or
   - A previously closed code reopens at the same location; or
   - Mean drops by `>= 0.20` without closing a `HARD_FAULT`.
4. **Recovery, tie-check, and rollback:**
   - On a first regression with budget left, issue a surgical merge brief combining `v*`'s intact sections with the verified fix.
   - For a close non-passing delta at `high` or `ultra`, run a position-swapped pairwise comparison with a blind judge. Promote `v<N>` only when both orders choose it.
   - On clean rollback, select the best verified `v*` lexicographically: fewest `HARD_FAULT`, meets floors, highest minimum dimension, highest mean, fewest `MUST_FIX`, latest verified version. Ask Episteme to restore that snapshot's spine files as a new revision. Restore the modality artifact from the Parable snapshot, re-run deterministic gates, and update `manifest.json` to the new spine revision and `v*`. Episteme flags other modalities stale when their recorded revision differs.

## Series review

Run [series-review.md](series-review.md) on an Epos playlist after all episode plans exist. Save the report under `.lesson/<series-slug>/parable/series/series-review.md`. The same acceptance rule applies: zero confirmed `HARD_FAULT`, zero open `MUST_FIX`, and every required series check passes. Route fixes to the owning episode plan or series manifest and re-run `check_series.py`.

## Final record and delivery

Complete [iteration-log.md](../assets/iteration-log.md) and [checkpoint.md](../assets/checkpoint.md) under `.lesson/<slug>/parable/<modality>/`, update `manifest.json`, and deliver or promote. Never describe an unpassed candidate as satisfactory or an unsigned Stage 6 video as `Verified`.
