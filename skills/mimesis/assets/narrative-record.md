# Mimesis narrative record: {{Title}}

## Run options

- **Effort:** {{low, medium, or high. Uses Parable's content scope. Sets no video length limit.}}
- **Rhapsode depth:** {{Per-concept depth used for Tier C or content expansion, or not applicable}}
- **Content tier:** {{A, B, or C}}
- **Source paths and SHA-256 hashes:** {{Every supplied resource, verified lesson, ledger, claim record, model export, and verification file}}
- **Input status:** {{Verified, provisional, or unverified with the reason}}
- **Learner and prior knowledge:** {{Who the video is for and what they already know}}
- **Purpose:** {{What the lesson is for and how the learner will use it}}
- **Format:** {{Width, height, and fps. Default 1920 by 1080 at 30 fps}}
- **Narration:** {{off, or elevenlabs with the user-named .env path, model, and settings. The voice profile or voice ID is recorded in Stage 4.}}
- **Captions:** {{Always delivered. Burned-in captions plus sidecar SRT}}
- **Render intent:** {{Preview only, or explicit render request and output path}}
- **Output path:** {{Default `videos/<slug>.mp4`}}
- **Run folder:** {{Default `.mimesis/<slug>/`}}

## Source coverage matrix

Effort does not cap length. Cover every core insight from every supplied resource at every effort. List non-core deferrals with a reason and put a material boundary on screen.

| Insight ID | Resource and section | Core insight | Prerequisite | Chapter | Scene or line range | Check line | Status |
|---|---|---|---|---|---|---|---|
| {{I01}} | {{Source}} | {{Core insight or skill}} | {{Prerequisite insight}} | {{CH01}} | {{S01-L01 to S01-L03}} | {{S01-L03}} | {{core, deferred, or boundary}} |

- **Coverage total:** {{Core insights covered out of total core insights across supplied resources}}
- **Plan registries:** {{Copy each insight ID into `plan.json.insights` with status `core` or `deferred`, and map core IDs through `chapters[].insightIds`. Give every deferred insight a reason.}}
- **Deferred non-core content:** {{Items left out and why each is non-core, or none}}

## Claim and source contract

- **Claim authority:** {{Ledger path and claim record paths}}
- **Registries in plan.json:** {{Insight IDs, promises, claims, ledger IDs, and source IDs used by the plan}}
- **Added claims:** {{New factual claims with source and verification plan, or none}}
- **Content defects returned to Rhapsode:** {{Defect, affected claim, and owner, or none}}

## Learner, objective, and through-line

- **Through-line:** {{One sentence that connects every chapter}}
- **Learning objective:** {{What the learner can explain, predict, or do after watching}}
- **Central question:** {{One answerable question that drives the video}}
- **Opening frame:** {{Concrete puzzle, then one-sentence overall frame before any case applies it}}
- **Promise and payoff:** {{What the opening promises and where the video delivers it}}
- **Starting misconception:** {{The likely wrong model in the learner's words}}
- **Stakes:** {{What changes if the learner answers the question correctly}}

## Chapter map

Each chapter owns one main idea, one question, one Feynman cycle, and at least one check line. A long lesson may have many chapters. Split into parts only when comprehension benefits, with one complete plan per part.

| Chapter | Title | Question | Main idea | Feynman cycle beats | Scenes | Check line IDs |
|---|---|---|---|---|---|---|
| {{CH01}} | {{Title}} | {{Question}} | {{Main idea}} | {{Case, model, test, rule, check}} | {{S01, S02}} | {{S01-L03}} |

## Feynman fit and claim audit

| Fit check | Yes or no | Evidence or adjustment |
|---|---|---|
| A phenomenon or surprising contrast exists | {{Yes or no}} | {{Concrete case}} |
| One traceable mechanism or invariant carries the chapter | {{Yes or no}} | {{Mechanism or invariant}} |
| Prerequisites support a concrete anchor | {{Yes or no}} | {{Known background or bridge}} |
| An honest boundary or failure case exists | {{Yes or no}} | {{Limit or contrast}} |
| Uncertainty is bounded and worth stating | {{Yes or no}} | {{What remains open}} |
| A wrong first guess can be corrected on screen | {{Yes or no}} | {{Prediction and repair}} |

- **Fit decision:** {{Full cycle, compressed cycle, or direct formal instruction, with the reason}}
- **Claim audit:** {{Each adapted explanation labeled stable principle, dated illustration, simplified model, or contested claim}}
- **Correction or version card:** {{Source edition, assumptions, known correction, and current source, or none}}

## Narrative decisions

| Decision | Choice | Reason |
|---|---|---|
| Narrative spine | {{Contrasting cases, failure and repair, worked example, historical discovery, design challenge, or another spine}} | {{Why this is the lightest spine that serves the objective}} |
| Rejected alternative | {{A serious alternative spine}} | {{Why it loses}} |
| Opening promise and payoff | {{Promise and the chapter check or line that delivers it}} | {{Why the payoff is earned}} |
| Definition order | {{What is operational before naming, and when each formal term arrives}} | {{Why reasoning never uses an undefined term}} |
| Scope boundary | {{What the video leaves open or defers}} | {{Why that cut protects the objective}} |
| Fidelity rule | {{How simplification, analogy, and uncertainty are labeled}} | {{Where the model stops being true}} |
| Emotional arc | {{Curiosity, tension, insight, and return to evidence}} | {{Where tension comes from a real constraint}} |

## Procedures and memory aids

- **Procedure card:** {{Named repeatable method, worked trace, decision rule, or none}}
- **Persistent reference panel:** {{What concise rules, notation matrix, or formula stay visible, and its continuity entity ID}}
- **Rejected representation:** {{A visual representation considered and why the chosen anchor makes the invariant clearer}}

### Notation contract

Use when a symbol, formula, direction, or concept appears in more than one notation. Every rendered label must match one row.

| Symbol or pattern | Notation | Formal meaning | Spoken wording | On-screen label | Evidence |
|---|---|---|---|---|---|
| {{Symbol}} | {{Notation A, Notation B, formula, or other}} | {{Exact formal meaning}} | {{Exact spoken phrase}} | {{Exact label}} | {{claim:ID, ledger:ID, or source:ID}} |

### Promise ledger

Every spoken or on-screen promise names its delivering line IDs. Mirror each row in `plan.json.promises` with `spokenBy` and later `deliveredBy` line IDs.

| Promise ID | Promise | Spoken by line | Delivered by line IDs | Verification |
|---|---|---|---|---|
| {{P01}} | {{We will finish with a check}} | {{S01-L03}} | {{S04-L03 to S04-L05}} | {{check role and scene}} |

## Provisional time budget

Runtime is derived from the content, spoken words, holds, and measured audio. No effort band or preset target limits it.

| Segment | Chapter | Line range | Content required | Hold allowance | Provisional seconds |
|---|---|---|---|---|---|
| {{S01}} | {{CH01}} | {{S01-L01 to S01-L04}} | {{Core insights and check}} | {{Lead-ins, prediction pauses, end hold}} | {{Seconds}} |

- **Provisional total:** {{Sum of segment seconds and holds from the script}}
- **Pool of checks:** {{Check lines and their hold budget. Each check line needs at least 3 seconds of hold.}}

## Hard checks

- [ ] Every core insight from every supplied resource appears in the coverage matrix or has a non-core reason.
- [ ] Each chapter has one main idea, one Feynman cycle, and a check line with at least 3 seconds of hold.
- [ ] The opening gives a concrete entry point, then the overall frame before any case.
- [ ] No line asks the learner to reason with an undefined term.
- [ ] Tension comes from a real discrimination, constraint, or failed prediction.
- [ ] Every simplification, analogy, and contested claim has a label and a limit.
- [ ] Every promise in the promise ledger maps to real line IDs.
- [ ] Every cross-notation symbol appears in the notation contract.
- [ ] Every extraneous detail fails the removal test.

## Critique log

Record the critic for every round. Withhold the author's reasoning from a fresh-context critic. A must-fix finding needs a source, calculation, or check as evidence.

| Round | Critic | Finding ID | Severity | Target | Evidence | Resolution |
|---|---|---|---|---|---|---|
| {{1}} | {{Self-critique, fresh context, model name, Parable, or user}} | {{F01}} | {{must-fix, should-fix, or optional}} | {{S01-L03, CH01, I01, or S02}} | {{Source, calculation, or check}} | {{Fixed, rejected with reason, deferred, or open}} |

## Open risks

{{Coverage, fidelity, timing, narration, notation, or continuity risks that later stages must watch}}
