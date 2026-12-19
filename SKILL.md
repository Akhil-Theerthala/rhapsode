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
  loops, constructive alignment, domain-authentic visual/HTML skill composition,
  linked simulation fidelity, SME accuracy audits, and deterministic HTML validation.
  Use whenever creating a lesson, interactive tutorial, technical explainer, study
  module, or turning raw lecture/research material into teaching content.
---

# Lesson Making

## First principles: what a lesson is

A lesson is not a topic summary or a flat list of facts. A lesson is a bounded causal bridge that moves a learner from a known baseline state to one verified capability inside a 4-chunk working-memory limit.

A lesson can be built from user-provided materials (lecture transcripts, slides, research papers, briefs), independent research, or both. Regardless of source, the finished lesson must be self-contained: the learner never needs an external slide deck, transcript, lookup table, or prior hidden fact to understand every step and pass every check.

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
- Verify **zero forward references**: no prose, SVG label, table, slider, or recovery step may use a term, symbol, or rule before the step that introduces it.
- **Expand every domain acronym** on its first visible use (`Renin-Angiotensin-Aldosterone System (RAAS)`, `Alternating Current (AC)`, `Intravenous (IV)`, `Profit and Loss (P&L)`).

### 3. Build the causal narrative spine (ABT)

Replace "And, And, And" exposition with an **And, But, Therefore** spine built around one real-world failure, bench measurement, clinical case, or operational problem:

- **And:** Establish the concrete baseline system and normal behavior.
- **But:** Introduce the breakdown, anomaly, or constraint that creates tension.
- **Therefore:** Drive every content step as a causal response that resolves one gap left by the previous step. Do not bold **but** or **Therefore** as template tags; let the causal logic read naturally.

Never force decorative fictional stories onto formal math or syntax; open directly with a concrete technical problem.

### 4. Teach every content step mechanism-first

For each content step (one idea per step):

1. **Point-stating heading:** State the causal takeaway in sentence case (ISO 24495-1). Never use generic titles (`Introduction`, `Overview`, `Background`, `Summary`).
2. **Concrete before symbolic:** Show the observable physical, biological, logical, or numerical cause first. Never substitute misleading analogies for real causes.
3. **Name and bound after mechanism:** Give the formal technical term or equation *after* showing how the mechanism works. Immediately state every simplifying parameter or domain guard (for example, `Valid in CCM`, `Valid when σ = 1.0`, `Assuming ΔAP = 0 under Net-0 supplier terms`).
4. **Zero-magic worked example:** Wrap concrete numerical, code, clinical, or ledger walkthroughs in `data-block="worked-example"`. Keep core scenario numbers consistent across steps, inline any referenced lookup table (such as a compact `z`-score table), and show why each transition happens.
5. **Verified explanatory visual:** Draw real causal, structural, flow, or state geometry as inline `<svg>` figures with `<defs><marker>` arrowheads matched to stroke tokens and static pre-JS fallback geometry. Check wire endpoint continuity (zero mid-air gaps), stop arrows at node perimeters (`endpoint - radius`), keep text clear of lines/shapes, and enforce monotonic time axes (`x_effect >= x_cause`).

### 5. Enforce the dual language register

Separate narrative guidance from operational and definitional text. Tag HTML blocks explicitly with `data-register="plain"` or `data-register="ste"`. Read [references/language-registers.md](references/language-registers.md) before drafting.

| Lesson element | Register | HTML markup | Hard rules |
|---|---|---|---|
| Problem scenes, motivations, causal walkthroughs, transitions | **ISO 24495-1:2023 (Plain language)** | `data-register="plain"` | Relevant (goal-only), Findable (point headings, paragraphs <= 90 words), Understandable (familiar words, active voice, mechanism before jargon), Usable (ties directly to action). Zero AI slop words. Zero em dashes (`—`). |
| Procedures and recovery / troubleshooting scripts | **ASD-STE100 (Procedural)** | `data-register="ste" data-ste-type="procedure"` or `"recovery"` | **Max 20 words per sentence. Exactly ONE sentence and ONE atomic action per `<li>`.** Split compound `and`/`or` commands into separate steps. Active voice, imperative verb first. **Urgency first** (stabilize life/hardware before confirmation). Place every condition FIRST (`If X, do Y.`). Guard every conditional branch explicitly with `If`. Max 7 steps per ungrouped `<ol>` (split > 7 into named phases). Match heading step count to actual `<li>` count. |
| Formal definitions, checkpoint feedback, recall model answers | **ASD-STE100 (Descriptive)** | `data-register="ste" data-ste-type="definition"` or `"feedback"` | **Max 25 words per sentence.** One topic per sentence. Active voice. Noun clusters <= 3 nouns. Keep articles (`a`, `the`). One exact name per concept. |
| Hazards and supplemental tips inside procedures | **ASD-STE100 (Warnings / Notes)** | `data-register="ste" data-ste-type="warning"` | Place Warnings/Cautions immediately *before* the risky step. Put the condition FIRST (`Before resistance tests, discharge...`). State exact hazard. Notes never contain commands. |

### 6. Build retention mechanics and domain-authentic visual HTML

**Retention and constructive alignment (Biggs):**
- **Closed Predict-Observe-Explain (POE) loop:** Put a core-concept prediction input (`id="pred-input"`, `data-quiz="prediction"`) in Step 1. Capture it in JS and **echo it verbatim** inside `[data-prediction-echo="true"]` on the resolution step beside the real mechanism.
- **Constructively aligned checkpoints:** Add a check every 1 to 2 steps: at least 2 applied diagnostic multiple-choice questions (3 to 4 options balanced within 5 words, each distractor failing for a distinct causal reason; never let an adjacent simulator's default readout give away the answer) plus 1 to 2 free-recall prompts with revealable STE answers. Every question and model answer MUST rely strictly on mechanisms taught in earlier steps—test transfer via *new numbers or scenarios*, never untaught facts.
- **Explanatory feedback:** Every option displays immediate STE feedback (`>= 8` words, `<= 25` words/sentence) explaining why right works or why wrong fails, with retries allowed.
- **Summary step:** 4 to 6 concrete capability takeaways plus a completion marker (`data-complete="true"`).

**Visual skill composition and linked simulation fidelity:**
Read [references/visual-and-html.md](references/visual-and-html.md) for companion skill routing (`frontend-design`, `diagram-design`, `anatomy`, `canvas-design`, `generative_ui`), the **6-Domain WCAG-Verified Palette & Typography Matrix** (never clone one stock palette across unrelated subjects), paired `--fb-on-*` contrast tokens (`>= 4.5:1` in light and dark mode), and PhET linked-representation rules (every control updates *both* SVG geometry and labels, reproduces the lesson's anchor case, deletes dead mode branches, checks dynamic bar-label fit, and computes reading time from `.step` `.textContent`, never `.innerText`).

### 7. Run SME technical audit and mechanical verification

Before validating mechanically, run a focused **SME, Alignment, and Geometry Audit**:
1. **Physics/domain & formula guards:** Verify signs, equilibrium loops (e.g., open `R_bot` drives `V_out` to `V_ref`, never `0 V` with `V_FB > V_ref`), general parameters (`σ`, `+ ΔAP`), clinical contraindications (fluid check for volume overload), and protocol timelines (e.g., Raft Fig. 8 Terms 2->3->4->5).
2. **Constructive alignment:** Verify every quiz stem, recall answer, and recovery action uses only concepts and lookup tables provided inside the lesson.
3. **Simulation & SVG fidelity:** Verify every interactive button/slider updates SVG shapes alongside text, matches static pre-JS state, avoids text-line collisions, and keeps causal timelines monotonic.

Then run the deterministic validator from this skill's directory:

```bash
python3 scripts/validate_lesson.py <path-to-lesson.html>
```

Fix every reported WCAG contrast error, `.innerText` trap, SVG geometry issue, unexpanded acronym, unclosed POE echo, compound/multi-sentence STE step, count mismatch, or JS error until the validator prints `[PASS]` (`>= 95.0/100`, zero critical failures).

## Reference files

- [references/pedagogy-and-triage.md](references/pedagogy-and-triage.md) — Content Triage, Concept Inventory & Dependency Matrix, Constructive Alignment, Formula Domain Guards, and SME Accuracy Checklist.
- [references/language-registers.md](references/language-registers.md) — ISO 24495-1:2023 and ASD-STE100 rulebook, single-action `<li>` atomicity, conditional `or` splitting, urgency-first checklists, and BAD vs. GOOD rewrites.
- [references/visual-and-html.md](references/visual-and-html.md) — Companion skill routing, 6-Domain WCAG-Verified Palette & Typography Matrix, PhET linked-simulation fidelity, SVG micro-geometry invariants, and standalone HTML contract.
- [references/checklists-and-examples.md](references/checklists-and-examples.md) — Placeholder-token HTML skeleton (anti-anchoring), `.textContent` reading-time script, POE echo wiring, and pre-validation audit list.
