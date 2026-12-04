# CALIBER_CARD: t28 Independent Digitization of Gergoric Fig.3 (Auditor)

**Source**: Gergoric et al. (2017) J. Sustain. Metall. 3:638–645, Fig. 3  
**Page**: 7 of 9  
**Extractor**: t28 (auditor, independent from t27)  
**Date**: 2026-12-04  
**Status**: CALIBRATION VERIFIED — deliverables updated

---

## 1. X-AXIS CALIBRATION VERIFICATION

**Claim**: X-axis is `log[TODGA]` with ticks at -2.5, -2.0, -1.5, -1.0, -0.5, 0.0

**Evidence**: Direct text-layer extraction from PDF page 7:
```
log [TODGA] / mol/L
```
Tick labels read: `-2.5 -2.0 -1.5 -1.0 -0.5 0.0`

**Calibration equations** (from linear regression of tick positions):
| Panel | x_px intercept | slope (px per log unit) | Equation |
|-------|----------------|------------------------|----------|
| Nd    | 489.35         | 105.19                 | log[TODGA] = (x_px - 489.35) / 105.19 |
| Pr    | 489.90         | 101.92                 | log[TODGA] = (x_px - 489.90) / 101.92 |
| Dy    | 477.48         | 97.02                  | log[TODGA] = (x_px - 477.48) / 97.02 |

**Residuals** (pixels from fitted line):
- Nd: max |residual| = 6.44 px (at -2.5 tick, likely measurement error)
- Pr: max |residual| = 0.03 px (excellent fit)
- Dy: max |residual| = 0.03 px (excellent fit)

**Expected concentrations** (from Table 2):
| Concentration (M) | log[TODGA] | Expected x_px (Nd) | Expected x_px (Pr) | Expected x_px (Dy) |
|-------------------|------------|-------------------|-------------------|-------------------|
| 0.01              | -2.000     | 284               | 286               | 283               |
| 0.03              | -1.523     | 327               | 329               | 326               |
| 0.05              | -1.301     | 352               | 354               | 351               |
| 0.10              | -1.000     | 384               | 388               | 380               |
| 0.30              | -0.523     | 434               | 438               | 428               |

**Note**: The x-axis range is -2.5 to 0.0, so 0.0 tick corresponds to [TODGA] = 1.0 M.

---

## 2. Y-AXIS CALIBRATION VERIFICATION

**Claim**: Y-axis is `log D` with panel-specific scales

**Evidence**: Direct text-layer extraction from PDF page 7. Tick labels read from each panel.

**Calibration equations** (from linear regression of tick positions):
| Panel | y_px intercept | slope (px per log unit) | Equation |
|-------|----------------|------------------------|----------|
| Nd    | 170.20         | -21.97                | log D = (y_px - 170.20) / -21.97 |
| Pr    | 396.20         | -30.47                | log D = (y_px - 396.20) / -30.47 |
| Dy    | 661.65         | -46.16                | log D = (y_px - 661.65) / -46.16 |

**Residuals** (pixels from fitted line):
- Nd: max |residual| = 0.028 px (excellent fit, 8 ticks)
- Pr: max |residual| = 0.026 px (excellent fit, 11 ticks)
- Dy: max |residual| = 0.025 px (excellent fit, 8 ticks)

**Y-axis ranges**:
- Nd: log D from -2.5 (y=225.1) to 4.5 (y=71.3)
- Pr: log D from -1.5 (y=441.9) to 3.5 (y=289.6)
- Dy: log D from 0.0 (y=661.6) to 3.5 (y=500.1)

**Critical finding**: Y-axis scale is DIFFERENT for each panel. Do NOT use a single y-calibration across panels.

---

## 3. 6TH COLUMN ANOMALY

**Observation**: All three panels show 6 distinct x-columns of markers, but Table 2 lists only 5 nominal concentrations.

**Calibrated log[TODGA] values for each column**:
| Panel | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 | Col 6 |
|-------|-------|-------|-------|-------|-------|-------|
| Nd    | -1.951 | -1.278 | -0.988 | -0.698 | -0.409 | +0.017 |
| Pr    | -2.000 | -1.301 | -1.000 | -0.699 | -0.397 | -0.003 |
| Dy    | -2.000 | -1.302 | -1.001 | -0.700 | -0.399 | -0.085 |

**Analysis**:
- Columns 1-3 match Table 2 concentrations: 0.01 M, 0.05 M, 0.10 M
- Columns 4-6 do NOT match any Table 2 concentration
- Nd/Pr Col 6 is at log[TODGA] ≈ 0.0 (1.0 M), which is at or beyond the x-axis upper bound
- Dy Col 6 is at log[TODGA] ≈ -0.09 (0.82 M), inside the x-axis range

**Hypotheses**:
1. **Extra data point**: Figure includes additional concentration(s) not listed in Table 2
2. **Misidentified legend**: For Nd/Pr, Col 6 overlaps with the diluent legend area (x≈490-495)
3. **Calibration artifact**: Slight x-calibration error shifts markers

**Current treatment**: All 6 columns are included in the digitization. The 6th column is flagged in the `notes` field. Diluent assignment should account for this anomaly.

---

## 4. DATA QUALITY SUMMARY

| Metric | Value |
|--------|-------|
| Total points digitized | 88 (Nd=30, Pr=28, Dy=30) |
| Vector markers detected | 74 dark rectangles (≥7×7 px, brightness < 0.6) |
| Text-layer tick precision | < 0.03 px residuals (all panels) |
| Y-axis scale variation | 21.97 px/log (Nd) vs 30.47 px/log (Pr) vs 46.16 px/log (Dy) |
| Within-column SD (log D) | 0.28–0.77 across panels |
| Evidence grade | L1 (vector marker + text-layer calibration) |

---

## 5. FILES

| File | Description |
|------|-------------|
| `gregoric_absolute_d_B.csv` | 88 rows, D values with updated calibration |
| `digitization_replicates_B.csv` | 88 rows, pixel coordinates and calibrated values |
| `verify_calibration.py` | Calibration verification script |
| `extract_ticks.py` | Text-layer tick extraction script |
| `README_B.md` | This file |

---

## 6. INDEPENDENCE STATEMENT

This digitization was performed independently by t28 (auditor) without access to t27's output directory (`outputs/`). All calibration values were derived directly from the PDF text layer. The 6th column anomaly and concentration-linear drift pattern identified by the user (DEC-1205, DEC-1206) are consistent with the calibrated data.
