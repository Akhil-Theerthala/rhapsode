# Worked examples

Load this reference when you need a concrete model showing how to keep the same technical claim while changing register, `entry_profile`, or `depth`.

## Softmax: one claim across registers

The examples restrict the domain to nonempty finite vectors, state the binary64 overflow boundary at about 709.783, explain `NaN` via `inf / inf`, and separate exact invariance from binary64 rounding.

```markdown
:::spec
For a nonempty vector of finite logits $z \in \mathbb{R}^K$, softmax returns $p_i = \exp(z_i) / \sum_j \exp(z_j)$.
In IEEE 754 binary64 arithmetic, $\exp(z_i)$ overflows to $+\infty$ when $z_i$ exceeds about 709.783.
Let $m = \max_j z_j$ and $z'_i = z_i - m$. Each shifted logit satisfies $z'_i \le 0$, so every $\exp(z'_i)$ is finite and lies in $[0, 1]$.
Because $\exp(z_i - m) = \exp(z_i)\exp(-m)$, the factor cancels in the ratio. The exact result is unchanged, though binary64 rounding may differ.
:::

:::step
1. Confirm that the vector is nonempty and every logit is finite.
2. Find the largest logit $m = \max_j z_j$.
3. Subtract $m$ from every logit to form $z'_i = z_i - m$.
4. Compute $e_i = \exp(z'_i)$ for each logit.
5. Sum all $e_i$ and divide each $e_i$ by that sum.
:::

:::guide
In IEEE 754 binary64 arithmetic, `exp(z)` overflows to positive infinity once `z` rises above about 709.783. When the largest term overflows, the denominator is infinity, and dividing infinity by infinity produces `NaN`. For a nonempty vector of finite logits, subtract the largest logit $m$ from every entry before calling `exp`. Every shifted logit is at most zero, so the denominator stays finite and lies between 1 and $K$. In exact arithmetic, shifting multiplies every exponential by the same positive factor, $\exp(-m)$, and that factor cancels in the ratio. The exact softmax is unchanged, though binary64 rounding may differ.
:::
```

All three blocks share the same domain, operation, cancellation, result, and rounding caveat. `spec` states the invariant, `step` orders the actions, and `guide` explains why the shift works. None claims bitwise-identical floating-point results.

## Same claim adapted to profile and depth

**Novice (`entry_profile: novice`, `depth: low`)**

Start with finite logits and subtract the largest one from every entry. For logits 800 and 799, that gives 0 and -1. `exp(0)` is 1 and `exp(-1)` is about 0.368, so the denominator is finite and the probabilities are about 0.731 and 0.269. Without the shift, binary64 computes `exp(800)` as infinity and returns `NaN`. In exact arithmetic, shifting multiplies all exponentials by the same factor, so the factor cancels and the probabilities do not change.

**Practitioner (`entry_profile: practitioner`, `depth: medium`)**

In binary64 arithmetic, `exp(z)` overflows above about 709.783, and `inf / inf` produces `NaN`. For finite logits, subtract `m = max z` before exponentiating. Each shifted logit is at most zero, so every exponential stays finite and the denominator lies in `[1, K]`. The factor `exp(-m)` cancels, so the exact softmax is unchanged, though rounding may differ. Shifting by an arbitrary constant such as 900 also preserves the exact ratio, but can underflow or lose precision.

**Advanced (`entry_profile: advanced`, `depth: high`)**

For nonempty finite $z \in \mathbb{R}^K$, let $m = \max_j z_j$ and $T_m(z) = z - m\mathbf{1}$. Then $\operatorname{softmax}(T_m(z)) = \operatorname{softmax}(z)$ because $\exp(-m)$ cancels in numerator and denominator.

The shifted vector has maximum 0. Its exponential sum lies in $[1, K]$, which prevents overflow from large positive logits without changing the exact function. The shift does not repair nonfinite input: any $+\infty$ entry or an all-$-\infty$ vector yields `NaN`. The shift also does not prevent underflow of negligible relative weights. Binary64 rounding can differ from unshifted evaluation.

The three versions keep the same domain, shift, invariance, and caveats. Added detail changes support and cognitive work, not the central claim. The novice example uses concrete values first. The practitioner version contrasts an arbitrary shift. The advanced version states the invariant and failure boundary formally.
