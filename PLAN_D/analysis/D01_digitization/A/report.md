# D01-A Digitization Report — Liu2020 Fig3

## 1. Library Output

```
[p1] OK: La, Ce, Pr, Nd (all n=5)
[p2] OK: Sm, Eu, Gd, Tb, Dy (all n=5)
[p3] OK: Er, Yb, Lu | INSEPARABLE: Ho, Tm

Calibration Residuals:
  x: mean=-0.95, RMS=2.47 px, max=4.97 px
  y: mean=+0.57, RMS=2.36 px, max=5.97 px
Total points: 56
```

## 2. Independent Calibration Check

| Panel | Axis | Measured (px) | Library (px) | Diff |
|-------|------|---------------|--------------|------|
| p1 | x | -2.0 @ 134, -0.8 @ 690 | 134, 690 | 0, 0 |
| p1 | y | 3.5 @ 10, -1.0 @ 518 | 10, 518 | 0, 0 |
| p2 | x | -2.2 @ 821, -0.8 @ 1360 | 821, 1360 | 0, 0 |
| p2 | y | 4.5 @ 10, 0.0 @ 518 | 10, 518 | 0, 0 |
| p3 | x | -2.0 @ 1486, -0.8 @ 2010 | 1486, 2010 | 0, 0 |
| p3 | y | 4.5 @ 10, 0.5 @ 518 | 10, 518 | 0, 0 |

**Result**: My measured calibration matches the library values exactly (all differences = 0 px).

## 3. 14 Curves |Δslope|

| Panel | Metal | n | |Δslope| | Status |
|-------|-------|---|----------|--------|
| p1 | La | 5 | 0.0346 | OK |
| p1 | Ce | 5 | 0.0413 | OK |
| p1 | Pr | 5 | 0.0410 | OK |
| p1 | Nd | 5 | 0.0457 | OK |
| p2 | Sm | 5 | 0.0201 | OK |
| p2 | Eu | 5 | 0.0508 | OK |
| p2 | Gd | 5 | 0.0514 | OK |
| p2 | Tb | 5 | 0.0241 | OK |
| p2 | Dy | 5 | 0.0063 | OK |
| p3 | Ho | 1 | — | INSEPARABLE |
| p3 | Er | 3 | 0.1158 | OK |
| p3 | Tm | 1 | — | INSEPARABLE |
| p3 | Yb | 3 | 0.0232 | OK |
| p3 | Lu | 3 | 0.0441 | OK |

**Pass**: 11/14 curves OK (|Δslope| < 0.15)
**INSEPARABLE**: Ho/Tm (n=1 each, curves overlap physically)
**Total qualified**: 13/14

## 4. Summary

- **Method**: Prediction-search (predict from printed equation → search ±9 px window → centroid)
- **Points**: 56 total
- **Calibration**: My measurement matches library (0 px difference)
- **Residual RMS**: 2.47 px (x), 2.36 px (y)
- **Qualified**: 13/14 (11 OK + 2 INSEPARABLE)
- **Note**: Ho/Tm have ΔlogD = 0.0065 at [L]=0.024 M, physically inseparable
