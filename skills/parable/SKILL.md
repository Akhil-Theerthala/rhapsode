---
name: parable
description: >-
  Run an iterative critique-and-refinement loop on a Rhapsode lesson or Mimesis
  video plan at low, medium, high, or ultra effort. Use for blind review,
  advisor models, reviewer councils, or scored mastery loops.
---

# Parable

Parable runs a scored, bias-resistant critique and refinement loop over a **Rhapsode** web lesson (`Web` pack) or a **Mimesis** Stage 3.5 video plan (`Video-Plan` pack). Parable owns effort tiers, blind review, Core-7 + active Modality Pack BARS scoring, council adjudication, regression guards, and checkpoints. Target skills own content creation and deterministic verification: load `rhapsode` (web) or `mimesis` (video) via native skill discovery.

If the required target skill is missing, stop and ask the user to install it with `npx skills add Akhil-Theerthala/rhapsode --skill rhapsode` (web) or `npx skills add Akhil-Theerthala/rhapsode --skill mimesis` (video). Keep the full verified workflow intact rather than substituting a shortened pass.

## Resolve run options

Confirm these settings before planning or generation, and state the resolved modality, effort, depth, `entry_profile`, seat-to-model map (`degraded_diversity` if `< 3` models), and pass gate up front:

1. **Modality & stage boundary:**
   - **`Web (W1–W3)`:** Rhapsode HTML lesson in `.lesson/<slug>/html/lesson.html`, delivered to `lessons/<slug>.html`.
   - **`Video-Plan (V1–V3, Stage 3.5 — pre-TTS)`:** Audited by Parable on canonical `.lesson/<slug>/video/plan.json` before `narrate.py` and Remotion. Winning `v*` promotes back to `.lesson/<slug>/video/plan.json` for Mimesis Stage 4–5.
   - **`Video-Render (Stage 6 — post-render)`:** Owned by Mimesis (`qa_video.py`, `narrate.py --scan-leaks`, `check_plan.py --stage deliver`, human listening/watch sign-off). Optional Parable Stage 6 audit evaluates telemetry + contact sheets only (`V3` caps at `4` / `PROVISIONAL` until `HUMAN_GATE_PENDING` clears).
2. **Effort & `entry_profile`:** Choose `low`, `medium` (default), `high`, or `ultra`, plus `entry_profile` (`novice`, `practitioner`, or `advanced` — treat `researcher` as `advanced`; inherit from `spine.json` when present). At `ultra`, enforce zero-background only when `entry_profile` is `novice` or unspecified; when `spine.json` declares `practitioner` or `advanced`/`researcher`, audit rigor against that declared profile cleanly. See [effort.md](references/effort.md).
3. **Depth:** Pass the effort's default depth to Rhapsode or Mimesis. An explicit user depth wins; raise depth when the requested capability requires it and log why.
4. **Review strategy & Host Model Availability:** Default to `council` sized per [effort.md](references/effort.md) (or `advisor` / explicit `self-critique`). Use distinct user-named models when available; default reasoning effort to `medium` when unnamed. When the host exposes only **1 or 2 distinct models**, apply the **Host Model Availability Fallback Seat Table** in [protocol.md](references/protocol.md) (independent blind subagents with isolated context + distinct persona briefs, log `degraded_diversity: true` and the seat-to-model map) — **never deadlock or abort**.
5. **Round budget & gate:** Apply the pass gate and refinement ceiling in [effort.md](references/effort.md) unless overridden. Critique the final candidate after the last refinement.
6. **Unified workspace & `manifest.json` (`.lesson/<slug>/`):** Share `.lesson/<slug>/spine/` (`spine.json`, `exports.json`, `model.*`) and `.lesson/<slug>/manifest.json` (per-modality `modalities.html` and `modalities.video` pointers; see exact schema in [protocol.md](references/protocol.md)) so HTML and Video never collide. Store Parable artifacts under `.lesson/<slug>/parable/<modality>/` (`versions/v<N>/`, `critiques/`, `iteration-log.md` from [iteration-log.md](assets/iteration-log.md), and `checkpoint.md` from [checkpoint.md](assets/checkpoint.md)).

## 1. Plan and generate `v0`

Build or reuse the **verified spine** (`.lesson/<slug>/spine/`) and modality plan with `rhapsode` or `mimesis`. Run the effort's staged plan reviews in [protocol.md](references/protocol.md) until every required stage closes with `0 HARD_FAULT` and `0 MUST_FIX`.

Generate `v0` at the canonical working path (`.lesson/<slug>/html/lesson.html` or `.lesson/<slug>/video/plan.json`) and pass every deterministic gate (`validate_spine.py`, `check_lesson.py` + WCAG 2.2 browser sweep for Web; `check_plan.py --stage plan` on canonical `.lesson/<slug>/video/plan.json` for Video-Plan Stage 3.5) before any review. Freeze `v0` under `.lesson/<slug>/parable/<modality>/versions/v0/` archiving **both** `spine/spine.json` and `spine/exports.json` (plus `spine/model.*` if executable) alongside the modality artifact (`lesson.html` or `plan.json` + `script.md`). Archived `plan.json` copies are immutable snapshots — always run `check_plan.py` against canonical `.lesson/<slug>/video/plan.json` so `spinePath: "../spine/spine.json"` resolves cleanly. Update `manifest.json` (`spine.sha256`, `modalities.<modality>.activeVersion: "v0"`) and log verification evidence.

**Ready when:** required plan-review stages pass, deterministic gates pass on canonical paths, `v0` (with `spine/spine.json` + `spine/exports.json`) is frozen, and `manifest.json` records `activeVersion: "v0"`.

## 2. Run blind review

Send reviewers **only** what their role requires (never coordinator orchestration from [protocol.md](references/protocol.md)):

- **Technical seats (`council` / `advisor` / `held-out-confirmer`):** Send the Technical Reviewer brief from [reviewer-brief.md](references/reviewer-brief.md) plus **Core-7 + ONLY the active modality pack** (`W1–W3` for Web **OR** `V1–V3` for Video-Plan — never both!) from [rubric.md](references/rubric.md), along with the original request, supplied sources, agreed scope/deferrals, effort/depth/`entry_profile`, pass gate, deterministic pre-check summary, and frozen candidate.
- **Novice reader (`entry_profile: novice` at `high`/`ultra`, or unspecified at `ultra`):** Send **only** the lightweight Novice-Reader brief from [reviewer-brief.md](references/reviewer-brief.md) + the frozen candidate. Never hand `novice-reader` the `/50` technical BARS rubric.
- **Blind isolation:** Run every seat in its own fresh, parallel context; collect all reports before reading or comparing them. Withhold author rationale, plan-review logs, prior drafts, and prior scores. Save raw reports unaltered under `.lesson/<slug>/parable/<modality>/critiques/`.

**Ready when:** every assigned seat's raw report is saved under `parable/<modality>/critiques/` with completed binary checks, coded findings, and BARS scores (or comprehension friction log for `novice-reader`).

## 3. Adjudicate, check gate, and triage

Record all reviewer scores and findings in `iteration-log.md`. Verify every `HARD_FAULT` against deterministic exports, sources, or rendered artifacts. Run the 3-step adjudication protocol in [protocol.md](references/protocol.md) on every `>= 2 pt` spread, every **gate-crossing split** (e.g., `3 vs 4` across a `>= 4` floor, or `4 vs 5` on `C4` at `ultra`), and every unilateral `HARD_FAULT`.

Check the effort's pass gate (using post-adjudication per-dimension floors and `V3` Stage 6 honesty cap). For `ultra`, freeze any passing candidate and run the fresh `N = 2` confirmation council (`>= 1` held-out model when `>= 3` host models exist, or Fallback Seat Table). Stop immediately on confirmed pass, plateau stop, or budget end; otherwise compile one deduplicated refinement brief from confirmed findings plus protected `Strengths`.

**Ready when:** every hard fault, `>= 2 pt` spread, and gate-crossing split is adjudicated, post-adjudication gate status is logged, and either stopping criteria trigger or one deduplicated refinement brief is ready.

## 4. Refine with regression guard

Send the author model the active candidate, the deduplicated refinement brief (with protected `Strengths` and `>= 4` dimensions), and the active modality section of [rubric.md](references/rubric.md). Fix root causes across related locations rather than patching isolated clauses.

- **Presentation-only edits:** Keep `.lesson/<slug>/spine/spine.json` byte-immutable so `manifest.json` `spine.sha256` stays stable across HTML and Video.
- **Semantic/model edits:** Edit `.lesson/<slug>/spine/` (`spine.json`, `model.*`, regenerated `exports.json`), re-run `validate_spine.py` (`--sync-hashes` if needed), and update `manifest.json` `spine.sha256`. (Prior spine states remain preserved inside every earlier `versions/v<N>/spine/` snapshot.)
- **Deterministic pre-critique gate:** Re-run every target-skill deterministic gate on canonical paths (`html/lesson.html` or `video/plan.json`) before freezing `v<N>`. Discard any candidate that fails deterministic checks without advancing `activeVersion`.

Freeze `v<N>` (archiving `spine/spine.json`, `spine/exports.json`, and the modality artifact), critique it in Step 2, and run the 4-point **Regression Guard** in [protocol.md](references/protocol.md) (including `ultra` floor drops such as `C4: 5 -> 4`). Advance `modalities.<modality>.activeVersion` only when `v<N>` beats or maintains `v*`; on regression, run a surgical merge or execute a **clean rollback** to `v*` restoring BOTH `spine/spine.json` and `spine/exports.json` into `.lesson/<slug>/spine/` and updating `manifest.json`.

**Done when:** `v<N>` either passes deterministic gates, is frozen + critiqued + cleared by the 4-point Regression Guard and recorded in `iteration-log.md`, or is cleanly rolled back to `v*` with `spine/` and `manifest.json` restored and re-verified.

## 5. Repeat, confirm, or stop

Repeat Steps 2–4 until the pass gate closes (plus `N = 2` confirmation council for `ultra`), the plateau or 2-consecutive-regression stop triggers, or the refinement budget ends. Any edit after an `ultra` confirmation resets confirmation. If no version passes, select the highest-ranked verified `v*` per [protocol.md](references/protocol.md), restore its `spine/` + modality artifact if `v*` is not current, update `manifest.json`, and state explicitly that the threshold was not met.

**Done when:** a clear stopping rule triggers, `v*` is active in `manifest.json` with matching `.lesson/<slug>/spine/` (`spine.sha256` verified), and `ultra` confirmation status (including any post-edit reset) is logged.

## 6. Deliver and write checkpoint

- **Web:** Copy active `lesson.html` to `lessons/<slug>.html` (or user-named path) and set `modalities.html.deliveredPath` in `manifest.json`.
- **Video-Plan (Stage 3.5):** Promote active `v*` `plan.json` (and its `spine/` snapshot) to canonical `.lesson/<slug>/video/plan.json` and `.lesson/<slug>/spine/`, verify `check_plan.py --stage plan`, and hand off to Mimesis Stage 4 (`narrate.py`) + Stage 5 (Remotion) + Stage 6 (Mimesis delivery to `videos/<slug>.mp4` + `videos/<slug>.srt`).
- **Video-Render (Stage 6 optional audit):** Record telemetry + contact-sheet ruling and keep status `Provisional` (`HUMAN_GATE_PENDING`) until human listening/watch sign-off is logged.

Complete `.lesson/<slug>/parable/<modality>/iteration-log.md` and `checkpoint.md` (referencing `spine.json` concept IDs). Label delivery **Provisional** whenever `degraded_diversity: true` on `high`/`ultra`, or any required check or human video sign-off remains open.

Report in chat: delivered/promoted path, gate/confirmation status (`Verified`, `Provisional`, or `Threshold not met`), modality pack & stage, effort, depth, `entry_profile`, review strategy + seat-to-model map (`degraded_diversity`), round count, score trajectory, adjudicated splits, regression/rollback events, accepted/rejected/deferred findings, deterministic evidence, and workspace paths.

**Done when:** deliverable or Stage 3.5 promoted `plan.json` is written, `manifest.json` is synced, `iteration-log.md` + `checkpoint.md` are complete under `.lesson/<slug>/parable/<modality>/`, and the final summary is reported in chat.

## Continue from a checkpoint

Read `.lesson/<slug>/parable/<modality>/checkpoint.md`, `.lesson/<slug>/manifest.json`, `.lesson/<slug>/spine/spine.json`, and the active modality artifact. Keep the checkpoint's effort, depth, and `entry_profile` unless overridden, and apply the Host Model Availability table for reviewer seats. Load `modalities.<modality>.activeVersion` as the new baseline without overwriting prior `versions/`, reuse the **verified spine**, and plan-review deferred concepts or deeper coverage before refining.
