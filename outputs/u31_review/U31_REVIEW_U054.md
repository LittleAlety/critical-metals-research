# U31 Review: U054 Rank Theory

**Reviewer**: Agent 7 (Independent Scientific Reviewer)  
**Date**: 2026-12-08  
**Status**: Independent derivation of rank bound and model comparison

---

## 1. Independent Derivation of Rank Bound

### Setup

Let **z** ∈ ℝ^q be the state vector (q independent intensive variables).
Let ε ∈ ℝ^n be the experimental input vector (n perturbation directions).

The distribution coefficients are functions of state:
```
D_i = D_i(z),  i = 1,...,n
```

The state depends on inputs:
```
z_a = z_a(ε),  a = 1,...,q
```

### Response Matrix

The response matrix J (n × n) is:
```
J_ij = ∂ln D_i / ∂ε_j
```

By the chain rule:
```
J_ij = Σ_{a=1}^q (∂ln D_i/∂z_a) · (∂z_a/∂ε_j)
```

Define:
- A (n × q): A_{ia} = ∂ln D_i/∂z_a  (sensitivity of metal i to state a)
- B (q × n): B_{aj} = ∂z_a/∂ε_j     (response of state a to input j)

Then:
```
J = A · B
```

### Rank Bound Proof

**Theorem**: rank(J) ≤ q

**Proof**:
1. J = A · B where A is n×q and B is q×n
2. rank(J) ≤ min(rank(A), rank(B))  (submultiplicativity of rank)
3. rank(B) ≤ q  (B has only q rows)
4. Therefore rank(J) ≤ q  ∎

**Verdict**: ✓ **CONFIRMED** — Agent 2's rank bound is mathematically correct.

---

## 2. Analysis of "Complete Mediation" Condition

### Formal Statement

Agent 2 claims: The rank bound holds if and only if complete mediation holds.

**Complete mediation**: D_i(ε) = D_i(z(ε)) for all i

That is, D_i depends on ε **only through** z.

### Is This Equivalent to the Chain Rule?

**My analysis**: The chain rule gives:
```
∂ln D_i/∂ε_j = Σ_a (∂ln D_i/∂z_a)(∂z_a/∂ε_j) + (∂ln D_i/∂ε_j)_direct
```

Complete mediation means (∂ln D_i/∂ε_j)_direct = 0.

**Agent 2's claim**: rank(J) ≤ q ⇔ complete mediation.

**Verdict**: 
- ⇒ direction: If complete mediation fails (direct terms exist), then J gains extra structure, potentially increasing rank. ✓ Correct.
- ⇐ direction: If complete mediation holds, then J = A·B and rank(J) ≤ q. ✓ Correct.

**Conclusion**: ✓ **CONFIRMED** — The equivalence is valid.

---

## 3. Does M2 Have Independent Predictive Power?

### The Core Question

Agent 2 claims M2 (q=2, with state variables {a_L, a_H}) is recommended.

**Key question**: Does M2 predict something M1 cannot, or is it just "M1 with an extra parameter"?

### Mathematical Comparison

**M1** (q=1):
```
D_i = K_i · a_L^{ν_i}
```
- State: only a_L (free extractant activity)
- Rank bound: rank(J) ≤ 1
- Acid dependence enters only through a_L

**M2** (q=2):
```
a_L = f(C_L, [HL⁺], θ)  (mass balance with protonation)
D_i = K_i · a_L^{ν_i}
```
- States: {a_L, a_H}  
- Rank bound: rank(J) ≤ 2
- Acid dependence enters through a_L AND through explicit a_H dependence

### Critical Test: Acid Crossover

**M1 prediction**: Metal selectivity order is **invariant** to acid concentration. Why?
- D_i/D_j = (K_i/K_j) · (a_L/a_L)^{ν} = constant ratio
- Changing acid only scales all D_i by same factor

**M2 prediction**: If pK_a effects differ, selectivity order **can change** with acid.
- Different metals have different extraction pH profiles
- Crossover possible when extraction mechanisms differ

**Agent 2's falsifiable prediction** (from U054_THEORY.md):
> "If two metals show crossover in extraction efficiency as a function of acid concentration, M2 is falsified."

Wait — this seems backwards. Let me re-read...

**Correction**: Agent 2 states:
> "If two metals show **crossover** in extraction efficiency as a function of acid concentration, M2 is falsified (direct acid effect on metal specificity exists)."

This is confusing. Let me analyze:

- M1 predicts NO crossover (all metals respond identically to acid)
- M2 allows crossover (different pK_a values)
- If crossover is observed, M1 is falsified, M2 is supported
- Agent 2 says "M2 is falsified" — this appears to be a typo or confusion

**Verdict**: Agent 2's statement seems internally inconsistent. M2 should be **supported** by crossover, not falsified.

---

## 4. Is M2 Just "Reparameterization" of M1?

### Parameter Count

**M1**:
- 2 parameters per metal (log K_i, ν_i)
- Total: 2n parameters

**M2**:
- 1 parameter per metal (log K_i)
- 1 global parameter (pK_a)
- Total: n + 1 parameters

**Observation**: M2 has FEWER parameters than M1 for n > 1.

### Information Content

The key question is whether M2 adds **new degrees of freedom** or just rewrites M1.

**Analysis**:
- M1: D_i depends on acid ONLY through a_L
- M2: D_i depends on acid through a_L, but a_L itself depends on a_H

The transformation is:
```
M1: a_L = a_L(C_L, loading)  [no explicit acid]
M2: a_L = a_L(C_L, a_H, loading)  [with protonation equilibrium]
```

**Conclusion**: M2 is NOT just reparameterization. It adds a new physical mechanism (protonation) that changes the functional form.

**Independent prediction test**:
- M1: At fixed loading, D_i vs pH is flat (if a_L fixed) or follows extraction equilibrium
- M2: At fixed loading, D_i vs pH has characteristic S-shape (protonation curve)

**Verdict**: ✓ **CONFIRMED** — M2 has independent predictive power through the protonation mechanism.

---

## 5. The "J Rank 1" vs "M2 Allows Rank 2" Apparent Contradiction

### Agent 2's Claims

1. CPFE (M1) has J with rank 1 (structurally)
2. M2 allows rank up to 2

**Question**: If CPFE already has rank 1, how can M2 add rank?

**Resolution**: 

**CPFE (U051.1)**: 
- Single state variable: free extractant l (or a_L)
- J = ν̄ ⊗ (du/dε) — outer product
- rank(J) = 1 always

**M2 (Agent 2's theory)**:
- Two state variables: {a_L, a_H}
- If both a_L and a_H independently affect D_i, then:
  ```
  J_ij = (∂ln D_i/∂a_L)(∂a_L/∂ε_j) + (∂ln D_i/∂a_H)(∂a_H/∂ε_j)
  ```
- This is sum of two outer products: rank(J) ≤ 2

**Key distinction**: CPFE assumes D_i = f(a_L) only. M2 assumes D_i = f(a_L, a_H).

**Conclusion**: No contradiction. M1/M2 are different physical models with different rank bounds.

---

## 6. Critical Analysis: When Does M2 Matter?

### Physical Regime

M2 adds value when:
1. **Protonation is significant**: pH is within ±2 of pK_a
2. **Metal extraction depends on protonation state**: ν_i differs for HL⁺ vs L
3. **Acid varies**: If acid is constant, M2 collapses to M1

### For U040 (Diaz Gomez 2023)

**Conditions**: 7.4 M HNO₃, DGA extractant

**Analysis**:
- DGA pK_a ≈ 3-4 (very weak base)
- At 7.4 M HNO₃, fully protonated
- Protonation state is saturated
- Changing acid slightly doesn't change protonation

**Conclusion**: For U040, M2 likely adds minimal value — the system is in "saturated protonation" regime where M1 is sufficient.

This matches U051.1's finding that J is rank 1 for CPFE (which assumes single state variable).

---

## 7. Overall Verdict on U054

| Claim | Verdict | Notes |
|-------|---------|-------|
| rank(J) ≤ q under complete mediation | **CONFIRMED** | Correct mathematical proof |
| M2 recommended (q=2) | **PARTIALLY SUPPORTED** | M2 has independent power, but may not be needed for U040 |
| M2 falsified by crossover | **REFUTED** (Agent 2 typo) | Crossover supports M2, falsifies M1 |
| Rank bound violation conditions | **CONFIRMED** | Direct terms from non-ideality, complexation, etc. |
| M2 vs M1: independent prediction? | **YES** | Protonation mechanism adds new physics |

### Key Finding

Agent 2 has a **typo/error** in the falsification criterion:
- States: "crossover → M2 falsified"
- Should be: "crossover → M2 **supported**, M1 falsified"

This is a critical error in the theory documentation that needs correction.

---

## 8. Contradictions Found

1. **Agent 2's falsification criterion is backwards**: Crossover supports M2, not falsifies it.

2. **M2 recommendation may be premature for U040**: At 7.4 M HNO₃, DGA is fully protonated; M1 (q=1) may be sufficient.

3. **Rank bound "PROVEN" vs. "NOT_TESTABLE" tension**: Agent 2 claims rank bound is PROVEN (true mathematically), but also notes minimum q is "NOT_TESTABLE" empirically. These are consistent but potentially confusing.

---

*Independent derivation confirms mathematical structure. Physical applicability needs case-by-case assessment.*
