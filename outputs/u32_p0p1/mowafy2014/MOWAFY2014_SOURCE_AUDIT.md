# Mowafy & Mohamed (2014) — source recovery and data audit

**Status:** SOURCE_RECOVERED; TABLE_EXTRACTION_COMPLETE; FIGURE_TABLE_SLOPE_RECONCILIATION_OPEN  
**DOI:** 10.1016/j.seppur.2014.03.005  
**Citation:** E.A. Mowafy and D. Mohamed, *Separation and Purification Technology* 128 (2014), 18–24.  
**Source file:** user-supplied 7-page original PDF; SHA-256 02257dfdea533f993c577e194fdb257fa34cdf91c7f3820f2dd77939f66210fb.

## 1. Recovery

This is the exact primary article required by the previous P0 gap register. Printed p.20 contains Table 1 (10 DGA structures × 8 lanthanides = 80 distribution-ratio cells). Printed p.22 contains Table 2 (9 author-reported slopes) and Figs. 5–7 (La, Nd, Eu concentration scans). The figures were digitized from vector marker geometry in the PDF, not estimated from a low-resolution screenshot.

Files:
- mowafy2014_table1_distribution_ratios.csv — 80 direct Table 1 transcriptions.
- mowafy2014_table2_slopes.csv — 9 direct Table 2 transcriptions.
- mowafy2014_fig5_7_digitized_points.csv — 41 plotted marker centers and calibrated axis values.
- mowafy2014_digitization_summary.json — per-series digitized slope comparison.
- mowafy2014_table1_stats.json — descriptive statistics for Table 1.
- mowafy2014_digitize.py and mowafy2014_table1_stats.py — reproducible scripts.

The copyrighted source PDF is not copied into the repository; its SHA-256 and derived data are recorded.

## 2. Conditions

**Table 1:** 1.5 M HNO3; 0.1 M of each DGA in toluene; 25 ± 0.5 °C; metals La, Nd, Sm, Eu, Gd, Dy, Er, Lu; endpoint D; 10 × 8 = 80 values.

**Figs. 5–7 / Table 2:** TDDGA in toluene; 1, 3, 5 M HNO3; 25 ± 0.5 °C; Fig. 5 La(III), Fig. 6 Nd(III), Fig. 7 Eu(III). The methods state 5 × 10^-3 M metal-nitrate feed, equal aqueous/organic phase volumes, 15 min equilibration, and pre-equilibration of the organic phase with corresponding aqueous acidity to suppress HNO3 co-extraction. Fig. 5 and Fig. 6 label x as [TDDGA]; Fig. 7 explicitly labels [TDDGA]initial. The digitized CSV therefore uses a neutral axis-value field rather than silently harmonizing labels.

## 3. Table 2 — author-reported slopes

| Metal | 1 M HNO3 | 3 M HNO3 | 5 M HNO3 |
|---|---:|---:|---:|
| La(III) | 3.75 | 3.56 | 3.34 |
| Nd(III) | 3.90 | 3.63 | 3.20 |
| Eu(III) | 3.80 | 3.60 | 3.30 |

All three reported slopes decrease monotonically as acidity rises from 1 to 5 M. The mean falls from 3.8167 at 1 M to 3.2800 at 5 M (−0.5367, −14.1%).

**Interpretation boundary:** the authors state that only at 1 M HNO3, where activity coefficients are approximately unity and TDDGA aggregation is neglected, can the slope be treated as a stoichiometric number. The 3 M and 5 M values remain apparent slopes, not direct coordination-number measurements.

## 4. Figs. 5–7 — vector digitization and unresolved discrepancy

41 visible marker centers were extracted: 15 for La/Fig. 5, 14 for Nd/Fig. 6, and 12 for Eu/Fig. 7. OLS was applied to all digitized markers in each acid series using log10(D) against log10(TDDGA axis value).

| Metal / figure | Acid | Points | Digitized OLS slope | Table 2 slope | Difference |
|---|---:|---:|---:|---:|---:|
| La / Fig. 5 | 1 M | 5 | 2.6840 | 3.75 | −1.0660 |
| La / Fig. 5 | 3 M | 5 | 2.3286 | 3.56 | −1.2314 |
| La / Fig. 5 | 5 M | 5 | 2.1836 | 3.34 | −1.1564 |
| Nd / Fig. 6 | 1 M | 5 | 2.6097 | 3.90 | −1.2903 |
| Nd / Fig. 6 | 3 M | 5 | 2.4335 | 3.63 | −1.1965 |
| Nd / Fig. 6 | 5 M | 4 | 2.2993 | 3.20 | −0.9007 |
| Eu / Fig. 7 | 1 M | 4 | 3.1542 | 3.80 | −0.6458 |
| Eu / Fig. 7 | 3 M | 4 | 3.0912 | 3.60 | −0.5088 |
| Eu / Fig. 7 | 5 M | 4 | 2.8498 | 3.30 | −0.4502 |

The all-marker figure-derived OLS slopes are systematically below Table 2 (absolute difference 0.45–1.29), too large to dismiss as marker-center rounding. The paper says Table 2 slopes were obtained from Figs. 5–7, but the plotted markers over their full visible ranges do not reproduce the reported slopes.

**Do not silently choose one version.** Keep Table 2 as AUTHOR_REPORTED_TABLE_SLOPE and the digitized values as DIGITIZED_ALL_MARKER_OLS_SLOPE. Quarantine both from pooled cross-paper slope fitting until the fitting interval, axis convention, or source inconsistency is resolved. The digitized values are approximate plot recoveries, not raw measurements, and have no replicate-level uncertainty.

## 5. Table 1 — descriptive matched-matrix result

All ten ligand-specific Table 1 profiles show positive rank association between D and atomic number (Spearman rho 0.881–1.000). Across 45 pairs of ligand profiles, mean Spearman correlation is 0.9275 (median 0.9524; range 0.7857–1.000). Mean log10(D) rises monotonically La < Nd < Sm < Eu < Gd < Dy < Er < Lu.

A balanced two-way additive decomposition of log10(D) assigns 79.1% of the sum of squares to the metal main effect, 14.1% to the ligand main effect, and 6.8% to the ligand × metal residual interaction. This is descriptive only: no replicate-level SD/SE is provided, so no p-values are reported.

This is useful within-paper, fixed-condition evidence that broad lanthanide extraction order is fairly stable across ten DGA structures, while ligand-specific local departures remain. It is not independent-source validation and does not establish a universal solution-phase mechanism.

## 6. Source-internal transcription warning

The narrative ranking below Table 1 contains apparent editorial/transcription errors: the DIBDODGA prose sequence duplicates DMDODGA values, and the D2EHDODGA prose sequence omits Dy and misorders at least one remaining pair. The CSV transcribes Table 1 cells as printed and does not use the narrative ranking list as the numeric source.

## 7. P1 decision

1. P0's missing-source blocker is closed: original paper, Table 1, Table 2, and Figs. 5–7 are recovered.
2. Keep Table 1 D data in its own endpoint-specific matrix; do not mix D with ligand-order slopes.
3. Keep the nine Table 2 slopes separate from the 41 digitized figure markers.
4. Do not append the nine Table 2 slopes to the 86-row pooled ligand-order analysis until a second review resolves the figure/table discrepancy and confirms the fitting convention.
5. No quantum-chemistry, MD, or HPC calculations are needed for this recovery.

## 8. Reproduction

```bash
python outputs/u32_p0p1/mowafy2014/mowafy2014_digitize.py path/to/mowafy2014.pdf --outdir outputs/u32_p0p1/mowafy2014/rebuilt
python outputs/u32_p0p1/mowafy2014/mowafy2014_table1_stats.py outputs/u32_p0p1/mowafy2014/mowafy2014_table1_distribution_ratios.csv --out outputs/u32_p0p1/mowafy2014/rebuilt/table1_stats.json
```

Dependencies: Python 3, PyMuPDF, NumPy, pandas, SciPy. The input must be the exact 7-page article with the SHA-256 listed above.
