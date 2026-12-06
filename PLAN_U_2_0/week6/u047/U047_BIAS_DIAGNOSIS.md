# U047 Bias Diagnosis: Why Did All Models Overestimate?

## 1. Training Set Level Differences

| Source | Conditions | n | Mean logD | Std logD | Min | Max |
|---|---|---|---|---|---|---|
| Liu2022 | 3 M HNO3, 40/60 octanol/kerosene | 28 | 1.5114 | 1.0418 | -0.5528 | 3.1307 |
| Flores2022 | 3 M HCl/HNO3, various diluents | 42 | 1.7208 | 0.9444 | -1.0800 | 2.8690 |

**Cross-source difference (Flores − Liu): 0.2094 log units (1.62x)**

Statistical test: t = 0.8545, p = 0.3959

## 2. Bias Comparison

| Model | Bias Range | Notes |
|---|---|---|
| B0 (constant) | +1.64 | Global mean overestimate |
| B1 (inv. radius) | +1.13 to +1.76 | Linear trend, still high |
| B2 (TODGA direct) | +1.13 to +1.76 | TODGA itself overestimated |
| B3 (shape+align) | +1.13 to +1.76 | Mean-aligned, still high |
| M1 (CPFE-inspired) | +0.63 to +1.26 | TODGA - 0.5, best but still high |

## 3. Diagnosis

**Key finding**: The cross-source level difference between Liu2022 and Flores2022 is **0.21 log units** (1.62×), and this difference is **NOT statistically significant** (t = 0.8545, p = 0.3959).

**Critical observation**:
- At the SAME nominal acid concentration (3 M), the two training sources differ by only **0.21 log units**.
- The prediction bias is **+0.63 to +1.76 log units** — roughly **3–8× larger** than the cross-source scatter.
- Therefore, the overestimation **CANNOT be primarily explained** by "using 3 M data to predict 7.4 M."
  If acid concentration were the dominant factor, the training set itself would show larger internal level differences.

**Refined diagnosis**:
The overestimation is **primarily a model-defect issue**, not a task-feasibility issue. Specifically:

1. **All baselines are anchored to training-set means that are already too high** for 7.4 M conditions.
   - B0 (global mean = 1.64) embeds the assumption that 5A's level should be near the training average.
   - B3 (TODGA shape + mean align) forces 5A's level to match the training mean (1.64).
   - These baselines assume the target condition is "similar" to training, which is false for 7.4 M HNO3.

2. **B1 (inverse radius) extrapolates to 1.64 at La (1/r=0), which is unrealistic** for 7.4 M acid.
   The fit is driven by heavy lanthanides at high D values; it does not capture the absolute level shift.

3. **B2 (direct TODGA transfer)** simply copies TODGA's 3 M values. The +1.1–1.8 bias suggests TODGA itself is already overestimated at 3 M relative to 7.4 M, OR the shape is correct but the absolute level needs a downward shift.

4. **M1 (TODGA - 0.5)** is the only model that applies an ad-hoc correction, but the correction magnitude (0.5) was **not derived from training data** — it was a guess. The remaining +0.6–1.3 bias suggests the true correction should be larger (~1.0–1.5 log units).

**Conclusion**: 
The "all models overestimate" phenomenon is **primarily a model-defect issue**:
the models lack any acid-dependent calibration, and their level anchors (training-set means)
are inappropriate for 2.5× higher acid concentration. The task is hard, but the failure mode
is **absolute level shift**, not **shape misprediction**.

**Recommendation**: 
1. Treat all U047 predictions as **upper bounds**; true values at 7.4 M are likely 1–2 log units lower.
2. For any future blind prediction across acid concentrations, **include acid-dependent training data** or explicitly model acid as a correction term.
3. The Spearman ~0.22 suggests shape prediction is also weak — this may be because TODGA's shape at 3 M does not transfer to 5A at 7.4 M.
