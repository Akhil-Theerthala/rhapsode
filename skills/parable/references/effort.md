# Parable Effort, Learner Profile & Acceptance Rules

Parable separates three independent controls. A stricter review must never change who the lesson is for or how hard it is.

- **`effort` (`low | medium | high | ultra`, default `medium`):** Review rigor only. It sets council size, plan-review depth, refinement budget, and pass gate. It does not set content depth.
- **`depth` (`low | medium | high`):** Target content rigor. Take it from the spine or the user request. Review effort never changes it.
- **`entry_profile` (`novice | practitioner | advanced`):** Learner starting floor and scaffolding. Inherit from `spine.json` when present. Legacy aliases: `course_baseline` means `practitioner`; `researcher` means `advanced`. If omitted, infer from the request and sources and state the choice. Never default to `novice` from a review tier.

## Review effort table

| Control | `low` | `medium` (default) | `high` | `ultra` |
|---|---|---|---|---|
| **Council seats** | 2 technical reviewers | 2 technical reviewers | 3 technical reviewers | 3 technical reviewers + fresh `N = 2` confirmation council |
| **Plan reviews** | Stage 1 | Stages 1–2 | Stages 1–4 | Stages 1–4 until every stage closes clean |
| **Refinement budget** | 1 round, plus 1 if a confirmed `HARD_FAULT` remains | 3 rounds | 5 rounds | Batches of 5; confirm with the user before another batch |
| **Critical `>= 4` floor** | `C1`, `C2`, `C4`, `C7`, and `W2` or `V2` | `C1`, `C2`, `C4`, `C6`, `C7`, and `W2` or `V2` | Every dimension `>= 4` | Every dimension `>= 4` and `C4 = 5` |
| **Mean or total gate** | Mean `>= 3.8`, every dimension `>= 3` | Mean `>= 4.0`, every dimension `>= 3` | Mean `>= 4.4`, every dimension `>= 4` | Every technical reviewer `>= 48/50`, `C4 = 5`, every dimension `>= 4` |
| **Score `3` rule** | Blocks on critical dimensions. On a non-critical dimension it marks `REVISE_MINOR` but does not block when all other acceptance conditions hold. | Same as `low`. | Any score `3` blocks because every dimension floor is `>= 4`. | Any score `3` blocks. |
| **Novice comprehension gate** | Required for every `novice` video. Optional for Web. | Required for every `novice` video. Optional for Web. | Required for every `novice` video; required for `novice` Web. | Required for every `novice` video; required for `novice` Web. Excluded from `/50`. |
| **Plateau and regression stop** | Stop at pass, budget end, or `REGRESSION_EVENT` against `v0` | Stop at pass, budget end, 2 consecutive rounds without gain, or 2 consecutive regression events | Stop at pass, budget end, 2 consecutive rounds without gain, or 2 consecutive regression events | Stop at confirmation pass, user limit, or a batch with no gain |

Research ceilings and round budgets are upper bounds, not quotas. Stop at the first passing candidate, subject to `ultra` confirmation.

## Single acceptance rule

Parable has one acceptance rule. It lives here and applies at every effort and for every modality, including a Series review.

A candidate is accepted only when **all** of these conditions hold:

1. Zero confirmed `HARD_FAULT` findings remain open.
2. Zero open `MUST_FIX` findings remain open. This applies at `low` and `medium` too.
3. For Web and Video-Plan, every critical dimension scores `>= 4`. At `ultra`, `C4 = 5`.
4. Apply the effort score gate to individual reviews. For the series verdict, require `PASS` on all five [series checks](series-review.md).
5. Every active comprehension gate passes with zero blocking items.
6. Any required human sign-off is recorded, or status is honestly capped `Provisional`.

A score of `3` never hides an open `MUST_FIX`. A dimension score of `3` is `REVISE_MINOR`. At `low` and `medium`, a `3` on a non-critical dimension does not block by itself when conditions 1–6 hold. At `high` and `ultra`, any `3` fails a floor and blocks. `>= 3 POLISH` findings in one dimension escalate that dimension to `3`.

The overall verdict uses this rule only. Other documents and reviewer templates defer to this section.

## Review round ownership

- A standalone Mimesis Stage 3.5 review stops after two rounds maximum. Escalate open disagreements to the user.
- When Parable runs the review, Parable's budget controls the number of rounds. Mimesis's deterministic checks and pre-narration requirements still run before voice lock and every stage transition.
- Any edit after an `ultra` confirmation resets confirmation.

## Universal invariants across every effort

- Every Web run and spine-linked Video-Plan run reuses a verified spine from Episteme (`.lesson/<slug>/spine/spine.json` + `exports.json` + `review.json`) and passes deterministic gates before critique.
- At every effort, disclose an explicit Tier C waiver. Mark `spinePath: null` deliverables unverified and cap their status at `Provisional`.
- Zero unresolved `HARD_FAULT` and zero open `MUST_FIX` may remain.
- Agreed scope, verified facts, and visible deferrals hold across refinements.
- Preserve one teaching home (`C7 >= 4`). Higher depth adds mechanism, derivation, or diagnosis rather than restatement.

## Calibrating `entry_profile`

| `entry_profile` | Assumed learner floor | Scaffolding |
|---|---|---|
| `novice` | Literacy and basic arithmetic only; no domain jargon assumed | Concrete jargon-free anchor before every formalism; connected prerequisite ramp; labeled simplifications; comprehension check required for every novice video |
| `practitioner` | Familiar with adjacent vocabulary and notation; needs the target mechanism and edge cases | Brief 1–2 sentence refreshers for blocking gaps; contrasting cases, genuine refutations, and faded traces |
| `advanced` | Domain-fluent; wants precision, derivations, trade-offs, and failure diagnosis | Open with formal invariants and DOK 3–4 diagnosis; omit elementary ramps and routine worked traces |

A novice learner can target any depth. A practitioner or advanced learner never receives novice ramps because review effort is `ultra`.

## Explicit exam triage (`depth: low` only, opt-in)

At low depth, cover every essential concept briefly. Trim scope only when the user explicitly requests time-boxed exam triage:

1. Keep every concept with direct assessment evidence plus its prerequisite closure.
2. Rank optional concepts by explicit weight and place worked checks on high-weight concepts.
3. Ask Episteme to mark deferred concepts in `spine.json` with `status: "deferred"` and a non-empty `deferReason`. Show deferrals in the lesson boundary. Label missing topics as "not in your materials".

## `ultra` confirmation

When an `ultra` candidate passes the loop gate, freeze it under `.lesson/<slug>/parable/<modality>/versions/` and dispatch a fresh `N = 2` confirmation council in new isolated contexts. When the host has enough models, include at least one held-out confirmer never used in earlier rounds. Count models after reserving the author and held-out confirmer, then use the fallback table in [protocol.md](protocol.md). Mark `degraded_diversity: true` when the fallback applies.

Confirmation passes only when every technical confirmation seat scores `>= 48/50`, every dimension `>= 4`, `C4 = 5`, zero `HARD_FAULT` and zero open `MUST_FIX` remain, any active novice gate passes, and required human sign-off is attached. Any edit after confirmation resets it.

## Checkpoint and resume

Write `.lesson/<slug>/parable/<modality>/checkpoint.md` from [checkpoint.md](../assets/checkpoint.md) at run end. Record `activeVersion`, `spine.sha256`, `spine.revision`, review effort, depth, `entry_profile`, `degraded_diversity`, independence status, model map, covered and deferred concept IDs, open findings, and next step. Resume with `continue <slug> at <effort | depth | entry_profile>` without overwriting prior versions.
