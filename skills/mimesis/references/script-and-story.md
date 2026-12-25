# Script, story, and presenter craft

Read this reference in Stages 1 and 2. It turns verified source material into a **verified spine** and a YouTube-grade screenplay written in **presenter voice**.

## Effort and source coverage

Effort (`low`, `medium` default, `high`) sets content scope and depth only. **There is no video length limit**, scene quota, or production tier. Accept `med` as `medium`; map `ultra` to `high` and say so.

| Control | `low` (Exam checkpoint) | `medium` (Understanding pass) | `high` (Mastery pass) |
|---|---|---|---|
| Scope | Every core insight across all supplied resources with prerequisite closure (never applies a Pareto cutoff). | All core insights plus commonly missed distinctions, connecting steps, and a fresh application per misconception. | Full capability plus prerequisite ramp, derivations or symbolic traces, implementation, diagnosis, and edge failures. |
| Delivery | Concise, high-impact presenter pass: concrete anchor, vivid intuition, crisp takeaway. Never dry flashcards. | Mechanism, contrasts, missed steps, and natural checks on key misconceptions. | Deeper stress tests, multiple contrasts, derivations, and diagnostic transfers. |

Rhapsode depth is a separate per-concept setting. To raise effort from an existing lesson, expand verified claims in Rhapsode before planning.

### Build the verified spine

Inventory and SHA-256 hash every supplied resource before choosing a story shape. Give every core insight (essential, central, or directly assessed concept, procedure, relationship, or boundary plus prerequisites) an ID, copy it to `plan.json.insights` (`core` or `deferred` with a reason), and map every `core` insight through `chapters[].insightIds`.

- Tag every factual line with `claim:<id>`, `ledger:<id>`, or `source:<id>`.
- Tag non-claim lines with one kind tag (`narrative`, `analogy`, or `boundary`); non-claim lines may also carry evidence tags.
- State explicit limits wherever a simplification, analogy, dated illustration, or contested claim appears.

## Story architecture and retention

Plan backward in `record.md`: learner and starting misconception -> outcome objective -> central question -> curiosity promise and payoff -> lightest causal spine -> chapter map. Choose one spine and record one rejected alternative:

| Spine | Best for | Watch for |
|---|---|---|
| Contrasting cases | Definitions, categories, algorithms, statistics | Cases differ in one load-bearing way. |
| Failure and repair | Debugging, systems, misconceptions | Failure follows directly from the naive model. |
| Worked example with contrast | Procedures, proofs, calculations | Exposes structure rather than mechanical answers. |
| Invent before telling | Mechanisms with a plausible first guess | Guess is testable visually on screen. |
| Design challenge | Systems and engineering tradeoffs | Constraints stay concrete and visible. |
| Mystery or puzzle | Counterintuitive results | Delays the payoff or name, never a needed definition. |
| Historical discovery / derivation | Shifted models or formal proofs | Keep history accurate; use direct instruction when motivation adds little. |

Each chapter owns one main idea and one answerable question. For longer lessons, structure chapters as **3–5 minute self-contained acts** (matching the ~6-minute engagement plateau of Guo et al. 2014) with no cap on total runtime. Use Feynman's teaching discipline (concrete phenomenon -> naive guess -> test/contrast -> formal rule -> transfer) wherever a concrete contrast or traceable mechanism exists; use direct worked instruction for wide reference coverage or advanced proofs.

### Cold open, curiosity loops, and resonant ending

- **Cold open rhythm ("What, then Why"):**
  - **0–5s hard hook:** Open directly on striking scale, a concrete paradox, or a broken intuition before naming the formal mechanism.
  - **5–15s pattern interrupt:** Trigger the first crisp visual-audio shift (camera push, contrast flip, or vocal drop) to lock attention.
  - **15–30s curiosity promise:** Frame the payoff through stakes (`"A billion sorted names, and thirty guesses finds any one of them. Watch why."`) — keep syllabus summaries in the chapter map, never in spoken lines.
- **Curiosity loops and re-hooks:** Open a real question early and let tension pull across scenes. Plant micro-rehooks every 60–90 seconds (`"That works cleanly—until one edge case wrecks the whole rule."`) and break predictable rhythm with a perspective shift, scale jump, or vocal drop.
- **Earned tension:** Ground every hook in a real constraint, surprise, or failed prediction. Delay the mechanism or formal name, never a definition the learner needs to reason.
- **Resonant ending:** End at peak insight with a one-sentence callback to the opening paradox or a forward curiosity bridge (`<= 1.2s` settle). Cut cleanly instead of telegraphing sign-off with *"In conclusion"* or *"Today we learned..."*.

## Presenter voice and vocal direction

Write for a magnetic human presenter *guiding and reliving* the discovery, not reporting a textbook. Shape every **spoken beat** using Vinh Giang's five vocal foundations:

1. **Rate (Pace):** Contrast energetic **155–180 WPM** hooks and rising builds against measured **125–140 WPM** on dense equations and key pivots (Guo et al. 2014). Pair flowing 18–26 word buildups with crisp 2–5 word punches (`"And it breaks."`, `"Not even close."`).
2. **Volume and intimacy:** Alternate bright outward energy on hooks and payoffs with quiet lean-in intimacy on twists (`[whispers]` in `ttsText`, or `"Pause right here."`).
3. **Pitch and melody:** Break flat declarative chains with genuine questions, surprises, and turns of phrase, and land key assertions on a firm downward cadence (**Authority Finish**).
4. **Tonality (`Delivery`):** Author an intentional `Delivery` cue on every line (`hook/curious`, `build/energetic`, `lean-in/quiet`, `twist/crisp`, `explain/warm`, `payoff/grounded`, `check/inviting`) so vocal texture shifts across beats.
5. **Pause (Silence):** Use micro-pauses (`—`, `...`) inside `ttsText` to create anticipation before a twist and weight after an insight. Keep macro-holds (`leadInMs`, `holdAfterMs`) tight (`80–250ms`) between connected beats; reserve longer holds (`1200–3500ms`) for visual reveals or real prediction pauses.

### Coach aloud, keep a clean frame

- **Narrate intuition, not numbered manuals:** When teaching a procedure, reveal compact steps progressively on canvas while the **presenter voice** explains *why* the move works and where people trip (`"Here's the move that makes this effortless: lock down one student first, then count who they can actually point to."`).
- **Visual silence on screen:** Leave `On-screen text` empty (`-` in `script.md`, `""` in `plan.json`) whenever the animation carries the beat. Reserve short visual anchor labels (`<=6` words) for key terms, equations, or values; see [Visuals and motion](visuals-and-motion.md) for **clean frame** rules and progressive reveals.
- **Natural prediction beats over pop quizzes:** Chapter checks are optional (`checkLineIds: []` is valid when narrative flow benefits). When used, voice them as shared curiosity (`"Before I flip that middle card—take a guess. Which half is dead on arrival?"`) followed by a crisp reveal, with a hold (`>=1200ms`) matched to the question's weight.

## Screenplay format (`script.md`)

Write `script.md` as scene sections (`## <scene-id>: <title>`) with a six-column table matching `check_plan.py --write-script`. Each row is one **spoken beat** (one to three connected sentences). Use `cues[]` in `plan.json` when multiple visual cues land inside one fluid beat rather than chopping speech into fragments.

```markdown
## S01: Sixteen cards, one cut

| Line | Spoken line | Delivery | Visual action | On-screen text | Tags |
|---|---|---|---|---|---|
| S01-L01 | Sixteen closed cards, sorted low to high. Most people start at the left and flip one by one—until they hit a billion cards. | hook/curious | Reveal 16 cards in a clean row, then sweep a faint scan pulse across the left edge. | 16 sorted cards | narrative |
| S01-L02 | A linear scan checks each card in turn, so worst case you flip all sixteen. | build/crisp | Flip cards one through four rapidly while the remaining twelve loom ahead. | - | claim:C01 |
| S01-L03 | What if one single flip wiped out half the table? | lean-in/quiet | Spotlight pushes gently onto the middle card; outer cards dim. | - | narrative |
```

- `Spoken line` is exact display and caption text (`text`). Escape literal pipes as `\|` (e.g., `P(A\|B)`).
- Put `[audio tags]` (`[warmly]`, `[curious]`, `[whispers]`, `[pause]`) and expanded math/code pronunciations in `ttsText` only — never in display `text`. See [Narration and captions](narration-and-captions.md).
- Record `ttsText`, holds, and timing in `plan.json`, never inside `Spoken line`.

## Spoken syntax and technical forms

Validate spoken prose with `check_plan.py`'s built-in spoken check:

```bash
python3 "$MIMESIS/scripts/check_plan.py" --script-prose script.md
```

- **Welcome in presenter speech:** contractions (`it's`, `don't`, `you'll`), natural `This`/`That`/`It` starts when clear in context, em dashes (`—`) and ellipses (`...`) for micro-pauses, short punch fragments, deliberate callbacks/refrains, and call-and-response (`"Why? Because half the row just vanished."`).
- **Rejected by the checker:** semicolons, slash tokens (`foo/bar` breaks ElevenLabs v4), raw SSML, `[audio tags]` in display `text`, and AI-slop clichés (`delve`, `tapestry`, `utilize`, `underscore`, `pivotal`, `testament`, `furthermore`, `moreover`, `it is important to note`, `in conclusion`). Watch soft warnings for >30-word sentences or >35% dead-air ratio.

Agree on one spoken form per technical element before drafting (and list cross-notation mappings in `record.md`'s notation contract):

| Element | Spoken treatment |
|---|---|
| Definition | Concrete anchor first -> name -> plain spoken meaning -> symbol if needed -> boundary. |
| Equation | State the intuition first, symbols second. Read grouping aloud (`"the fraction x plus one over n"`). Hold 1–2s on reveal. |
| Derivation | Narrate the *reason* for each move; leave routine algebra to the visual morph. |
| Number and unit | Speak rounded intuitive numbers while exact values sit on screen; say units one consistent way. |
| Code | Explain what the line achieves, name only load-bearing identifiers, and trace one concrete pass. |
| Diagram / Edge case | Narrate the *change and consequence*, not screen layout; state edge cases in one crisp boundary line. |

## Runtime estimate and Stage 2 check

Estimate provisional runtime in `record.md` from words and holds (`60 * words / WPM + holds`), using `155–180` WPM on hooks and conversational builds and `125–140` WPM on dense notation and pivots (planning baseline ~`150` WPM). Never cut a core insight to hit a clock; split a long lesson into 3–5 minute chapters or complete parts when comprehension benefits.

**Stage 2 is ready when:**
1. `check_plan.py --script-prose script.md` passes with zero errors and healthy pacing warnings.
2. Every core insight, promise, and notation contract item appears with valid provenance or kind tags.
3. Reading the `Spoken line` column aloud sounds like an engaging YouTube presenter with clear vocal contrast.
4. A fresh reader recovers the hook, through-line, and core takeaways from the `Spoken line` column alone.
