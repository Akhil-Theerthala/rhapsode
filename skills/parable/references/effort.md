# Parable Effort, Entry Profile & Pass Gates

Parable separates two orthogonal controls to prevent both novice overload and expert expertise reversal:
- **`effort` (`low | medium | high | ultra`):** Sets target cognitive rigor (DOK 1–4), scope verification bar, research ceiling, council size, plan-review depth, refinement budget, and pass gate. Defaults to `medium`.
- **`entry_profile` (`novice | practitioner | advanced`, optional — treat `researcher` as `advanced`):** Sets assumed learner prior knowledge and scaffolding. Inherit from `spine.json` when present; if omitted at `low`/`medium`/`high`, infer from request/sources and state it at run start. At `ultra`, default to `novice` (zero-background floor) **only** when `entry_profile` is `novice` or unspecified; when `spine.json` or the user declares `practitioner` or `advanced`/`researcher`, audit `ultra` depth and rigor against that declared profile without forcing novice ramps (matching Mimesis).

## Unified effort & pass-gate table (Web + Video)

| Control | `low` (Rapid / Exam Checkpoint) | `medium` (Default — Understanding) | `high` (Mastery Pass) | `ultra` (Maximum Assurance) |
|---|---|---|---|---|
| **Target rigor & depth** | DOK 1–2 · default depth `low` | DOK 2–3 · default depth `medium` | DOK 3–4 · default depth `high` | DOK 3–4 + adversarial confirmation · default depth `high` |
| **Mimesis alignment** | `low` (all core insights + prereqs) | `medium` (default) | `high` | Native `ultra` aligned to `entry_profile` (Stage 3.5 `Video-Plan` via Parable; Stage 6 `Video-Render` owned by Mimesis) |
| **Scope policy** | **100% of essential concepts in supplied scope** at terse depth (1 anchor + 1 check each); **zero silent Pareto cuts** | All essential concepts + load-bearing distinctions, misconceptions, and fresh transfer checks | Full capability + derivations, implementation, boundary & failure diagnosis | Full `high` scope; independent 2-source verification for disputed/externally introduced central claims |
| **Research ceiling** | Up to 3 targeted gap-fill sources | Up to 6 sources (mechanisms & misconceptions) | Uncapped, question-driven | Uncapped; 2 independent reliable sources for disputed/central external claims |
| **Council seats** *(see fallback table in [protocol.md](protocol.md))* | 2 technical reviewers | 2 technical reviewers | 3 technical reviewers | 3 technical reviewers + fresh `N = 2` confirmation council (`>= 1` held-out model when `>= 3` models exist); add lightweight `novice-reader` iff `entry_profile: novice` (or unspecified) |
| **Plan reviews** | Stage 1 | Stages 1–2 | Stages 1–4 | Stages 1–4 repeated until `0 HARD_FAULT / 0 MUST_FIX` |
| **Refinement budget** | `1` round (`+1` if `HARD_FAULT` or critical regression remains) | `3` rounds | `5` rounds | Batches of `5` (confirm with user before next batch) |
| **Critical `>= 4` floor** *(post-adjudication per-dim min)* | `C1, C2, C4, C7` + (`W2` Web / `V2` Video) `>= 4` | `C1, C2, C4, C6, C7` + (`W2` Web / `V2` Video) `>= 4` | **Every dimension `>= 4`** | **Every dimension `>= 4` AND `C4 = 5`** |
| **Mean / Total gate** *(technical seats)* | Mean `>= 3.8`, all dims `>= 3` | Mean `>= 4.0`, all dims `>= 3` | Mean `>= 4.4`, all dims `>= 4` | **Every technical reviewer `>= 48/50`**, `C4 = 5`, all dims `>= 4` + confirmation council pass (any edit resets confirmation) |
| **Novice-reader gate** *(when active)* | Off | Off | Pass/fail comprehension gate (`0 HARD_FAULT / 0 MUST_FIX`; excluded from `/50`) | Pass/fail comprehension gate (`0 HARD_FAULT / 0 MUST_FIX`; excluded from `/50`) |
| **Plateau & regression stop** | Stop at pass, budget end, or `REGRESSION_EVENT` vs. `v0` (keep `v0` unless closing `HARD_FAULT` without breaking a critical floor) | Stop at pass, budget end, **2 consecutive rounds** without gain in `(HARD_FAULTs, min dim, mean >= +0.15)`, or **2 consecutive `REGRESSION_EVENT`s** | Stop at pass, budget end, **2 consecutive rounds** without gain in `(HARD_FAULTs, min dim, mean >= +0.10)`, or **2 consecutive `REGRESSION_EVENT`s** | Stop at confirmation pass, user/host limit, or a batch (or 2 consecutive rounds after round 2) with no gain in lowest reviewer total, `C4 = 5`, or `HARD_FAULT`s |
| **Video Stage 6 honesty rule** | `V3` caps at `4` (`PROVISIONAL`) until human listening & watch sign-off is logged | Same | Same | Stage 6 cannot close as `Verified` until human listening & watch sign-off is logged |

Research ceilings and round budgets are upper bounds, never quotas. Stop at the first passing candidate (subject to `ultra` confirmation). All critical `>= 4` / `C4 = 5` floors evaluate on **post-adjudication per-dimension minimums** across technical seats (ceiling-recomputed when adjudication confirms or dismisses a defect).

## Universal invariants across every effort

- Every Web run and spine-linked Video-Plan run builds or reuses a **verified spine** (`.lesson/<slug>/spine/spine.json` + `exports.json`) and passes all deterministic gates before critique. (If running standalone Tier C Video-Plan with `spinePath: null`, disclose it explicitly and mark `high`/`ultra` runs **Provisional**.)
- Zero unresolved `HARD_FAULT` findings and zero silent drops of essential concepts may remain.
- Preserve **one teaching home** (`C7 >= 4`): higher depth adds mechanism, derivation, or diagnosis rather than restating points (post-attempt causal widget/check feedback is exempt from `C7.1` delete-test cuts).
- Preserve agreed scope, verified facts, and visible deferrals across refinements.

## Calibrating `entry_profile`

| `entry_profile` | Assumed learner floor | Scaffolding & `ultra` audit behavior |
|---|---|---|
| `novice` *(also default at `ultra` when omitted)* | Literacy + basic arithmetic only (zero domain jargon assumed). | Concrete jargon-free anchor before every formalism; connected prerequisite ramp; labeled simplifications; activates the lightweight **novice-reader** comprehension gate ([reviewer-brief.md](reviewer-brief.md)) at `high` and `ultra`. |
| `practitioner` *(default at `low`/`medium`/`high` when sources assume fluency)* | Familiar with adjacent vocabulary/notation; needs target mechanism and edge cases. | Brief 1–2 sentence refreshers only for blocking gaps; favor contrasting cases, genuine refutations, and faded traces. At `ultra`, audit mechanism depth, edge failures, and rigor at practitioner baseline — do **not** inject novice ramps or `novice-reader`. |
| `advanced` *(alias: `researcher`)* | Domain-fluent; targets precision, derivations, trade-offs, and failure diagnosis. | Open directly with formal invariants and DOK 3–4 diagnosis; omit elementary ramps and routine worked traces to prevent expertise reversal. At `ultra`, enforce formal precision, boundary proofs, and adversarial edge diagnosis without novice scaffolding. |

## Explicit exam-triage rule (`low` only, opt-in)

At `low`, cover **every essential concept** in supplied materials at terse depth by default — never apply a silent Pareto cutoff. Trim scope **only** when the user explicitly requests time-boxed exam triage (e.g., hard time/length cap):

1. Keep every concept with direct assessment evidence (objectives, marking schemes, past questions, graded assignments) plus its prerequisite closure.
2. Rank optional concepts by explicit weight (3 = directly assessed, 2 = repeatedly emphasized, 1 = mentioned once; +1 if `>= 2` essential concepts depend on it) and place worked checks on the highest-weight concepts.
3. Record every deferred concept in `spine.json` (`status: "deferred"`, non-empty `deferReason`) and display it in the lesson's visible `Next checkpoint` boundary section. Label syllabus topics absent from supplied materials as `"not in your materials"` without inventing coverage.

## `ultra` confirmation protocol

When an `ultra` candidate passes the loop gate, freeze it in `.lesson/<slug>/parable/<modality>/versions/` and dispatch a fresh **`N = 2` confirmation council** in new isolated contexts including **at least one held-out confirmer** never used during earlier rounds (when `>= 3` distinct host models exist; on 1–2 model hosts, follow the Fallback Seat Table in [protocol.md](protocol.md) and mark `degraded_diversity: true`), plus the lightweight `novice-reader` iff `entry_profile == "novice"` (or unspecified). Confirmation passes only when every technical confirmation seat scores `>= 48/50`, every dimension `>= 4`, `C4 = 5`, zero `HARD_FAULT`s remain, `novice-reader` (if active) passes with `0 HARD_FAULT / 0 MUST_FIX`, and (for Stage 6 Video-Render) human listening/watch sign-off is attached. Any edit after confirmation resets confirmation.

## Checkpoint and resume

Write `.lesson/<slug>/parable/<modality>/checkpoint.md` from [checkpoint.md](assets/checkpoint.md) at run end, recording `modalities.<modality>.activeVersion`, `spine.sha256`, effort, depth, `entry_profile`, `degraded_diversity` + model map, `spine.json` covered/deferred concept IDs, demonstrated capabilities, open findings, and next recommended step. Resume with `continue <slug> at <effort | depth | entry_profile>` without overwriting prior versions.
