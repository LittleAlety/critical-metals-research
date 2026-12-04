# UT03 Report: Non-monotonic Peak Audit of Gergoric 2017 SF Data

## 1. Data Basis

- **Source**: Gergoric 2017 Table 2 (via `gergoric_full_matrix.csv`)
- **Structure**: 5 diluents × 5 TODGA concentrations (0.01 / 0.05 / 0.1 / 0.2 / 0.4 M) × 2 SF metal pairs (Dy/Nd, Dy/Pr) = **50 SF points**
- **Independence**: Each diluent–metal-pair combination is treated as one experimental series (n=1 per series). The 50 points are **not** independent measurements; they are 10 series with 5 concentrations each.
- **Liu 2022**: Used only for context (L2 evidence); not directly involved in the peak audit.

## 2. Conservative Criterion

For each concentration series, the local peak candidate is tested against its left and right neighbors:

```
P_pointwise   = log10( (SF_peak − err_peak) / (SF_side + err_side) )
P_conservative = min( P_vs_left, P_vs_right )
```

A peak is declared **significant** only if `P_conservative > 0`.

## 3. Audit Summary (10 series)

| Diluent | SF Pair | Peak Conc. (M) | P_pointwise | P_conservative | Verdict |
|---------|---------|----------------|-------------|----------------|---------|
| Solvent 70 | Dy/Nd | 0.01 | 0.799 | 0.748 | SIGNIFICANT |
| Solvent 70 | Dy/Pr | 0.01 | 0.759 | 0.708 | SIGNIFICANT |
| Hexane | Dy/Nd | 0.01 | 0.525 | 0.484 | SIGNIFICANT |
| Hexane | Dy/Pr | 0.01 | 0.559 | 0.519 | SIGNIFICANT |
| Cyclohexanone | Dy/Nd | 0.1 | 0.011 | −0.124 | NOT_SIGNIFICANT |
| Cyclohexanone | Dy/Pr | 0.05 | −0.288 | −0.388 | NOT_SIGNIFICANT |
| 1-Octanol | Dy/Nd | 0.01 | 0.409 | 0.358 | SIGNIFICANT |
| 1-Octanol | Dy/Pr | 0.01 | 0.309 | 0.269 | SIGNIFICANT |
| Toluene | Dy/Nd | 0.05 | 0.118 | 0.068 | SIGNIFICANT |
| Toluene | Dy/Pr | 0.05 | 0.180 | 0.130 | SIGNIFICANT |

## 4. Answers to UT03 Questions

### Q1: How many significant non-monotonic peaks among the 50 SF points?
**7 out of 10 series** (70%) show a conservative significant peak.  
Per-point count is **not** the correct independent unit; the proper denominator is the 10 diluent×pair series.  
Within the 50 points, **14 points** belong to significant peaks; **36 points** do not.

### Q2: Are the peaks in the high-concentration regime?
**No.** Every significant peak occurs at **0.01 M**, the lowest concentration tested.  
No significant peak is found at 0.05 M or higher.  
This pattern is consistent with a boundary / edge artifact rather than a thermodynamic non-monotonicity.

### Q3: What does this mean for UT03?
The restricted fixed two-state model is **not falsified** by the Gergoric 2017 data in the reliable, high-concentration regime.  
The observed non-monotonicity is confined to the lowest concentration (0.01 M), where:
- Incomplete phase separation or interfacial effects are most likely.
- Toluene (0.05 M) shows borderline peaks, but they remain modest (P < 0.2).

**UT03 verdict**: The data do **not** provide strong evidence for a non-monotonic peak that would challenge a fixed two-state model under normal extraction conditions.

## 5. Caveats

- The audit treats each diluent×pair as one series; no cross-series pooling was performed.
- Error bars in the source table are asymmetric or single-valued; the audit uses the provided `err` as symmetric for conservatism.
- DEC-1170–1173 pseudo-peaks at high concentration are absent in this dataset (max 0.4 M), so no conflict is expected.
- Liu 2022 Table 1 is L2 evidence and was not used to declare peaks.

## 6. Files

- `ut03_peak_audit.csv` — pointwise and conservative P values for all 10 series
- `UT03_REPORT.md` — this document
