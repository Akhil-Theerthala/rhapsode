# Parable Series Review

Use this review for an Epos playlist, after all episode plans exist and before narration or rendering. It checks the series as a teaching sequence. Episode reviews still check each episode against its own modality pack.

## Inputs

Give the series reviewer:

- The series manifest `.lesson/<series-slug>/series.json`.
- The shared verified spine `spine.json`, `exports.json`, and `review.json`.
- The final learning goal and agreed scope.
- `entry_profile`, `depth`, and review effort.
- Every episode plan and script, plus the assigned `primaryConceptIds`, `recallConceptIds`, and prerequisites.
- Deterministic results from `check_series.py` and each episode's `check_plan.py --stage plan`.

Withhold author rationale, rejected alternatives, previous scores, and critique history. Reviewers judge the current series candidate only. Reviewers work from these inputs and the series checks without loading authoring skills.

## Series severity and gate

Use the same severities as individual reviews: `HARD_FAULT`, `MUST_FIX`, `POLISH`. Use the same acceptance rule in [effort.md](effort.md): zero confirmed `HARD_FAULT`, zero open `MUST_FIX`, and all required series checks `PASS`.

## Series checks

| ID | Check | Pass criterion | Blocking defect |
|---|---|---|---|
| **SR1** | Prerequisites across episodes | Every prerequisite is taught earlier in the series or listed in `entryState`; recall references only earlier concepts; no episode depends on a later one | A concept is used or tested before its teaching home (`HARD_FAULT` when reasoning breaks; otherwise `MUST_FIX`) |
| **SR2** | Concept ownership and non-repetition | Each core concept has one primary teaching episode; later episodes use short recall prompts or fresh applications, not full retelling | Duplicate primary teaching, repeated full explanation, or a concept with no primary episode (`MUST_FIX`; silent omission is `HARD_FAULT`) |
| **SR3** | Difficulty progression | Episode order rises smoothly for the declared `entry_profile` and `depth`; each episode's scope matches its assigned outcome and examples; jumps name and supply their prerequisites | Unexplained difficulty jump or episode scope drift (`MUST_FIX`) |
| **SR4** | Promises and final learning goal | Every series-level promise and open loop pays off in a named episode; completed scope covers every core concept; the last episode reaches the final learning goal | Unresolved promise, missing core concept, or playlist that does not reach the stated goal (`MUST_FIX`; false coverage is `HARD_FAULT`) |
| **SR5** | Shared conventions and production state | Shared notation, examples, visual rules, pronunciation, and narrator choices are consistent; manifest paths and completion states match real outputs; stale or provisional episodes are labelled | Conflicting conventions or false completion claim (`MUST_FIX`) |

## Finding format

Each finding states:

`[ID] [HARD_FAULT|MUST_FIX|POLISH] [CODE] [Check] target episode or manifest field — evidence — learning consequence — required fix`

Use codes `ORDER` for prerequisite faults, `LOAD` for repetition, `SCOPE` for missing or extra scope, `GROUND` for weak or missing examples, `FACT` for unsupported claims, and `PACING` for series rhythm. For any deviation from a pacing or composition default, explain how it affects learning before treating it as a defect.

## Output and record

Save `.lesson/<series-slug>/parable/series/series-review.md`:

```markdown
# Parable Series Review — <series title>

- **Series manifest:** `.lesson/<series-slug>/series.json`
- **Shared spine revision:** `<revision>` (`<sha256>`)
- **Reviewer:** `<model>` (`<role>`)
- **Effort:** `<review effort>` | **Entry profile:** `<profile>` | **Depth:** `<depth>`

## Checks
| Check | Result | Evidence |
|---|---|---|
| SR1 Prerequisites | PASS/FAIL | ... |
| SR2 Ownership and repetition | PASS/FAIL | ... |
| SR3 Difficulty progression | PASS/FAIL | ... |
| SR4 Promises and final goal | PASS/FAIL | ... |
| SR5 Conventions and production state | PASS/FAIL | ... |

## Findings
- `[F1] [SEVERITY] [CODE] [Check] <target>` — Evidence: ... → Consequence: ... → Fix: ...

## Series Verdict
- **HARD_FAULT:** `<count>`
- **Open MUST_FIX:** `<count>`
- **Verdict:** `ACCEPT` | `REVISE`
```

When findings close, record the resolution and re-run the series review on the revised manifest and affected plans. Update the series review path in every episode entry.
