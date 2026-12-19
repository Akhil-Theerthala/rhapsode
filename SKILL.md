---
name: lesson-making
description: >-
  Guides agents to design and generate high-retention, low-cognitive-load lessons
  from first principles using user-provided sources (transcripts, slides, papers,
  briefs), independent research, or both. Enforces content triage and containment,
  causal narrative framing, mechanism-first instruction, dual language registers
  (ISO 24495-1:2023 Plain language for scenes and motivations; ASD-STE100
  Simplified Technical English for procedures, recovery scripts, definitions, and
  checkpoint answers), companion visual skill routing, and deterministic HTML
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

Before reading deeply or drafting, write a 3-line private contract:

- **Target capability:** One observable action the learner can perform after finishing (diagnose, calculate, predict, or recover a failure). Never write "understand X".
- **Proof of mastery:** The diagnostic questions, free-recall prompts, and recovery task that prove the learner gained the capability.
- **Learner baseline and format:** Assumed prior knowledge, plus delivery format (default: single standalone interactive `.html` file). If the user has standing learning instructions in their workspace or global config, honor them alongside this skill.

### 2. Sort and contain information (triage before writing)

Read all user-provided files and gather missing causal facts via research. Sort every fact privately into three buckets (details in [references/pedagogy-and-triage.md](references/pedagogy-and-triage.md)):

| Bucket | Rule | Action |
|---|---|---|
| **Core (Must-Know)** | Removing this fact breaks the target capability. | Teach directly, one idea per content step. |
| **Prerequisite (Inline Once)** | Required to understand a Core step. | State briefly inline where first needed. |
| **Contained / Cut** | Trivia, speaker banter, history digressions, tangents, off-scope tools, decorative examples. | Delete completely. Do not sneak into sidebars. |

Scope the lesson to **3 to 6 content steps** (plus 1 Intro and 1 Summary). Order content steps in strict prerequisite sequence so no step relies on a term or mechanism explained later.

### 3. Build the causal narrative spine (ABT)

Replace "And, And, And" exposition with an **And, But, Therefore** spine built around one real-world failure, bench measurement, clinical case, or operational problem:

- **And:** Establish the concrete baseline system and normal behavior.
- **But:** Introduce the breakdown, anomaly, or constraint that creates tension.
- **Therefore:** Drive every content step as a causal response ("Because of that...") that resolves the problem.

Never force decorative fictional stories onto formal math or syntax; open directly with a real concrete technical problem.

### 4. Teach every content step mechanism-first

For each content step (one idea per step):

1. **Point-stating heading:** State the causal takeaway in sentence case (ISO 24495-1). Never use generic titles such as `Introduction`, `Overview`, `Background`, or `Summary`.
2. **Concrete before symbolic:** Show the observable physical, biological, logical, or numerical cause first. State hidden assumptions explicitly. Never use misleading analogies in place of real causes.
3. **Name after mechanism:** Give the formal technical term or equation only *after* showing how the mechanism behaves. Reuse that exact term consistently.
4. **Zero-magic worked example:** Wrap concrete numerical, code, clinical, or ledger walkthroughs in `data-block="worked-example"`. Show *why* each step transitions to the next.
5. **Explanatory visual:** Draw causal, structural, flow, or state relationships as inline `<svg>` figures (never decorative art or plain text in boxes). Every static SVG must render its core structure and labels without JavaScript.

### 5. Enforce the dual language register

Separate narrative guidance from exact operational/definitional text. Tag HTML blocks explicitly with `data-register="plain"` or `data-register="ste"` so both reader and validator verify compliance. Read [references/language-registers.md](references/language-registers.md) for bad-vs-good rewrites before drafting.

| Lesson element | Register | HTML markup | Hard rules |
|---|---|---|---|
| Problem scenes, motivations, causal walkthroughs, transitions | **ISO 24495-1:2023 (Plain language)** | `data-register="plain"` | Relevant (goal-only), Findable (point headings, short paragraphs <= 90 words), Understandable (familiar words, active voice, mechanism before jargon), Usable (ties directly to action). Zero AI slop words. Zero em dashes (`—`). |
| Procedures and recovery / troubleshooting scripts | **ASD-STE100 (Procedural)** | `data-register="ste" data-ste-type="procedure"` or `"recovery"` | **Max 20 words per sentence.** One instruction per sentence. Active voice and imperative verb first. Place conditions and warnings *before* the command (`If X, do Y.`). No weak modals (`should`, `might`, `try to`, `simply`). |
| Formal definitions, checkpoint answers, explanatory feedback, model answers | **ASD-STE100 (Descriptive)** | `data-register="ste" data-ste-type="definition"` or `"feedback"` | **Max 25 words per sentence.** One topic per sentence. Active voice. Noun clusters <= 3 nouns. Keep articles (`a`, `the`). One exact name per concept. |
| Hazards and supplemental tips inside procedures | **ASD-STE100 (Warnings / Notes)** | `data-register="ste" data-ste-type="warning"` | Warnings/Cautions state exact hazard and command before the risky step. Notes never contain commands. |

### 6. Build retention mechanics and visual HTML delivery

**Retention architecture:**
- **Intro step:** Concrete problem frame, explicit end capability, preview cue ("what to watch for"), and an optional one-line core-concept prediction prompt.
- **Interpolated checkpoints:** Add a check every 1 to 2 steps. Include at least 2 applied diagnostic multiple-choice questions (3 to 4 realistic options within 5 words of each other in length, each failing for a distinct causal reason) plus 1 to 2 free-recall prompts with revealable STE model answers.
- **Explanatory feedback:** Every multiple-choice option must show immediate STE feedback (>= 8 words, <= 25 words per sentence) explaining why the right answer works or why the chosen wrong option fails. Allow retries.
- **Recovery procedure:** Include an ordered STE recovery or troubleshooting script for real-world failure of the mechanism.
- **Summary step:** 4 to 6 concrete takeaways of what the learner can now do, plus a completion marker (`data-complete="true"`).

**Visual and HTML skill composition:**
Read [references/visual-and-html.md](references/visual-and-html.md) to choose companion skills and follow the standalone HTML blueprint:

- **Distinctive HTML layout, palette, typography:** Apply `frontend-design` principles (domain-authentic palette, crisp hierarchy, zero generic SaaS cards, zero tracked-out ALL-CAPS eyebrow pills, zero `←`/`→` arrow chrome).
- **Causal flowcharts, state machines, feedback loops, architecture diagrams:** Apply `diagram-design` rules (orthogonal connectors, <= 9 nodes per diagram, 1 to 2 focal accents, 4px grid, accessible `<title>` + `<desc>`).
- **Physical/mechanical instruments or stateful hardware machines:** Invoke or follow `anatomy` when an isometric interactive physical model explains the concept better than a 2D schematic.
- **Static study poster or printable visual handout (`.png` / `.pdf`):** Invoke `canvas-design` when the user requests a static poster or visual sheet.
- **Antigravity inline widget (<= 450px) or host-integrated HTML artifact:** Follow `generative_ui` theme tokens (`var(--background, var(--fb-bg))`, `var(--foreground, var(--fb-fg))`), declaring `--fb-*` fallbacks on `body` only, never on `:root`.

### 7. Validate mechanically and fix every failure

After writing the HTML lesson, run the validator from this skill's directory:

```bash
python3 scripts/validate_lesson.py <path-to-lesson.html>
```

Inspect every reported issue and STE sentence violation. Rewrite failing sentences or markup and re-run until the command prints `[PASS]` with zero critical failures.

## Reference files

Load these as needed before drafting:

- [references/pedagogy-and-triage.md](references/pedagogy-and-triage.md) — Content Triage rules, Reigeluth Epitome sequence, Concreteness Fading, ABT spine, and technical educator craft patterns.
- [references/language-registers.md](references/language-registers.md) — Complete ISO 24495-1:2023 and ASD-STE100 rulebook with bad-vs-good rewrites.
- [references/visual-and-html.md](references/visual-and-html.md) — Companion skill routing, standalone HTML/CSS/SVG contract, anti-template-slop rules, and accessible SVG template.
- [references/checklists-and-examples.md](references/checklists-and-examples.md) — Compact HTML skeleton and recurring LLM failure modes to avoid.
