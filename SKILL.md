---
name: lesson-making
description: >-
  Guides agents to design and generate standalone, high-retention, low-cognitive-load
  interactive lessons from first principles for complex technical, mathematical,
  research-paper, and software-design topics. Uses user-provided sources (papers,
  slides, transcripts, briefs), targeted external research, or both across three
  explicit depth levels (low, medium, high) with bounded source-centered prerequisite
  gap bridging. Enforces problem-first demystification, design-rationale mapping,
  causal ABT narrative framing, mechanism-first instruction, dual language registers
  (ISO 24495-1:2023 Plain language for scenes, intuition, and motivations; ASD-STE100
  Simplified Technical English for procedures, definitions, warnings, and checkpoint
  answers), Distill-style navigable HTML/SVG visual composition, Haladyna-balanced
  checks, SME accuracy audits, and deterministic HTML validation. Use whenever
  creating a standalone lesson, interactive explainer, research-paper walkthrough,
  or turning dense technical material into teaching content.
---

# Lesson Making

## First principles: what a lesson is

A lesson is not a topic summary, a slide dump, or a rigid quiz wizard. A lesson is a **self-contained causal bridge** that moves a learner from not even knowing what the problem is to a clear, verified mental model—and, at higher depths, operational mastery—without cognitive overload.

This skill operates **completely independently** of personal chat-format preferences. It generates a standalone, scrollable, navigable interactive HTML lesson (in the tradition of Distill.pub, Bartosz Ciechanowski, Jay Alammar, and Andrej Karpathy) directly from user sources, external research, or both.

## Workflow (follow in strict order)

### 1. Define the lesson contract, depth level, and problem statement

Before drafting, write a 4-line private contract:

- **Depth level (`low`, `medium`, or `high` — default `medium`):** Select the exact depth requested by the user (details in [references/pedagogy-and-triage.md](references/pedagogy-and-triage.md)). Declare `data-depth="low|medium|high"` on `<body>`.
- **Problem demystification:** State in one plain sentence *what the actual problem is* and *why the naive approach fails*—assuming the learner may not even understand the problem statement yet.
- **Target capability & proof:** One observable action the learner can perform after finishing (explain why each formula term exists, hand-trace the algorithm, diagnose a failure, or run an operational checklist), proven by applied checks.
- **Design-rationale map:** For every major equation term, architectural module, or theorem in the target source, write one line answering: *"What breaks if you remove this piece?"*

### 2. Sort, contain, and run bounded prerequisite gap-bridging

Read all user-provided sources first. Dense papers, slides, and posts almost always omit upstream prerequisites that the learner does not know they are missing. **Keep the user's source and core problem as the central spine; use external research ONLY to fill missing causal gaps, strictly bounded by depth level:**

| Depth | Target Reader & Goal | Prerequisite Gap-Bridging Budget (External Research) | Math / Formalism & Scope |
|---|---|---|---|
| **`low`** | Weak math/background; wants to grasp **what the problem is**, **what the math/system does intuitively**, and **why each piece exists** to follow research talks. | **0–1 hop (inline intuition only).** No separate prerequisite chapters. Translate scary symbols into 2-to-3-number or visual behavior inline; external research verifies plain meaning only. | Conceptual/visual math on toy numbers; skip derivations and formal proofs. Target `1,100–2,000` words (hard ceiling `2,600`), `>= 2` SVGs, `>= 2` MCs + `>= 1` recall. |
| **`medium`** *(default)* | Wants a **working mental model**: follow the source's real formulas/architecture, trace concrete examples by hand, and apply or debug the system. | **1–2 hops (top 2–3 targeted gap bridges).** Pull external sources *only* to fill the 2–3 missing concepts blocking the source (`data-block="prereq-bridge" data-bridge-unlocks="..."`), then return immediately to the source spine. | Concrete small-example hand trace before general equations; explicit scope guards; operational STE checklist when relevant. Target `1,800–3,200` words, `>= 2` SVGs, `>= 2` MCs + `>= 1` recall. |
| **`high`** | Wants **deep first-principles mastery** despite missing upstream foundations so they can read the full research series or implement/debug the system. | **2–3 hops (explicit Bounded Prerequisite Ramp).** Research upstream foundational works and build a compact ramp (`data-block="prereq-bridge" data-bridge-unlocks="..."`) before the main mechanism. | Ground-up symbol unpacking, concrete + symbolic worked traces, edge cases/failure modes, rigorous STE verification checklist. Target `2,600–4,600` words, `>= 3` SVGs, `>= 3` MCs + `>= 2` recalls. |

**Hard Stop Rule (Anti-Rabbit-Hole Invariant):** Every external prerequisite concept MUST explicitly state which exact equation, symbol, or design choice in the target source it unlocks (`data-bridge-unlocks="<target element>"`). If an external topic does not directly unlock an element in the target source, **delete it**.

Then run a private **Triage & Dependency Check**:
- **Cut** speaker banter, historical detours, off-scope tangents, and external file references (`"the brief states"`, `"Slide 4"`).
- **Zero forward references everywhere:** Introduce at most 3–4 new domain terms per section; never use an undefined term, symbol, error code, or acronym in prose, `<nav>` TOC labels, bridge prose, SVG labels, POE prompts, or earlier comparison tables (`data-bridge-unlocks` holds forward target metadata; bridge body stays self-contained).
- **Expand every domain acronym** before its first visible use anywhere in the page (TOC, headings, bridges, SVGs, prose) — e.g., `Full Name (ACRONYM)`.

### 3. Build the causal narrative spine (ABT)

Replace flat "And, And, And" exposition with an **And, But, Therefore** causal arc anchored in one concrete problem, running example, or failure scenario:
- **And:** Ground the concrete baseline problem or normal system behavior.
- **But:** Expose the exact breakdown, paradox, or flaw in the naive approach.
- **Therefore:** Drive every section as a causal response that introduces one element because the previous section left an unsolved gap. Never bold mechanical **but** / **Therefore** tags in prose.

### 4. Teach every section mechanism-first with color-coded math & visuals

1. **Point-stating heading:** State the causal takeaway in sentence case (ISO 24495-1). Never use generic headings (`Introduction`, `Overview`, `Summary`).
2. **Problem -> Cause -> Name -> Why it is here (Zero lies of commission):** Show observable behavior on a small concrete example first, name the formal term/equation *after* the mechanism, state idealization assumptions and domain/rank bounds directly underneath, and explain *why* the source includes that element. At `low`/`medium` depth, omit heavy proofs (*lies of omission*), never misattribute a tighter bound to a coarser approximation, and never hide a required enabling assumption.
3. **Color-coded math & subgoal-labeled derivations:** Match semantic CSS token colors across prose terms, displayed equations, and SVGs. At `high` depth, break non-obvious algebraic transitions and production algorithms into **3–4 action-oriented subgoals** (Catrambone subgoal labeling) instead of skipping steps.
4. **Zero-magic worked example (`data-block="worked-example"`):** At `medium` and `high` depth, trace the same anchor example step by step, exercise every displayed equation at least once, and include a compact **Scope & Failure Boundaries** table contrasting idealizations against real-world limits.
5. **Verified static-first `<svg>` visuals & dynamic plots:** Follow strict 5-layer painter's order (`grid -> edges stopping at shape perimeters -> node shapes -> edge label pills >= 8px clear of node boxes -> node text`), pre-seed non-empty `d`/`points` on every static/interactive `<path>`/`<polyline>`, group moving labels + backdrops in `<g transform>`, match `<marker>` colors to strokes, render math with Unicode + `<tspan>` (never raw `^{...}`/`_{...}`), auto-scale dynamic plot Y-axes with ~12% headroom (no flat-top clipping or `< 15%` squashing), and apply `window.devicePixelRatio` to any `<canvas>`. Never leak pixel coordinates into captions.

### 5. Enforce the dual language register

Separate narrative guidance from operational and definitional text using `data-register="plain"` and `data-register="ste"`. Read [references/language-registers.md](references/language-registers.md) before drafting.

| Lesson element | Register | HTML markup | Hard rules |
|---|---|---|---|
| Problem frames, prerequisite intuition, motivations, causal narrative | **ISO 24495-1:2023 (Plain language)** | `data-register="plain"` | Relevant (goal-only), Findable (point headings, paragraphs <= 90 words), Understandable (familiar words, active voice, mechanism before jargon), Usable. Zero AI slop. Zero em dashes (`—`). |
| Operational, diagnostic, debugging, or recovery procedures | **ASD-STE100 (Procedural)** | `data-register="ste" data-ste-type="procedure"` or `"recovery"` | **Max 20 words/sentence. Exactly ONE sentence and ONE atomic imperative action per `<li>`.** Split compound `and`/`or` commands. Finite verbs only (`Before you ...`, never `Before ...ing`). Urgency first + closed human state transitions (human actions only; record inputs before formulas). Condition FIRST (`If X, do Y.`). Max 7 steps per `<ol>`; heading count matches `<li>` count. |
| Formal definitions, checkpoint feedback, recall model answers | **ASD-STE100 (Descriptive)** | `data-register="ste" data-ste-type="definition"` or `"feedback"` | **Max 25 words/sentence. Complete sentences with subject + active finite main verb** (never verbless `"Term: A noun phrase..."` fragments; avoid `-ing` participles). One defined term per `<p>`; concise recall answers (1–2 sentences); noun clusters <= 3 nouns. |
| Hazards and cautions before procedures | **ASD-STE100 (Warnings)** | `data-register="ste" data-ste-type="warning"` | Place immediately *before* the risky procedure. **Max 20 words/sentence, single atomic command, finite-verb condition FIRST.** State exact hazard. |

### 6. Build micro-explorables, retention checks, and Distill-style navigable HTML

- **Navigable standalone layout with wired scroll-spy:** Use a scrollable Distill.pub / Ciechanowski essay layout with a **sticky `<nav>` Table of Contents** (plain-word labels, never unexpanded acronyms), a scroll progress bar, and working scroll-spy JS that updates `.active` as the reader scrolls.
- **Depth-calibrated micro-explorables (Bret Victor / Distill craft):** Anchor compact, static-first interactive widgets directly to prose claims, expose every active model parameter transparently, and boot steppers cleanly at **Step 1**:
  - `low`: 1 high-impact visual interactive widget with direct manipulation.
  - `medium`: 2 focused interactive widgets (or 1 dual-view workbench) covering both an intermediate building block and the climax mechanism.
  - `high`: 2–3 micro-labs across key pipeline stages, including an **ablation / bug-injection toggle** so learners break the climax mechanism live.
- **Unspoiled adjacent POE (White & Gunstone):** Phrase `data-quiz="prediction"` (`<textarea id="pred-input">`) strictly using terms already defined before it and place it immediately before its resolution section (never put a spoiling bridge between POE and echo). Echo learner text verbatim in `[data-prediction-echo="true"]` on the resolution section.
- **Backward-only Haladyna checks & overt retrieval:** Every 4-option MC (`a/b/c/d` balanced within 5–8 words, varying starting key and rotating evenly across `a`, `b`, `c`, `d` on fresh transfer scenarios) and every overt `<textarea>` free-recall prompt MUST test ONLY mechanisms already taught in earlier sections (place procedural recalls *after* the procedure section). At `low` depth, consider adding a compact 4-step STE misconception-audit checklist when common myths surround the topic.
- **Visual skill composition:** Read [references/visual-and-html.md](references/visual-and-html.md) for companion skill routing (`frontend-design`, `diagram-design`, `anatomy`, `canvas-design`, `generative_ui`), the **6-Domain WCAG-Verified Palette & Typography Matrix** (`>= 4.5:1` light & dark on `body` only), and plot/SVG invariants.

### 7. Run executable SME verification and deterministic validation

1. **Executable parity & boundary audit:** Run a short Python check confirming (a) every worked-example number matches the exact displayed formula, (b) every interactive widget holds at boundary inputs (`weight = 0`, `min/max`, symmetric/conservation pairs, disjoint state transitions), and (c) every live caption claim is numerically true on the plotted domain.
2. **Adversarial verifier & dependency audit:** Test EVERY STE verifier or operational checklist rule against both one normal case AND one boundary case from your own worked trace (checking edge-specific rules, normalized metrics, rank/domain limits, and exact system config/error codes). Confirm zero forward references across TOC, bridges, SVGs, POE, and checks.
3. Run the deterministic validator matching the requested depth:

```bash
python3 scripts/validate_lesson.py --depth <low|medium|high> <path-to-lesson.html>
```

Fix every reported issue until the validator prints `[PASS]` (`>= 95.0/100`, zero critical failures).

## Reference files

- [references/pedagogy-and-triage.md](references/pedagogy-and-triage.md) — Three-Depth Architecture (`low`/`medium`/`high`), Bounded Gap-Bridging & Hard-Stop Unlock Rules, Problem Demystification, Constructive Alignment, Haladyna MC Balance, and SME Audit.
- [references/language-registers.md](references/language-registers.md) — ISO 24495-1:2023 and ASD-STE100 rulebook, Degani-Wiener human state transitions, finite-verb `-ing` ban, single-action `<li>` atomicity, and BAD vs. GOOD rewrites.
- [references/visual-and-html.md](references/visual-and-html.md) — Distill/Ciechanowski navigable layout, companion skill routing, 6-Domain WCAG-Verified Palette Matrix, color-coded math, PhET linked-simulation fidelity, and SVG micro-geometry invariants.
- [references/checklists-and-examples.md](references/checklists-and-examples.md) — Anti-anchoring Distill-style navigable HTML v7 skeleton, prerequisite-bridge markup, finite-verb definitions, POE & recall wiring, and Stage 7 audit list.
