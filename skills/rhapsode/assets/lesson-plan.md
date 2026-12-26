# Lesson plan: {{Title}}

- **Canonical spine:** `.lesson/{{slug}}/spine/spine.json` (revision `{{N}}`, verified by Episteme)
- **Model exports:** `.lesson/{{slug}}/spine/exports.json`
- **Live HTML path:** `.lesson/{{slug}}/html/lesson.html` (promote the verified `html/v<N>/draft.html` here)
- **Manifest:** `.lesson/{{slug}}/manifest.json` (`modalities.html.activeVersion: "v<N>"`, `spineRevision: {{N}}`)

Keep the concept ledger, prerequisite DAG, symbols, source SHA-256 digests, and atomic claim records inside `spine.json` alone—reference them by ID (`K01`, `SYM01`, `C01`, `SRC01`) below instead of duplicating tables.

## Destination and controls

- **Expected outcome & intended use:** {{What the learner should explain or do, and how they will use the lesson. Use intake answers or provisional assumptions}}
- **Learner, `entry_profile`, and concrete baseline:** {{`novice` | `practitioner` | `advanced` — what the learner already knows or can do, with one concrete topic example}}
- **Current status & remaining gap:** {{What feels fuzzy or blocks the learner now, and what the lesson must close}}
- **Target `depth` (Webb DOK):** {{`low` (DOK 1–2) | `medium` (DOK 2–3) | `high` (DOK 3–4) and why it fits the expected outcome}}
- **Overall frame:** {{Compact framing of what the topic covers, its process, and exclusions—placed before any case study}}
- **Delivery format:** {{Standalone HTML lesson (`lessons/{{slug}}.html`), PDF, document, or slides}}
- **Visible scope & deferral note:** {{Covered concepts, assumed baseline, unresolved source gaps, and any user-requested deferred `K*` IDs}}

## Section sequence (single teaching home per concept)

| Section | Home concept IDs | Grounding pattern | Model values & bound claims | Display / Constructive widget | Check / Retrieval callback |
|---|---|---|---|---|---|
| {{S1}} | {{`K01`, `K02`}} | {{`REFUTATION_POE` \| `CONTRASTING_CASES` \| `WORKED_TO_FADED` \| `DIRECT_GROUNDING`}} | {{`values.*`, `C01`}} | {{Figure or ICAP >= C widget wrapper}} | {{Fresh check or spaced callback}} |

## Constructive practice plan (ICAP >= Constructive)

- **Constructive widget wrappers:** {{Widget ID, wrapper type (Predict-Commit-Test / Target-Constraint / Fault-Induction / Faded-Step), and `test_vectors` covered}}
- **Two-Tier & MCQ checks:** {{Concept IDs, fresh legal-origin states from `exports.json`, 3–4 plausible misconceptions (Two-Tier required for every `REFUTATION_POE` concept)}}
- **Written recall & backward-faded tasks:** {{Concept IDs, faded steps or fresh diagnosis prompt, rubric criteria}}
- **Spaced retrieval & interleaved set:** {{Later-section callback without re-explanation + interleaved discrimination check mixing 2–4 confusable `K*` IDs}}

## Build handoff (Web Adapter)

- **Prose registers (`lexis`):** {{Blocks tagged `data-register="guide"` vs `data-register="spec"` / `"step"`}}
- **Visual identity (`frontend-design`):** {{Reading flow, constructive interaction states, WCAG 2.2 AA & reduced-motion constraints}}
- **Diagrams & physical models (`diagram-design` / `anatomy`):** {{Target concept IDs, exact states to compare, model equations; record settled tokens in `spine.json::visualHandoff` if companion video is planned}}
- **Format skill (if non-HTML):** {{`pdf`, `docx`, `pptx`, `xlsx`, `canvas-design`, or `web-artifacts-builder`}}

## Verification log (Three Gates)

- **Gate 1 (Spine & Runtime Parity):** {{Episteme revision and review status, `validate_spine.py --html` exit code, `P1` test-vector parity, HTML `data-claim` binding check}}
- **Gate 2 (Static HTML & Prose):** {{`check_lesson.py` exit code, hard Lexis errors, reviewed `--pedantic` advisories and glossary alias flags, manual single-teaching-home and delete-test pass}}
- **Gate 3 (WCAG 2.2 Browser Sweep B1–B9):** {{Screenshots (`320x568`, `375x812`, `1280x800`), offline/console result, widget parity, contrast, keyboard/focus, 24x24 px targets, reduced motion, live regions, no-JS & print}}
