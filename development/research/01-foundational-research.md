# Foundational research for the lesson-making skill

This document records the research basis for designing a lesson-making skill aimed at steering AI agents, including smaller or less capable models such as Gemini Helium, to produce high-retention, low-cognitive-load lessons from first principles.

## 1. What a lesson is from first principles

A lesson is not an encyclopedia entry, a topic summary, or a flat list of facts ("And, And, And"). From first principles of human cognition, a lesson is a bounded causal bridge that moves a learner from a known baseline state to a verified new capability without overflowing working memory.

Four empirical constraints define every effective lesson:

1. **Bounded working memory.** Pure focus of attention holds about 4 chunks (3 to 5) without rehearsal (Cowan, 2001). Sweller's Cognitive Load Theory separates mental effort into intrinsic load (inherent element interactivity), extraneous load (clutter and poor design), and germane load (building mental models). A lesson succeeds when it cuts extraneous load to zero, stages intrinsic load one causal idea at a time, and spends working memory on germane schema construction.
2. **Goal-first backward design.** Wiggins and McTighe's Backward Design establishes three stages in strict order: (a) state the observable end capability, (b) define the evidence that proves the learner gained it, and (c) design only the instruction that produces that evidence. Starting with "cover everything in the slides" causes scope bloat.
3. **Problem-centered causal sequence.** Merrill's First Principles of Instruction and Randy Olson's ABT (And, But, Therefore) structure show that exposition fails when facts connect only with "and". Effective technical explanation starts with a real problem (Agreement -> Contradiction -> Consequence), activates prior baseline facts, demonstrates mechanisms in causal order, lets the learner apply them, and ends with transfer.
4. **Testing and feedback drive retention.** Practice testing beats restudy (Adesope et al., 2017, g = 0.51; Yang et al., 2021, g = 0.50). High-information explanatory feedback (Wisniewski et al., 2020, d = 0.99) strongly outperforms right/wrong feedback (d = 0.46) and stops learners from memorizing multiple-choice distractors. Interpolated checkpoints every 1 to 2 segments reduce mind-wandering (Szpunar et al., 2013).

## 2. Information sorting, containment, and sequencing

Models fail most often *before* they write prose: they dump everything from source slides, transcripts, or internal memory onto the page. Instructional design solves this through two disciplined pre-writing operations:

### Content triage and containment (Harp & Mayer; Sundararajan & Adesope)
- **Seductive details effect.** Interesting but non-essential trivia, jokes, historical sidebars, and decorative visuals harm learning and retention (Sundararajan & Adesope, 2020, g = -0.33 overall, g = -0.37 retention). They hijack working memory and divert schema formation away from the causal mechanism.
- **Three-bucket triage.** Before drafting, sort every source fact into:
  1. **Core (Must-Know):** Facts and causal links without which the learner cannot achieve the stated outcome.
  2. **Prerequisite (Inline Once):** Foundational facts assumed by the Core that must be stated briefly inline so the lesson is self-contained. Never tell the reader to open slides, transcripts, or external files.
  3. **Contained / Cut (Nice-to-Know & Noise):** Off-topic tangents, redundant recaps, speaker filler, trivia, and advanced edge cases outside this lesson's target capability. Discard them explicitly.

### Macro-to-micro sequencing (Reigeluth's Elaboration Theory; Fyfe & McNeil)
- **Epitome and zoom-lens sequence.** Start with a simple, concrete, working whole-system view (the epitome) rather than abstract taxonomy. Zoom into one mechanism at a time in strict prerequisite order, then zoom back out to synthesize how the parts interact.
- **Concreteness fading and mechanism-first.** Fyfe and McNeil's concreteness fading moves explicitly from **Concrete (observable phenomenon/numbers) -> Iconic (causal diagram) -> Symbolic (formal term/equation)**. Explaining *how* a mechanism operates before giving its technical name prevents symbol-pushing and jargon overload.
- **Real causes over analogies.** Analogies often smuggle false assumptions (such as teaching electrical circuits solely as water pipes without showing where the mapping breaks). Use real physical, biological, logical, or economic causes. State hidden assumptions explicitly.

## 3. Craft patterns from master technical educators

Six widely studied technical educators converge on concrete structural habits that translate directly into agent instructions:

| Educator | Signature mechanism | Actionable rule for lessons |
|---|---|---|
| **Andrej Karpathy** (*Zero to Hero*, micrograd) | Zero-magic bottom-up build; real failure modes and live debugging | Never hide key mechanics behind black boxes. Show a concrete, minimal worked example with real numbers or state, and include a real failure/recovery case. |
| **Jay Alammar** (*The Illustrated Transformer*) | Progressive spatial diagrams; consistent visual encoding of inputs to outputs | Build mental models visually step by step. Reuse consistent node shapes and color semantics across steps instead of dropping one overloaded diagram at once. |
| **Sebastian Raschka** (*Build an LLM From Scratch*, *Ahead of AI*) | Text-to-example parity; evolutionary "why this exists" framing | Pair every conceptual explanation directly with a concrete worked step. Show the exact failure of the simpler method that forced the mechanism to exist. |
| **Bartosz Ciechanowski** (interactive physics essays) | Tangible causal mechanics; diagrams tied directly to system variables | Every figure must depict causal, structural, flow, or state relations—never text-in-boxes or decoration. Put labels directly on elements (spatial contiguity, g = 0.63). |
| **Andy Matuschak** (*Quantum Country*, Mnemonic Medium) | Interleaved active recall woven into prose | Embed brief retrieval and diagnostic prompts right after core mechanisms, not only in a distant quiz at the end. |
| **3Blue1Brown / Distill** | Visual intuition precedes formal notation | Introduce formulas or formal definitions only after the visual and causal behavior is obvious, and map every symbol back to a visible quantity. |

## 4. Dual language register specification

Lessons serve two distinct cognitive tasks: building a coherent mental model (motivation, scenes, causal walkthroughs) and executing or recalling exact rules (procedures, recovery scripts, definitions, checkpoint answers). A single register fails one of those tasks. The skill therefore enforces a strict dual-register contract.

### Register A: ISO 24495-1:2023 (Plain language)
**Applies to:** Problem framing, scenes, motivations, causal narrative transitions, and conceptual walkthroughs.

ISO 24495-1:2023 defines plain language around four interdependent principles centered on reader success:
1. **Relevant (5.1):** Match audience baseline; include only facts needed for the reader's goal; cut extraneous background.
2. **Findable (5.2):** Logical hierarchy; point-stating headings (never generic "Overview" or "Introduction"); scannable short paragraphs and structured layouts.
3. **Understandable (5.3):** Familiar words; explain necessary technical terms immediately after their mechanism; clear sentence structure; logical causal flow.
4. **Usable (5.4):** Directly enables the learner to decide, predict, or act on the knowledge.

### Register B: ASD-STE100 (Simplified Technical English)
**Applies to:** Step-by-step procedures, failure-recovery / troubleshooting scripts, formal definitions, warnings/cautions, and checkpoint answers/explanatory feedback.

Key ASD-STE100 structural rules enforced in Register B:
1. **Sentence length caps:** Maximum **20 words** per procedural sentence; maximum **25 words** per descriptive sentence (definitions, checkpoint feedback).
2. **One instruction per procedural sentence; one topic per descriptive sentence.**
3. **Active voice and imperative mood:** Procedures use active voice and imperative commands starting with a clear base verb ("Open the valve.", not "The valve should be opened."). Definitions and feedback use active voice wherever an actor exists.
4. **Conditions and warnings first:** State the precondition or hazard before the action ("If voltage drops below 4.5 V, check the diode."). Warnings/cautions name the exact hazard; Notes never contain commands.
5. **Short noun clusters and consistent terms:** Keep noun clusters to at most 3 nouns. Use one exact name per concept throughout. Never drop grammatical articles ("a", "the") to shorten a sentence. Never convert a technical noun into a verb.

## 5. Failure modes of smaller/weaker LLMs and how skills prevent them

Research on LLM-generated instruction and smaller-model skill adherence highlights recurring failure patterns:

1. **Textbook dump / AAA listing:** Models dump encyclopedic sections linked by "also" and "additionally" instead of a causal problem arc.
2. **Curse of knowledge / jargon-first:** Models open with formal definitions before explaining the concrete phenomenon.
3. **Seductive fluff and fake analogies:** Models pad intros with dramatic filler ("In today's fast-paced world...") or misleading metaphors instead of real mechanisms.
4. **External source leaks:** Given slides or transcripts, models write "As shown in Slide 3" or "The speaker mentions" instead of making the lesson self-contained.
5. **Superficial worked examples:** Models state steps without showing real values or explaining *why* each transition occurs.
6. **Weak checkpoints:** Multiple-choice distractors are obviously absurd or mismatched in length; feedback says only "Correct!" without explaining why right works and wrong fails.
7. **Register bleed:** Procedures turn into long passive narratives; definitions run 40+ words with nested clauses.
8. **Decorative or broken visuals:** SVGs either get skipped, collapse into generic text-boxes, overflow viewBoxes, use < 12px text, or fail dark/light contrast.

**How `SKILL.md` prevents these failures on smaller models:**
- Keep `SKILL.md` lean (< 500 lines) with an explicit ordered pipeline and mandatory pre-writing artifacts (Content Triage + Causal Blueprint).
- Offload deep rules, examples, and HTML templates into `references/` via progressive disclosure.
- Use concrete bad-vs-good rewrites and strict negative constraints.
- Encode mechanical rules into a runnable script (`scripts/validate_lesson.py`) and require the agent to run it until it passes (Encode Lessons in Structure).

## 6. Companion visual and HTML skill routing

The skill composes with installed specialized skills rather than reinventing them:

| Deliverable or visual need | Companion skill to invoke / follow | Role in lesson |
|---|---|---|
| Standalone HTML visual polish, typography, palette, responsive layout | `frontend-design` | Gives the lesson domain-authentic styling without generic SaaS cards or AI-slop chrome. |
| Causal flowcharts, feedback loops, state machines, architecture, data flows | `diagram-design` | Editorial inline SVG diagrams on a 4px grid, <= 9 nodes, orthogonal connectors, verified geometry. |
| Physical or mechanical instruments, interactive stateful machines | `anatomy` | High-craft interactive isometric SVG instruments when a physical machine *is* the explanation. |
| Printable static study poster, conceptual visual sheet (`.png` / `.pdf`) | `canvas-design` | Museum-grade visual art summary sheet when a static print/poster artifact is requested. |
| Antigravity inline interactive widget (<= 450px) or side-pane HTML artifact | `generative_ui` | Proper host theme variables (`--background`, `--foreground`), light/dark parity, zero `:root` fallback override. |

## 7. Selected diverse evaluation topics

To validate the skill across distinct cognitive structures and input modes without overfitting:

| ID | Domain | Input mode | Topic | Core causal & structural challenge |
|---|---|---|---|---|
| `electronics` | Hardware / Power Electronics | Research-based | How a Buck Converter Steps Down DC Voltage | Physical causality (inductor flux/current continuity), circuit SVG states (switch ON vs OFF), real duty-cycle math, fault recovery script. |
| `medicine` | Clinical Physiology / Pharmacology | Research-based | How RAAS Regulates Blood Pressure and Where ACE Inhibitors Act | Multi-organ negative feedback loop, causal biology without analogies, clinical diagnostic checkpoints, drug-intervention troubleshooting. |
| `psychology` | Cognitive / Experimental Psychology | Research-based | Signal Detection Theory: Separating Sensitivity from Decision Bias | Distinguishing 2 interacting mechanisms ($d'$ vs criterion $\beta$), concrete 2x2 outcomes (hit/miss/FA/CR), real worked calculation, bias-adjustment procedure. |
| `distributed-systems` | Software / Consensus Protocols | **Noisy user-provided transcript + slide notes** | Preventing Split-Brain Writes with Raft Terms and Quorum Commits | Heavy information sorting & containment (cutting speaker tangents/jokes), zero external slide/transcript references, state diagram, partition recovery script. |
| `finance` | Accounting / Corporate Finance | Hybrid user brief + research | Why Profitable Companies Run Out of Cash: Accrual Timing and Working Capital | Non-STEM domain test, concrete worked ledger numbers, cash-conversion-cycle diagram, liquidity crisis recovery procedure. |
| `holdout-materials` *(Gen 4 unseen)* | Materials Science / Mechanical Engineering | Research-based | Metal Fatigue and Crack Propagation Under Cyclic Loads | Unseen holdout topic tested only in Gen 4 to prove generalization (stress concentration, S-N curve, Paris-law growth intuition, inspection/prevention procedure). |
