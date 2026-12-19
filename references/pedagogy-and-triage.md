# Pedagogy, three-depth bounded gap-bridging, constructive alignment, and SME accuracy

Use this reference during Stages 1 to 4, Stage 6, and Stage 7 of `SKILL.md`.

## 1. Problem Demystification & Design Rationale (Before Any Solution)

Learners fail on hard research papers, deep mathematics, and complex software design for two upstream reasons before the first equation even appears:
1. **They do not know what the problem itself is** (e.g., why counting prime numbers relates to zeros of a complex function; why token-level entropy fails to flag hallucinations; why Snapshot Isolation is not already Serializable).
2. **They do not know why each element exists in the source** (e.g., why a paper factors one attention matrix into QK and OV circuits, uses a DETR decoder instead of sliding windows, or computes Dominance Frontiers instead of inserting $\phi$-nodes at every merge block).

**Mandatory Opening Rule:** Section 1 MUST explain the concrete problem statement and show why the obvious/naive approach fails *before* introducing the source's main formalism. Throughout the lesson, every major symbol, layer, or algorithm step MUST state its **design rationale**: *"What breaks if you delete this piece?"*

## 2. Three-Depth Architecture & Bounded Source-Centered Gap-Bridging

Grounded in Reigeluth's Elaboration Theory, Bruner's Spiral Curriculum, and Bounded-Depth Curriculum Knowledge Graph traversal ($k$-hop radius):

When a user supplies dense material (a paper, slides, transcript, or blog post), the source author suffers from the Expert Blind Spot and omits upstream prerequisites. **Keep the user's source as the central narrative spine, and use external research strictly to fill missing causal gaps up to the selected depth budget:**

| Dimension | `low` (Intuitive Problem Map) | `medium` (Working Mental Model — Default) | `high` (Deep First-Principles Mastery) |
|---|---|---|---|
| **Learner profile** | Weak math/background; wants the core intuition and "why" behind a hard paper/problem to follow research discussions. | Technical reader who wants to trace real formulas/architectures by hand and apply/debug them. | Learner lacking upstream foundations who wants ground-up mastery to read the entire research series or implement/verify the system. |
| **External gap-bridging hops** | **0–1 hop (inline only).** No separate prerequisite chapter. Translate each scary symbol into a 2-to-3-number or visual behavior inline. | **1–2 hops (2–3 targeted bridges).** Identify the top 2–3 missing concepts blocking the source (`data-block="prereq-bridge" data-bridge-unlocks="..."`), bridge each concisely, then return immediately to the source. | **2–3 hops (Bounded Prerequisite Ramp).** Research upstream foundational articles/math and teach a dedicated compact ramp before the main source sections. Tag every bridge with `data-block="prereq-bridge" data-bridge-unlocks="..."`. |
| **Hard Stop Rule** | Zero derivations, zero formal proofs, zero secondary edge-case theorems. | Stop bridging once the source's core equations/mechanisms can be hand-traced on a small concrete example. | **Forward-Unlock Invariant:** Every upstream prerequisite MUST unlock a named symbol, equation, or mechanism in the target source. Cut any background math that is not directly used in the target! |
| **Math / Code treatment** | Visual + toy-number intuition showing *what* each term does. | Concrete small-scale numerical/graph walkthrough -> general formula + scope guard. | Full ground-up symbol construction -> concrete + symbolic worked trace -> edge cases, bugs, and failure boundaries. |
| **Procedures & Checks** | `>= 2` SVGs, `>= 2` MCs + `>= 1` recall. STE procedure optional unless prompt asks for one. | `>= 2` SVGs, `>= 2` MCs + `>= 1` recall, worked example, STE operational/diagnostic procedure. | `>= 3` SVGs, `>= 3` MCs + `>= 2` recalls, multiple worked traces, rigorous STE verification/debugging procedure. |
| **Word budget** | `1,100–2,000` words (hard ceiling `2,600`). | `1,800–3,200` words. | `2,600–4,600` words. |

## 3. Content Triage & Concept Dependency Matrix

Sort every candidate fact into three buckets:
1. **CORE (Keep):** Directly needed to explain the problem, the target capability, or the causal chain.
2. **PREREQUISITE BRIDGE (Bounded by Depth):** Missing upstream concept needed to unlock a CORE element. State its forward link explicitly (`"Why we need this: unlocks <exact equation/module>"`). Never tell the learner to open slides, briefs, or external packets.
3. **CUT (Discard Completely):** Speaker logistics, historical trivia, tangential system comparisons, off-scope math that never feeds a target equation, and misleading analogies.

**Dependency Rules:**
- Cap new domain terms at **3–4 per section**; split dense formalisms across focused sections.
- **Zero forward references (`used_section >= introduced_section`):** Audit prose, tables, SVG labels, simulator banners, and checklists.
- **Expand every domain acronym** on its first visible use (`Large Language Model (LLM)`, `DEtection TRansformer (DETR)`, `Negative Log-Likelihood (NLL)`, `Intersection over Union (IoU)`, `Control-Flow Graph (CFG)`, `Static Single Assignment (SSA)`, `Serializable Snapshot Isolation (SSI)`).

## 4. Constructive Alignment, Haladyna Checks & Unspoiled POE

1. **Zero untaught quiz mechanisms (Biggs, 1996):** Every MC option, distractor explanation, and recall answer must rely strictly on mechanisms taught in earlier sections. Test transfer by changing *numbers, graphs, or failure scenarios*, never by introducing untaught concepts.
2. **Haladyna 4-option balance & key rotation:**
   - Give every `[data-quiz="mc"]` **4 options (`a, b, c, d`) balanced within 5–8 words** so length never leaks the key.
   - **Rotate correct keys across `a`, `b`, `c`, and `d`** (`<= 50%` on any single letter across the lesson).
   - Use fresh transfer inputs rather than re-asking the exact worked-example numbers right above.
3. **Roediger & Karpicke overt recall:** Every `[data-quiz="recall"]` MUST contain a `<textarea>` commit box above its reveal button.
4. **Unspoiled POE timing:** If Section 1 includes a `data-quiz="prediction"` prompt, NEVER reveal its answer in the paragraph right above it, and echo the learner's text verbatim inside `[data-prediction-echo="true"]` on the **very first** section that reveals the real mechanism.
5. **Inline reference tables:** Whenever a worked trace or STE procedure references lookup values, include a compact inline table in the lesson.

## 5. Universal SME Technical Accuracy Audit

1. **Explicit scope/parameter guards under every formula:** State simplifying assumptions (`attention-only without MLP/LayerNorm`, `Re(s) > 1 before analytic continuation`, `fully reversed R = -1`, `non-Byzantine crash recovery`) plus boundary guards (divergence, division by zero, false-positive aborts).
2. **Conservation, consistency, and complete proof steps:** Verify every worked numerical/matrix/graph value end-to-end; never mix conflicting model assumptions inside the same diagram; state every comparison rule needed to close a causal proof (such as candidate log-term priority, Beta boundary bounds `[0, 1]`, or strict vs. non-strict dominance).
3. **Exercise every displayed formula:** Every formal equation shown at `medium` or `high` depth must appear in at least one concrete worked calculation or trace.
4. **Clean table semantics & failure boundaries:** Verify every row sits in the right conceptual column and state where the paper/algorithm breaks (e.g., skip-trigram cross-pairing bugs, SpanUQ domain shift / unknown unknowns, SSI false-positive `40001` aborts).
