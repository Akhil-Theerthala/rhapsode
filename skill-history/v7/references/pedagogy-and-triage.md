# Pedagogy, three-depth bounded gap-bridging, constructive alignment, and SME accuracy

Use this reference during Stages 1 to 4, Stage 6, and Stage 7 of `SKILL.md`.

## 1. Problem Demystification & Design Rationale (Before Any Solution)

Learners fail on hard research papers, deep mathematics, and complex software design for two upstream reasons before the first equation even appears:
1. **They do not know what the problem itself is** (why the naive solution fails and what exact quantity or invariant the formalism protects).
2. **They do not know why each element exists in the source** (why each factorization, constraint, data structure, or loss term is present).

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
- **Zero forward references (`used_section >= introduced_section`):** Audit `<nav>` TOC labels, prose, bridge bodies, POE prompts, comparison tables, SVG `<text>`, simulator banners, and quiz/recall checks. Keep `<nav>` TOC labels in plain words; use `data-bridge-unlocks` metadata to name the target formula while keeping bridge prose self-contained. Never list an untaught term in an earlier comparison table or write `"covered in Section N"`.
- **Expand every domain acronym** before its first visible use anywhere in the document (TOC, headings, bridges, SVGs, prose) using `Full Name (ACRONYM)`.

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
4. **White & Gunstone adjacent POE readiness:** Learners cannot make reasoned predictions about undefined symbols. Phrase `data-quiz="prediction"` strictly using terms already defined before it and place it immediately before the resolution section (never put an intervening prerequisite bridge that spoils the answer between the POE and `[data-prediction-echo="true"]`).
5. **Inline tables & failure boundaries:** Include a compact inline lookup table whenever a worked trace or procedure needs reference values, plus a **Scope & Failure Boundaries** table at `medium`/`high` depth contrasting idealizations against real-world production limits.

## 5. Universal SME Technical Accuracy & Executable Parity Audit

1. **Lies of omission, never lies of commission (Cohen & Stewart):** At `low` and `medium` depth, omit formal proofs cleanly while framing the model as a bounded lens. NEVER attach a tighter asymptotic bound or theorem to a coarser approximation, NEVER omit an enabling hidden assumption (such as positional inputs, graph reachability, or domain clamping), and NEVER mislabel distributional or geometric shapes relative to slider bounds.
2. **Executable Python verification (worked traces & boundary inputs):** Before finalizing, run a short Python check verifying:
   - Every worked-example number (means, matrix products, probabilities, bounds, set traces) matches the exact displayed equations.
   - Every interactive widget obeys boundary inputs (`weight = 0`, slider `min`/`max`, symmetric/conservation pairs, non-colliding disjoint writes) and every live caption claim is numerically true on the plotted axis domain.
3. **Two-case boundary audit on every STE checklist & verifier rule:** Test every operational checklist step against one normal case AND one edge/boundary case from your own worked trace (for example, checking non-zero rank-restricted eigenvalues, edge-specific operand dominance plus intra-block ordering, normalized scale-invariant metrics, and exact system config parameters, side-effect guards, and retryable error codes).
4. **Exercise every displayed formula & close every causal proof:** Every formal equation shown at `medium` or `high` depth must appear in at least one concrete worked calculation or trace, and every diagram must match the exact semantics of the equations (distinguishing operators from data states and showing full causal paths).
