# Script, story, and presenter craft

Read this reference in Stages 1 and 2. It turns a **verified spine** into a YouTube-grade screenplay written in **presenter voice**.

## Depth, `entry_profile`, review effort, and source coverage

Resolve three separate controls before planning. **There is no video length limit**, scene quota, or production tier. Cover all core insights in the agreed scope.

- **`depth` (`low`, `medium`, `high`):** Inherit the verified spine's depth. Default to `medium` only when the user and spine leave it open.
- **`entry_profile` (`novice`, `practitioner`, `advanced`):** Starting floor and scaffolding. Origin is `spine.json` or user instruction. Legacy `course_baseline` means `practitioner`; `researcher` means `advanced`. If omitted, infer from the request and sources and state it. Never make a learner a novice because review effort is `ultra`.
- **`review_effort` (`low`, `medium` default, `high`, `ultra`):** Parable review budget and rigor only. It never sets content depth or learner background.

| Depth | Learner work | Scope and delivery |
|---|---|---|
| **`low`** | Explain and apply straightforward cases | Every core insight plus prerequisite closure; concise concrete anchor, intuition, takeaway |
| **`medium`** | Trace mechanisms, distinguish cases, transfer | Core insights plus commonly missed distinctions, connecting steps, and a fresh application per misconception |
| **`high`** | Derive, implement, diagnose failures | Full capability, derivations and symbolic traces, implementation, diagnosis, and edge failures |

`entry_profile` shapes scaffolding at every depth. A `novice` video needs a concrete everyday analogy before each domain term or symbol, an explicit breaking point, and one comprehension check at every review effort. A `practitioner` video uses brief refreshers for blocking gaps. An `advanced` video opens directly with formal invariants and diagnosis without elementary ramps.

Keeping these controls independent respects the Expertise Reversal Effect (Kalyuga et al., 2003): novices need bridging analogies before formal notation, while advanced learners move directly into formal derivations.

### Request, reuse, or standalone spine

- **Tier A or B:** Request or reuse a verified spine through Episteme. For single videos, use `spinePath: "../spine/spine.json"`. For Epos episodes, set `spinePath` and `seriesPath` as specified in the workspace instructions. Pin `spineRef` with `check_plan.py plan.json --stage plan --sync-hashes`.
- **Tier C (standalone, explicit waiver only):** Inventory and SHA-256 hash supplied resources in `record.md`, set `spinePath: null`, and register every core insight in `plan.json.insights`. Mark deliverables unverified. Without an explicit waiver, load Episteme first.
- Tag every factual line with `claim:<id>`, `ledger:<id>`, or `source:<id>`; tag non-claim lines with `narrative`, `analogy`, or `boundary`.
- Give every linked insight `conceptIds` from `spine.json`. Cover every required concept in scope or record a deferred insight with `reason` and `userApproved: true`.
- When `entry_profile == "novice"`, complete the **Zero-Background Analogy Ladder** in `record.md` (concept/symbol, everyday anchor, first line, breaking point `boundary` line) so no symbol appears before concrete intuition.

## Story architecture and retention

Plan backward in `record.md`: learner floor and starting misconception -> outcome objective -> central question -> curiosity promise and payoff -> lightest causal spine -> chapter map. Choose one spine and record one rejected alternative:

| Spine | Best for | Watch for |
|---|---|---|
| Contrasting cases | Definitions, categories, algorithms, statistics | Cases differ in one load-bearing way. |
| Failure and repair | Debugging, systems, misconceptions (Muller 2008 refutation) | Genuine misconception exists—never invent fake strawmen. |
| Worked example with contrast | Procedures, proofs, calculations | Exposes structure rather than mechanical answers. |
| Invent before telling | Mechanisms with a plausible first guess (Sanderson) | Guess is testable visually on screen. |
| Design challenge | Systems and engineering tradeoffs | Constraints stay concrete and visible. |
| Mystery or puzzle | Counterintuitive results | Delays the payoff or name, never a needed definition. |
| Historical discovery / derivation | Shifted models or formal proofs | Keep history accurate; use direct instruction when motivation adds little. |

Each chapter owns one main idea and one answerable question. For longer lessons, chunk into **3–5 minute self-contained acts** (Guo, Kim & Rubin 2014 ~6-minute engagement plateau) with no cap on total runtime.

### Cold open, curiosity loops, and resonant ending

- **Cold open rhythm ("What, then Why"):**
  - **0–5s hard hook:** Open directly on striking scale, a concrete paradox, or a real broken intuition before naming the formal mechanism.
  - **5–15s pattern interrupt:** Trigger the first crisp visual-audio shift (camera push, contrast flip, or vocal drop) to lock attention.
  - **15–30s curiosity promise:** Frame the payoff through stakes (`"A billion sorted names, and thirty guesses finds any one of them. Watch why."`)—keep syllabus summaries in the chapter map, never in spoken lines.
- **Curiosity loops and re-hooks:** Open a real question early and plant micro-rehooks every 60–90 seconds (`"That works cleanly—until one edge case wrecks the whole rule."`).
- **Resonant ending:** End at peak insight with a one-sentence callback to the opening paradox or a forward curiosity bridge (`<= 1.2s` settle). Cut cleanly instead of telegraphing sign-off with *"In conclusion"* or *"Today we learned..."*.

## Presenter voice and guided `Delivery` palette

Write for a charismatic human presenter *guiding and reliving* discovery (Mayer Personalization/Voice principles), shaped by Vinh Giang's five vocal foundations:

1. **Rate (Pace):** Contrast energetic **155–185 WPM** hooks and builds (Guo et al. 2014) against measured **125–145 WPM** on dense equations and key pivots. Pair flowing 18–26 word buildups with crisp 2–5 word punches (`"And it breaks."`, `"Just four."`).
2. **Volume and intimacy:** Use bright energy on hooks and payoffs. For twists, try `[whispers]` in `ttsText` or `"Pause right here."`.
3. **Pitch and melody:** Break flat statements with genuine questions and surprises. Land key assertions on a firm downward pitch (**Authority Finish**).
4. **Tonality (`Delivery`):** Author an intentional vocal cue on every line so texture shifts across beats.
5. **Pause (Silence):** Use micro-pauses (`—`, `...`) in `ttsText` for anticipation. Between connected beats, keep `leadInMs` and `holdAfterMs` at `80–250 ms`. Reserve `1200–3500 ms` holds for reveals or predictions.

### Guided (non-brittle) Vinh Giang `Delivery` starter palette

`line.delivery` is a **free-form string** (`check_plan.py` never crashes on custom modifiers or spelling variants, emitting soft warnings only if >50% of narrated lines are blank or 6+ consecutive lines repeat identically). Start from these 7 canonical beats and append free-form modifiers when helpful (e.g., `lean-in/quiet, slow on integral`):

| Canonical beat | Vinh Giang focus | Pacing / hold | Typical `eleven_v4` `ttsText` cue |
|---|---|---|---|
| `hook/curious` | Rate (brisk) + Pitch (bright lift) | `80–150 ms` lead-in, `—` pivot | `[curious]` or `[warmly]` |
| `build/energetic` | Rate (rising) + Volume (forward) | Tight linked gaps (`80–200 ms`) | `[energetic]` / `[excited]` (sparingly) |
| `lean-in/quiet` | Volume (intimate drop) + Pause | `—` / `...` before reveal | `[whispers]` or `[softly]` |
| `twist/crisp` | Pause + Pitch (sharp contrast) | 2–5 word punch; `200–350 ms` settle | `[surprised]` or clean `[matter-of-fact]` |
| `explain/warm` | Tonality (coach) + Rate (135–155 WPM) | Fluid multi-cue `cues[]` beats | `[warmly]` or `[thoughtful]` |
| `payoff/grounded` | Pitch (**Authority Finish**) + Pause | `300–600 ms` absorb hold (`<= 1200 ms` final) | `[grounded]` / `[calm]` (resets earlier excitement) |
| `check/inviting` | Volume (pull) + Pause (thinking hold) | `holdAfterMs: 1200–3500 ms` | `[curious]` + shared-curiosity prompt |

### Coach aloud, keep a clean frame

- **Narrate intuition, not numbered manuals:** Reveal compact steps progressively on canvas while **presenter voice** explains *why* the move works and where intuition trips.
- **Visual silence on screen:** Leave `On-screen text` empty (`-` in `script.md`, `""` in `plan.json`) whenever the animation carries the beat; reserve anchor labels (`<= 6` words) for key terms, equations, or values.
- **Natural prediction beats over pop quizzes:** Chapter checks are optional (`checkLineIds: []` is valid). When used, voice them as shared curiosity (`"Before we peek—take a guess."`) with a hold `>= 1200 ms`.

## Screenplay format (`script.md`)

Write `script.md` as scene sections (`## <scene-id>: <title>`) with a six-column table matching `check_plan.py --write-script`. Each row is one **spoken beat** (1–3 connected sentences); use `cues[]` in `plan.json` for multiple visual beats inside one fluid line.

```markdown
## S01: Sixteen cards, one cut

| Line | Spoken line | Delivery | Visual action | On-screen text | Tags |
|---|---|---|---|---|---|
| S01-L01 | Sixteen closed cards, sorted low to high. Most people start at the left and flip one by one—until they hit a billion cards. | hook/curious | Reveal 16 cards in a clean row, then sweep a faint scan pulse across the left edge. | 16 sorted cards | narrative |
| S01-L02 | A linear scan checks each card in turn, so worst case you flip all sixteen. | explain/warm, crisp | Flip cards one through four rapidly while the remaining twelve loom ahead. | - | claim:C01 |
| S01-L03 | What if one single flip wiped out half the table? | lean-in/quiet | Spotlight pushes gently onto the middle card; outer cards dim. | - | narrative |
```

- `Spoken line` is exact display and caption text (`text`); escape literal pipes as `\|`.
- Put `[audio tags]` and expanded math/code pronunciations in `ttsText` only—never in display `text`.

## Spoken syntax and technical forms

Validate spoken prose with `check_plan.py` (which delegates to `lexis/scripts/lint_style.py --register spoken --pedantic --no-directives` from trusted skill roots, falls back to legacy `clear-guide-writing`, and uses built-in zero-FP spoken checks standalone):

```bash
python3 "<mimesis-dir>/scripts/check_plan.py" --script-prose script.md
```

- **Welcome in `spoken` register:** contractions, conversational `This`/`That`/`It`, em dashes (`—`) and ellipses (`...`) for micro-pauses, short punch fragments, callbacks, math intervals/indices/ML tokens (`[0, 1]`, `array[i]`, `[CLS]`, `[MASK]`), and legitimate technical terms (`CPU utilization`, `leading underscore`, `loss landscape`, `high leverage`).
- **Hard-blocked:** semicolons, slash tokens (`foo/bar` or `foo / bar` break TTS; URLs and inline `$...$` LaTeX are masked), raw SSML, expressive `[audio tags]` in display `text`, and Tier-1 editorial slop (`delve*`, `tapestry`, `testament`, verb `utiliz*`, `vibrant`, `boast*`, `seamlessly`, `furthermore`, `moreover`, `additionally`, `in conclusion`, `to summarize`, meta-throats). Watch soft warnings for >30-word sentences, Tier-2 excess style advisories, >35% dead-air ratio, or monotonous `Delivery` runs.

| Element | Spoken treatment |
|---|---|
| Definition | Concrete anchor first -> name -> plain spoken meaning -> symbol if needed -> boundary. |
| Equation | Intuition first, symbols second. Read grouping aloud (`"the fraction x plus one over n"`). Hold 1–2 s on reveal. |
| Derivation | Narrate the *reason* for each move; leave routine algebra to the visual morph. |
| Number & unit | Speak rounded intuitive numbers while exact values sit on screen; expand powers (`10^6` -> `"one million"`) in words in `ttsText`. |
| Code | Explain what the line achieves, name only load-bearing identifiers, and trace one concrete pass. |
| Diagram / Edge case | Narrate the *change and consequence*, not screen layout; state edge cases in one crisp `boundary` line. |

## Runtime estimate and Stage 2 check

Estimate provisional runtime in `record.md` (`60 * words / WPM + holds`, `155–185` WPM hooks/builds, `125–145` WPM dense pivots; baseline `155–165` WPM). Never cut a core insight to hit a clock.

**Stage 2 is ready when:** `--script-prose` passes with zero errors; every core insight, promise, and notation item has valid tags; reading aloud has clear vocal contrast; and a fresh reader recovers the hook, through-line, and core takeaways from the `Spoken line` column alone.

## Blind-review boundary

Send reviewers the sources or verified spine, agreed scope and coverage, learner profile, current learner-facing script and plan, timeline, and deterministic check evidence. Do not send author rationale, rejected alternatives, earlier drafts, scores, or critique history. Keep `record.md`'s planning and critique log out of the reviewer packet. For every `novice` video, run one comprehension check from the learner-facing screenplay at every review effort. Request factual or model fixes through Episteme; do not edit the spine in Mimesis.
