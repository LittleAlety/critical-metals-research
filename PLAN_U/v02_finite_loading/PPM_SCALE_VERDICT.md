# 决定性证据：原文「ICP-OES (ppm scale)」与逐点浓度换算

**生成**：`scripts/pe_g139_ppm_scale_verdict.py`

## 一、原文三项关键（逐字）

1. **仪器量程**：「diluted with 0.5 M HNO₃ … for measurement with **ICP-OES (ppm scale)**」
2. **D 的算法**：「distribution ratios were calculated as **mass balance**, the concentration of the elements in the aqueous solution **before and after** the extraction」
3. ⇒ **D 是差减法**：`D = (C₀ − C_aq)/(θ·C_aq)`

## 二、逐点 C_aq 换算成 ppb

| 金属 | [TODGA] | D | C_aq (ppb) | vs ppm scale |
|---|---|---|---|---|
| Nd | 0.01 M | 0.05957 | 958127.9 | **在 ppm 之上** |
| Nd | 0.05 M | 1.679 | 378975.1 | **在 ppm 之上** |
| Nd | 0.10 M | 14.13 | 67119.0 | **在 ppm 之上** |
| Nd | 0.20 M | 167.9 | 6011.4 | **在 ppm 之上** |
| Nd | 0.40 M | 562.3 | 1802.1 | **在 ppm 之上** |
| Pr | 0.01 M | 0.06318 | 98572.8 | **在 ppm 之上** |
| Pr | 0.05 M | 1.544 | 41187.0 | **在 ppm 之上** |
| Pr | 0.10 M | 12.69 | 7652.5 | **在 ppm 之上** |
| Pr | 0.20 M | 161.3 | 645.6 | **低于 ppm** |
| Pr | 0.40 M | 537.9 | 194.5 | **低于 ppm** |
| Dy | 0.01 M | 0.8339 | 23556.0 | **在 ppm 之上** |
| Dy | 0.05 M | 30.89 | 1354.7 | **在 ppm 之上** |
| Dy | 0.10 M | 200.6 | 214.3 | **低于 ppm** |
| Dy | 0.20 M | 1242 | 34.7 | **低于 ppm** |
| Dy | 0.40 M | 1237 | 34.9 | **低于 ppm** |

## 三、0.2 M 处的判决

- **Nd**：6011 ppb（6.0114 ppm）⇒ **在 ppm 之上，可靠**
- **Pr**：646 ppb（0.6456 ppm）⇒ **低于 ppm，不可靠**
- **Dy**：35 ppb（0.0347 ppm）⇒ **低于 ppm，不可靠**

## 四、差减法的放大因子

`∂lnD/∂lnC_aq = −1/(1−f)` ⇒ f>0.99 时放大 >100×，Dy 的 f=0.9992 ⇒ 约 1240×

## 五、判决

| 证据 | 内容 | 强度 |
|---|---|---|
| E-a | 作者声明 ICP-OES (ppm scale) | 强（逐字）|
| E-b | Dy 在 0.2–0.4 M = 35 ppb，低于 ppm | 强（算术）|
| E-c | Nd 在同点 = 6011 ppb，在 ppm 之上 | 强 |
| E-d | 差减法放大因子 Dy≈1240 | 强（代数）|
| E-e | Nd/Dy 斜率比 −290，排除配体侧机制 | 强（DEC-1159）|

**⇒ 对 Dy 的高浓度平台，P1 获得直接正向证据（不再只是「不可排除」）；
但按新标准仍是 E2+部分 E4，不是 E3（尚未预测未参与建模的新点）。**

**⇒ 低浓度段的 SF 峰不受影响（C_aq 数千至 14 万 ppb）⇒ UT03 反例地位保留。**
