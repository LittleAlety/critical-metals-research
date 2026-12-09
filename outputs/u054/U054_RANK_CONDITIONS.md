# Rank Conditions for Multistate Response Theory

## 1. Statement of the Rank Bound

**Theorem (Rank Bound)**: Under the **complete mediation condition**, the response matrix J satisfies:

```
rank(J) ≤ q
```

where q is the number of independent state variables.

**Proof**: J = A · B, where A (n×q) maps state sensitivities to metal responses and B (q×n) maps input perturbations to state responses. Since B has only q rows, rank(B) ≤ q. By submultiplicativity of rank, rank(J) ≤ rank(B) ≤ q. ∎

---

## 2. Complete Mediation Condition

### 2.1 Formal Statement

The complete mediation condition holds **if and only if**:

```
∀ i ∈ {1,...,n}, ∀ j ∈ {1,...,n}:
   D_i(ε) = D_i(z(ε))
```

That is, the distribution coefficient of every metal depends on the experimental inputs **only** through the state vector **z**.

### 2.2 Equivalent Conditions

The following are equivalent to complete mediation:

1. **Chain rule form**:
   ```
   ∂ln D_i/∂ε_j = Σ_{a=1}^q (∂ln D_i/∂z_a)(∂z_a/∂ε_j)
   ```
   (No direct term.)

2. **Integrability**: There exists a scalar function f_i(z) such that D_i = exp(f_i(z(ε))).

3. **Path independence**: The change in D_i between two operating points depends only on the endpoints, not on the path taken through ε-space.

---

## 3. Conditions for Rank Bound Violation

### 3.1 Direct Input Responses

The rank bound is **violated** if and only if:

```
∃ i, j:  (∂ln D_i/∂ε_j)_direct ≠ 0
```

where the direct term is:

```
(∂ln D_i/∂ε_j)_direct = ∂ln D_i/∂ε_j - Σ_a (∂ln D_i/∂z_a)(∂z_a/∂ε_j)
```

### 3.2 Physical Mechanisms Producing Direct Terms

| Mechanism | Mathematical Form | Rank Effect | Recoverable as State Variable? |
|-----------|------------------|-------------|-------------------------------|
| **Non-ideal aqueous activity** | ∂ln γ_i/∂C_{j,0} ≠ 0 | Adds n direct directions | Yes, if we include all activity coefficients as state variables (q → n²) |
| **Metal-metal complexation** | ∂[M_iM_j]/∂C_{j,0} ≠ 0 | Adds 1 per independent binuclear complex | Yes, if complex concentrations are state variables |
| **Site saturation with local effects** | ∂γ_i/∂θ ≠ Σ_a (∂γ_i/∂z_a)(∂z_a/∂θ) | Adds 1 if local env. independent of bulk θ | Only if local environment is measured/state |
| **Phase-ratio change** | ∂V_org/∂ε ≠ 0 | Adds 1 (volume is an extensive variable) | No—volume is not an intensive state variable |
| **Kinetic trapping** | ∂D_i/∂path ≠ 0 | Adds history-dependent directions | No—requires path integral, not state |

### 3.3 Strict Sufficient Conditions for Violation

**Condition 1 (Non-ideal activity)**:
If the aqueous phase activity coefficient matrix **Γ** (n×n) depends on total metal concentration C_M, and C_M appears in the perturbation independently of **z**, then:

```
rank(J) can exceed q by up to n
```

**Condition 2 (Metal-metal complexation)**:
If there exist M independent binuclear (or higher) complex species, and their concentrations depend directly on feed compositions, then:

```
rank(J) can exceed q by up to M
```

**Condition 3 (Phase-ratio change)**:
If the organic:aqueous volume ratio O:A changes with ε (e.g., due to extraction-induced density changes), and O:A is not a function of **z**, then:

```
rank(J) gains at least 1 additional independent direction
```

**Condition 4 (Kinetic trapping)**:
If the system can access multiple metastable states with different D_i(ε) functions, and the state visited depends on the path, then:

```
rank(J) is not well-defined (path-dependent)
```

---

## 4. Necessary Conditions for Rank Bound to Hold

The rank bound **holds** if **all** of the following are true:

1. **Ideal solution behavior**: Activity coefficients are constant (independent of composition).
2. **No polynuclear complexes**: All complexes are mono-metal.
3. **Constant phase ratio**: O:A is fixed by experimental design, not by system response.
4. **Steady state**: The system reaches equilibrium independent of path.
5. **Single-phase**: No third-phase formation that depends on history.

---

## 5. Practical Rank Estimation from Data

### 5.1 Experimental Design Requirements

To estimate the true rank r of J from data:

1. **Minimum perturbations**: Need at least r+1 independent perturbation directions.
2. **Perturbation diversity**: Perturbations should span different physical mechanisms (acid, extractant, metal, diluent).
3. **Metal coverage**: Need at least r metals (otherwise J is wide and rank ≤ n is trivial).

### 5.2 Rank Estimation Algorithm

```
Input: D matrix (n metals × m conditions)
1. Compute Ĵ via finite differences or regression
2. Compute singular values σ₁ ≥ ... ≥ σ_n of Ĵ
3. Estimate effective rank r = #{i: σ_i > τ · σ₁}, where τ ∈ [0.05, 0.15]
4. Minimum state variables q_min = r
```

**Noise threshold τ**: Typically 5-15% of largest singular value. Lower τ → more conservative (higher q_min).

### 5.3 Interpretation

- If r = 1: Single state variable (M1) sufficient.
- If r = 2: Need at least two state variables (M2 or M3).
- If r ≥ 3: M3 or higher needed.

---

## 6. Summary of Rank Conditions

| Scenario | rank(J) | Condition |
|----------|---------|-----------|
| **Ideal, dilute, single-phase** | ≤ 1 | Complete mediation via a_L only |
| **Acid-dependent extraction, ideal** | ≤ 2 | Mediation via a_L and a_H |
| **High loading, competitive** | ≤ 3 | Mediation via a_L, a_H, θ |
| **Non-ideal aqueous activity** | Can exceed q | Direct concentration dependence |
| **Metal-metal complexation** | Can exceed q | Direct cross-metal terms |
| **Phase-ratio variation** | Can exceed q | Volume is not a state variable |
| **Kinetic trapping** | Not well-defined | Path-dependent |

---

## 7. Final Statements

1. **The rank bound is PROVEN** under the complete mediation condition.
2. **The rank bound can be violated** by direct input responses from non-ideality, polynuclear complexes, phase-ratio changes, or kinetic trapping.
3. **For lanthanide extraction with DGA ligands**, the most likely violation mechanism is **non-ideal aqueous activity** at high ionic strength (> 3 M HNO₃), where activity coefficients depend strongly on total metal concentration.
4. **The minimal number of state variables** is an **empirical question** to be answered by rank estimation from multi-perturbation data.
