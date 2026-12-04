# UT02: Low-Dimensional Curve Analysis Report

## Task Summary
Test the proposition: **Lanthanide selectivity has a transferable low-dimensional shape** using SVD/PCA on complete lanthanide sequences from multiple sources.

## Data Collection

### Sources Identified
| Source | Ligands | Metals | Status |
|--------|---------|--------|--------|
| Liu2022 | LI, LII | 14 | ✅ Used |
| Flores2022 | TODGA, DEHPDGA, DMDODGA | 14 (DMDODGA: 13) | ✅ Used |
| Stamberga2020 | 15 ligands | 2 (La, Sm) | ❌ Insufficient |

### Critical Limitation
**Only 4 curves available with ≥14 metals:**
1. `LI_Liu2022`
2. `LII_Liu2022`
3. `TODGA_Flores2022`
4. `DEHPDGA_Flores2022`

This is **far below** the "multiple sources" requirement for meaningful cross-validation.

## SVD Analysis Results

### Matrix Configuration
- Shape: (4 curves, 14 metals)
- Metals: La, Ce, Pr, Nd, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb, Lu
- Standardization: Mean-subtracted per curve

### Singular Value Spectrum

| Component | Singular Value | Explained Variance | Cumulative |
|-----------|---------------|-------------------|------------|
| 1 | 6.8628 | **98.3%** | 98.3% |
| 2 | 0.8180 | 1.4% | 99.7% |
| 3 | 0.3164 | 0.2% | 99.9% |
| 4 | 0.2434 | 0.1% | 100.0% |

### Reconstruction RMSE

| k (components) | RMSE |
|----------------|------|
| 1 | 0.1216 |
| 2 | 0.0534 |
| 3 | 0.0325 |

**Interpretation:**
- First component captures 98.3% of variance
- k=1 reconstruction RMSE = 0.12 log units
- This suggests the curves are **highly correlated** (nearly rank-1)

## Leave-One-Source-Out Holdout

| Held-Out Source | k=1 RMSE | k=2 RMSE | k=3 RMSE |
|-------------------|----------|----------|----------|
| Liu2022 | 1.5446 | 1.5447 | 1.5447 |
| Flores2022 | 1.5634 | 1.5653 | 1.5653 |

**Critical Issue:**
- With only 4 curves (2 sources × 2 curves), leave-one-source-out leaves only 2 training samples
- Prediction RMSE (~1.5) is **much higher** than within-sample reconstruction RMSE (~0.12)
- This indicates **overfitting** - the model cannot generalize to new sources

## Honest Assessment

### What This Means
The SVD shows the 4 curves are nearly rank-1 (98.3% variance in first component), but this is **not evidence of a transferable low-dimensional shape** because:

1. **Insufficient data**: Only 4 curves from 2 sources
2. **Holdout fails**: Cross-validation RMSE is 10× higher than reconstruction RMSE
3. **Confounded sources**: Liu2022 and Flores2022 use different conditions (acid, diluent, concentration)
4. **No independent replication**: Cannot distinguish "true low-dimensionality" from "small sample size artifact"

### Red Flags (Package U034 Requirements)
- ⚠️ "不要把同源的图、表、D、SF 重复计为独立证据" — The 4 curves come from only 2 sources
- ⚠️ "如果只有 2-3 个来源，PCA 的「低维」很可能是数据太少的必然结果" — Exactly the case here
- ⚠️ "维数选择只在训练折内完成" — Held, but with only 2 training samples, meaningless

## Conclusion

**The proposition "lanthanide selectivity has a transferable low-dimensional shape" CANNOT be verified with current data.**

**Required for meaningful analysis:**
- At least 8-10 curves from ≥4 independent sources
- Same metal coverage (ideally all 14 lanthanides)
- Documented conditions to assess confounding

**Current status:** Insufficient data for UT02 validation.

---

**Evidence Level:** L2 (transcribed from published tables)
**Method:** SVD with leave-one-source-out cross-validation
**Limitation:** Only 2 sources, 4 curves total
