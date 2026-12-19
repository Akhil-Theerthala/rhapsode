# Dual language register guide: ISO 24495-1:2023 and ASD-STE100

Every lesson uses two distinct registers. Never blend them inside the same block. Tag every block explicitly in HTML (`data-register="plain"` or `data-register="ste"`).

## 1. Register A — ISO 24495-1:2023 (Plain language)

**Where to use (`data-register="plain"`):**
- Problem frames, opening scenes, motivations, and "what to watch for" cues
- Causal narrative explanations and step-to-step transitions
- Worked-example context and summary takeaways

**Four governing principles applied to lessons:**

1. **Relevant:** Include only facts that serve the learner's target capability. Cut background padding and filler openers.
2. **Findable:** Write descriptive, point-stating headings in sentence case. Keep paragraphs short (2 to 4 sentences, max 90 words). Use HTML `<table>` elements for 2x2 matrices or multi-column comparisons instead of redrawing tables inside SVG.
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

### Procedural and safety-checklist rules (`procedure`, `recovery`)

1. **Urgency first:** Put life-safety and hardware-protection actions BEFORE diagnostic confirmation (for example, order a 12-lead ECG and give IV calcium BEFORE repeating a blood draw; disconnect sensitive loads BEFORE probing spikes).
2. **Strict single-action atomicity (`1 <li> = 1 sentence = 1 verb`):**
   - **Maximum 20 words per sentence.**
   - Put **exactly ONE sentence** and **exactly ONE imperative action** inside each `<li>`.
   - **Never chain two commands with `and`** (`Hold the dose and check for dehydration` -> split into two sequential `<li>` items!).
   - **Never bundle two alternatives with `, or`** (`Negotiate Net-30 terms, or match inventory buys` -> split into two explicit `If [condition], [command].` items!).
   - **Never pack two `If ...` sentences into one `<li>`** (`If V_FB is 0 V, measure R_top. If R_top is open, replace it.` -> split into two separate `<li>` items!).
3. **Active voice and imperative mood only.** Start with a base action verb (`Measure`, `Hold`, `Calculate`, `Verify`, `Replace`, `Disconnect`, `Give`, `Inspect`). Avoid `-ing` participles (`using`, `creating`, `flowing`) and unapproved verbs (`corrupts` -> `damages`).
4. **Condition FIRST, NEVER trailing.** Place `If ...`, `When ...`, `Before ...`, or `Unless ...` at the START of the sentence (`Before you reconnect the load, verify V_out.`, NOT `Verify V_out before reconnecting the load.`).
5. **Guard every conditional branch explicitly.** If step 3 applies only to an abnormal state, start it with `If ...`. Do not leave follow-on emergency steps unguarded below an `If` step.
6. **Chunking and exact count parity:** Keep each `<ol>` to **at most 7 steps**. Split 8 to 12 steps into 2 or 3 named phases (`Phase 1: Measure baseline`, `Phase 2: Compute new cutoff`). Match any number in a heading ("five-step") to the exact `<li>` count.
7. **No weak modals or filler:** Ban `should`, `might`, `could`, `would`, `try to`, `consider`, `simply`, `easily`, `quickly`, `just`, `please`. Keep articles (`a`, `an`, `the`).

### Warnings, Cautions, and Notes (`warning`)

- **Condition-first applies to Warnings and Cautions too!** Place `Before ...`, `When ...`, or `If ...` at the START of the command, never trailing. Ensure the condition scope matches the exact forbidden action (do not write `"Unless you restore a snapshot, do not edit Raft logs by hand"` if hand-editing logs is *always* forbidden—say `"Never edit Raft log files by hand. Use a verified snapshot to restore a damaged node."`).
- **WARNING (injury / life hazard):** Place immediately before the risky procedure. Name exact command and hazard.
- **CAUTION (equipment / data / calculation hazard):** Place immediately before the risky step. Name exact command and failure.
- **NOTE (supplemental fact only):** Never put commands inside a Note.

### Descriptive rules (`definition`, `feedback`, `answer`)

1. **Maximum 25 words per sentence.** Keep multi-sentence feedback blocks concise (1 to 2 crisp sentences, each `<= 25` words).
2. **One topic per sentence; active voice.** Avoid passive voice and trailing `-ing` participial clauses (`", creating a falsely high reading"` -> `". That leak causes a falsely high reading."`).
3. **Noun clusters <= 3 nouns; one exact name per concept.** Never turn a technical noun into a verb.

## 3. Concrete BAD vs. GOOD rewrites

### Single-Action Atomicity & Splitting `and` / `or` / Multi-Sentence `<li>`

- **BAD (two sentences packed in one `<li>`):**
  > 1. If V_FB reads near 0 V, measure R_top resistance unpowered. If R_top is open, replace it.
- **GOOD (one sentence, one action per `<li>`):**
  > 1. If V_FB reads near 0 V, turn power off and disconnect the input supply. *(Wait—even better, split!)*
  > 1. If V_FB reads near 0 V, disconnect the input supply.
  > 2. Measure R_top resistance across the unpowered divider.
  > 3. If R_top reads open, replace R_top.

- **BAD (compound `and` command inside one `<li>`):**
  > 4. Hold the next ACE inhibitor dose and check for dehydration or extra diuretics.
- **GOOD (atomic steps):**
  > 4. Hold the next ACE inhibitor dose.
  > 5. Check the patient for dehydration or concurrent diuretic use.

- **BAD (unguarded `, or` alternative inside one `<li>`):**
  > 4. Negotiate Net-30 supplier terms to raise DPO, or match inventory buys to confirmed deposits.
- **GOOD (explicit condition-first split):**
  > 4. Request Net-30 credit terms from chip suppliers to raise DPO.
  > 5. If suppliers refuse Net-30 terms, match every parts purchase to a confirmed customer deposit.

### Warnings & Cautions (Condition-FIRST + Exact Scope)

- **BAD (trailing `before` and `when`; ambiguous `unless`):**
  > WARNING: Obtain a 12-lead ECG before you repeat the blood draw when potassium is 6.0 mEq/L or higher.
  > CAUTION: Unless you restore from a verified snapshot, do not force-promote a minority node or edit Raft logs by hand.
- **GOOD (condition first, exact scope, <= 20 words per sentence):**
  > WARNING: When potassium reaches 6.0 mEq/L, obtain a 12-lead ECG first. Do not delay cardiac checks for a repeat draw. High potassium triggers fatal arrhythmia.
  > CAUTION: Never force-promote a minority node or edit Raft log files by hand. Restore damaged nodes from a verified snapshot only.
