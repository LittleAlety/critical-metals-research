# U056: Minimum Conditions for Full Rank (M1 Model)

## Executive Summary

| Design | Min Conditions | FIM Rank | Full Rank? | Information Gain |
|--------|---------------|----------|------------|------------------|
| Single Condition | 1 | 14/28 | No | Baseline |
| **C0 Variation** | **2** | **28/28** | **Yes** | +3.41 log det |
| **L_T Variation** | **4** | **28/28** | **Yes** | +80.44 log det |
| Competitive (Design F) | 14 | 14/28 | No | -156.41 log det |

## Single Condition Analysis

### M1 (q=1, single state per metal)
- **Parameters**: 28 (14 metals × 2: logK_i, nu_i)
- **Observations**: 14 (lnD_i for each metal)
- **FIM Rank**: 14/28
- **Nullity**: 14
- **Condition Number**: Infinite (numerically singular)
- **Singular Values**: First 14 are ~631, remaining 14 are ~0

### M2 (q=2, two states per metal)
- **Parameters**: 56 (14 metals × 4: logK_i1, nu_i1, logK_i2, nu_i2)
- **Observations**: 14 (lnD_i for each metal)
- **FIM Rank**: 14/56
- **Nullity**: 42
- **Condition Number**: Infinite

### Conclusion: Single Condition Cannot Identify logK/nu

The degeneracy is **structural**: For single condition:
- logK and nu are perfectly anti-correlated (correlation = -1.000)
- Only the COMBINATION logK + nu·ln(l) is identifiable, not logK and nu separately
- This is a **fundamental identifiability limit** of the CPFE model

## Design Comparison

### Design A: Metal Feed Concentration (C0) Variation

**Mechanism**: Varying C0 changes the loading fraction f_i, which changes:
- How the free ligand l responds to metal concentrations
- The sensitivity of D_i to parameter changes

**Results**:
| C0 Levels | FIM Rank | Nullity | Achieves Full Rank? |
|-----------|----------|---------|---------------------|
| 1 | 14/28 | 14 | No |
| **2** | **28/28** | **0** | **Yes** |
| 3 | 28/28 | 0 | Yes |
| 4 | 28/28 | 0 | Yes |

**Minimum**: **2 conditions** (e.g., 1 uM and 100 uM metal feeds)

**Practical Implementation**:
- Measure D_i at low loading (C0 = 1e-6 M)
- Measure D_i at high loading (C0 = 1e-4 M)
- The two conditions break the logK/nu degeneracy

### Design B: Ligand Concentration (L_T) Variation

**Mechanism**: Varying L_T changes free ligand l, which changes:
- The average stoichiometry nu_bar (for multi-state models)
- The curvature of D vs l relationship

**Results**:
| L_T Levels | FIM Rank | Information Gain |
|------------|----------|------------------|
| 1 | 14/28 | Baseline |
| 2 | 28/28 | +40.2 |
| 4 | 28/28 | +80.4 |

**Minimum**: **4 conditions** to achieve full rank (slower convergence than Design A)

**Why Design A is better**: Metal feed directly perturbs the load-dependent behavior, providing orthogonal information more efficiently.

### Design F: Competitive Metal Composition

**Mechanism**: Vary one metal's concentration while keeping others constant, then measure all D_i.

**Results**:
- With 14 single-metal perturbations: Rank = 14/28
- **Does NOT achieve full rank**
- Information gain is NEGATIVE (due to increased uncertainty)

**Why it fails**: Competitive effects don't provide independent information about (logK, nu) pairs. The response matrix is still rank-deficient.

## Mathematical Insight

The FIM for M1 (single condition) has structure:

```
FIM = [ ∂lnD/∂logK ]^T [ ∂lnD/∂logK ] + [ ∂lnD/∂nu ]^T [ ∂lnD/∂nu ]
```

Where:
- ∂lnD_i/∂logK_j = w_i δ_ij (state weight × Kronecker)
- ∂lnD_i/∂nu_j = w_i ln(l) δ_ij

These two sensitivity vectors are **collinear** (differ only by scalar ln(l)):
- rank([∂lnD/∂logK, ∂lnD/∂nu]) = n (not 2n)

Adding a **second condition with different C0**:
- Changes w_i (state weights change due to loading)
- Changes ln(l) (free ligand level changes)
- Creates NON-collinear sensitivity directions
- **Full rank achieved**

## Minimum Conditions Answer

**For M1 (q=1)**: **2 conditions** minimum (varying C0)
**For M2 (q=2)**: More than 10 conditions needed (highly underdetermined)

## Recommendation

Use **Design A with 2 C0 levels** (1 uM and 100 uM) as the minimum viable experiment.
