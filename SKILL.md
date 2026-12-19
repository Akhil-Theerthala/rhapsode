---
name: lesson-making
description: >-
  Guides agents to design and generate high-retention, low-cognitive-load lessons
  from first principles using user-provided sources (transcripts, slides, papers,
  briefs), independent research, or both. Enforces content triage and containment,
  prerequisite dependency checking, causal narrative framing, mechanism-first
  instruction, dual language registers (ISO 24495-1:2023 Plain language for scenes
  and motivations; ASD-STE100 Simplified Technical English for procedures,
  recovery scripts, definitions, and checkpoint answers), closed Predict-Observe-Explain
  loops, Haladyna-balanced checks, Degani-Wiener human-factors checklists,
  constructive alignment, domain-authentic visual/HTML skill composition, linked
  simulation fidelity, SME accuracy audits, and deterministic HTML validation.
  Use whenever creating a lesson, interactive tutorial, technical explainer, study
  module, or turning raw lecture/research material into teaching content.
---

# Lesson Making

## First principles: what a lesson is

A lesson is not a topic summary or a flat list of facts. A lesson is a bounded causal bridge that moves a learner from a known baseline state to one verified capability inside a 4-chunk working-memory limit.

A lesson can be built from user-provided materials (lecture transcripts, slides, research papers, briefs), independent research, or both. Regardless of source, the finished lesson must be self-contained: the learner never needs an external slide deck, transcript, lookup table, or hidden prerequisite to follow every step and pass every check.

## Workflow (follow in strict order)

### 1. Define the lesson contract

Write a 3-line private contract before drafting:

- **Target capability:** One observable action the learner can perform after finishing (diagnose, calculate, predict, or recover a failure). Never write "understand X".
- **Proof of mastery:** The diagnostic questions, free-recall prompts, and recovery task that prove the learner gained the capability.
- **Learner baseline and format:** Assumed prior knowledge, plus delivery format (default: single standalone interactive `.html` file). If the user has standing learning instructions in their workspace or global config, honor them alongside this skill.

### 2. Sort, contain, and audit dependencies (triage before writing)

Read all user-provided files and gather missing causal facts via research. Sort every candidate fact privately into three buckets (details in [references/pedagogy-and-triage.md](references/pedagogy-and-triage.md)):

| Bucket | Rule | Action |
|---|---|---|
| **Core (Must-Know)** | Removing this fact breaks the target capability. | Teach directly, one idea per content step. |
| **Prerequisite (Inline Once)** | Required to understand a Core step. | State briefly inline where first needed. |
| **Contained / Cut** | Trivia, speaker banter, history digressions, tangents, off-scope tools, decorative examples. | Delete completely. Do not sneak into sidebars. |

Then run a private **Concept Inventory and Dependency Check**:
- Scope the lesson to **3 to 6 content steps** (plus 1 Intro and 1 Summary).
- Cap new domain terms at **3 to 4 per content step**. Split dense cascades across two focused steps.
- Verify **zero forward references**: no prose, table, SVG label, simulator banner, or recovery step may reference a term, symbol, or rule before the step that introduces it.
- **Expand every domain acronym** on its first visible use (including short clinical, physical, or financial symbols such as `AC`, `DC`, `IV`, `SBP`, `DBP`, `QRS`, `P&L`, `ROC`).

### 3. Build the causal narrative spine (ABT)

Replace "And, And, And" exposition with an **And, But, Therefore** spine built around one real-world failure, bench measurement, clinical case, or operational problem:

- **And:** Establish the concrete baseline system and normal behavior.
- **But:** Introduce the breakdown, anomaly, or constraint that creates tension.
- **Therefore:** Drive every content step as a causal response that resolves one gap left by the previous step. Do not bold **but** or **Therefore** as template signposts; let the causal logic read naturally.

Never force decorative fictional stories onto formal math or syntax; open directly with a concrete technical problem.

### 4. Teach every content step mechanism-first

For each content step (one idea per step):

1. **Point-stating heading:** State the causal takeaway in sentence case (ISO 24495-1). Never use generic titles (`Introduction`, `Overview`, `Background`, `Summary`).
2. **Concrete before symbolic:** Show the observable physical, biological, logical, or numerical cause first. Never substitute misleading analogies for real causes.
3. **Name and bound after mechanism:** Give the formal technical term or equation *after* showing how the mechanism works. Immediately state every simplifying assumption or domain guard beneath the formula, and exercise every displayed equation in at least one worked calculation.
4. **Zero-magic worked example:** Wrap concrete numerical, code, clinical, or ledger walkthroughs in `data-block="worked-example"`. Keep core scenario numbers consistent across steps, inline any lookup table referenced by a procedure, and show why each transition happens.
5. **Verified explanatory visual:** Draw real causal, structural, flow, or state geometry as inline `<svg>` figures with `<defs><marker>` arrowheads matched to stroke tokens and static pre-JS fallback geometry. Keep wire/vessel endpoints continuous, stop arrows at node perimeters (`endpoint - radius`), align axis ticks and curves via one shared mapping function, and never leak raw pixel coordinates into captions.

### 5. Enforce the dual language register

Separate narrative guidance from operational and definitional text. Tag HTML blocks explicitly with `data-register="plain"` or `data-register="ste"`. Read [references/language-registers.md](references/language-registers.md) before drafting.

| Lesson element | Register | HTML markup | Hard rules |
|---|---|---|---|
| Problem scenes, motivations, causal walkthroughs, transitions | **ISO 24495-1:2023 (Plain language)** | `data-register="plain"` | Relevant (goal-only), Findable (point headings, paragraphs <= 90 words), Understandable (familiar words, active voice, mechanism before jargon), Usable (ties directly to action). Zero AI slop words. Zero em dashes (`—`). |
| Procedures and recovery / troubleshooting scripts | **ASD-STE100 (Procedural)** | `data-register="ste" data-ste-type="procedure"` or `"recovery"` | **Max 20 words per sentence. Exactly ONE sentence and ONE atomic action per `<li>`.** Split compound `and`/`or` commands. Use finite verbs (`Before you ...`, never `Before ...ing`). **Urgency first** and **closed human state transitions** (include explicit numbered power-off/isolation and input-measurement steps; human actions only). Condition FIRST (`If X, do Y.`). Guard conditional branches with `If`. Max 7 steps per `<ol>`; match heading count to `<li>` count. |
| Formal definitions, checkpoint feedback, recall model answers | **ASD-STE100 (Descriptive)** | `data-register="ste" data-ste-type="definition"` or `"feedback"` | **Max 25 words per sentence.** Put one defined term per `<p>` (never bundle 4 definitions into one long paragraph). Keep recall model answers concise (1 to 2 short sentences). Active voice; noun clusters <= 3 nouns; one exact name per concept. |
| Hazards and supplemental tips inside procedures | **ASD-STE100 (Warnings / Notes)** | `data-register="ste" data-ste-type="warning"` | Place Warnings/Cautions immediately *before* the risky step. **Max 20 words per sentence; single atomic command; finite verb condition FIRST (`Before you ...`).** State exact hazard. Notes never contain commands. |

### 6. Build retention mechanics and domain-authentic visual HTML

**Retention, Haladyna balance, and constructive alignment:**
- **Unspoiled Predict-Observe-Explain (POE) loop:** Put a core-concept prediction input (`id="pred-input"`, `data-quiz="prediction"`) in Step 1. Capture it in JS and **echo it verbatim** inside `[data-prediction-echo="true"]` on the **very first step** that reveals the predicted outcome (never one step after a worked example already answered it).
- **Haladyna-balanced checkpoints:** Add a check every 1 to 2 steps: at least 2 to 3 applied diagnostic multiple-choice questions (**4 balanced options `a/b/c/d`** within 5 words of each other, rotating correct keys across `a`, `b`, `c`, and `d` so no letter dominates, using **fresh transfer numbers** rather than copying the worked table right above) plus 1 to 2 free-recall prompts with an **overt `<textarea>` commit box** above each reveal button. Every question and model answer MUST rely strictly on mechanisms taught in earlier steps.
- **Explanatory feedback:** Every MC option shows immediate STE feedback (`>= 8` words, `<= 25` words/sentence) explaining why right works or why wrong fails, with retries allowed.
- **Summary step:** 4 to 6 concrete capability takeaways plus a completion marker (`data-complete="true"`).

**Visual skill composition and linked simulation fidelity:**
Read [references/visual-and-html.md](references/visual-and-html.md) for companion skill routing (`frontend-design`, `diagram-design`, `anatomy`, `canvas-design`, `generative_ui`), the **6-Domain WCAG-Verified Palette & Typography Matrix** (never clone one stock palette across unrelated subjects), paired `--fb-on-*` contrast tokens (`>= 4.5:1` in light and dark mode), and PhET linked-representation rules (sync SVG geometry with text, reproduce the anchor case, delete dead branches, keep stacked-bar labels clear of neighboring bars, and compute reading time from `.step` `.textContent`).

### 7. Run SME technical audit and mechanical verification

Before validating mechanically, run a 3-part **SME, Alignment, and Geometry Audit**:
1. **Physics, math, clinical, and protocol consistency:** Verify conservation/equilibrium laws across every label on the same diagram (single model assumption), explicit formula parameter/boundary guards, complete proof comparison rules, table-column semantics, and clinical/hardware contraindications.
2. **Constructive alignment & closed human checklists:** Verify every quiz item, recall prompt, and recovery step relies solely on taught mechanisms, inline lookup tables, and explicit human-executable state transitions.
3. **Visual & simulation fidelity:** Verify `<desc>` matches drawn SVG parts, axis ticks share the curve's `mapX`/`mapY` transform, every control updates both SVG shapes and text, and zero pixel coordinates appear in learner captions.

Then run the deterministic validator from this skill's directory:

```bash
python3 scripts/validate_lesson.py <path-to-lesson.html>
```

Fix every reported WCAG contrast error, `.innerText` trap, SVG geometry or caption leak, unexpanded acronym, unclosed POE echo, MC key bias, missing recall `<textarea>`, STE gerund/warning/atomic-step violation, count mismatch, or JS error until the validator prints `[PASS]` (`>= 95.0/100`, zero critical failures).

## Reference files

- [references/pedagogy-and-triage.md](references/pedagogy-and-triage.md) — Content Triage, Concept Inventory & Dependency Matrix, Constructive Alignment, Haladyna MC Design, and Universal SME Accuracy Audit.
- [references/language-registers.md](references/language-registers.md) — ISO 24495-1:2023 and ASD-STE100 rulebook, Degani-Wiener human-factors state transitions, finite-verb `-ing` ban, single-action `<li>` atomicity, and BAD vs. GOOD rewrites.
- [references/visual-and-html.md](references/visual-and-html.md) — Companion skill routing, 6-Domain WCAG-Verified Palette & Typography Matrix, PhET linked-simulation fidelity, synchronized SVG coordinate invariants, and standalone HTML contract.
- [references/checklists-and-examples.md](references/checklists-and-examples.md) — Anti-anchoring placeholder HTML skeleton, `.textContent` reading-time script, POE echo and overt recall wiring, and Stage 7 audit list.
