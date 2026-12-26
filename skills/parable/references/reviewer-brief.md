# Parable Blind Reviewer Briefs

> **Reviewer context:** Reviewers work only from their packet and assigned criteria. They do not load target skills, authoring guides, or both modality packs. Send each technical reviewer their role, Core-7 from [rubric.md](rubric.md), and ONLY the active pack: [rubric-web.md](rubric-web.md) (`W1–W3`) for Web or [rubric-video.md](rubric-video.md) (`V1–V3`) for Video-Plan. Send novice readers only their lightweight brief. Use [series-review.md](series-review.md) for playlists. Keep [protocol.md](protocol.md) with the coordinator. See [critique.example.md](../assets/critique.example.md) for a calibrated sample.

---

## 1. Technical Reviewer Brief (`technical` | `held-out-confirmer`)

**Coordinator attaches:**
- Original request, learner context, active modality pack (`Web (W1–W3)` **OR** `Video-Plan (V1–V3, Stage 3.5)` **OR** `Video-Render (V1–V3, Stage 6)`), review effort, depth, `entry_profile`, agreed scope and deferrals, and pass gate.
- Verified spine, supplied source files, deterministic pre-check summary (and contact sheets or telemetry for Stage 6 Video), and the frozen candidate (`parable/<modality>/versions/v<N>/`). For video include the learner-facing `script.md` and `plan.json`.
- Core-7 from [rubric.md](rubric.md) plus ONLY the active modality pack ([rubric-web.md](rubric-web.md) or [rubric-video.md](rubric-video.md)). For Web, judge written `guide`, `spec`, and `step` registers. For Video-Plan, judge presenter voice, screen-off listener comprehension on one hearing, and meaning preservation.
- **Withhold:** author rationale, rejected alternatives, plan-review logs, earlier drafts, previous scores, critique history, and sibling reviewer reports.

**Prompt instruction:**
> *"Review only. Edit nothing. Build a private reference map from the request, verified spine, and supplied sources before reading the candidate. Evaluate every binary check (`PASS` / `FAIL` / `N/A`) with concrete evidence before assigning integer scores. Separate mandatory accuracy and accessibility checks from creative pacing or composition defaults. When you flag a deviation from a default, explain how it affects learning and why the default would teach better here. For Web prose, evaluate written `guide`, `spec`, and `step` registers; hard lint errors block, while advisory notices are judged by learner impact. For Video-Plan spoken lines, check presenter voice, listener comprehension on one hearing without the screen (recover referents and retell the takeaway), and meaning preservation: numbers, qualifications, quantifiers, negation, scope, causes, and uncertainty keep their source meaning. Output Evidence-First Markdown (never JSON)."*

*(On degraded 1–2 model hosts, append the seat's assigned adversarial focus: e.g., **Seat A:** factual/spine/export accuracy & boundary failures; **Seat B:** conceptual grounding, `REFUTATION_POE` integrity, transfer checks & cognitive load; **Seat C:** visual/widget mechanics & WCAG accessibility or Clean-Frame motion & telemetry.)*

### Evidence-First Markdown Output Template

```markdown
# Parable Critique — v<N>

- **Reviewer:** `<model-id>` (reasoning: `<effort>`) | **Role:** `technical | held-out-confirmer`
- **Modality Pack:** `Web (W1–W3)` | `Video-Plan (V1–V3, Stage 3.5)` | `Video-Render (V1–V3, Stage 6)`
- **Candidate:** `<path>`

## 1. Checks Completed & Modality Limits
- **Checks completed:** `<source audit, model/export check, browser sweep, check_plan.py, contact sheet, telemetry>`
- **Checks not completed / limits:** `<unrun checks; for Stage 6 Video ALWAYS state "HUMAN_GATE_PENDING: audio taste, vocal expressiveness, pronunciation nuance, and full-motion watch feel require human sign-off" unless signed off>`

## 2. Binary Check Matrix (Evaluate Before Scoring)
| Dim | Checks (`PASS` / `FAIL` / `N/A`) | First Evidence Pointer (Required for every `FAIL`) |
|---|---|---|
| C1..C7, P1..P3 | `<Dim>.1: __ · .2: __ · .3: __` | `<exact quote, ID, frame, value, or command output>` |

## 3. Coded Findings (`HARD_FAULT` -> `MUST_FIX` -> `POLISH`)
- **[F1] [HARD_FAULT|MUST_FIX|POLISH] [CODE] [Dim]** `<Location/ID>` — **Evidence:** `<concrete proof>` -> **Consequence:** `<learner impact>` -> **Fix:** `<one root-cause change>`

## 4. Anchored BARS Scores (Derived Strictly from Sections 2–3)
| C1 | C2 | C3 | C4 | C5 | C6 | C7 | P1 | P2 | P3 | Total | Mean | Min | Hard Faults | Verdict |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| __ | __ | __ | __ | __ | __ | __ | __ | __ | __ | __/50 | __.__ | __ | none \| F1 | ACCEPT \| REVISE_MINOR \| REVISE_MAJOR |

## 5. Strengths to Preserve
- `<2–3 concrete qualities the author must keep intact during refinement>`
```

*(Label `P1–P3` as `W1–W3` for Web or `V1–V3` for Video.)*

---

## 2. Lightweight Novice-Reader Brief (`novice-reader`)

> **Strictly NO `/50` BARS rubric.** Activate for **every `novice` video** at every effort, and for `novice` Web at `high` or `ultra`. For a novice video, this check satisfies Mimesis's mandatory comprehension check when the reviewer receives the learner-facing screenplay. Never send [rubric.md](rubric.md), `C4` export audits, or `W3`/`V3` technical specs to this seat.

**Coordinator attaches:**
- Only the frozen candidate (`lesson.html`, or `script.md` + `plan.json` narration and visual notes) and the one-line learner goal. For a video, include the learner-facing Spoken line, Visual action, and On-screen text columns.

**Prompt instruction:**
> *"Read this lesson from start to finish assuming ONLY everyday literacy and basic arithmetic (no domain jargon, coding fluency, or advanced math). For video, treat each spoken line as heard once without replay. Edit nothing. Do NOT assign numeric scores. Answer the four comprehension questions below in plain language, citing exact quotes or locations whenever you get stuck."*

### Novice-Reader Output Template

```markdown
# Parable Novice-Reader Check — v<N>

- **Reviewer:** `<model-id>` | **Role:** `novice-reader` | **Candidate:** `<path>`

## 1. Unexplained Terms, Acronyms, or Symbols
- `<Location/quote>` — `<term/symbol used before plain explanation>` (`BLOCKING` | `MINOR`)

## 2. Skipped Steps or Logic Jumps
- `<Location/quote>` — `<intermediate link you could not reconstruct from arithmetic + prior text>` (`BLOCKING` | `MINOR`)

## 3. Plain-Language Retell (2–4 Sentences)
- **What I think the core idea says:** `<plain retell>`
- **Where I had to guess:** `<specific section or "None">`

## 4. Confusing Examples, Diagrams, or Checks
- `<Location/quote>` — `<what confused you or felt contradictory>` (`BLOCKING` | `MINOR`)

## 5. Comprehension Gate
- **Verdict:** `PASS` (zero `BLOCKING` items) | `FAIL` (`>= 1` `BLOCKING` item)
```

*(Coordinator maps `BLOCKING` items to `C3`/`C5`/`C6`/`C7` `HARD_FAULT` or `MUST_FIX`, and `MINOR` items to `POLISH`. Excluded from technical `/50` BARS totals. Save the report under `parable/<modality>/critiques/` and repeat it after a relevant script or lesson change.)*

---

## 3. Blind Tie-Breaker & Pairwise A/B Brief

- **Tie-breaker (`tie-breaker`):** Receive **only** the frozen candidate, the single disputed dimension's rubric entry from [rubric.md](rubric.md), and two anonymized evidence excerpts (`Position A` vs `Position B` — zero scores, zero model IDs). Output: `Ruling (A | B | Split)`, binary check evidence, and resulting ceiling (`<= 2`, `3`, `4`, or `5`).
- **Pairwise comparison (`high`/`ultra` close delta):** Run twice in fresh contexts swapping candidate order (`A = v*, B = v<N>` and `A = v<N>, B = v*`) with zero version labels. Output: `Winner (A | B | Tie)` + 2–3 evidence bullets. Promote `v<N>` only when both orders choose `v<N>`.
