# Dual language register guide: ISO 24495-1:2023 and ASD-STE100

Every lesson uses two distinct registers. Never blend them inside the same block. Tag every block explicitly in HTML (`data-register="plain"` or `data-register="ste"`).

## 1. Register A — ISO 24495-1:2023 (Plain language)

**Where to use (`data-register="plain"`):**
- Problem frames and opening scenes
- Motivation and "what to watch for" cues
- Causal narrative explanations and step-to-step transitions
- Worked-example context and summary takeaways

**Four governing principles applied to lessons:**

1. **Relevant:** Include only facts that serve the learner's stated goal. Cut background padding and filler openers ("In today's complex world...").
2. **Findable:** Write descriptive, point-stating headings in sentence case ("An inductor resists sudden current change", never "Overview"). Keep paragraphs short (2 to 4 sentences, max 90 words). Use tables or lists when comparing 3 or more items.
3. **Understandable:** Use familiar everyday words ("use", not "utilize"; "start", not "commence"; "stop", not "terminate"). Write in active voice. Introduce technical terms right after explaining the mechanism they name. Keep one main idea per sentence.
4. **Usable:** Connect every concept directly to a prediction, calculation, or real-world decision the learner will make.

**Banned AI-slop patterns in Plain language:**
- No em dashes (`—`). Use a period or a comma.
- No filler vocabulary: `delve`, `crucial`, `pivotal`, `underscore`, `foster`, `showcase`, `landscape`, `vibrant`, `realm`, `testament`, `boasts`, `serves as`, `stands as`, `leverage`, `utilize`, `seamless`, `game-changer`, `fascinating`.
- No "not just X, but Y", no "it is important to note that", no cliché analogies ("think of it like water in a pipe").

## 2. Register B — ASD-STE100 (Simplified Technical English)

**Where to use (`data-register="ste"`):**
- Step-by-step procedures (`data-ste-type="procedure"`)
- Failure-recovery and troubleshooting scripts (`data-ste-type="recovery"`)
- Formal term definitions (`data-ste-type="definition"`)
- Warnings, cautions, and notes (`data-ste-type="warning"`)
- Multiple-choice explanatory feedback and recall model answers (`data-ste-type="feedback"`)

### Procedural rules (`procedure`, `recovery`)

1. **Maximum 20 words per sentence.** Split any longer step into two numbered steps or two short sentences.
2. **One instruction per sentence.** Never combine two separate actions unless they occur at the exact same moment.
3. **Active voice and imperative mood only.** Begin with a clear base action verb (`Measure`, `Hold`, `Calculate`, `Verify`, `Replace`, `Disconnect`).
4. **Condition or warning BEFORE the action.** Put `If ...`, `When ...`, or `Before ...` at the start of the sentence so the reader checks the condition before acting.
5. **No weak modals or fluff adverbs.** Never write `should`, `might`, `could`, `try to`, `consider`, `simply`, `easily`, `quickly`, `just`, or `please`.
6. **Keep articles (`a`, `an`, `the`).** Never drop grammar words to shorten a sentence.

### Descriptive rules (`definition`, `feedback`, `answer`)

1. **Maximum 25 words per sentence.** Split long explanations into 2 or 3 crisp sentences.
2. **One topic per sentence.** Do not pack cause, exception, and next step into one sprawling clause.
3. **Active voice preferred.** Name the physical or logical actor ("Aldosterone opens ENaC channels", not "ENaC channels are opened by aldosterone").
4. **Noun clusters <= 3 nouns.** Rewrite "high-side switch gate driver fault voltage" as "the fault voltage on the gate driver of the high-side switch".
5. **One word, one meaning; one name per concept.** Never alternate between synonyms for the same component or metric. Never turn a technical noun into a verb.

### Warnings, Cautions, and Notes

- **WARNING (injury/life safety):** Place immediately *before* the risky step. Give a direct command and state the exact hazard (`WARNING: Check for cardiac ECG changes before repeating the blood draw. High potassium can trigger fatal arrhythmia.`).
- **CAUTION (equipment/data damage):** Place immediately *before* the risky step. Give a direct command and state the exact damage (`CAUTION: Discharge the output capacitor below 1 V before resistance tests. Stored charge can damage the meter.`).
- **NOTE (supplemental fact only):** Never put commands or instructions inside a Note.

## 3. Concrete BAD vs. GOOD rewrites

### Procedure / Recovery (STE Procedural, max 20 words/sentence)

- **BAD (56 words, passive, multiple actions, em dash):**
  > If ECG changes or severe K+ (>= 6.0 mEq/L): Act in three ordered steps—(1) stabilize heart membrane with IV calcium (does not lower K+), (2) shift K+ into cells with IV insulin + dextrose, (3) remove K+ from the body with a loop diuretic or binder.
- **GOOD (STE compliant — 11 to 14 words each, imperative, condition first):**
  > 1. If the ECG shows peaked T waves, give IV calcium first.
  > 2. Give IV insulin with dextrose to shift potassium into cells.
  > 3. Give a loop diuretic or potassium binder to remove potassium from the body.

- **BAD (condition after action, weak modal, em dash):**
  > Compute a 13-week rolling cash forecast before accepting any bulk order—you should check weekly bank balances rather than quarterly profit.
- **GOOD (STE compliant — condition first, imperative, <= 20 words):**
  > 1. Before you accept a bulk order, compute a 13-week rolling cash forecast.
  > 2. Check weekly bank cash balances instead of quarterly net profit.

### Formal Definition (STE Descriptive, max 25 words/sentence)

- **BAD (38 words, passive, jargon-heavy):**
  > Perceptual sensitivity, which is denoted by d-prime, can be defined as the standardized distance between the signal-plus-noise distribution mean and the noise-only distribution mean when equal variances are assumed across both Gaussian distributions.
- **GOOD (STE compliant — 16 and 14 words, active):**
  > **Perceptual sensitivity (`d'`):** The horizontal distance between the noise peak and the signal peak in standard-deviation units. This formula assumes both curves are normal and share the same spread.

### Checkpoint Explanatory Feedback (STE Descriptive, max 25 words/sentence)

- **BAD (41 words, single sprawling sentence, source leak):**
  > Incorrect. The brief states that Kestrel paid suppliers on Net-0 terms, which means the $45,000 for the extra March chips was already wired out of the bank account immediately upon delivery, even though those chips were not yet expensed as COGS.
- **GOOD (STE compliant — 13 and 14 words, self-contained, active):**
  > Incorrect. Kestrel paid suppliers on delivery, so $45,000 left the bank in March. Those chips stayed off the income statement because no finished kit shipped yet.
