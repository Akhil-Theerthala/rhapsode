# Dual language register guide: ISO 24495-1:2023 and ASD-STE100

Every lesson uses two distinct registers. Never blend them inside the same block. Tag every block explicitly in HTML (`data-register="plain"` or `data-register="ste"`).

## 1. Register A — ISO 24495-1:2023 (Plain language)

**Where to use (`data-register="plain"`):**
- Problem frames, opening scenes, motivations, and "what to watch for" cues
- Causal narrative explanations and step-to-step transitions
- Worked-example context and summary takeaways

**Four governing principles applied to lessons:**

1. **Relevant:** Include only facts that serve the learner's target capability. Cut background padding and filler openers.
2. **Findable:** Write descriptive, point-stating headings in sentence case. Keep paragraphs short (2 to 4 sentences, max 90 words). Use HTML `<table>` elements for matrices or multi-column comparisons instead of redrawing tables inside SVG.
3. **Understandable:** Use familiar words ("use", not "utilize"; "start", not "commence"). Write in active voice. Introduce technical terms right after their mechanism. Expand every domain acronym on its first visible use.
4. **Usable:** Tie every concept directly to a prediction, calculation, or decision.

**Banned AI-slop patterns in Plain language:**
- Zero em dashes (`—`). Use a period or a comma.
- Zero filler vocabulary (`delve`, `crucial`, `pivotal`, `underscore`, `foster`, `showcase`, `landscape`, `vibrant`, `realm`, `testament`, `boasts`, `serves as`, `stands as`, `leverage`, `utilize`, `seamless`, `game-changer`, `fascinating`).
- Zero cliché analogies (`think of it like...`, `molecular scissors`, `water in a pipe`).
- Do not bold mechanical transition words (`**but**`, `**Therefore**`) inside prose.

## 2. Register B — ASD-STE100 (Simplified Technical English)

**Where to use (`data-register="ste"`):**
- Step-by-step procedures (`data-ste-type="procedure"`)
- Failure-recovery and troubleshooting scripts (`data-ste-type="recovery"`)
- Formal term definitions (`data-ste-type="definition"`)
- Warnings, cautions, and notes (`data-ste-type="warning"`)
- Multiple-choice explanatory feedback and recall model answers (`data-ste-type="feedback"`)

### Procedural and Degani-Wiener human-factors checklist rules (`procedure`, `recovery`)

1. **Urgency first & closed human state transitions (Degani & Wiener):**
   - Put life-safety and hardware-protection actions BEFORE diagnostic confirmation.
   - Make every hazardous **state transition** (such as turning power off and discharging stored energy before parts replacement) an **explicit numbered `<li>` step**, never hidden only in a `CAUTION` banner.
   - Record every **input variable** in an earlier numbered step before a later calculation step uses it.
   - Write **only human-executable operator actions** (never instruct a human operator to manually send an internal daemon-only protocol RPC).
2. **Strict single-action atomicity (`1 <li> = 1 sentence = 1 verb`):**
   - **Maximum 20 words per sentence.**
   - Put **exactly ONE sentence** and **exactly ONE imperative action** inside each `<li>`.
   - Split compound `and` commands (`Hold X and check Y`) and alternative `, or` commands (`Do X, or do Y`) into separate steps.
   - Never pack two `If ...` sentences into one `<li>`.
3. **Finite verbs only — ban `-ing` gerund openers:**
   - Start procedural conditions with finite verbs (`Before you approve...`, `Before you give...`, `When you inspect...`), NEVER gerunds (`Before approving...`, `Before giving...`, `When inspecting...`).
   - Start unconditional commands with a base imperative verb (`Measure`, `Hold`, `Calculate`, `Verify`, `Replace`, `Disconnect`, `Give`, `Inspect`). Avoid `-ing` participles (`using`, `creating`, `flowing`).
4. **Condition FIRST, NEVER trailing:** Place `If ...`, `When ...`, `Before you ...`, or `Unless ...` at the START of the sentence. Guard every conditional branch explicitly with `If`.
5. **Chunking and exact count parity:** Keep each `<ol>` to **at most 7 steps**. Split 8 to 12 steps into 2 or 3 named phases. Match any number in a heading ("five-step") to the exact `<li>` count.
6. **No weak modals or filler:** Ban `should`, `might`, `could`, `would`, `try to`, `consider`, `simply`, `easily`, `quickly`, `just`, `please`. Keep grammatical articles (`a`, `an`, `the`).

### Warnings, Cautions, and Notes (`warning`)

- **Maximum 20 words per sentence, single atomic command, finite-verb condition FIRST (`Before you ...`, `When ...`, `If ...`), zero compound `and`/`or` commands.**
- **WARNING (injury / life hazard):** Place immediately before the risky procedure. Name exact command and hazard.
- **CAUTION (equipment / data / calculation hazard):** Place immediately before the risky step. Name exact command and failure.
- **NOTE (supplemental fact only):** Never put commands inside a Note.

### Descriptive rules (`definition`, `feedback`, `answer`)

1. **Maximum 25 words per sentence.** Put **one defined term per `<p>`** (never bundle 4 definitions into one 60-word paragraph). Keep formula scope guards concise or tag them `data-register="plain"`.
2. **Concise recall model answers:** Write 1 to 2 crisp STE sentences (`<= 25` words per sentence; aim for `<= 25` words total when one sentence suffices).
3. **One topic per sentence; active voice; noun clusters <= 3 nouns; one exact name per concept.** Avoid passive voice and trailing `, which` or `-ing` clauses.

## 3. Concrete BAD vs. GOOD rewrites

### Finite-Verb Openers & Atomic `WARNING` / `CAUTION` Blocks

- **BAD (gerund opener + compound `and` command > 20 words):**
  > CAUTION: Before approving any large order, turn input power off and discharge the output capacitor below 1 V so stored energy cannot damage the meter.
- **GOOD (finite verb, condition first, atomic sentences <= 20 words each):**
  > CAUTION: Before you test component resistance, turn input power off. Then discharge the output capacitor below 1 V. Stored energy damages your meter.

### Single-Action Atomicity & Splitting `and` / `or` / Multi-Sentence `<li>`

- **BAD (two sentences packed in one `<li>`):**
  > 1. If V_FB reads near 0 V, measure R_top resistance unpowered. If R_top is open, replace it.
- **GOOD (one sentence, one action per `<li>`):**
  > 1. If V_FB reads near 0 V, disconnect the input supply.
  > 2. Measure R_top resistance across the unpowered divider.
  > 3. If R_top reads open, replace R_top.

- **BAD (compound `and` command and unguarded `, or` alternative):**
  > 4. Hold the next dose and check for dehydration.
  > 5. Request Net-30 supplier terms, or match inventory buys to confirmed deposits.
- **GOOD (atomic steps + explicit condition-first branch):**
  > 4. Hold the next medication dose.
  > 5. Check the patient for dehydration.
  > 6. Request Net-30 credit terms from suppliers.
  > 7. If suppliers refuse Net-30 terms, match every parts purchase to a confirmed deposit.
