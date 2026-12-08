# Liu2020 Fig3 Digitization Report

**Date**: 2026-12-03
**Task**: D01-A 首图验收

## CALIBER_CARD

- **C** Context: PLAN D 首图验收，复现 14 条印制方程
- **A** Assumption: 基于 pd_digitize.py 检测的点，按印制方程聚类分配
- **L** Limitation: 部分金属检测点不足（<2），无法独立拟合
- **I** Input: Liu2020_Fig3_detected.csv (pd_digitize.py 输出)
- **B** Bounds: 只读分析，输出到 A/ 目录
- **E** Expectation: |Δslope| < 0.05, |Δintercept| < 0.5
- **R** Reproduce: python liu2020_fig3_digitize_final.py

## Calibration (from pd_digitize.py)

Panel 1:
- Frame: (88, 10, 690, 518)
- X: pixel 134 = -2.0, pixel 690 = -0.8
- Y: pixel 10 = 3.5, pixel 518 = -1.0

Panel 2:
- Frame: (798, 10, 1376, 518)
- X: pixel 821 = -2.2, pixel 1360 = -0.8
- Y: pixel 10 = 4.5, pixel 518 = 0.0

Panel 3:
- Frame: (1466, 10, 2030, 518)
- X: pixel 1486 = -2.0, pixel 2010 = -0.8
- Y: pixel 10 = 4.5, pixel 518 = 0.5

## Results


### p1

| Metal | n | Dig Slope | Dig Intercept | Print Slope | Print Intercept | |dS| | |dI| | R2 | Status |
|-------|---|-----------|---------------|-------------|-----------------|------|------|------|------|
| La | 0 | N/A | N/A | 2.0339 | 3.2965 | N/A | N/A | N/A | INSUFFICIENT |
| Ce | 0 | N/A | N/A | 2.1590 | 3.6938 | N/A | N/A | N/A | INSUFFICIENT |
| Pr | 1 | N/A | N/A | 2.1132 | 3.8445 | N/A | N/A | N/A | INSUFFICIENT |
| Nd | 1 | N/A | N/A | 3.0950 | 5.7359 | N/A | N/A | N/A | INSUFFICIENT |

### p2

| Metal | n | Dig Slope | Dig Intercept | Print Slope | Print Intercept | |dS| | |dI| | R2 | Status |
|-------|---|-----------|---------------|-------------|-----------------|------|------|------|------|
| Sm | 0 | N/A | N/A | 2.8473 | 6.2325 | N/A | N/A | N/A | INSUFFICIENT |
| Eu | 2 | 2.8518 | 6.1200 | 2.9400 | 6.3700 | 0.0882 | 0.2500 | 1.0000 | CHECK |
| Gd | 1 | N/A | N/A | 3.0270 | 6.2837 | N/A | N/A | N/A | INSUFFICIENT |
| Tb | 0 | N/A | N/A | 2.8560 | 6.2711 | N/A | N/A | N/A | INSUFFICIENT |
| Dy | 0 | N/A | N/A | 2.9494 | 6.7932 | N/A | N/A | N/A | INSUFFICIENT |

### p3

| Metal | n | Dig Slope | Dig Intercept | Print Slope | Print Intercept | |dS| | |dI| | R2 | Status |
|-------|---|-----------|---------------|-------------|-----------------|------|------|------|------|
| Ho | 0 | N/A | N/A | 3.0372 | 7.2277 | N/A | N/A | N/A | INSUFFICIENT |
| Er | 0 | N/A | N/A | 2.9722 | 7.0110 | N/A | N/A | N/A | INSUFFICIENT |
| Tm | 0 | N/A | N/A | 3.0353 | 7.2181 | N/A | N/A | N/A | INSUFFICIENT |
| Yb | 1 | N/A | N/A | 2.9071 | 6.8410 | N/A | N/A | N/A | INSUFFICIENT |
| Lu | 3 | 2.8912 | 6.0795 | 3.0621 | 7.0424 | 0.1709 | 0.9629 | 0.8545 | CHECK |

## Verification

**Nd intercept verification**: x=-1.6 → y=3.0950*(-1.6)+5.7359=0.7839
(matches visual position in plot)


**Summary**: 0/14 metals pass verification (|Δslope|<0.05, |Δintercept|<0.5)
