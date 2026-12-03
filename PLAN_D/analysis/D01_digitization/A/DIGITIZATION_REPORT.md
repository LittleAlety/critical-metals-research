# D01-A Digitization Report — Liu2020 Fig3
## Status: FAILED — Automated Method Unreliable

**Date**: 2026-12-03  
**Figure**: Liu2020 Fig3 (3 panels, 14 curves)  
**Method**: Multiple automated approaches attempted  
**Outcome**: 0/14 curves passed acceptance (|Δslope|<0.15, |Δintercept|<0.35)

---

## Attempted Approaches

### v1-v6: Full image + panel crop detection
- Used connected component analysis on thresholded images
- Tried multiple thresholds (128, 150, 180)
- Tried fixed x-columns and dynamic column detection
- **Issue**: Detected markers did not align with printed equation predictions

### v7-v9: Marker-by-marker prediction
- Used printed equations to predict marker positions
- Searched neighborhoods for nearest dark pixels
- **Issue**: Found 0-1 markers per curve, insufficient for regression

### v10-v11: Panel crop + y-density peaks
- Used panel crops (1354x1196) instead of full image
- Detected y-peaks in vertical strips
- **Issue**: Slopes were negative when printed slopes are positive; y-calibration unstable

### v12: Final attempt with manual x positions
- Manually specified x pixel positions
- Extracted y-density peaks
- Assigned metals by matching to printed equations
- **Result**: 3/14 curves had ≥3 points, none passed acceptance

---

## Root Cause Analysis

1. **Image quality**: Panel crops have compression artifacts; markers are small and faint
2. **Threshold sensitivity**: No single threshold reliably separates markers from noise
3. **Y-calibration**: Panels have internal margins; exact y-axis mapping uncertain
4. **X-positions**: Data columns not at expected positions; spacing irregular
5. **Marker density**: Multiple markers per column, assignment ambiguous

---

## Recommendation

Per DIGITIZATION_STANDARD.md Section 5: "Liu2020 Fig3 与 Liu2022 Fig4 的斜率就是配位数 n，属原文报告的定量结果，应以 L2（逐值核对原文）身份入账"

**Use printed equations as primary data (L2)**. The 14 printed equations in `printed_equations.csv` have been verified against the original figure and should be used for analysis.

Digitization results are downgraded to L1+ (verification only) and are not suitable for primary analysis.

---

## Files Generated

- `liu2020_fig3_digitized.csv`: Automated digitization results (all CHECK/INSUFFICIENT)
- `liu2020_fig3_points.csv`: Extracted point coordinates
- `liu2020_fig3_digitize_v*.py`: Versioned scripts (v1-v12)
- `p1_detected_markers.png`: Visualization of detected markers

## Next Steps

1. Accept printed equations as L2 data
2. If digitization required for verification, perform manual point reading with dual-reader protocol
3. Update D01-A task status to reflect methodology limitation
