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
| **Math / Code treatment** | Visual + toy-number intuition showing *what* each term does; zero lies of commission. | Concrete small-scale numerical/graph walkthrough -> general formula + scope guard. | Full ground-up symbol construction -> **subgoal-labeled algebraic derivations / production algorithms** -> concrete + symbolic worked traces -> edge cases and failure boundaries. |
| **Micro-explorables & checks** | 1 live interactive visual widget; `>= 2` SVGs, `>= 2` MCs + `>= 1` recall. STE procedure optional unless requested. | 2 focused interactive widgets (or 1 dual-view workbench exposing all active parameters); `>= 2` SVGs, `>= 2` MCs + `>= 1` recall, worked example, STE operational procedure. | 2–3 micro-labs (including an ablation / bug-injection toggle); `>= 3` SVGs, `>= 3` MCs + `>= 2` recalls, multiple worked traces, rigorous STE verification procedure. |
| **Word budget** | `1,100–2,000` words (hard ceiling `2,600`). | `1,800–3,200` words. | `2,600–4,600` words. |

## 3. Content Triage & Concept Dependency Matrix

Sort every candidate fact into three buckets:
1. **CORE (Keep):** Directly needed to explain the problem, the target capability, or the causal chain.
2. **PREREQUISITE BRIDGE (Bounded by Depth):** Missing upstream concept needed to unlock a CORE element. State its forward link explicitly (`"Why we need this: unlocks <exact equation/module>"`). Never tell the learner to open slides, briefs, or external packets.
3. **CUT (Discard Completely):** Speaker logistics, historical trivia, tangential system comparisons, off-scope math that never feeds a target equation, and misleading analogies.

**Dependency Rules:**
- Cap new domain terms at **3–4 per section**; split dense formalisms across focused sections.
- **Zero forward references (`used_section >= introduced_section`):** Audit `<nav>` TOC labels, prose, bridge bodies, POE prompts, tables, SVG labels, simulator banners, and quiz/recall checks. Keep `<nav>` TOC labels in plain words; use `data-bridge-unlocks` metadata to name the target formula while keeping bridge prose self-contained.
- **Expand every domain acronym** before its first visible use anywhere in the document (`Large Language Model (LLM)`, `DEtection TRansformer (DETR)`, `Depth-First Search (DFS)`, `Negative Log-Likelihood (NLL)`, `Intersection over Union (IoU)`, `Control-Flow Graph (CFG)`, `Static Single Assignment (SSA)`, `Serializable Snapshot Isolation (SSI)`, `Random Access Memory (RAM)`, `Central Processing Unit (CPU)`).

**Subgoal-Labeled Derivations (`high` depth — Catrambone, 1998):**
- Never jump across a non-obvious algebraic transition (such as transpose reversal `(AB)^T = B^T A^T`, matrix-to-vector Kronecker flattening `vec(X)`, or recursive fixed-point steps) and never dump 12 ungrouped lines of math or pseudocode.
- Group each high-depth derivation or algorithm into **3–4 action-oriented subgoals** (for example: *Subgoal 1: Expand transpose reversal*, *Subgoal 2: Factor position and feature maps*, *Subgoal 3: State vectorization/shape contract*) so learners encode transferable structure.

## 4. Constructive Alignment, Haladyna Checks & Unspoiled POE

1. **Strict backward-only checks (Biggs, 1996):** Every MC option, distractor explanation, and free-recall `<textarea>` prompt MUST test ONLY mechanisms, rules, or procedures taught in the current or earlier sections—NEVER forward-reference an upcoming section (for example, place retry/recovery recall prompts *after* the recovery procedure section). Test transfer by changing *numbers, graphs, or failure scenarios*, never untaught concepts.
2. **Haladyna 4-option balance & varied key rotation:**
   - Give every `[data-quiz="mc"]` **4 options (`a, b, c, d`) balanced within 5–8 words** so length never leaks the key.
   - **Rotate correct keys evenly across `a`, `b`, `c`, and `d`** (`<= 50%` on any single letter) and vary the starting key across lessons instead of reusing one fixed permutation.
   - Use fresh transfer inputs rather than re-asking the exact worked-example numbers right above.
3. **Roediger & Karpicke overt recall:** Every `[data-quiz="recall"]` MUST contain a `<textarea>` commit box above its reveal button.
4. **White & Gunstone POE prerequisite readiness:** Learners cannot make reasoned predictions about undefined symbols. Either phrase a Section 1 `data-quiz="prediction"` strictly in plain observable terms already grounded in Section 1, OR place the POE right after the section that defines its symbols and immediately before the paradox resolution section. Never spoil the answer right above the prompt; echo learner text verbatim in `[data-prediction-echo="true"]` on the **very first** resolution section.
5. **Inline reference tables:** Whenever a worked trace or STE procedure references lookup values, include a compact inline table in the lesson.

## 5. Universal SME Technical Accuracy Audit (Zero Lies of Commission)

1. **Lies of omission, never lies of commission (Cohen & Stewart):** At `low` and `medium` depth, omit formal proofs and secondary corrections cleanly while framing the model as a bounded lens. NEVER attach an asymptotic bound, invariant, or formula to a coarser object when it holds only for a refined one, NEVER omit an enabling hidden assumption (such as positional information for relative-offset attention or reachability for dominance fixed points), and NEVER mislabel distributional/geometric shapes (for example, calling interior-mode bimodal curves with `α, β >= 1` `"U-shaped"`).
2. **Explicit scope/parameter guards under every formula:** State simplifying assumptions (`attention-only without MLP/LayerNorm`, `Re(s) > 1 before analytic continuation`, `open interval (0, 1) epsilon clamping`, `non-Byzantine crash recovery`) plus boundary guards (divergence, division by zero, false-positive aborts).
3. **Two-case boundary audit on every STE checklist & verifier rule:** Test every operational checklist step against one normal case AND one edge/boundary case from your own worked trace (for example, verify that a dominance rule handles both non-`φ` uses with intra-block ordering and `φ`-operand predecessor dominance; verify that matrix composition scores normalize by Frobenius norms; verify exact system parameter names, thresholds, and error codes in recovery scripts).
4. **Exercise every displayed formula & close every causal proof:** Every formal equation shown at `medium` or `high` depth must appear in at least one concrete worked calculation or trace, and every diagram must match the exact semantics of the equations (distinguishing operators from data states and showing full causal paths).
