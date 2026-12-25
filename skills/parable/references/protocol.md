# Parable Coordinator Protocol (Orchestration, Adjudication & Rollback)

> **Coordinator-only reference.** Do **not** send this file into blind reviewer contexts — send reviewers only [reviewer-brief.md](reviewer-brief.md) plus the active modality slice of [rubric.md](rubric.md).

## Unified `manifest.json` & workspace layout

Every lesson workspace (`.lesson/<slug>/`) shares one canonical `.lesson/<slug>/manifest.json` with per-modality tracking so HTML and Video runs never collide:

```json
{
  "schemaVersion": "1.0",
  "slug": "<slug>",
  "updatedAt": "2026-01-01T00:00:00Z",
  "spine": {
    "path": "spine/spine.json",
    "exportsPath": "spine/exports.json",
    "sha256": "<sha256-of-spine.json>"
  },
  "modalities": {
    "html": {
      "activeVersion": "v1",
      "artifactPath": "html/lesson.html",
      "deliveredPath": "lessons/<slug>.html",
      "parableDir": "parable/html"
    },
    "video": {
      "activeVersion": "v1",
      "planPath": "video/plan.json",
      "deliveredPath": "videos/<slug>.mp4",
      "captionsPath": "videos/<slug>.srt",
      "parableDir": "parable/video"
    }
  }
}
```

- **Canonical live paths:** `.lesson/<slug>/spine/` (`spine.json`, `exports.json`, `model.*`), `.lesson/<slug>/html/lesson.html`, `.lesson/<slug>/video/plan.json` (+ `script.md`).
- **Per-modality Parable directories:** `.lesson/<slug>/parable/html/` and `.lesson/<slug>/parable/video/`, each holding `versions/v<N>/`, `critiques/`, `iteration-log.md`, and `checkpoint.md`.
- **Stage 3.5 vs Stage 6 split (Video):**
  - **Stage 3.5 (`Video-Plan`, pre-TTS — owned by Parable):** Refines `.lesson/<slug>/video/plan.json` + `script.md` under `Core-7 + V1–V3`. Archived `.lesson/<slug>/parable/video/versions/v<N>/plan.json` copies are **immutable snapshots**; `check_plan.py` **always runs against canonical `.lesson/<slug>/video/plan.json`** (where relative `spinePath: "../spine/spine.json"` resolves cleanly). On completion, promote `v*` to canonical `.lesson/<slug>/video/plan.json` and `.lesson/<slug>/spine/` before Mimesis Stage 4 (`narrate.py`) and Stage 5 (Remotion).
  - **Stage 6 (`Video-Render`, post-render — owned by Mimesis):** Mimesis runs `qa_video.py`, `narrate.py --scan-leaks`, `check_plan.py --stage deliver`, and delivers `videos/<slug>.mp4` + `videos/<slug>.srt`. If Parable runs an optional Stage 6 audit, inspect rendered telemetry + contact sheets without copying multi-100MB `narration/` or `.mp4` trees into `versions/v<N>/`.

## Review strategies & Host Model Availability Fallback Seat Table

Use exact host-accepted model identifiers and default reasoning effort to `medium` when unnamed. When a multi-model host has distinct user-named models, assign distinct reviewer models from the author model. **When the host only exposes 1 or 2 distinct models, apply the fallback table below — NEVER deadlock or abort:**

| Host distinct models | `low` / `medium` (2 tech seats) | `high` (3 tech seats) | `ultra` (3 tech seats + `N = 2` confirmation) | Diversity flag & status |
|---|---|---|---|---|
| **`3+` models** (`M_auth`, `M_r1`, `M_r2`, `M_hold`...) | `M_r1`, `M_r2` (distinct from `M_auth`) | `M_r1`, `M_r2`, `M_r3` (or `M_r1`+`M_r2` + distinct persona if 3 total) | Loop: 3 distinct reviewer models; Confirm (`N=2`): `>= 1` held-out model `M_hold` never used in loop + 1 fresh seat | `degraded_diversity: false` (full `Verified` eligible) |
| **`2` models** (`M_auth`, `M_rev`) | 2 independent fresh-context blind subagents on `M_rev` with distinct adversarial personas (A: Accuracy/Spine; B: Pedagogy/Modality) | 3 independent fresh-context blind subagents on `M_rev` (A: Accuracy/Spine; B: Pedagogy/Transfer; C: Modality/Access) | Loop: 3 isolated `M_rev` subagents with distinct personas; Confirm (`N=2`): 2 fresh isolated `M_rev` subagents with adversarial confirmation prompts (zero loop history) | `degraded_diversity: true`; log exact `seat -> model` map; `ultra` marked **Provisional** (no held-out model) |
| **`1` model** (`M_only`) | 2 independent fresh-context blind subagents on `M_only` with isolated context + distinct personas (zero author history) | 3 independent fresh-context blind subagents on `M_only` with isolated context + distinct personas | Loop: 3 isolated `M_only` subagents; Confirm (`N=2`): 2 fresh isolated `M_only` adversarial subagents | `degraded_diversity: true`; log exact `seat -> model` map; mark `high`/`ultra` **Provisional** (same-model diversity limit) |

- **Novice-reader seat** (active iff `entry_profile == "novice"` at `high`/`ultra`, or unspecified at `ultra`): always runs in its own isolated fresh context using the lightweight Naive-Reader brief in [reviewer-brief.md](reviewer-brief.md) (distinct model if available, otherwise isolated subagent on `M_rev`/`M_only`).
- **Mid-run seat failure:** Log the failure, retry once in a fresh context, or continue with `>= 2` completed blind seats and note the degradation in `iteration-log.md`.

## Staged plan reviews

Run plan reviews before generating `v0` (`low`: Stage 1; `medium`: Stages 1–2; `high`: Stages 1–4; `ultra`: Stages 1–4 until every stage closes clean):

1. **Scope & coverage:** Verify selected concepts, deferrals, assessment alignment, and `spine.json` source hashes.
2. **Prerequisites, `entry_profile` & misconceptions:** Check DAG ordering, learner floor (`novice`/`practitioner`/`advanced`), genuine misconceptions (zero fake strawmen), and **anti-`REFUTATION_POE` dodging**: if a technical topic claims zero `REFUTATION_POE` concepts, require explicit justification (and at `medium`/`high`/`ultra`, verify `>= 1` Two-Tier check whenever a genuine misconception exists).
3. **Model & boundaries:** Check executable model / truth table, invariants, counterexamples, `test_vectors`, and claim predicates (`exports.json`).
4. **Explanation, practice & modality plan:** Check **one teaching home**, real **constructive checks** (Web — zero theater-constructive widgets), or Cold Open / **clean frame** / **spoken beat** cadence (Video).

Give plan reviewers the plan, `spine.json`, request, sources, scope/deferrals, and gate — withholding author rationale. Ask for coded findings (`HARD_FAULT | MUST_FIX | POLISH` + 10 codes from [rubric.md](rubric.md)). A stage passes at `0 HARD_FAULT` and `0 MUST_FIX`. Save reports under `parable/<modality>/critiques/`; keep plan reviews hidden from candidate reviewers.

## Council aggregation & adjudication (`>= 2 pt`, gate-crossing splits & `HARD_FAULT`s)

Preserve every raw reviewer report unaltered in `parable/<modality>/critiques/`. Compute per-dimension mean/min and overall mean across technical seats (excluding `novice-reader` from `/50` totals; log `novice-reader` separately as pass/fail comprehension gate).

Trigger 3-step adjudication whenever **any** of these occurs on a dimension:
- **Spread `>= 2 pt`:** `max(score) - min(score) >= 2`; OR
- **Gate-crossing split:** Reviewers straddle a required pass floor (e.g., **`3 vs 4`** across a `>= 4` / `3.5–4.0` pass threshold, or **`4 vs 5` on `C4` at `ultra`** where `C4 = 5` is required); OR
- **Unilateral `HARD_FAULT`:** Any reviewer reports a `HARD_FAULT` missed by others.

Resolve in strict order and record post-adjudication ceiling-recomputed scores alongside raw scores in `iteration-log.md`:

1. **Deterministic oracle first:** For verifiable facts, math, code, `exports.json`, DOM/WCAG checks, `check_lesson.py`, `check_plan.py`, `ffprobe`, `ebur128`, or sampled pixels (`C4`, `W1`, `W3`, `V3`, or any `FACT`/`ACCESS`/`AUDIO_SPEC` finding), verify directly against sources, exports, or tool output. Confirmed defects stand (high scores cannot average them away); refuted findings are dismissed with logged counter-evidence and their score ceiling is lifted.
2. **Evidence audit (pedagogical/craft splits):** Compare binary checks, cited locations, and concrete impact of the low vs. high reviewer (including the `>= 3 POLISH` escalation rule). Accept accurate, concrete `MUST_FIX` evidence overlooked by the high reviewer (lowering that seat's ceiling accordingly); dismiss ungrounded preferences or misreadings with logged counter-evidence.
3. **Blind tie-break or user escalation:** Only when both sides cite valid competing pedagogical arguments on a gate-blocking split: dispatch a fresh **tie-breaker** (distinct model if available, else isolated blind subagent) using the Tie-Breaker brief in [reviewer-brief.md](reviewer-brief.md) — **only** the candidate, the dimension's rubric, and the two anonymized evidence excerpts (never scores or model names). If a scope/taste split remains, escalate concisely to the user.

## Refinement brief & execution

Send the author model **one deduplicated refinement brief** (leaving raw scores and deferred polish in `critiques/` and `iteration-log.md`):
- Active canonical candidate path (`html/lesson.html` or `video/plan.json`) and confirmed `HARD_FAULT` + accepted `MUST_FIX` findings (`[ID] [SEVERITY] [CODE] [Dim]`, location, evidence, consequence, required fix, reporting seats) plus any confirmed `novice-reader` comprehension blocks.
- Rejected findings *only* where needed to protect verified content or agreed scope, with dismissing evidence.
- **Protected regions:** Section 5 `Strengths`, dimensions scoring `>= 4` (and `C4 = 5` at `ultra`), agreed scope, and visible deferrals.

Author rules:
1. Fix root causes across related locations; merge duplicate exposition into **one teaching home** (preserving post-attempt causal feedback on constructive checks).
2. Keep `.lesson/<slug>/spine/spine.json` byte-immutable on presentation-only edits. On semantic/model edits, update `.lesson/<slug>/spine/` (`spine.json`, `model.*`, regenerated `exports.json`), re-run `validate_spine.py`, and record the new `spine.sha256` in `manifest.json`.
3. Pass every deterministic gate on the canonical path (`html/lesson.html` or `video/plan.json`) before freezing `v<N>`. Return a change list mapping every edit to its finding ID.

## Per-round regression guard & clean rollback (`v3 -> v2`)

Every snapshot under `.lesson/<slug>/parable/<modality>/versions/v<N>/` archives:
- `spine/spine.json` **AND** `spine/exports.json` (plus `spine/model.*` when executable)
- AND the modality artifact (`lesson.html` for `html`; `plan.json` + `script.md` for `video`).

Every refinement transition `v* -> v<N>` passes four guards:

1. **Pre-critique deterministic gate:** Failed deterministic verification discards `v<N>` before any LLM review; canonical `spine/`, modality artifact, and `manifest.json` remain on `v*`.
2. **Protected-regions preservation:** Verify the refinement brief's `Strengths` and protected dimensions remained intact.
3. **Post-critique `REGRESSION_EVENT` check:** Flag a regression vs. best verified `v*` if **any** of these occur:
   - Unresolved confirmed `HARD_FAULT` count increases; OR
   - Any dimension scoring `>= 4` in `v*` drops to `<= 3` in `v<N>`; OR
   - **`ultra` floor drop:** At `ultra`, **any** drop below an `ultra` required floor — specifically **`C4: 5 -> <= 4`**, any dimension dropping below `4`, or any technical seat dropping from `>= 48/50` to `< 48/50` (or mean dropping below `4.5` / `4.8` when `v*` met it); OR
   - A previously closed `[CODE]` reopens at the same location (`REOPENED`); OR
   - Mean drops by `>= 0.20` without closing a `HARD_FAULT`.
4. **Recovery, pairwise tie-check & clean rollback:**
   - **First `REGRESSION_EVENT` (budget remaining):** Issue a surgical merge brief combining `v*`'s intact sections with `v<N>`'s verified fix.
   - **Close non-passing delta (`|mean(vN) - mean(v*)| <= 0.15`, equal hard faults, equal critical floors & min dim) at `high`/`ultra`:** Run a position-swapped (`A/B` and `B/A`) pairwise comparison via a blind judge (distinct model or isolated subagent; see [reviewer-brief.md](reviewer-brief.md)). Promote `v<N>` only if both orders agree; on split/tie (`A/B != B/A`), keep `v*`.
   - **Clean rollback (`v3 -> v2`, second consecutive `REGRESSION_EVENT`, or budget end without pass):** Select best `v*` ranked lexicographically: `fewest unresolved HARD_FAULTs` -> `meets effort-critical floors (including C4 = 5 at ultra)` -> `highest min dimension` -> `highest mean` -> `fewest MUST_FIX` -> `latest verified version`. Restore cleanly:
     1. Copy **BOTH** `spine/spine.json` **AND** `spine/exports.json` (plus `spine/model.*` if archived) from `parable/<modality>/versions/v*/spine/` back into `.lesson/<slug>/spine/` so downstream Mimesis/Rhapsode **never** reads a rejected `v3` spine!
     2. Copy the archived modality artifact (`lesson.html` or `plan.json` + `script.md`) back to its canonical live path (`.lesson/<slug>/html/lesson.html` or `.lesson/<slug>/video/plan.json`).
     3. Update `.lesson/<slug>/manifest.json`: set `spine.sha256` to the restored `spine.json` SHA-256, update `updatedAt`, and set `modalities.<modality>.activeVersion` to `v*`.
     4. Re-run `validate_spine.py` (and `check_plan.py --stage plan` for Video) to confirm canonical workspace parity.

## Final record & delivery

Complete [iteration-log.md](assets/iteration-log.md) and [checkpoint.md](assets/checkpoint.md) under `.lesson/<slug>/parable/<modality>/`, update `manifest.json`, and deliver (Web) or promote to Mimesis Stage 4–5 (Video-Plan Stage 3.5). Never describe an unpassed candidate as satisfactory or an unsigned Stage 6 video as `Verified`.
