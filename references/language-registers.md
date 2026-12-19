# Dual language register guide: ISO 24495-1:2023 and ASD-STE100

Every lesson uses two distinct registers. Never blend them inside the same block. Tag every block explicitly in HTML (`data-register="plain"` or `data-register="ste"`).

## 1. Register A — ISO 24495-1:2023 (Plain language)

**Where to use (`data-register="plain"`):**
- Problem demystification, opening scenes, motivations, and design rationales ("why this element exists")
- Bounded prerequisite bridges (`data-block="prereq-bridge"`) and intuitive math/architecture walkthroughs
- Worked-example narrative context and takeaway summaries

**Four governing principles applied to lessons:**

1. **Relevant:** Include only facts that serve the learner's goal at the requested depth (`low`, `medium`, or `high`). Cut padding and historical detours.
2. **Findable:** Write descriptive, point-stating headings in sentence case. Keep paragraphs short (2 to 4 sentences, max 90 words). Use HTML `<table>` elements for structured comparisons instead of redrawing text tables inside SVG.
3. **Understandable:** Use familiar words ("use", not "utilize"; "start", not "commence"). Write in active voice. Explain how a mechanism behaves before naming it. Expand every domain acronym on its first visible use.
4. **Usable:** Tie every concept directly to understanding the target problem, tracing an example, or making a design/debugging decision.

**Banned AI-slop patterns in Plain language:**
- Zero em dashes (`—`). Use a period or a comma.
- Zero filler vocabulary (`delve`, `crucial`, `pivotal`, `underscore`, `foster`, `showcase`, `landscape`, `vibrant`, `realm`, `testament`, `boasts`, `serves as`, `stands as`, `leverage`, `utilize`, `seamless`, `game-changer`, `fascinating`).
- Zero cliché analogies (`think of it like...`, `molecular scissors`, `water in a pipe`).
- Do not bold mechanical transition words (`**but**`, `**Therefore**`) inside prose.

## 2. Register B — ASD-STE100 (Simplified Technical English)

**Where to use (`data-register="ste"`):**
- Operational, diagnostic, verification, or debugging procedures (`data-ste-type="procedure"` or `"recovery"`)
- Formal term definitions (`data-ste-type="definition"`)
- Pre-procedure hazards and cautions (`data-ste-type="warning"`)
- Multiple-choice explanatory feedback and recall model answers (`data-ste-type="feedback"`)

### Procedural and Degani-Wiener human-factors checklist rules (`procedure`, `recovery`)

1. **Urgency first & closed human state transitions (Degani & Wiener):**
   - Put safety, data-integrity, or system-isolation actions BEFORE diagnostic probing.
   - Make every hazardous **state transition** (isolating traffic, disabling writes, backing up state, capturing snapshots) an **explicit numbered `<li>` step**, never hidden only in a `CAUTION` banner.
   - Record every **input variable or log artifact** in an earlier numbered step before a later analysis step uses it.
   - Write **only human-executable actions** (never instruct a human operator to manually send an internal daemon-only RPC or alter internal kernel state directly).
2. **Strict single-action atomicity (`1 <li> = 1 sentence = 1 verb`):**
   - **Maximum 20 words per sentence.**
   - Put **exactly ONE sentence** and **exactly ONE imperative action** inside each `<li>`.
   - Split compound `and` commands (`Inspect X and reset Y`) and alternative `, or` commands (`Do X, or do Y`) into separate steps.
   - Never pack two `If ...` sentences into one `<li>`.
3. **Finite verbs only — ban `-ing` gerund openers:**
   - Start procedural conditions with finite verbs (`Before you deploy...`, `Before you retry...`, `When you inspect...`), NEVER gerunds (`Before deploying...`, `Before retrying...`, `When inspecting...`).
   - Start unconditional commands with a base imperative verb (`Measure`, `Query`, `Verify`, `Check`, `Retry`, `Inspect`, `Dump`, `Isolate`, `Abort`). Avoid `-ing` participles (`using`, `creating`, `checking`).
4. **Condition FIRST, NEVER trailing:** Place `If ...`, `When ...`, `Before you ...`, or `Unless ...` at the START of the sentence. Guard every conditional branch explicitly with `If`.
5. **Chunking and exact count parity:** Keep each `<ol>` to **at most 7 steps**. Split 8 to 12 steps into 2 or 3 named phases inside separate `<div data-register="ste" data-ste-type="...">` containers. Match any number in a heading ("five-step") to the exact `<li>` count of its list.
6. **No weak modals or filler:** Ban `should`, `might`, `could`, `would`, `try to`, `consider`, `simply`, `easily`, `quickly`, `just`, `please`. Keep articles (`a`, `an`, `the`).

### Warnings, Cautions, and Notes (`warning`)

- **Maximum 20 words per sentence, single atomic command, finite-verb condition FIRST (`Before you ...`, `When ...`, `If ...`), zero compound `and`/`or` commands.** Do not attach `"Before you..."` to permanent prohibitions—write `"Never ignore SQLSTATE 40001 aborts."` directly.
- **WARNING (injury / irreversible safety hazard)** / **CAUTION (data corruption / silent miscalibration / production outage):** Place immediately before the risky procedure. Name the exact command and failure consequence.
- **NOTE (supplemental fact only):** Never put commands inside a Note.

### Descriptive rules (`definition`, `feedback`, `answer`)

1. **Maximum 25 words per sentence.** Put **one defined term per `<p>`** (never bundle 4 definitions into one 60-word paragraph). Tag longer equation scope guards as `data-register="plain"` rather than `data-ste-type="definition"`.
2. **Concise recall model answers:** Write 1 to 2 crisp STE sentences (`<= 25` words per sentence). Avoid first-person `"Our"` or vague slang.
3. **One topic per sentence; active voice; noun clusters <= 3 nouns; one exact name per concept.** Avoid passive voice and trailing `, which` or `-ing` clauses.

## 3. Concrete BAD vs. GOOD rewrites

### Finite-Verb Openers & Atomic `CAUTION` Blocks

- **BAD (gerund opener + compound command > 20 words):**
  > CAUTION: Before deploying the uncertainty probe to a new domain, measure calibration error and verify label drift so silent overconfidence cannot pass unflagged.
- **GOOD (finite verb, condition first, atomic sentences <= 20 words):**
  > CAUTION: Before you deploy the probe on a new domain, measure expected calibration error. Domain shift causes silent overconfidence on wrong spans.

### Single-Action Atomicity & Human-Executable Steps

- **BAD (compound `and` + internal daemon action):**
  > 1. Query `pg_locks` and retry the transaction immediately.
  > 2. Send an internal `SIREAD` conflict edge to abort the pivot transaction.
- **GOOD (atomic human actions, condition first):**
  > 1. Query `pg_locks` for active `SIReadLock` entries on the target relation.
  > 2. If PostgreSQL returns `SQLSTATE 40001`, roll back the aborted transaction cleanly.
  > 3. Wait for a bounded random jitter delay.
  > 4. Re-execute the entire transaction from its first statement with a fresh snapshot.
