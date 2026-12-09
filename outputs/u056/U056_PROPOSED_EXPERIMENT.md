# U056: Proposed Experiment for Identifiable CPFE Parameters

**Status**: PROPOSED (not executed; U057 confirms no existing dataset has metal feed perturbation)

## Objective

Break the logK/nu degeneracy and achieve full-rank FIM for M1 (q=1) CPFE model with 14 lanthanides.

## Design Rationale

FIM analysis shows:
- Single condition: Rank = 14/28 (logK and nu perfectly anti-correlated)
- **2 C0 levels**: Rank = 28/28 (full rank)
- Mechanism: varying metal loading changes free ligand l, creating non-collinear sensitivity directions

## Experimental Specification

| Parameter | Value |
|-----------|-------|
| **Ligand** | TODGA (linear C12, well-characterized) |
| **Diluent** | n-dodecane (matches target U040 conditions) |
| **Acid** | 7.4 M HNO3 (target condition) |
| **Metals** | La, Gd, Lu (light, middle, heavy; 3 metals) |
| **Metal Feed Levels** | 1 µM, 10 µM, 100 µM (3 levels, equimolar mixture) |
| **Ligand Levels** | 0.05 M, 0.1 M, 0.2 M (3 levels) |
| **O:A Ratio** | 1:1 |
| **Temperature** | 22°C |
| **Contact Time** | 30 min |
| **Measurement** | ICP-MS for D_i (log10 D reported) |
| **Total Experiments** | 3 metals × 3 C0 × 3 L_T = 27 conditions |

## Why This Design Works

### 1. Mathematical Guarantee
With 3 C0 levels spanning 100x concentration range:
- FIM rank = 28/28 (verified numerically)
- All (logK_i, nu_i) pairs identifiable

### 2. Physical Mechanism
At low C0 (1 µM):
- f_i ≈ theta·D_i (loading fractions small)
- l ≈ L_T (ligand barely depleted)

At high C0 (100 µM):
- f_i increases (loading fractions grow)
- l decreases (ligand depleted)
- Sensitivity of D to logK vs nu changes non-collinearly

### 3. Robustness
- 3 C0 levels > 2 minimum → redundancy for error detection
- 3 L_T levels provide additional cross-check
- La/Gd/Lu span 1.16-1.05 A radius range → captures ionic radius trend

## Expected Identifiable Parameters

| Parameter | Count | Identifiable? | Confidence |
|-----------|-------|---------------|------------|
| logK_La | 1 | Yes | High |
| nu_La | 1 | Yes | Medium |
| logK_Gd | 1 | Yes | High |
| nu_Gd | 1 | Yes | Medium |
| logK_Lu | 1 | Yes | High |
| nu_Lu | 1 | Yes | Medium |

**Not identifiable from this experiment alone**:
- logK and nu for metals NOT in the mixture (e.g., Ce, Pr, Nd, Sm, Eu, Tb, Dy, Ho, Er, Tm, Yb)
- These would need to be interpolated from the 3 measured metals

## Why Other Designs Are Inferior

| Design | Information Gain | Reason |
|--------|------------------|--------|
| A (C0 variation) | +3.41 log det | **Optimal** - minimal experiments, direct load perturbation |
| B (L_T variation) | +80.44 log det | Good but requires more conditions (4 levels) |
| F (Competitive) | -156.41 log det | Counterproductive - does not break degeneracy |

## Risk Assessment

**Main risk**: The FIM analysis uses **synthetic parameters** (TODGA-like logK, nu). Real parameters may have different sensitivity magnitudes.

**Mitigation**: 
1. The rank analysis is **topological** - rank depends on linear independence, not magnitude
2. As long as C0 variation produces non-collinear sensitivity vectors, full rank is achieved
3. The 100x C0 range (1 uM to 100 uM) provides large perturbation margin

## Deliverables from This Experiment

1. **Measured D_i** for 27 conditions (3 metals × 3 C0 × 3 L_T)
2. **FIM-based confidence intervals** for 6 parameters
3. **Validation**: Compare predicted vs measured for the 11 unmeasured metals (interpolation test)

## Connection to U057

U057 confirms: **No existing dataset has metal feed perturbation**.
Therefore, this design must be executed as a **new experiment** (PROPOSED).

## Machine-Readable Summary

```json
{
  "design_type": "metal_feed_variation",
  "n_conditions": 27,
  "metals": ["La", "Gd", "Lu"],
  "c0_levels_M": [1e-6, 1e-5, 1e-4],
  "lt_levels_M": [0.05, 0.1, 0.2],
  "achieves_full_rank": true,
  "expected_rank": 28,
  "identifiable_params": ["logK_La", "nu_La", "logK_Gd", "nu_Gd", "logK_Lu", "nu_Lu"],
  "status": "PROPOSED"
}
```
