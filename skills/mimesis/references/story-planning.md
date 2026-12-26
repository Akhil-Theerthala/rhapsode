# Story planning and coverage

Read this reference in Stage 1 to set scope, story, coverage, and retention before narration. Request narration and listener adaptation from `akroasis` in Stage 2.

## Depth and entry profile

Use the run options resolved in `SKILL.md`. Depth and `entry_profile` change scope and scaffolding. Review effort never changes either one.

| Depth | Learner work | Scope and delivery |
|---|---|---|
| **`low`** | Explain and apply straightforward cases | Every core insight plus prerequisite closure; concise concrete anchor, intuition, takeaway |
| **`medium`** | Trace mechanisms, distinguish cases, transfer | Core insights plus commonly missed distinctions, connecting steps, and a fresh application per misconception |
| **`high`** | Derive, implement, diagnose failures | Full capability, derivations and symbolic traces, implementation, diagnosis, and edge failures |

`entry_profile` shapes scaffolding at every depth. A `novice` video needs a concrete everyday analogy before each domain term or symbol, an explicit breaking point, and one comprehension check at every review effort. A `practitioner` video uses brief refreshers for blocking gaps. An `advanced` video opens directly with formal invariants and diagnosis without elementary ramps.

Keeping these controls independent respects the Expertise Reversal Effect (Kalyuga et al., 2003): novices need bridging analogies before formal notation, while advanced learners move directly into formal derivations.

## Spine, provenance, and coverage

- Reuse the verified spine that the run options select. Send factual and model corrections to Episteme, never into the spine from Mimesis.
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

Pass the chosen spine, chapter map, promises, learner floor, and vocabulary limits to `akroasis` with the Stage 2 handoff. Break the arc, hook, and retention pattern into spoken lines there.

## Runtime estimate

Estimate provisional runtime in `record.md` (`60 * words / WPM + holds`, `155–185` WPM hooks/builds, `125–145` WPM dense pivots; baseline `155–165` WPM). Never cut a core insight to hit a clock.
