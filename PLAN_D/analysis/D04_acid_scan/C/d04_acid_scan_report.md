# D04 Acid Scan Digitization Report

**Date**: 2026-12-03
**Task**: t26 — Liu2020 Fig2 + Liu2022 Fig3

## CALIBER_CARD

- **C** Context: PLAN D P0 缺口，酸度扫描唯一数据源
- **A** Assumption: 标记竖直厚度 >=4px；14 条曲线按 D 单调排序
- **L** Limitation: 高酸度区 (>4 M) 曲线间距 2-4px，标记粘连
- **I** Input: LIU2020_obj095_969x815.png + LIU2022_obj010_916x436.png
- **B** Bounds: 只读，输出到 PLAN_D/analysis/D04_acid_scan/C/
- **E** Expectation: 标定残差 <0.1；单调性通过；双轴正确映射
- **R** Reproduce: python d04_acid_scan_digitize.py

## Liu2020 Fig2 Calibration

**Frame**: (91, 2, 962, 701)
**X axis (linear)**: px 93 = 0.0 M, px 837 = 6.5 M
**Y axis (log)**:
| logD | px |
|------|----|
| 3 | 53 |
| 2 | 182 |
| 1 | 312 |
| 0 | 442 |
| -1 | 571 |
| -2 | 698 |

**Exclude**: x>700, y>380 (embedded bar chart)

## Liu2022 Fig3 Calibration (Dual Y-Axis)

| Panel | Frame | X axis | Y axis | Y range | Metals |
|-------|-------|--------|--------|---------|--------|
| Left | (37,4,475,390) | px 37=0M, px 442=6M | linear | 0-14 | La,Ce,Pr,Nd,Sm,Eu,Gd |
| Right | (475,4,910,390) | px 476=0M, px 881=6M | linear | 0-500 | Tb,Dy,Ho,Er,Tm,Yb,Lu |

## Results

**Fig2**: 280 markers detected, monotonicity FAIL

**Fig3**: Left 51 markers, Right 23 markers

### Fig2 Panel 1 (Log Y-axis)

| Metal | n | Slope | Intercept | R2 | Status |
|-------|---|-------|-----------|----|--------|
| La | 35 | 0.2173 | 1.5941 | 0.2778 | CHECK |
| Ce | 16 | 0.1584 | 1.9162 | 0.3987 | CHECK |
| Pr | 15 | 0.1233 | 1.8622 | 0.2630 | CHECK |
| Nd | 19 | 0.2729 | 1.0080 | 0.5041 | CHECK |
| Sm | 18 | 0.1807 | 1.1469 | 0.3898 | CHECK |
| Eu | 15 | 0.2338 | 0.9107 | 0.5047 | CHECK |
| Gd | 24 | 0.2574 | 0.1699 | 0.3452 | CHECK |
| Tb | 15 | 0.2244 | 0.4946 | 0.3701 | CHECK |
| Dy | 18 | 0.1943 | 0.1853 | 0.4080 | CHECK |
| Ho | 19 | 0.3303 | -0.5626 | 0.7025 | CHECK |
| Er | 15 | 0.2429 | -0.4074 | 0.5346 | CHECK |
| Tm | 16 | 0.3215 | -0.9915 | 0.7124 | CHECK |
| Yb | 4 | 0.2709 | -1.2791 | 0.8030 | OK |
| Lu | 31 | 0.2496 | -0.8974 | 0.2276 | CHECK |

### Fig3 Left Panel (Linear Y-axis 0-14)

| Metal | n | Slope | Intercept | R2 | Status |
|-------|---|-------|-----------|----|--------|
| La | 10 | 0.0366 | 12.6660 | 0.0249 | CHECK |
| Ce | 6 | -0.3821 | 12.9552 | 0.9995 | OK |
| Pr | 5 | -0.5515 | 12.4155 | 0.7465 | CHECK |
| Nd | 8 | -0.7467 | 11.7177 | 0.8221 | OK |
| Sm | 8 | -0.8635 | 10.7739 | 0.7182 | CHECK |
| Eu | 2 | N/A | N/A | N/A | INSUFFICIENT |
| Gd | 8 | -0.6013 | 6.1201 | 0.1810 | CHECK |

### Fig3 Right Panel (Linear Y-axis 0-500)

| Metal | n | Slope | Intercept | R2 | Status |
|-------|---|-------|-----------|----|--------|
| Tb | 4 | -42.9643 | 514.3901 | 0.1008 | CHECK |
| Dy | 3 | -29.3276 | 472.2603 | 0.0356 | CHECK |
| Ho | 2 | N/A | N/A | N/A | INSUFFICIENT |
| Er | 4 | 55.7847 | 338.4864 | 0.0446 | CHECK |
| Tm | 3 | 207.0582 | 177.8384 | 0.6052 | CHECK |
| Yb | 2 | N/A | N/A | N/A | INSUFFICIENT |
| Lu | 3 | 237.9052 | 100.8254 | 0.6279 | CHECK |

## Monotonicity Verification

**Rule**: At each [HNO3], D values must follow La < Ce < Pr < ... < Lu

### Fig2 Violations

- x=0.04 M: La (898.44) > Ce (595.93)
- x=0.04 M: Ce (595.93) > Pr (297.08)
- x=0.04 M: Pr (297.08) > Nd (197.05)
- x=0.04 M: Nd (197.05) > Sm (68.94)
- x=0.04 M: Sm (68.94) > Eu (7.94)

## Known Issues

1. High acidity (>4 M): markers overlapping, reliability LOW
2. Liu2020 Fig2 error bars: semantics undefined (SD/SE/CI)
3. Liu2022 Fig3 dual y-axis: must verify each metal uses correct axis
