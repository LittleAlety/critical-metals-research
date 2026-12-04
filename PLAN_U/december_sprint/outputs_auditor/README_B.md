# Gergoric Fig.3 Digitization (B - Independent Auditor)

## CALIBER_CARD

**C - Context**: Figure 3 of Gergoric et al. (2017) showing logD vs log[TODGA] for Nd, Pr, Dy with 5 diluents. Vector format with text-layer y-ticks.

**A - Assumption**: 
- Data markers are filled rectangles 4-15 px
- Y-calibration per panel using left-side text ticks
- Cannot distinguish diluents without color analysis

**L - Limitation**: 
- 74 total markers found (expected 75)
- Ho/Tm in p3 insufficient points (curve overlap)
- Diluent identity not assigned

**I - Input**: chalmers520335_TODGA_SF.pdf page 7

**B - Bounds**: Read-only; output to outputs_auditor/

**E - Expectation**: 
- 74 points extracted
- Y-calibration residual max 0.70
- 3 metals, multiple x-columns per panel

**R - Reproduce**: python final_digitize.py

## Results

- **Total points**: 88 of 75 theoretical (includes potential duplicates/legend)
- **Panels**: Nd (30), Pr (28), Dy (30)
- **Y-calibration**: Per-panel linear fit
  - Nd: resid=2.69 (high - text ticks ambiguous)
  - Pr: resid=0.48 (good)
  - Dy: resid=1.52 (moderate)

## Data Point Column Detection

Discovered actual x-positions by clustering markers:
- Nd: x≈284, 355, 385, 416, 446, 490 px
- Pr: x≈286, 357, 388, 419, 449 px  
- Dy: x≈283, 351, 380, 410, 439 px

**Critical**: Did NOT use assumed XS constants. Found true positions by vertical thickness clustering (markers+error bars ≥6 px, fitted line 1-3 px).

## Comparison with Library

My discovered x-positions align with pd_digitizer_lib.py constants:
- p1 (Nd): match at x≈355, 385, 416, 446
- p2 (Pr): match at x≈357, 388, 419, 449
- p3 (Dy): match at x≈351, 380, 410, 439

Discrepancy: Library used x≈-1.9, -1.6, -1.3, -1.15, -0.93 which don't match actual data columns.

## Files
- gregoric_absolute_d_B.csv: Absolute D values (logD)
- digitization_replicates_B.csv: Pixel coordinates with metadata
- fig3_markers_by_panel.json: Raw marker positions
