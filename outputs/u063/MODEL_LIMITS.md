# Model Limits and Applicability Domains

## 1. General Principles

### 1.1 Model Hierarchy

| Model | State Variables | Rank Bound | Applicability | Limitations |
|-------|----------------|------------|---------------|-------------|
| **M1** | a_L (or a_HL) | 1 | Dilute loading, ideal solution, single extractant | Cannot predict acid-induced selectivity changes; assumes all metals respond identically to acid |
| **M2** | a_L + a_H | 2 | Moderate acid, dilute to moderate loading | Cannot predict loading-induced crossover; assumes no metal-metal effects |
| **M3** | a_L + a_H + θ | 3 | High loading (>10%), competitive extraction | Requires more parameters; may overfit if loading range is narrow |

### 1.2 Critical Distinctions

**Closed system vs Fixed chemical potential reservoir**:
- **Closed system**: All species conserved; minimize `G` subject to element balances.
- **Fixed μ reservoir**: External reservoir fixes chemical potential; minimize `G_res = G - Σ μ_k n_k`.

**Rank bound is PROVEN for complete mediation**:
- If all effects of perturbations flow through state variables, `rank(J) ≤ q`.
- If direct input responses exist, rank can exceed q.

---

## 2. DGA Family Limits

### 2.1 M1 (Single State: a_L)

**Assumptions**:
1. Ideal solution (γ = 1)
2. No protonation (a_H fixed or negligible)
3. No metal-metal interactions
4. Nitrate co-extraction is stoichiometric (3 NO₃⁻ per ML₃)

**Limits**:
- **Acid range**: Only valid at low acid where protonation is negligible.
- **Loading range**: Only valid at dilute loading (<5%) where activity coefficients are ~1.
- **Metal range**: Assumes all metals have same ν (=3). If ν varies, M1 still holds but with different slopes.

**Falsifiable prediction**: All metals show identical relative response to acid concentration changes.

**Violation indicators**:
- Acid-induced crossover in metal selectivity
- Deviation from `D ∝ l³` at high acid
- Loading-dependent changes in selectivity order

### 2.2 M2 (Two States: a_L + a_H)

**Assumptions**:
1. Ideal solution (γ = 1)
2. Protonation follows known equilibrium: `K_a = a_L·a_H / a_HL`
3. No metal-metal interactions
4. No loading-dependent activity coefficients

**Limits**:
- **Acid range**: Valid where protonation is the dominant acid effect. At very high acid (>3 M), activity coefficients become concentration-dependent.
- **Loading range**: Valid at dilute to moderate loading (<10%).
- **Metal range**: Assumes no metal-specific acid complexation.

**Falsifiable prediction**: Metal selectivity order is invariant to acid concentration (after correcting for K_ex).

**Violation indicators**:
- Metal-specific acid effects (some metals more sensitive than others)
- Non-monotonic acid dependence
- Loading-induced changes in activity coefficients

### 2.3 M3 (Three States: a_L + a_H + θ)

**Assumptions**:
1. Non-ideal organic phase: `γ_org = γ_org(θ)`
2. Loading follows competitive isotherm
3. Protonation still ideal

**Limits**:
- **Loading range**: Only necessary at high loading (>10%).
- **Model complexity**: 3-4 parameters per metal; requires wide loading range for identification.
- **Stability**: Competitive isotherm must be convex; otherwise multiple minima possible.

**Falsifiable prediction**: At constant `a_L` and `a_H`, increasing θ changes D_i monotonically.

**Violation indicators**:
- Non-monotonic loading dependence
- Metal-metal competition not following Langmuir isotherm
- Third-phase formation at high loading

---

## 3. D2EHPA Family Limits

### 3.1 M1 (Single State: a_HL)

**Assumptions**:
1. Ideal solution (γ = 1)
2. No dimerization (or dimerization absorbed into K)
3. No proton activity effects beyond stoichiometry

**Limits**:
- **Concentration range**: Only valid at low extractant concentration (<0.01 M) where dimerization is negligible.
- **Acid range**: Assumes proton release is the only acid effect.
- **Loading range**: Valid at dilute loading.

**Falsifiable prediction**: D ∝ (a_HL)³ / (a_H)³.

**Violation indicators**:
- Deviation from slope = 3 in log D vs log [HL]
- Dimerization signatures (slope ≠ 3 in log D vs log C_HL)
- Non-ideal behavior at high loading

### 3.2 M2 (Two States: a_HL + a_H)

**Assumptions**:
1. Ideal solution (γ = 1)
2. Proton activity enters explicitly
3. Dimerization may be present but is absorbed into effective K

**Limits**:
- **Acid range**: Valid where proton activity is the dominant acid effect.
- **Concentration range**: Valid if dimerization is treated via effective equilibrium constant.
- **Loading range**: Valid at dilute to moderate loading.

**Falsifiable prediction**: No acid-induced crossover in selectivity order.

**Violation indicators**:
- Metal-specific acid effects
- Dimerization-induced non-ideality
- Loading-dependent activity coefficients

### 3.3 M3 (Three States: a_HL + a_H + θ)

**Assumptions**:
1. Non-ideal organic phase: `γ_org = γ_org(θ, C_HL)`
2. Dimerization may be loading-dependent
3. Competitive extraction follows known isotherm

**Limits**:
- **Loading range**: Only necessary at high loading (>10%).
- **Model complexity**: Most complex; requires identification of multiple interaction parameters.
- **Stability**: May have multiple local minima in G.

**Falsifiable prediction**: Loading-dependent crossover in selectivity order.

---

## 4. Cross-Family Limits

### 4.1 What Cannot Be Shared

| Parameter | DGA | D2EHPA | Reason |
|-----------|-----|--------|--------|
| Extraction logK | Different range | Different range | Different mechanisms |
| Protonation pKa | ~3.5-4.5 | ~1.5-2.5 | Different acid strengths |
| Dimerization logK | N/A | ~3-4 | DGA does not dimerize |
| Nitrate co-extraction | Yes (3 NO₃⁻) | No | Different charge balance |

### 4.2 What Can Be Shared

| Parameter | DGA | D2EHPA | Justification |
|-----------|-----|--------|---------------|
| Aqueous activity model | Same | Same | Same aqueous phase |
| Metal ionic radii | Same | Same | Same metal |
| Standard state conventions | Same | Same | Same framework |

### 4.3 Rank Bound Comparison

| Model | DGA Rank Bound | D2EHPA Rank Bound | Difference |
|-------|----------------|-------------------|------------|
| M1 | 1 | 1 | None |
| M2 | 2 | 2 | None |
| M3 | 3 | 3 | None |

**Conclusion**: Rank bounds are identical across families. The difference is in species and reactions, not in model structure.

---

## 5. Applicability Decision Tree

```
START
├── Is loading < 5%? ── YES → M1 possible
│   └── Is acid concentration varying? ── YES → Test M1 vs M2
│       └── Is there acid-induced crossover? ── YES → M2 required
│           └── Is loading > 10%? ── YES → M3 required
└── Is loading > 10%? ── YES → M3 required
    └── Is there metal-metal competition? ── YES → M3 required
```

---

## 6. Numerical Stability Limits

### 6.1 DGA

| Parameter | Safe Range | Failure Mode |
|-----------|------------|--------------|
| L_T | 0.01 - 0.5 M | Below 0.01: HL dominates; above 0.5: activity effects |
| H_T | 0.1 - 5 M | Below 0.1: negligible protonation; above 5: activity coefficients unreliable |
| C_M | 1e-6 - 0.01 M | Below 1e-6: numerical precision; above 0.01: loading effects |
| a_NO3 | Fixed at 1.0 | If varies, need explicit NO3 balance |

### 6.2 D2EHPA

| Parameter | Safe Range | Failure Mode |
|-----------|------------|--------------|
| C_HL | 0.001 - 0.1 M | Below 0.001: dimer negligible; above 0.1: non-ideality |
| H_T | 0.1 - 5 M | Same as DGA |
| C_M | 1e-6 - 0.01 M | Same as DGA |
| θ | 0 - 0.8 | Above 0.8: third phase risk |

---

## 7. Conclusions

1. **DGA and D2EHPA share the same thermodynamic framework** but require different species and reactions.
2. **M1 is insufficient** for systems with acid-induced selectivity changes (both families).
3. **M2 is the minimum viable model** for acid-dependent extraction.
4. **M3 is only necessary** at high loading (>10%) or in competitive extraction.
5. **Rank bounds are identical** across families: rank(J) ≤ q.
6. **Parameter values are NOT transferable** between families.
