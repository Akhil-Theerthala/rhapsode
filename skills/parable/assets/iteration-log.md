# Parable Iteration Log: {{Title}}

## Run Configuration

- **Request:** {{Topic, learner, purpose, and target deliverable}}
- **Modality Pack & Stage:** {{Web (W1–W3) | Video-Plan (V1–V3, Stage 3.5) | Video-Render (V1–V3, Stage 6) | Series}}
- **Review Effort / Depth / Entry Profile:** {{low|medium|high|ultra}} / {{low|medium|high}} / {{novice|practitioner|advanced}}
- **Review Strategy, Diversity & Independence:** {{council | advisor | self-critique}} · `degraded_diversity: {{false | true}}` · `independent_review: {{available | unavailable}}`
- **Author Model:** `{{model-id}}`
- **Seat-to-Model Map:** {{Seat A -> `model` (focus, reasoning); Seat B -> `model`; Seat C -> `model`; `novice-reader` -> `model` or N/A; `held-out-confirmer` -> `model` or N/A}}
- **Budget / Gate:** {{From effort.md or user override; single acceptance rule in effort.md}}
- **Workspace & Manifest:** `.lesson/{{slug}}/` · `manifest.json` (`modalities.{{html|video}}.activeVersion: {{vN}}`, `spine.revision: {{N}}`, `spine.sha256: {{hash}}`, `stale: {{false|true}}`)

## Plan Reviews

| Stage | Reviewers | `HARD_FAULT` / `MUST_FIX` IDs | Resolution (incl. `REFUTATION_POE` check at Stage 2) | Result |
|---|---|---|---|---|
| {{1..4}} | {{Models}} | {{IDs or None}} | {{Change applied}} | {{Pass | Fail}} |

## Version History & Regression Guard

| Version | Trigger | `spine.revision` | `spine.sha256` | Deterministic Gates (Canonical Path) | Mean | Min Dim | Unresolved `HARD_FAULT` | Open `MUST_FIX` | Regression Guard / Rollback | `manifest.json` |
|---|---|---|---|---:|---:|---:|---:|---|---|
| `v0` | Initial build | `{{N}}` | `{{hash}}` | {{Pass | Fail}} | {{0.00}} | {{Dim: score}} | {{0}} | {{0}} | Baseline | `active` |

## Evidence-First Score Record (`P1–P3` = `W1–W3` Web or `V1–V3` Video)

*(Record raw scores; when adjudication adjusts a dimension ceiling, log `raw -> adj`. Exclude `novice-reader` from `/50` totals and log it below.)*

| Ver | Rd | Reviewer (Role) | C1 | C2 | C3 | C4 | C5 | C6 | C7 | P1 | P2 | P3 | Total | Mean | Min | Hard Faults | MUST_FIX | Verdict |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `v0` | 1 | `{{model}}` (`technical`) | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}}/50 | {{0.00}} | {{0}} | {{none | IDs}} | {{0}} | {{ACCEPT | REVISE_MINOR | REVISE_MAJOR}} |

## Comprehension Gate (Active for every `novice` video; Web `novice` at `high`/`ultra`)

| Ver | Rd | Reviewer | Blocking Friction Items | Mapped Findings (`C3/C5/C6/C7`) | Verdict |
|---|---:|---|---|---|---|
| `v0` | 1 | `{{model}}` (`novice-reader`) | {{None or quotes}} | {{IDs or None}} | {{PASS | FAIL | N/A}} |

## Adjudications (`>= 2 pt` Spreads, Gate-Crossing Splits & `HARD_FAULT`s)

| Ver | Dim / ID | Trigger (`>=2pt` · gate-cross · `C4 = 5 ultra` · `HARD_FAULT`) | Step (1: Oracle · 2: Evidence · 3: Tie-Break/User) | Ruling & Ceiling Adjustment |
|---|---|---|---|---|
| {{vN}} | {{Dim/ID}} | {{e.g., 3 vs 4 gate-cross}} | {{Step 1|2|3}} | {{Confirmed | Dismissed | Escalated + proof}} |

## Round Decisions

### Round {{N}} on `v{{N}}`

- **Critiques:** {{Paths under `.lesson/<slug>/parable/<modality>/critiques/`}}
- **Confirmed `HARD_FAULT`s:** {{None, or ID + `[CODE]` + resolution/evidence}}
- **Findings Triage:**
  - `[F1]` `[SEVERITY]` `[CODE]` `[Dim]` `{{location}}` — {{accepted | rejected | deferred}}: {{reason/evidence}}
- **Protected Strengths:** {{Strengths carried into refinement brief}}
- **Spine Change Request:** {{None, or correction/rollback sent to Episteme with evidence and new revision}}
- **Refinement / Recovery:** {{Changes linked to finding IDs, surgical merge, or rollback through Episteme with `stale` flags}}

## Final Decision

- **Selected Version (`modalities.<modality>.activeVersion`):** `{{vN}}` -> `{{delivered path, promoted plan, or playlist index}}`
- **Status:** {{Verified | Provisional | Threshold not met}}
- **Basis:** {{Single acceptance rule from effort.md, `N=2` confirmation result, or lexicographic `v*` selection}}
- **Deterministic Evidence:** {{`validate_spine.py`, `check_lesson.py` + WCAG sweep, `check_plan.py --stage plan`, `check_series.py`, or Stage 6 `qa_video.py --verify`}}
- **Open / Deferred Findings & Concepts:** {{Finding IDs and `spine.json` deferred IDs}}
- **Limits & Human Sign-Off:** {{`degraded_diversity`, independence limit, unrun checks, or `HUMAN_GATE_PENDING`}}
