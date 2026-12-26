---
name: parable
description: >-
  Run an iterative critique-and-refinement loop on a lesson, video plan, or
  complete video series at low, medium, high, or ultra review effort. Use for
  blind review, reviewer councils, regression guards, and series review.
---

# Parable

Parable runs a scored, bias-resistant critique and refinement loop over a **Rhapsode** web lesson (`Web` pack), a **Mimesis** Stage 3.5 video plan (`Video-Plan` pack), or an **Epos** playlist (`Series` review). Parable owns review effort, blind review, Core-7 + active Modality Pack scoring, council adjudication, regression guards, and checkpoints. Target skills own content creation and deterministic verification: load `rhapsode` (web), `mimesis` (video), or `epos` (series) via native skill discovery. **Lexis** owns written web prose in `guide`, `spec`, and `step` registers. **Akroasis** owns spoken narration and its editorial review. Blind reviewers work from their packet and rubric slice without loading target skills or authoring guides. **Episteme** owns the shared spine; Parable requests factual or model changes through Episteme and never edits the spine itself.

If a required target skill is missing, stop and ask the user to install it:

```sh
npx skills add Akhil-Theerthala/rhapsode --skill rhapsode
npx skills add Akhil-Theerthala/rhapsode --skill mimesis
npx skills add Akhil-Theerthala/rhapsode --skill episteme
npx skills add Akhil-Theerthala/rhapsode --skill epos
```

Keep the full verified workflow intact rather than substituting a shortened pass.

## Resolve run options

Confirm these settings before planning or generation, and state them up front: modality, review effort, depth, `entry_profile`, seat-to-model map, independence status, and pass gate.

1. **Modality and stage boundary:**
   - **`Web (W1–W3)`:** Rhapsode HTML lesson at canonical `.lesson/<slug>/html/lesson.html`, delivered to `lessons/<slug>.html`. Immutable copies live under `.lesson/<slug>/parable/html/versions/v<N>/`.
   - **`Video-Plan (V1–V3, Stage 3.5, pre-TTS)`:** Reviewed on canonical `.lesson/<slug>/video/plan.json` before `narrate.py` and Remotion. The winning copy is promoted to `.lesson/<slug>/video/plan.json` for Mimesis Stages 4–5.
   - **`Video-Render (Stage 6, post-render)`:** Owned by Mimesis (`qa_video.py`, `narrate.py --scan-leaks` when narrated, `check_plan.py --stage deliver`, human listening and watch sign-off). An optional Parable Stage 6 audit evaluates telemetry and contact sheets only and caps `V3` at `4` / `PROVISIONAL` until `HUMAN_GATE_PENDING` clears.
   - **`Series`:** After each episode passes Stage 3.5, go to Step 5. Apply the five [series checks](references/series-review.md) to the playlist. Keep numerical scores for individual lessons and video plans.
2. **Review effort, depth, and `entry_profile`:** Resolve three separate controls.
   - `effort` (`low`, `medium` default, `high`, or `ultra`) sets only review rigor, council size, review budget, and pass gate.
   - `depth` (`low`, `medium`, `high`) sets target content rigor. Take it from the spine or user request. Never raise depth because review effort is stricter.
   - `entry_profile` (`novice`, `practitioner`, or `advanced`; legacy aliases `course_baseline` and `researcher`) sets learner scaffolding. Inherit from `spine.json` when present. Apply [effort.md](references/effort.md). A `novice` video always needs one comprehension check at every effort.
3. **Review strategy and host model availability:** Default to `council` sized per [effort.md](references/effort.md), or `advisor` or explicit `self-critique`. Use distinct user-named models when available. Count eligible models after reserving the author and the held-out confirmer. Apply the fallback table in [protocol.md](references/protocol.md) when the host exposes few models. Log `degraded_diversity: true` and the seat-to-model map. Never deadlock.
4. **Independent reviewer availability:** Each blind seat needs a fresh context with no author history. If fresh contexts are unavailable, run one sequential blind-brief self-critique, log `independent_review: unavailable`, mark delivery `Provisional`, and do not claim `Verified`. An `ultra` candidate cannot close as `Verified` without independent review.
5. **Round budget and gate:** Apply the review budget, score-3 rule, and single acceptance rule in [effort.md](references/effort.md). Critique the final candidate after the last refinement.
6. **Workspace and `manifest.json` (`.lesson/<slug>/`):** Share `.lesson/<slug>/spine/` (`spine.json`, `exports.json`, `model.*`) and `.lesson/<slug>/manifest.json`. Store Parable artifacts under `.lesson/<slug>/parable/<modality>/` (`versions/v<N>/`, `critiques/`, `iteration-log.md`, `checkpoint.md`). For a series, use `.lesson/<series-slug>/parable/series/`.

## 1. Plan and generate `v0`

Use the verified spine from Episteme and the plan from Rhapsode or Mimesis. For an episode, follow `spinePath` to the shared spine and `seriesPath` to its assignment. For an explicit Tier C waiver, omit the spine snapshot, leave spine fields null, and mark the video unverified.

Run the effort's staged plan reviews in [protocol.md](references/protocol.md) until every required stage closes with `0 HARD_FAULT` and `0 MUST_FIX`.

Generate `v0` at the canonical live path (`.lesson/<slug>/html/lesson.html` or `.lesson/<slug>/video/plan.json`) and pass every deterministic gate before review. Freeze `v0` under `.lesson/<slug>/parable/<modality>/versions/v0/`, archiving `spine/spine.json`, `spine/exports.json`, `spine/model.*` when present, and the modality artifact (`lesson.html`, or `plan.json` + `script.md`). Run `check_plan.py` against the canonical plan path so relative `spinePath` resolves. Update `manifest.json` (`spine.sha256`, `spine.revision`, `modalities.<modality>.activeVersion: "v0"`, recorded `spineRevision` and `spineSha256`) and log verification evidence.

**Ready when:** required plan-review stages pass, deterministic gates pass on canonical paths, `v0` is frozen with its spine snapshot, and `manifest.json` records the current spine revision and `activeVersion: "v0"`.

## 2. Run blind review

Send reviewers only what their role requires: the relevant scope and the evaluation criteria below. Never send coordinator orchestration from [protocol.md](references/protocol.md). Blind reviewers do not load target skills, both authoring guides, or both modality packs.

- **Blind-review packet:** original request, verified spine and supplied sources, agreed scope and deferrals, `entry_profile`, depth, pass gate, deterministic pre-check summary, and the frozen candidate. Include learner-facing plan and script for video.
- **Exclude from blind review:** author rationale, rejected alternatives, earlier drafts, previous scores, critique history, plan-review logs, and sibling reviewer reports.
- **Technical seats (`council`, `advisor`, `held-out-confirmer`):** Technical Reviewer brief from [reviewer-brief.md](references/reviewer-brief.md) plus Core-7 from [rubric.md](references/rubric.md) and ONLY the active modality pack ([rubric-web.md](references/rubric-web.md) for Web or [rubric-video.md](references/rubric-video.md) for Video-Plan, never both). For Web, review written `guide`, `spec`, and `step` registers, with hard lint errors blocking and advisory notices judged by learner impact. For Video-Plan, review spoken lines for presenter voice, screen-off listener comprehension on one hearing, and meaning preservation. For a Series review, send [series-review.md](references/series-review.md) plus the series manifest, spine, and episode plans.
- **Novice reader (required for every `novice` video at any effort; required for `novice` Web at `high`/`ultra`):** Send only the lightweight Novice-Reader brief from [reviewer-brief.md](references/reviewer-brief.md) plus the frozen candidate. For a novice video, Parable's novice-reader check satisfies Mimesis's mandatory comprehension check when it receives the learner-facing screenplay and records blocking findings. Judge spoken lines as heard once. Never give `novice-reader` the `/50` technical rubric.
- **Blind isolation:** Run every seat in its own fresh, parallel context. Collect all reports before reading or comparing them. Save raw reports unaltered under `.lesson/<slug>/parable/<modality>/critiques/`.

**Ready when:** every assigned seat's raw report is saved under `parable/<modality>/critiques/` with binary checks, coded findings, and scores or a comprehension friction log for `novice-reader`.

## 3. Adjudicate, check gate, and triage

Record all reviewer scores and findings in `iteration-log.md`. Verify every `HARD_FAULT` against deterministic exports, sources, or rendered artifacts. Run the 3-step adjudication protocol in [protocol.md](references/protocol.md) on every `>= 2 pt` spread, every gate-crossing split, and every unilateral `HARD_FAULT`.

Apply the single acceptance rule in [effort.md](references/effort.md). Any confirmed `HARD_FAULT` or open `MUST_FIX` blocks promotion at every effort. Score `3` effects follow the effort table. For `ultra`, freeze any passing candidate and run the fresh `N = 2` confirmation council using the fallback table when fewer models exist. Stop on confirmed pass, plateau stop, or budget end. Otherwise compile one deduplicated refinement brief from confirmed findings plus protected `Strengths`.

**Ready when:** every hard fault, spread, and gate-crossing split is adjudicated, gate status is logged, and either a stopping rule triggers or one deduplicated refinement brief is ready.

## 4. Refine with regression guard

Send the author model one deduplicated refinement brief with confirmed findings, protected `Strengths`, and the active rubric slice. Fix root causes across related locations rather than patching isolated clauses. For prose changes, load only the owning guide: `lexis` for Web written registers or `akroasis` for spoken narration.

- **Presentation-only edits:** Keep `.lesson/<slug>/spine/spine.json` byte-immutable.
- **Factual or model corrections:** Do not edit the spine directly. Send a correction request with evidence to **Episteme**. Episteme updates the spine, exports, model, revision, and `review.json`, then syncs hashes and flags affected deliverables stale.
- **Rollback:** Select the target spine revision and ask Episteme to restore it as a new revision. Episteme flags affected deliverables stale; the owning skill rebuilds and re-verifies them.
- **Deterministic pre-critique gate:** Re-run every target-skill deterministic gate on canonical paths before freezing `v<N>`. Discard any candidate that fails deterministic checks without advancing `activeVersion`.

Freeze `v<N>` with the current spine snapshot and modality artifact, critique it in Step 2, and run the 4-point Regression Guard in [protocol.md](references/protocol.md). Advance `modalities.<modality>.activeVersion` only when `v<N>` beats or maintains `v*`. On regression, run a surgical merge or roll back to `v*` through the owning skill and Episteme, then re-verify.

**Done when:** `v<N>` passes deterministic gates and the Regression Guard, or is cleanly rolled back to `v*` with its spine and manifest verified.

## 5. Review a complete series

For an Epos playlist, run the Series review in [series-review.md](references/series-review.md). Check missing prerequisites, repetition, difficulty jumps, unresolved promises, shared conventions, and the final learning goal. Save the report at `.lesson/<series-slug>/parable/series/series-review.md` and update `series.json` review paths.

A series review closes only with zero open `HARD_FAULT` or `MUST_FIX`. Route episode fixes to the owning episode plan or series manifest, then re-review affected checks.

**Done when:** the series review passes and every episode plan still passes its own deterministic checks.

## 6. Deliver and write checkpoint

- **Web:** Copy active `html/lesson.html` to `lessons/<slug>.html` and set `modalities.html.deliveredPath`. Record `spineRevision`, `spineSha256`, and `stale: false`.
- **Video-Plan (Stage 3.5):** Promote the active `v*` plan to canonical `.lesson/<slug>/video/plan.json` and hand off to Mimesis Stages 4–6. Record completion as `plan` if no video is rendered.
- **Video-Render (Stage 6 optional audit):** Record telemetry and contact-sheet ruling. Keep status `Provisional` (`HUMAN_GATE_PENDING`) until human sign-off is logged.
- **Series:** Deliver the ordered `playlists/<series-slug>.md` index with titles, video and caption paths, verification states, and outstanding items.

Complete `iteration-log.md` and `checkpoint.md`. Label delivery `Provisional` whenever `degraded_diversity: true` on `high` or `ultra`, independence is unavailable, or any required check or human sign-off remains open.

Report in chat: delivered or promoted path, gate and confirmation status, modality and stage, review effort, depth, `entry_profile`, seat-to-model map, independence status, round count, score trajectory, adjudicated splits, regression events, accepted and deferred findings, deterministic evidence, and workspace paths.

**Done when:** the deliverable is written, `manifest.json` is synced, Parable records are complete, and the final summary is reported.

## Continue from a checkpoint

Read `.lesson/<slug>/parable/<modality>/checkpoint.md`, `.lesson/<slug>/manifest.json`, `.lesson/<slug>/spine/spine.json`, and the active artifact. Keep checkpoint review effort, depth, and `entry_profile` unless overridden. Load `activeVersion` as the baseline without overwriting prior versions. Reuse the verified spine and review any deferred concepts or coverage changes through Episteme.
