# Dense Source Packet: A Mathematical Framework for Transformer Circuits (Excerpt & Lecture Notes)

*(Raw technical reading notes distilled from Elhage, Nanda, Olsson et al., Anthropic Transformer Circuits Thread, Dec 2021. Assumes the reader already understands Distill.pub's "circuits" view of neural networks and linear algebra notation.)*

## 1. Architecture Simplification (Attention-Only Toy Transformers)
We strip out MLP layers and ignore LayerNorm scaling to study zero-layer, one-layer, and two-layer attention-only autoregressive transformers.
- Vocabulary size $N_{\text{vocab}}$, context length $n_{\text{ctx}}$, residual stream dimension $d_{\text{model}}$, head dimension $d_{\text{head}}$.
- Tokens are embedded into the residual stream via $x_0 = W_E t$, where $t$ is a one-hot token matrix ($N_{\text{vocab}} \times n_{\text{ctx}}$) and $W_E \in \mathbb{R}^{d_{\text{model}} \times N_{\text{vocab}}}$.
- Logits are read out by unembedding: $T(t) = W_U x_{\text{final}}$.
- Crucially, the residual stream is a linear communication channel (shared vector bus): every attention head $h$ reads a low-rank projection from the residual stream and *adds* its low-rank output back into the residual stream:
  $$x_{l+1} = x_l + \sum_{h \in H_l} h(x_l)$$
- Because $d_{\text{model}}$ is much larger than $d_{\text{head}}$, heads can read and write in nearly orthogonal subspaces without overwriting each other.

## 2. Tensor-Product Factorization of an Attention Head
Using the mixed-product property of tensor (Kronecker) products across sequence positions ($n_{\text{ctx}} \times n_{\text{ctx}}$) and residual dimensions ($d_{\text{model}} \times d_{\text{model}}$), a single attention head acts on residual tensor $x$ as:
$$h(x) = \left(A^h \otimes W_O^h W_V^h\right) \cdot x$$
where the attention pattern $A^h \in \mathbb{R}^{n_{\text{ctx}} \times n_{\text{ctx}}}$ is computed by:
$$A^h = \text{softmax}^*\!\left(x^T W_Q^{hT} W_K^h x\right)$$
(`softmax*` denotes causally masked row-wise softmax so position $i$ attends only to positions $j \le i$).

This factors every head into two completely independent bilinear/linear circuits:
- **QK Circuit:** $W_{QK}^h = W_Q^{hT} W_K^h \in \mathbb{R}^{d_{\text{model}} \times d_{\text{model}}}$. Determines *which* source token $j$ each destination token $i$ attends to.
- **OV Circuit:** $W_{OV}^h = W_O^h W_V^h \in \mathbb{R}^{d_{\text{model}} \times d_{\text{model}}}$. Determines *how* attending to source token $j$ shifts output logits at destination $i$.

## 3. One-Layer Attention-Only Models = Direct Bigram + Skip-Trigrams
Expanding a one-layer model directly from tokens $t$ to logits $T(t)$:
$$T(t) = \left(\text{Id} \otimes W_U W_E + \sum_{h} A^h \otimes (W_U W_{OV}^h W_E)\right) \cdot t$$
- The direct path $W_U W_E$ captures bigram statistics (current token -> next token).
- Each attention head computes **skip-trigrams** of the form `[A] ... [B] -> [C]`: token `B` (query) attends back to earlier token `A` (key) via $W_E^T W_{QK}^h W_E$, and copies/transforms `A` into logit boost for `C` via $W_U W_{OV}^h W_E$.
- **Predicted structural bug:** Because QK (`A` and `B` pairing) and OV (`A -> C` mapping) are factored independently, a head that learns `keep ... in -> mind` and `keep ... at -> bay` also increases logits for nonsense cross-pairings like `keep ... in -> bay` or `keep ... at -> mind`.
- **Copying heads** exhibit positive real eigenvalues in $W_U W_{OV}^h W_E$ (attending to token `X` raises the logit of `X`).

## 4. Two-Layer Models: Virtual Weights, Q/K/V-Composition & Induction Heads
In a two-layer model, a Layer-2 head reads the sum $x_1 = x_0 + \sum_{h_1} h_1(x_0)$, creating **virtual weights** formed by multiplying Layer-2 input projections with Layer-1 output projections:
- **Q-Composition:** $W_Q^{h_2} W_{OV}^{h_1}$ (Layer 1 changes *what* Layer 2 searches for).
- **K-Composition:** $W_K^{h_2} W_{OV}^{h_1}$ (Layer 1 changes *where* Layer 2 matches keys).
- **V-Composition:** $W_{OV}^{h_2} W_{OV}^{h_1}$ (Layer 1 transforms the value payload moved by Layer 2).

The flagship two-layer circuit is the **Induction Head**, which implements in-context copying of arbitrary novel sequences `[A][B] ... [A] -> [B]` via **K-composition**:
1. **Layer 1 (Previous-Token Head):** Attends from position $i$ to position $i-1$ and copies token `[A]`'s identity into position `[B]`'s residual stream subspace.
2. **Layer 2 (Induction Head):** At the second occurrence of `[A]`, its QK circuit matches its query (`[A]`) against the *shifted key* written by Layer 1 into `[B]`'s position (`K-composition`), so it attends directly to `[B]` and uses its copying OV circuit to predict `[B]` next.

*(Note: Real paper omits prerequisite tutorials on what a "circuit" is in neural nets, how matrix multiplication acts on subspaces/rank, how outer/tensor products work, and what eigenvalues mean for copying.)*
