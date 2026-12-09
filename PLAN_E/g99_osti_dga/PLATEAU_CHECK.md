# 检验原文断言「plateau onset at about Gd」

**生成**：`scripts/pe_g103_plateau.py`

**原文（逐字）**：「for mid and heavy Ln, the trend **starts to plateau**」；「This crowding-in **ceases midway through the series at about Gd**, corresponding to the **onset of the plateau behavior**」

**方法**：逐元素增量 = [logD(Z₂) − logD(Z₁)] / (Z₂ − Z₁)；以「首次低于中位数」与「首次低于中位数一半」定位平台起点。

## TODGA

中位增量 = +0.154 log/step

| 区间 | 增量 (log/step) |
|---|---|
| La→Ce | +0.672 |
| Ce→Pr | -0.040 |
| Pr→Nd | +0.405 |
| Nd→Sm | +0.423 |
| Sm→Eu | +0.322 |
| Eu→Gd | +0.154 |
| Gd→Tb | +0.305 |
| Tb→Dy | +0.130 |
| Dy→Ho | +0.102 |
| Ho→Er | -0.045 |
| Er→Tm | +0.177 |
| Tm→Yb | +0.066 |
| Yb→Lu | +0.103 |

首个低于中位数：Ce→Pr；首个低于一半：Ce→Pr

## DEHPDGA

中位增量 = +0.097 log/step

| 区间 | 增量 (log/step) |
|---|---|
| La→Ce | +0.239 |
| Ce→Pr | +0.097 |
| Pr→Nd | +0.068 |
| Nd→Sm | +0.287 |
| Sm→Eu | +0.238 |
| Eu→Gd | +0.067 |
| Gd→Tb | +0.119 |
| Tb→Dy | +0.096 |
| Dy→Ho | -0.039 |
| Ho→Er | +0.091 |
| Er→Tm | +0.080 |
| Tm→Yb | +0.162 |
| Yb→Lu | +0.118 |

首个低于中位数：Pr→Nd；首个低于一半：Dy→Ho

## DMDODGA

中位增量 = +0.128 log/step

| 区间 | 增量 (log/step) |
|---|---|
| La→Ce | +0.461 |
| Ce→Pr | +0.163 |
| Pr→Nd | +0.441 |
| Nd→Sm | +0.365 |
| Sm→Gd | -0.038 |
| Gd→Tb | +0.190 |
| Tb→Dy | -0.040 |
| Dy→Ho | -0.060 |
| Ho→Er | +0.093 |
| Er→Tm | +0.012 |
| Tm→Yb | +0.064 |
| Yb→Lu | +0.246 |

首个低于中位数：Sm→Gd；首个低于一半：Sm→Gd


## 与原文「about Gd」的对照

**实测：1/3 个配体的「首个低于中位增量」区间含 Gd。**
