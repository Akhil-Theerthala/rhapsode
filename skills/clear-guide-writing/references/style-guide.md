# House Style: Three Registers for Clear Technical Writing

Every technical explanation mixes distinct jobs: specifying exact rules, guiding a reader through an idea, and speaking naturally aloud. Applying one rule set to all three either makes specifications ambiguous or makes narratives and video scripts sound robotic.

## 1. The Three Registers

| Register | Primary Standard | Use For | Core Goal |
|---|---|---|---|
| **`spec`** (`step` sub-register) | ASD-STE100 Issue 9 (STE-lite) | Definitions, invariants, preconditions, schemas, checkpoint answers (`A:`), recovery steps, ordered procedures (`step`). | Zero ambiguity on first read; explicit actors and guards. |
| **`guide`** | ISO 24495-1:2023 + Williams & Pinker | Lesson narrative, framing, motivation, analogies, worked stories, transitions, checkpoint prompts (`Q:`), hero/lede copy. | Relevant, findable, understandable, and usable explanation. |
| **`spoken`** | Mayer (2021) Personalization & Voice | Video screenplays, spoken beats, and TTS voiceover (`text` and `ttsText`). | Conversational **presenter voice**, rhythmic contrast, clean TTS/captions. |

### Register Rules at a Glance

- **`spec` / `step`:** Main fact first. One idea or instruction per sentence. Max **25 words** in `spec` descriptive sentences, **20 words** in `step` procedural sentences, **6 sentences** per `spec` paragraph. Active voice with explicit subjects; imperative mood in `step`; condition before the command it guards. No semicolons, em dashes, or ambiguous prose slashes. One name for one quantity.
- **`guide`:** Put the reader first (ISO 24495-1). Lead with the main point, then give context. Target <=25 words per sentence and <=6 sentences per paragraph, breaking rules intentionally when narrative flow needs room. Warm second person (`you`), contractions, and cohesive `This <noun>` openings are welcome. Each paragraph adds a new fact, contrast, or step.
- **`spoken`:** Write for the ear, not the page. Contractions, natural `This`/`That` starts, em dashes (`—`) for vocal micro-pauses, short 2–5 word punches, and call-and-response questions are welcome. Spell out every slash as spoken words (slashes break TTS engines), avoid semicolons, keep `[audio tags]` and `<break>` tags out of display captions, and drop stiff written transitions (`furthermore`, `moreover`, `in conclusion`). Target <=30 words per spoken sentence.

## 2. Deterministic Linter Matrix (`<clear-guide-writing-dir>/scripts/lint_style.py`)

| Check | `spec` / `step` | `guide` | `spoken` |
|---|---|---|---|
| Sentence length cap | **Hard error** (`spec` >25w, `step` >20w) | Advisory (`>25w`) | Advisory (`>30w`) |
| Paragraph length (>6 sentences) | **Hard error** (`spec`) | Advisory | Off (per-beat) |
| Semicolon (`;`) | **Hard error** | Advisory | **Hard error** |
| Em dash (`—`) / spaced en dash (` – `) | **Hard error** | Advisory | **Allowed** |
| Prose slash (`a/b`) | **Hard error** (tech/unit allowlist) | Advisory (allowlist) | **Hard error** (all non-URL slashes) |
| Bare vague pronoun (`It...`, `They...`, `This is...`) | **Hard error** (`spec`; allows `This <noun>`) | Advisory | **Allowed** |
| Question + short fragment (`<10w`) | **Hard error** (`spec`) | Advisory | **Allowed** |
| TTS/caption hazards (`<speak>`, `<break>`, display `[tag]`) | Off | Off | **Hard error** |
| Tier-1 AI slop (pure editorial fillers) | **Hard error** | **Hard error** | **Hard error** |
| Tier-1-Spoken written transitions | Advisory | Advisory | **Hard error** |
| Tier-2 excess vocabulary (context-dependent) | Advisory | Advisory | Advisory |

**Extraction:** HTML inputs use `data-register="spec|step|guide|spoken"` (aliases `strict`, `procedure`, `narrative`) on block or inline spans and skip `<script>`, `<style>`, `<svg>`, `<pre>`, `<math>`, and `data-lint="ignore"`. Headings (`<h1>`–`<h6>`) and short table labels (`<th>`, short `<td>`) are checked for Tier-1 slop without false-failing concise labels, while prose table cells inherit the enclosing register. Inline `<code>` and LaTeX math (`$...$`, `\(...\)`) are masked without swallowing currency pairs (`$5` ... `$10`) or inequalities (`x < y`). Markdown inputs use `:::spec`, `:::step`, `:::guide`, `:::spoken`, `:::checkpoint` (`Q:`/`A:`), and legacy aliases (`:::script`, `:::worst`, `:::can-do`, `:::strict`). Pass `--no-directives` (or an explicit `--register spoken`) to ignore inline register switches and lint plain prose strictly in one register.

**Technical slash allowlist (`spec` and `guide` only):** Standard protocols/terms (`I/O`, `read/write`, `TCP/IP`, `HTTP/2`, `CI/CD`, `A/B`, `0/1`, `24/7`, plus compounds like `I/O-bound`), numeric/asymptotic ratios (`1/2`, `13/15`, `1/n`, `O(N/2)`), and SI/computing rates (`m/s`, `m/s^2`, `KB/s`, `MB/s`, `GB/s`, `ms/token`, `ops/s`). Spaced prose slashes (`input / output`) are always flagged. Disabled in `spoken` so TTS pronounces explicit words.

## 3. Curated Two-Tier Lexical Lists (Zero-False-Positive Design)

Grounded in Kobak et al. (*Science Advances*, 2025) excess-vocabulary findings, lexical checks split into two tiers so legitimate domain terms never fail a build:

- **Tier 1 — Hard Error (all registers):** Pure editorial slop with zero legitimate technical collisions: `delve`/`delves`/`delved`/`delving`, `tapestry`/`tapestries`, `testament`, verb `utilize`/`utilise` (explicitly exempts noun `utilization`/`utilisation`, e.g., `CPU utilization`), `vibrant`, `boasts`/`boasting`, `seamlessly`, `ever-evolving`, `game-changer`/`game-changing`, `it is important to note`, `it is worth noting`, `it should be noted`, `needless to say`, `at the end of the day`, `in today's fast-paced/modern/digital world`, `embark on a journey`, `serves/stands as a testament/reminder/beacon`.
- **Tier 1-Spoken — Hard Error in `spoken` only (advisory elsewhere):** `furthermore`, `moreover`, `additionally`, `in conclusion`, `to summarize`.
- **Tier 2 — Advisory Only (`--pedantic`):** Excess LLM style words that carry valid CS, ML, math, or engineering senses: `underscore` (Python `_`), `landscape` (`loss landscape`), `scaffolding` (`instructional scaffolding`), `paradigm` (`functional paradigm`), `ratchet` (`Double Ratchet`), `flywheel` (`flywheel inertia`), `enhance` (`contrast enhancement`), `leverage` (`high-leverage point`), `pivotal` (`pivotal quantity`), `crucial`, `foster`, `showcase`, `intricate`, `comprehensive`, `meticulous`, `realm`, `nuanced`, `notably`, `in order to`, `north star`, `serves as`, `stands as`.

## 4. Craft-Only Principles (Never Regex-Gated)

The linter enforces mechanics only. The following qualities require human or critic judgment and **must never** be turned into hard regex gates—primary linguistics and assessment research proves mechanical proxies produce severe false positives and reward hacking:

- **Characters and actions (Williams):** Name the real actor as grammatical subject and the real action as verb. Unpack empty nominalizations (*"performed an evaluation"* -> *"evaluated"*) while keeping legitimate technical nouns (*normalization*, *attention*, *distribution*, *convergence*). Do not gate on `-tion`/`-ment`/`-ity` suffixes.
- **Old-before-new cohesion (Williams):** Start sentences with familiar context (`This shifted vector...`) and land new or emphatic information in the end stress position.
- **Classic style and Curse of Knowledge (Pinker):** Point directly at concrete mechanisms as equals; define symbols and acronyms before relying on them.
- **Sentence rhythm (burstiness) and clause structure:** Vary short and medium sentences organically for cadence—never game a sentence-length variance (CV) metric or delete helpful causal connectives (`because`, `when`, `if`) to flatten clause depth.
- **Reader usability over readability scores (ISO 24495-1):** Judge prose by whether the reader can locate, understand, and act on it—never by Flesch-Kincaid or Gunning Fog grade formulas.

## 5. Worked Examples Across All Three Registers

### Register 1: `spec` + `step` (Numerical Stability of Softmax)

```markdown
:::spec
The softmax function maps a real vector $z \in \mathbb{R}^K$ to a probability distribution whose entries sum to 1.
Evaluating $\exp(z_i)$ directly overflows 64-bit floating-point arithmetic when $z_i > 709.78$.
Subtracting $m = \max_j z_j$ from every entry keeps every exponent at or below zero without changing the output probabilities.
:::

:::step
1. Find the maximum logit $m = \max_j z_j$ across the input vector.
2. Subtract $m$ from every entry to form the shifted vector $z' = z - m$.
3. Compute $e_i = \exp(z'_i)$ for each entry.
4. Divide each $e_i$ by $\sum_j e_j$ to produce the normalized probabilities.
:::
```

### Register 2: `guide` (Before and After)

**Before (AI slop, buried actors, roundabout, 72 words):**
> When delving into neural classifiers, it is important to note that utilizing naive softmax creates a challenging numerical landscape. Why does this happen? Because of overflow. In order to foster stability, practitioners leverage a pivotal shift; they subtract the maximum logit before exponentiating, showcasing an invariant property and underscoring why raw logits/scores cannot be exponentiated safely without preprocessing.

**After (ISO 24495-1 + Williams/Pinker guide voice, 64 words):**
> Naive softmax overflows 64-bit floats as soon as a single logit passes 709.78. Once `exp(z)` hits infinity, dividing infinity by infinity produces `NaN` and halts training. You can prevent that overflow without changing a single output probability. Subtract the largest logit from every entry before calling `exp`. Because the same constant factor cancels from numerator and denominator, every exponent stays safely at or below zero.

### Register 3: `spoken` (Mimesis Presenter Beat)

```markdown
:::spoken
Give softmax a single score above seven hundred and ten, and sixty-four-bit math blows straight to infinity.
Divide infinity by infinity—and your whole training run turns into NaN.
Here's the fix, and it's almost unfair how clean it is.
Subtract the biggest score from every entry first.
That common factor cancels right out of the fraction, so the probabilities never move—not by a single bit—while every exponent stays safely below zero.
:::
```

## 6. Standards and Primary Sources

- **ASD-STE100 Issue 9** (January 2025): <https://www.asd-ste100.org/> — Rules 1.5, 3.6, 5.1, 5.2, 6.1, 6.4, 8.1.
- **ISO 24495-1:2023** Plain language, Part 1: <https://www.iso.org/standard/78907.html> — Relevant, findable, understandable, usable.
- **Diátaxis** (Daniele Procida): <https://diataxis.fr/> — Separating Reference/How-to from Tutorials/Explanation.
- **Kobak et al. (2025):** *Science Advances* 11(27), eadt3813 (<https://doi.org/10.1126/sciadv.adt3813>) — LLM excess vocabulary across 15M abstracts.
- **Mayer, R. E. (2021):** *Multimedia Learning* (3rd ed., Cambridge University Press) — Personalization ($d = 1.00$) and Voice ($d = 0.74$) principles.
- **Williams & Bizup:** *Style: Lessons in Clarity and Grace*; **Pinker (2014):** *The Sense of Style*.
