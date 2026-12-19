# Dual language register guide: ISO 24495-1:2023 and ASD-STE100

Every lesson uses two distinct registers. Never blend them inside the same block. Tag every block explicitly in HTML (`data-register="plain"` or `data-register="ste"`).

## 1. Register A — ISO 24495-1:2023 (Plain language)

**Where to use (`data-register="plain"`):**
- Problem frames, opening scenes, motivations, and "what to watch for" cues
- Causal narrative explanations and step-to-step transitions
- Worked-example context and summary takeaways

**Four governing principles applied to lessons:**

1. **Relevant:** Include only facts that serve the learner's target capability. Cut background padding and filler openers.
2. **Findable:** Write descriptive, point-stating headings in sentence case. Keep paragraphs short (2 to 4 sentences, max 90 words). Use HTML tables for 2x2 matrices or multi-column comparisons instead of redrawing tables inside SVG.
3. **Understandable:** Use familiar words ("use", not "utilize"; "start", not "commence"). Write in active voice. Introduce technical terms right after their mechanism. Expand every domain acronym on first use.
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
2. **Maximum 20 words per sentence.** One instruction per sentence.
3. **Active voice and imperative mood only.** Start with a base action verb (`Measure`, `Hold`, `Calculate`, `Verify`, `Replace`, `Disconnect`, `Give`).
4. **Condition FIRST, NEVER trailing.** Always place `If ...`, `When ...`, `Before ...`, or `Unless ...` at the START of the sentence (`Before you reconnect the load, verify V_out.`, NOT `Verify V_out before reconnecting the load.`).
5. **Guard every conditional branch explicitly.** If step 3 starts `If the ECG shows changes, give IV calcium.`, and steps 4 and 5 also apply ONLY to acute hyperkalemia, guard them with `If ...` or place them inside a clearly labeled acute sub-procedure (`Procedure B1: Urgent ECG changes` vs `Procedure B2: Normal ECG`).
6. **Chunking and exact count parity:** Keep each `<ol>` to **at most 7 steps**. If a workflow requires 8 to 12 steps, split it into 2 or 3 named phases (`Phase 1: Measure baseline`, `Phase 2: Compute new cutoff`, `Phase 3: Validate`). Ensure any number in a heading ("five-step") matches the exact `<li>` count.
7. **No weak modals or filler:** Ban `should`, `might`, `could`, `would`, `try to`, `consider`, `simply`, `easily`, `quickly`, `just`, `please`. Keep grammatical articles (`a`, `an`, `the`).

### Warnings, Cautions, and Notes (`warning`)

- **Condition-first applies to Warnings and Cautions too!** Place `Before ...`, `When ...`, or `If ...` at the START of the command, never trailing at the end.
- **WARNING (injury / life hazard):** Place immediately before the risky procedure. Name the exact command and hazard.
- **CAUTION (equipment / data / calculation hazard):** Place immediately before the risky step. Name the exact command and failure.
- **NOTE (supplemental fact only):** Never put commands inside a Note.

### Descriptive rules (`definition`, `feedback`, `answer`)

1. **Maximum 25 words per sentence.** Split multi-part recall model answers into 2 to 3 short sentences (never one 40-word sentence).
2. **One topic per sentence; active voice.** Avoid passive participles (`released by`, `were truncated`).
3. **Noun clusters <= 3 nouns; one exact name per concept.** Never turn a technical noun into a verb.

## 3. Concrete BAD vs. GOOD rewrites

### Warnings & Cautions (Condition-FIRST!)

- **BAD (trailing `before` and `when` conditions):**
  > WARNING: Obtain a 12-lead ECG before you repeat the blood draw when potassium is 6.0 mEq/L or higher. High potassium triggers fatal cardiac arrhythmia.
- **GOOD (condition first, <= 20 words per sentence):**
  > WARNING: When potassium reaches 6.0 mEq/L, obtain a 12-lead ECG first. Do not delay cardiac checks for a repeat blood draw. High potassium triggers fatal arrhythmia.

- **BAD (trailing `unless` condition):**
  > CAUTION: Do not edit Raft log files by hand unless you restore from a verified snapshot.
- **GOOD (condition first, direct command):**
  > CAUTION: Unless you restore from a verified snapshot, do not edit Raft log files by hand. Manual edits break log matching and corrupt data.

### Branching Emergency Procedure (Urgency-FIRST + Explicit `If` Guards!)

- **BAD (diagnostic draw before emergency stabilization; unguarded acute steps):**
  > 1. Order a 12-lead ECG.
  > 2. Repeat the blood draw to rule out hemolysis.
  > 3. If the ECG shows changes, give IV calcium immediately.
  > 4. Give IV insulin with dextrose to shift potassium inside cells.
- **GOOD (urgency first, every acute branch explicitly guarded, <= 20 words each):**
  > 1. Order an immediate 12-lead electrocardiogram (ECG) to check for peaked T waves.
  > 2. If the ECG shows changes, give IV calcium first to stabilize the heart membrane.
  > 3. If the ECG shows changes or potassium reaches 6.0 mEq/L, give IV insulin with dextrose.
  > 4. If urgent potassium removal is required, give a loop diuretic or potassium binder.
  > 5. After immediate heart safety is confirmed, repeat the blood draw without a tight tourniquet.
