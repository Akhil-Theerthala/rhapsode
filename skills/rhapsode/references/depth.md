# Choose depth and entry profile

Target rigor (`depth`) and starting scaffolding (`entry_profile`) are **two independent controls**:

- **`depth` (`low` | `medium` | `high`)** sets the **target cognitive rigor** (Webb Depth-of-Knowledge, DOK 1–4 / Hess Cognitive Rigor Matrix) that the learner should reach by the end of the lesson.
- **`entry_profile` (`novice` | `practitioner` | `advanced`, optional)** sets the **starting scaffolding and prerequisite ramp** to prevent both novice cognitive overload and expert **expertise reversal** (Kalyuga et al., 2003). When omitted, infer `entry_profile` from the user's request and supplied materials and record it in the lesson plan.

Depth changes the cognitive work, never how often a point is restated. Cover **100% of essential concepts in the supplied scope** at every depth—apply zero silent Pareto cuts. Defer a concept only when the user explicitly requests a time-boxed or exam-triage subset, and list every deferred concept with its `deferReason` in `spine.json` and the lesson's visible boundary section.

## Target rigor by `depth`

When the request omits `depth`, choose the smallest level that supports the stated use and record the choice and boundary visibly. Some secondary concepts may take a lighter treatment inside a deeper lesson.

| Decision | `low` (Target DOK 1–2) | `medium` (Target DOK 2–3) | `high` (Target DOK 3–4) |
|---|---|---|---|
| **Learner action** | Explain what each concept means, how concepts relate, and apply to straightforward cases | Trace mechanisms by hand, distinguish confusable cases, and select/apply methods on fresh problems | Derive results, implement procedures, evaluate trade-offs, or diagnose non-routine failures |
| **Math and algorithms** | Show behavior with 2–3 numbers or a concrete visual; omit derivations and proofs | Concrete trace plus backward-faded step completion before general statements | Formal notation, assumptions, concrete + symbolic traces, backward-faded derivations, and failure limits |
| **Practice & interleaving** | Targeted constructive checks (Two-Tier for `REFUTATION_POE` concepts); procedures optional | Fresh-case checks, diagnostic checklist, and at least one interleaved discrimination set | Verification/diagnosis checklist, spaced retrieval callbacks, and interleaved fault-diagnosis checks |
| **Constructive widgets (ICAP >= C)** | One widget with a Constructive Wrapper (predict-commit-test or target-constraint challenge) | Two focused constructive widgets or one linked workbench requiring prediction, synthesis, or fault induction | Two or three constructive widgets across key stages, including a boundary or fault-induction case |
| **Minimum explanatory figures** | 2 | 2 | 3 |
| **Minimum MCQ / Two-Tier checks** | 2 | 2 | 3 |
| **Minimum written recalls / faded tasks** | 1 | 1 | 2 |

Treat counts as minimum coverage rather than quotas for filler. Unguided ICAP Active sliders without a constructive task wrapper do not satisfy the widget requirement.

## Calibrate scaffolding to `entry_profile`

Keep `entry_profile` orthogonal to `depth`—a `novice` can target `low` or `high`, and an `advanced` reader can request `high` mastery without elementary arithmetic ramps.

| `entry_profile` | Assumed baseline | Prerequisite ramp | Grounding & example pacing |
|---|---|---|---|
| **`novice`** | Literacy + basic arithmetic (or zero assumed subject jargon) | Connected prerequisite ramp for blocking math/concepts; concrete jargon-free anchor before every formalism; label every simplification honestly | Full `WORKED_TO_FADED` progression; guided `REFUTATION_POE` or `DIRECT_GROUNDING`; reserve open-ended Productive Failure until basic schemas are built |
| **`practitioner`** *(default when sources assume baseline fluency)* | Familiar with adjacent-field notation and core terms; missing target mechanism or edge cases | Inline 1–2 sentence refreshers only for blocking gaps | Favor `CONTRASTING_CASES`, `REFUTATION_POE` (when a genuine misconception exists), and compact backward-faded traces |
| **`advanced`** | Domain-fluent; wants fast formal precision, derivations, edge cases, and failure diagnosis | Omit elementary notation and arithmetic ramps; state assumptions concisely | Open directly with formal invariants, `CONTRASTING_CASES` / bounded Productive Failure, and DOK 3–4 fault diagnosis; skip routine full worked examples to prevent expertise reversal |

## Connect prerequisites cleanly

Record every missing prerequisite in `spine.json` with an explicit `requires` edge to the concept it unlocks. Explain a brief prerequisite inline in 1–2 sentences, or group related prerequisites into a tight ramp when `entry_profile` is `novice`. Return to the main concept as soon as the prerequisite does its job, and delete any prerequisite that no taught concept depends on (`validate_spine.py` flags unused prerequisites). Keep textbook chapter numbers, slide numbers, and source file names in `spine.json` metadata rather than learner-facing prose.
