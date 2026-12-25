# Parable v0.3 Review, Adjudication & Regression Protocol

Parable keeps authoring and refinement with the author model. Reviewers run **blind review** on frozen candidates and return Evidence-First Markdown. The author resolves accepted findings and passes deterministic verification before the next critique.

## Review strategies

| Strategy | When to use | Reviewer setup |
|---|---|---|
| `council` | Default for all efforts (sized per [effort.md](effort.md)) | Each user-named model runs in its own fresh, parallel context. Gather every report before reading any. |
| `advisor` | User names one distinct reviewer model | One fresh reviewer distinct from the author model. |
| `self-critique` | Explicit user request or agreed host fallback | Author model in a fresh context when supported; log same-context review as a limitation and mark run **provisional**. |

Use exact host-accepted model identifiers and default reasoning effort to `medium` when unnamed. Ask and wait for any missing seat rather than falling back silently. If a council seat fails mid-run, log the failure and continue with `>= 2` completed reviewers only with user agreement.

## Staged plan reviews

Run plan reviews before generating `v0` (`low`: Stage 1; `medium`: Stages 1–2; `high`: Stages 1–4; `ultra`: Stages 1–4 until every stage closes clean):

1. **Scope & coverage:** Verify selected concepts, deferrals, assessment alignment, and `spine.json` source hashes.
2. **Prerequisites, `entry_profile` & misconceptions:** Check DAG ordering, learner floor, and genuine misconceptions (zero fake strawmen).
3. **Model & boundaries:** Check executable model / truth table, invariants, counterexamples, and claim predicates (`exports.json`).
4. **Explanation, practice & modality plan:** Check **one teaching home**, **constructive checks** (Web) or Cold Open / **clean frame** / **spoken beat** cadence (Video).

Give plan reviewers the plan, `spine.json`, request, sources, scope/deferrals, and gate—withholding author rationale. Ask for coded findings (`HARD_FAULT | MUST_FIX | POLISH` + 10 codes from [rubric.md](rubric.md)). A stage passes at `0 HARD_FAULT` and `0 MUST_FIX`. Save reports under `.lesson/<slug>/parable/critiques/`; keep plan reviews hidden from lesson/video reviewers.

## Blind reviewer brief

Give every reviewer the identical frozen package:
- Original request, learner context, modality pack (`Web` or `Video-Plan`), effort, depth, `entry_profile`, scope/deferrals, and pass gate.
- Supplied source files and the frozen candidate (`versions/v<N>/` plus contact sheets / deterministic pre-check summary when available).
- [rubric.md](rubric.md) and the instruction: *"Review only. Edit nothing. Output Evidence-First Markdown (never JSON)."*
- For a `novice-reader` seat (`entry_profile: novice` at `high`/`ultra`): *"Read with literacy and arithmetic only; flag every unexplained term, symbol, or step."*

Withhold author rationale, plan-review logs, prior drafts, prior scores, and sibling reviewer reports (preventing Refinement-Aware and Bandwagon bias).

## Evidence-First Markdown report format

Require natural Markdown prose rather than rigid `critique.json` schemas (which degrade multi-step reasoning) and place verification evidence and coded findings *before* numeric scores:

```markdown
# Parable Critique — v<N>

- **Reviewer:** `<model-id>` (reasoning: `<effort>`) | **Role:** `technical | novice-reader | held-out-confirmer | tie-breaker`
- **Modality Pack:** `Web (W1–W3)` | `Video-Plan (V1–V3, Stage 3.5)` | `Video-Render (V1–V3, Stage 6)`
- **Candidate:** `<path>`

## 1. Checks Completed & Modality Limits
- **Checks completed:** `<source audit, model/export check, browser sweep, contact sheet, telemetry>`
- **Checks not completed / limits:** `<unrun checks; for Video ALWAYS state "HUMAN_GATE_PENDING: audio taste, vocal expressiveness, pronunciation nuance, and full-motion watch feel require human sign-off" unless signed off>`

## 2. Binary Check Matrix (Evaluate Before Scoring)
| Dim | Checks (`PASS` / `FAIL` / `N/A`) | First Evidence Pointer (Required for every `FAIL`) |
|---|---|---|
| C1..C7, W1/V1..W3/V3 | `<Dim>.1: __ · .2: __ · .3: __` | `<quote, frame, value, or command output>` |

## 3. Coded Findings (`HARD_FAULT` → `MUST_FIX` → `POLISH`)
- **[F1] [HARD_FAULT|MUST_FIX|POLISH] [CODE] [Dim]** `<Location/ID>` — **Evidence:** `<concrete proof>` → **Consequence:** `<learner impact>` → **Fix:** `<one root-cause change>`

## 4. Anchored BARS Scores (Derived Strictly from Sections 2–3)
| C1 | C2 | C3 | C4 | C5 | C6 | C7 | P1 | P2 | P3 | Total | Mean | Min | Hard Faults |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| __ | __ | __ | __ | __ | __ | __ | __ | __ | __ | __/50 | __.__ | __ | none \| F1 |

## 5. Strengths to Preserve
- `<2–3 concrete qualities the author must keep intact during refinement>`
```

*(Label `P1–P3` as `W1–W3` or `V1–V3` per modality pack.)*

## Council aggregation & `>= 2 pt` disagreement adjudication

Preserve every raw reviewer report unaltered in `critiques/`. Compute per-dimension mean/minimum and overall mean across reviewers. Flag every dimension where `max(score) - min(score) >= 2` or where any reviewer reports a `HARD_FAULT` missed by others, and resolve in strict order:

1. **Deterministic oracle first:** For verifiable facts, math, code, `exports.json`, DOM/WCAG checks, `check_plan.py`, `ffprobe`, `ebur128`, or sampled pixels (`C4`, `W1`, `W3`, `V3`, or any `FACT`/`ACCESS`/`AUDIO_SPEC` finding), test directly against sources, exports, or tool output. Confirmed defects stand (high scores cannot average them away); refuted findings are dismissed with logged counter-evidence and excluded from blocking the gate.
2. **Evidence audit (pedagogical/craft splits):** Compare binary checks and cited evidence of the low vs. high reviewer. Accept any concrete, accurate `MUST_FIX` evidence overlooked by the high reviewer; dismiss ungrounded preferences or misreadings with counter-evidence in `iteration-log.md`.
3. **Blind tie-break or user escalation:** Only when both sides cite valid competing pedagogical arguments on a gate-blocking dimension: dispatch a fresh **tie-breaker** (distinct third model if available) given *only* the candidate, the dimension's rubric, and the two anonymized evidence excerpts—never scores or model names. If no third model exists or a scope/taste split remains, escalate concisely to the user.

## Refinement brief & execution

Send the author model **one deduplicated refinement brief** (leaving raw scores, preferences, and deferred polish in `critiques/` and `iteration-log.md`):
- Active candidate path and confirmed `HARD_FAULT` + accepted `MUST_FIX` findings (`[ID] [SEVERITY] [CODE] [Dim]`, location, evidence, consequence, required fix, reporting seats).
- Rejected findings *only* where needed to protect verified content or agreed scope, with dismissing evidence.
- **Protected regions:** Section 5 `Strengths`, dimensions already scoring `>= 4`, agreed scope, and visible deferrals.

Author rules:
1. Fix root causes across all related spots; merge duplicate explanations into **one teaching home** rather than adding another recap.
2. Keep `.lesson/<slug>/spine/spine.json` unchanged on presentation-only edits. If a semantic/factual fix alters the spine or model, archive the prior spine to `.lesson/<slug>/spine/revisions/v<N-1>.spine.json`, regenerate `exports.json`, and re-run `validate_spine.py`.
3. Re-run every deterministic gate (`rhapsode` Gates 1–3 or `mimesis` Stage 3/6 checks) before freezing `v<N>`. Return a change list mapping every edit to its finding ID.

## Per-round regression guard & atomic rollback

Every refinement transition `v* -> v<N>` passes four guards:

1. **Pre-critique deterministic gate:** Failed deterministic verification discards `v<N>` before any LLM review; `.lesson/<slug>/manifest.json` (`activeVersion`) stays on `v*`.
2. **Protected-regions preservation:** Verify the refinement brief's `Strengths` and `>= 4` dimensions remained intact.
3. **Post-critique `REGRESSION_EVENT` check:** Flag a regression vs. best verified `v*` if any of these occur:
   - Unresolved confirmed `HARD_FAULT` count increases; OR
   - Any dimension scoring `>= 4` in `v*` drops to `<= 3` in `v<N>`; OR
   - A previously closed `[CODE]` reopens at the same location (`REOPENED`); OR
   - Mean drops by `>= 0.20` without closing a `HARD_FAULT`.
4. **Recovery, pairwise tie-check & atomic rollback:**
   - **First `REGRESSION_EVENT` (budget remaining):** Issue a surgical merge brief combining `v*`'s intact sections with `v<N>`'s verified fix.
   - **Close non-passing delta (`|mean(vN) - mean(v*)| <= 0.15`, equal hard faults & min dim) at `high`/`ultra`:** Run a position-swapped (`A/B` and `B/A`) pairwise comparison before promoting `v<N>` to `v*`.
   - **Second consecutive `REGRESSION_EVENT` or budget end without pass:** Roll back atomically by pinning `manifest.json.activeVersion` to `v*`, ranked lexicographically: `fewest unresolved HARD_FAULTs` → `highest min dimension` → `highest mean` → `fewest MUST_FIX` → `latest verified version`.

## Final record & delivery

Complete `assets/iteration-log.md` and `assets/checkpoint.md` under `.lesson/<slug>/parable/`, update `manifest.json.delivered`, and deliver the `activeVersion` output. Never describe an unpassed version as satisfactory or an unsigned Stage 6 video as `Verified`.
