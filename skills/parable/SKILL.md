---
name: parable
description: >-
  Run an iterative critique-and-refinement loop on a Rhapsode lesson or Mimesis
  video plan at low, medium, high, or ultra effort. Use for blind review,
  advisor models, reviewer councils, or scored mastery loops.
---

# Parable

Parable runs a scored, bias-resistant critique and refinement loop over a **Rhapsode** web lesson or a **Mimesis** video plan/render. Parable owns effort tiers, blind review, Core-7 + Modality Pack BARS scoring, council adjudication, regression guards, and checkpoints. Target skills own content creation and deterministic verification: load `rhapsode` for web lessons (`Web` pack) or `mimesis` for video plans/renders (`Video-Plan` pack) via native skill discovery.

If the required target skill is missing, stop and ask the user to install it with `npx skills add Akhil-Theerthala/rhapsode --skill rhapsode` (web) or `npx skills add Akhil-Theerthala/rhapsode --skill mimesis` (video). Keep the full verified workflow intact rather than substituting a shortened pass.

## Resolve run options

Confirm these settings before planning or generation, and state the resolved modality, effort, depth, entry profile, and reviewer models up front:

1. **Modality pack:** Select `Web (W1–W3)` for Rhapsode lessons or `Video-Plan (V1–V3)` for Mimesis Stage 3.5 plans and Stage 6 pre-delivery audits.
2. **Effort & entry profile:** Choose `low`, `medium` (default), `high`, or `ultra`, plus optional `entry_profile` (`novice`, `practitioner`, or `advanced`; inferred from request/sources when omitted). Read [effort.md](references/effort.md) for scope rules, research ceilings, council size, plan-review stages, budgets, pass gates, and plateau stops.
3. **Depth:** Pass the effort's default depth to Rhapsode or Mimesis. An explicit user depth wins; raise depth when the requested capability requires it and log the reason.
4. **Review strategy & models:** Use `council` (sized per [effort.md](references/effort.md)), `advisor`, or `self-critique` (only on explicit user request or agreed fallback). Use only user-named reviewer models distinct from the author model; ask and wait whenever a required advisor, council, novice-reader, or held-out confirmer seat is unnamed. Default reasoning effort to `medium` when the host supports variants and the user names none. If the host lacks the required council, disclose the limit, obtain agreement before proceeding with a weaker setup, and mark the run **provisional**.
5. **Round budget & gate:** Apply the pass gate and refinement ceiling in [effort.md](references/effort.md) unless overridden by the user. Critique the final version after the last refinement.
6. **Workspace (`.lesson/<slug>/`):** Share `.lesson/<slug>/spine/` (**verified spine**: `spine.json`, `exports.json`, `model.*`) and `.lesson/<slug>/manifest.json` (`activeVersion` atomic rollback pointer) with the target skill. Store Parable artifacts under `.lesson/<slug>/parable/` (`versions/v<N>/`, `critiques/`, `iteration-log.md` from [iteration-log.md](assets/iteration-log.md), and `checkpoint.md` from [checkpoint.md](assets/checkpoint.md)). Keep modality build files in `.lesson/<slug>/html/v<N>/` or `.lesson/<slug>/video/`. Add a numeric suffix when starting a separate run on an existing slug.

## 1. Plan and generate `v0`

Build the **verified spine** (`.lesson/<slug>/spine/`) and modality plan with `rhapsode` or `mimesis`. Run the effort's staged plan reviews from [protocol.md](references/protocol.md) until every required stage closes with zero `HARD_FAULT` or `MUST_FIX` findings.

Generate a complete `v0` candidate and pass every deterministic target-skill verification gate (`validate_spine.py`, `check_lesson.py` + WCAG 2.2 browser sweep for Web; `check_plan.py` + telemetry/contact sheet for Video) before dispatching any review. Freeze `v0` under `.lesson/<slug>/parable/versions/v0/`, record `activeVersion: "v0"` in `manifest.json`, and log verification evidence in `iteration-log.md`.

**Ready when:** required plan-review stages pass, deterministic target-skill gates pass, and `v0` is frozen in `manifest.json`.

## 2. Run blind review

Brief each reviewer with [protocol.md](references/protocol.md) and [rubric.md](references/rubric.md). Supply only the original request, supplied sources, agreed scope/deferrals, effort/depth/`entry_profile`, pass gate, deterministic pre-check summary, and frozen candidate. Withhold author rationale, plan-review logs, prior drafts, and prior scores to prevent Refinement-Aware and Bandwagon bias.

- **Council:** Run every named model in its own fresh, parallel context; collect all reports before reading or comparing them.
- **Advisor / Self-critique:** Run one fresh reviewer context (record same-context self-critique as a limitation if the host cannot isolate it).
- **Novice reader (`entry_profile: novice` at `high`/`ultra`):** Assign one reviewer to audit from literacy + arithmetic only and flag every unexplained term, symbol, or step.

Save every raw Evidence-First Markdown report unaltered under `.lesson/<slug>/parable/critiques/`.

**Ready when:** every assigned reviewer report is saved with completed binary checks, coded findings, and BARS scores.

## 3. Adjudicate, check gate, and triage

Record all reviewer scores and findings in `iteration-log.md`. Verify every reported **hard fault** against deterministic exports, sources, or rendered artifacts. Resolve every `>= 2` point council disagreement using the 3-step adjudication protocol in [protocol.md](references/protocol.md).

Check the effort's pass gate (and `V3` Stage 6 human-gate honesty cap on Video). For `ultra`, freeze any passing candidate and run the fresh confirmation council (including `>= 1` held-out model never used in the loop). Stop immediately on a confirmed pass, plateau stop, or budget exhaustion; otherwise build one deduplicated refinement brief from accepted findings plus protected `Strengths`.

**Ready when:** every hard fault and `>= 2 pt` split is adjudicated, gate status is recorded, and either stopping criteria trigger or the refinement brief is ready.

## 4. Refine with regression guard

Send the author model the current candidate, the deduplicated refinement brief (with protected `Strengths` and `>= 4` dimensions), and [rubric.md](references/rubric.md). Fix root causes across related locations rather than patching isolated clauses.

- **Presentation-only edits:** Keep `.lesson/<slug>/spine/spine.json` byte-immutable so `spineSha256` stays stable across HTML and Video.
- **Semantic/model edits:** Archive the prior spine under `.lesson/<slug>/spine/revisions/v<N-1>.spine.json`, update `spine.json`, re-run the model and `validate_spine.py`, and record the new hashes.
- **Deterministic pre-critique gate:** Pass every Rhapsode or Mimesis deterministic gate before freezing `v<N>`. If a refinement fails deterministic verification, discard it and leave `manifest.json.activeVersion` on the prior verified version.

Freeze `v<N>`, critique it in Step 2, and run the 4-point **Regression Guard** in [protocol.md](references/protocol.md). Advance `manifest.json.activeVersion` only when `v<N>` beats or maintains the best verified version `v*`; on regression, run a surgical merge or roll back atomically to `v*`.

## 5. Repeat, confirm, or stop

Repeat Steps 2–4 until the gate passes (plus confirmation council for `ultra`), the 2-round plateau or regression stop triggers, or the refinement budget ends. Any edit after an `ultra` confirmation resets confirmation. If no version passes the gate, select the highest-ranked verified version `v*` via [protocol.md](references/protocol.md), set `manifest.json.activeVersion`, and state clearly that the threshold was not met.

## 6. Deliver and write checkpoint

Write the selected deliverable to `lessons/<slug>.<ext>` (Web) or `videos/<slug>.mp4` + `videos/<slug>.srt` (Video), or to the user-named path, and update `manifest.json.delivered`. Complete `.lesson/<slug>/parable/iteration-log.md` and `.lesson/<slug>/parable/checkpoint.md` (referencing `spine.json` concept IDs). Label the delivery **provisional** whenever any required check, council seat, or human video listening/watch sign-off remains open.

Report in chat: selected deliverable path, gate/confirmation status (`Verified`, `Provisional`, or `Threshold not met`), modality pack, effort, depth, `entry_profile`, review strategy/models/reasoning effort, round count, score trajectory, adjudicated disagreements, regression events, accepted/rejected/deferred findings, deterministic verification evidence, and workspace paths.

## Continue from a checkpoint

Read `.lesson/<slug>/parable/checkpoint.md`, `.lesson/<slug>/manifest.json`, `.lesson/<slug>/spine/spine.json`, and the active deliverable. Keep the checkpoint's effort, depth, and `entry_profile` unless overridden, and ask for reviewer models if unnamed. Load `activeVersion` as the new baseline without overwriting prior `versions/`, reuse the **verified spine**, and plan-review deferred concepts or deeper coverage before refining.
