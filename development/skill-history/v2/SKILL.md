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
  loops, companion visual skill routing, SME accuracy checks, and deterministic HTML
  validation. Use whenever creating a lesson, interactive tutorial, technical
  explainer, study module, or turning raw lecture/research material into teaching
  content.
---

# Lesson Making

## First principles: what a lesson is

A lesson is not a topic summary or a flat list of facts. A lesson is a bounded causal bridge that moves a learner from a known baseline state to one verified capability inside a 4-chunk working-memory limit.

A lesson can be built from user-provided materials (lecture transcripts, slides, research papers, briefs), independent research, or both. Regardless of source, the finished lesson must be self-contained: the learner never needs to open a slide deck, transcript, or external file to understand every step.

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
- Cap new domain terms at **3 to 4 per content step**. If a biological, physical, or protocol cascade introduces 8+ terms, split it across two focused steps.
- Verify **zero forward references**: no prose, SVG label, slider control, or recovery step may reference a component, variable, or rule before the step that introduces it.
- **Expand every domain acronym** on its first use (for example, `Renin-Angiotensin-Aldosterone System (RAAS)`, `Profit and Loss (P&L)`, `Receiver Operating Characteristic (ROC)`).

### 3. Build the causal narrative spine (ABT)

Replace "And, And, And" exposition with an **And, But, Therefore** spine built around one real-world failure, bench measurement, clinical case, or operational problem:

- **And:** Establish the concrete baseline system and normal behavior.
- **But:** Introduce the breakdown, anomaly, or constraint that creates tension.
- **Therefore:** Drive every content step as a causal response that resolves one gap left by the previous step. Do not bold the words **but** or **Therefore** as mechanical signposts; let the causal logic read naturally.

Never force decorative fictional stories onto formal math or syntax; open directly with a concrete technical problem.

### 4. Teach every content step mechanism-first

For each content step (one idea per step):

1. **Point-stating heading:** State the causal takeaway in sentence case (ISO 24495-1). Never use generic titles (`Introduction`, `Overview`, `Background`, `Summary`).
2. **Concrete before symbolic:** Show the observable physical, biological, logical, or numerical cause first. State hidden assumptions and boundary conditions explicitly. Never substitute misleading analogies for real causes.
3. **Name after mechanism:** Give the formal technical term or equation only *after* showing how the mechanism behaves. Reuse that exact term consistently.
4. **Zero-magic worked example:** Wrap concrete numerical, code, clinical, or ledger walkthroughs in `data-block="worked-example"`. Keep core scenario numbers consistent across steps and explain *why* each transition happens.
5. **Explanatory visual:** Draw real causal, structural, flow, or state geometry as inline `<svg>` figures (coiled inductor paths, vessel lumens, probability curves, log entries — never plain 2x2 HTML tables redrawn in SVG or decorative art). Define `<defs><marker>` arrowheads matched to stroke tokens on every directional flow, current loop, or RPC connector. Every interactive SVG must ship with complete static fallback geometry and labels without JavaScript.

### 5. Enforce the dual language register

Separate narrative guidance from operational and definitional text. Tag HTML blocks explicitly with `data-register="plain"` or `data-register="ste"`. Read [references/language-registers.md](references/language-registers.md) before drafting.

| Lesson element | Register | HTML markup | Hard rules |
|---|---|---|---|
| Problem scenes, motivations, causal walkthroughs, transitions | **ISO 24495-1:2023 (Plain language)** | `data-register="plain"` | Relevant (goal-only), Findable (point headings, paragraphs <= 90 words), Understandable (familiar words, active voice, mechanism before jargon), Usable (ties directly to action). Zero AI slop words. Zero em dashes (`—`). |
| Procedures and recovery / troubleshooting scripts | **ASD-STE100 (Procedural)** | `data-register="ste" data-ste-type="procedure"` or `"recovery"` | **Max 20 words per sentence.** One instruction per sentence. Active voice, imperative verb first. **Urgency first** (stabilize life/hardware before confirmation). Place every condition BEFORE the verb (`If X, do Y.`). Guard every conditional branch explicitly with `If`. Max 7 steps per ungrouped `<ol>` (split > 7 into named phases). Match heading step count to actual `<li>` count. |
| Formal definitions, checkpoint feedback, recall model answers | **ASD-STE100 (Descriptive)** | `data-register="ste" data-ste-type="definition"` or `"feedback"` | **Max 25 words per sentence.** One topic per sentence. Active voice. Noun clusters <= 3 nouns. Keep articles (`a`, `the`). One exact name per concept. |
| Hazards and supplemental tips inside procedures | **ASD-STE100 (Warnings / Notes)** | `data-register="ste" data-ste-type="warning"` | Place Warnings/Cautions immediately *before* the risky step. Put the condition FIRST (`Before resistance tests, discharge...`, never trailing `before/when/unless`). State exact hazard. Notes never contain commands. |

### 6. Build retention mechanics and visual HTML delivery

**Retention architecture:**
- **Closed Predict-Observe-Explain (POE) loop:** Include a core-concept prediction input in Step 1 (`data-quiz="prediction"`). Store the learner's text in JS and **echo it verbatim** inside a dedicated comparison panel (`data-prediction-echo="true"`) on the resolution step beside the real causal answer so the learner reconciles their initial mental model.
- **Interpolated checkpoints:** Add a check every 1 to 2 steps: at least 2 applied diagnostic multiple-choice questions (3 to 4 balanced options within 5 words of each other, each failing for a distinct causal reason; never let a default simulator readout right above give away the answer) plus 1 to 2 free-recall prompts with revealable STE model answers.
- **Explanatory feedback:** Every option shows immediate STE feedback (>= 8 words, <= 25 words/sentence) stating why right works or why wrong fails, with retries allowed.
- **Summary step:** 4 to 6 concrete capability takeaways plus a completion marker (`data-complete="true"`). Avoid filler wellness/break notices unless explicitly requested by user standing rules.

**Visual and HTML skill composition:**
Read [references/visual-and-html.md](references/visual-and-html.md) for companion skill routing (`frontend-design`, `diagram-design`, `anatomy`, `canvas-design`, `generative_ui`) and the standalone HTML/CSS/SVG contract:
- Choose a domain-authentic palette and typographic voice per `frontend-design` (no generic SaaS cards, no tracked ALL-CAPS eyebrow pills, no `←`/`→` button arrows).
- Define `--fb-on-accent` / `--fb-on-warn` / `--fb-on-ok` contrast-paired foreground tokens on `body` (dark ink in dark mode!). **Never hardcode `#ffffff` text on `var(--fb-accent)` or `var(--fb-warn)` fills** in CSS or SVG.

### 7. Run SME technical audit and mechanical verification

Before validating mechanically, perform a 30-second **SME Accuracy & Continuity Audit**:
1. Check every mathematical sign, derivative, and boundary assumption (e.g., signed `z`-scores, equal-variance or CCM assumptions, exact failure-to-symptom physics).
2. Check that every definition is structurally accurate without pedagogical lies (e.g., an inductor stores energy in its magnetic field, Accounts Receivable is uncollected revenue not profit).
3. Check that interactive simulator axis ranges cover the full slider maximum without clipping, and static pre-JS paths match initial JS state.

Then run the deterministic validator from this skill's directory:

```bash
python3 scripts/validate_lesson.py <path-to-lesson.html>
```

Fix every reported issue, dark-mode contrast error, missing arrowhead, unexpanded acronym, unclosed prediction echo, count mismatch, JS error, or STE sentence violation, and re-run until the validator prints `[PASS]` (`>= 95.0/100`, zero critical failures).

## Reference files

- [references/pedagogy-and-triage.md](references/pedagogy-and-triage.md) — Content Triage, Concept Inventory & Dependency Matrix, Concreteness Fading, ABT spine, and SME accuracy habits.
- [references/language-registers.md](references/language-registers.md) — ISO 24495-1:2023 and ASD-STE100 rulebook, urgency-first safety checklists, condition-first warnings, and BAD vs. GOOD rewrites.
- [references/visual-and-html.md](references/visual-and-html.md) — Companion skill routing, `--fb-on-accent` dark-mode contrast contract, `<marker>` arrowhead pattern, POE echo wiring, and HTML rules.
- [references/checklists-and-examples.md](references/checklists-and-examples.md) — Compact HTML skeleton with paired contrast tokens, arrowheads, POE echo, and recurring failure checks.
