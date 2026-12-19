# Dense Source Packet: SpanUQ — Span-Level Uncertainty Quantification for LLM Generation (NeurIPS 2026 Brief)

*(Condensed poster/paper brief. Uses standard ML/NLP terminology without introductory tutorials on DETR object queries, Hungarian bipartite matching, Beta distributions, or hidden-state probing.)*

## 1. Task Motivation: Why Token-Level and Sequence-Level UQ Fail
Deploying Large Language Models (LLMs) in high-stakes tasks requires localizing which claims in a generated answer are unreliable. Existing uncertainty quantification (UQ) paradigms sit at two broken extremes:
- **Token-level UQ** (e.g., per-token negative log-probability or token entropy): Noisy and semantically fragmented. Function words ("the", "of", "was") and phrasing synonyms ("born in" vs. "native to") carry high lexical entropy even when the factual claim is certain, whereas hallucinated named entities often have low entropy once the first subword is sampled.
- **Sequence-level UQ** (e.g., Semantic Entropy across $K=10$–$20$ sampled completions): Collapses an entire multi-sentence paragraph into one scalar score, hiding *which* specific claim inside a mostly-correct answer is fabricated, and multiplies inference latency by $10\times$–$20\times$.

We formalize **Span-Level Uncertainty Estimation (SLUE)**: given a prompt $x$ and a single generated response $y = (y_1, \dots, y_T)$, jointly detect semantically coherent claim spans $s_m = [b_m, e_m]$ (each carrying one assessable unit of meaning) and predict a calibrated continuous uncertainty score $u_m \in [0, 1]$ for each span.

## 2. SpanUQ-Bench Dataset Construction
- 20,000 prompts producing ~293,000 annotated spans across QA, biography, and reasoning benchmarks.
- Each candidate span receives a **continuous soft label** $u_m^* \in [0, 1]$ derived from multi-sample claim verification (measuring the fraction of independent reference samples or verifiers that contradict or fail to support that exact claim), capturing graded ambiguity rather than brittle binary 0/1 flags.

## 3. SpanUQ Probe Architecture (~25M Parameters on Frozen Backbone)
SpanUQ attaches a lightweight ~25M-parameter probe onto a **frozen LLM backbone** and runs in a **single forward pass** (10–20× faster than multi-sample baselines):
1. **Multi-Layer Hidden-State Fusion:** Extracts residual hidden states from selected mid-to-late transformer layers (where factual confidence signals peak prior to final vocabulary projection), fuses them via learned scalar layer weights, and passes them through a shallow Token Encoder to obtain token representations $H \in \mathbb{R}^{T \times d}$.
2. **DETR-Style Span Decoder:** Instead of enumerating all $O(T^2)$ contiguous token pairs or relying on brittle regex sentence splitters, SpanUQ introduces $M$ learnable **span queries** $Q \in \mathbb{R}^{M \times d}$ that cross-attend to $H$. Each query slot predicts:
   - Span boundary logits (start index $b_m$, end index $e_m$, plus a "no-span / $\varnothing$" class), aligned to ground-truth spans during training via one-to-one **Hungarian bipartite matching**.
   - Span uncertainty distribution parameters from the decoded span representation.
3. **Mixture of Beta (MoB) Uncertainty Head:** Rather than regressing a single MSE scalar (which under-represents ambiguity on bounded $[0, 1]$ targets), each span slot outputs parameters $\{(\pi_k, \alpha_k, \beta_k)\}_{k=1}^{K}$ defining a **Mixture of Beta distributions**:
   $$p(u \mid z_m) = \sum_{k=1}^{K} \pi_k \, \text{Beta}(u; \alpha_k, \beta_k), \quad u \in (0, 1)$$
   A Beta mixture stays strictly bounded on $[0, 1]$ and models unimodal, U-shaped (polarized), or skewed uncertainty profiles.
4. **Joint Training Objective:** Combines span localization loss (boundary cross-entropy + span IoU), **Beta Negative Log-Likelihood (NLL)** regression on soft labels $u_m^*$, and a **contrastive ranking loss** ensuring higher-uncertainty spans outrank lower-uncertainty spans within the same generation.

## 4. Key Empirical Findings & Failure Boundaries
- Outperforms token-entropy heuristics, sequence-level semantic entropy, and sliding-window probes on SpanUQ-Bench localization F1 and uncertainty AUROC/ECE while running 10–20× faster than multi-sample UQ.
- **Known limits:** Probe calibration degrades under severe domain shift away from the frozen backbone's probe-training distribution; spans longer than the query capacity $M$ or nested conflicting sub-clauses require post-hoc deduplication; single-pass probing cannot detect *unknown unknowns* where the backbone's internal hidden states themselves carry no uncertainty signal (confident memorization errors).
