# Parable Iteration Log: {{Title}}

## Run Configuration

- **Request:** {{Topic, learner, purpose, and target deliverable}}
- **Modality Pack:** {{Web (W1–W3) | Video-Plan (V1–V3, Stage 3.5) | Video-Render (V1–V3, Stage 6)}}
- **Effort / Depth / Entry Profile:** {{low|medium|high|ultra}} / {{low|medium|high}} / {{novice|practitioner|advanced}}
- **Review Strategy:** {{council | advisor | self-critique}}
- **Author Model:** `{{model-id}}`
- **Reviewer Models:** {{Exact model IDs + reasoning effort; novice-reader and held-out confirmer seats when active}}
- **Research Ceiling / Budget / Gate:** {{From effort.md or user override}}
- **Workspace & Manifest:** `.lesson/{{slug}}/` · `manifest.json` (`activeVersion: {{vN}}`, `spineSha256: {{hash}}`)
- **Checkpoint:** `.lesson/{{slug}}/parable/checkpoint.md`

## Plan Reviews

| Stage | Reviewers | `HARD_FAULT` / `MUST_FIX` IDs | Resolution | Result |
|---|---|---|---|---|
| {{1..4}} | {{Models}} | {{IDs or None}} | {{Change applied}} | {{Pass | Fail}} |

## Version History & Regression Guard

| Version | Trigger | `spineSha256` | Deterministic Gates | Mean | Min Dim | Unresolved `HARD_FAULT` | Regression Guard | `manifest.json` |
|---|---|---|---|---:|---:|---:|---|---|
| `v0` | Initial build | `{{hash}}` | {{Pass | Fail}} | {{0.00}} | {{Dim: score}} | {{0}} | Baseline | `active` |

## Evidence-First Score Record (`P1–P3` = `W1–W3` Web or `V1–V3` Video)

| Ver | Rd | Reviewer (Role) | C1 | C2 | C3 | C4 | C5 | C6 | C7 | P1 | P2 | P3 | Total | Mean | Min | Hard Faults |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `v0` | 1 | `{{model}}` | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}}/50 | {{0.00}} | {{0}} | {{none | IDs}} |

## Adjudications (`>= 2 pt` Spreads & `HARD_FAULT` Checks)

| Ver | Dim / ID | Spread / Claim | Adjudication Step (1: Oracle · 2: Evidence · 3: Tie-Break/User) | Ruling & Evidence |
|---|---|---|---|---|
| {{vN}} | {{Dim/ID}} | {{e.g., 3 vs 5}} | {{Step 1|2|3}} | {{Confirmed | Dismissed | Escalated + proof}} |

## Round Decisions

### Round {{N}} on `v{{N}}`

- **Critiques:** {{Paths under `.lesson/<slug>/parable/critiques/`}}
- **Confirmed `HARD_FAULT`s:** {{None, or ID + `[CODE]` + resolution/evidence}}
- **Findings Triage:**
  - `[F1]` `[SEVERITY]` `[CODE]` `[Dim]` `{{location}}` — {{accepted | rejected | deferred}}: {{reason/evidence}}
- **Protected Strengths:** {{Strengths carried into refinement brief}}
- **Refinement / Rollback:** {{Changes linked to finding IDs, surgical merge, rollback to `v*`, or "No refinement needed"}}

## Final Decision

- **Selected Version (`activeVersion`):** `{{vN}}` → `{{delivered path}}`
- **Status:** {{Verified | Provisional | Threshold not met}}
- **Basis:** {{Gate pass, confirmation council result, or lexicographic `v*` selection}}
- **Deterministic Evidence:** {{`validate_spine.py`, `check_lesson.py` + WCAG browser sweep, or `check_plan.py` + `ffprobe`/`ebur128`/contact sheet}}
- **Open / Deferred Findings & Concepts:** {{Finding IDs and `spine.json` deferred IDs}}
- **Limits & Human Sign-Off:** {{Self-critique/reduced-council limits, unrun checks, or `HUMAN_GATE_PENDING` for Video audio taste & watch feel}}
