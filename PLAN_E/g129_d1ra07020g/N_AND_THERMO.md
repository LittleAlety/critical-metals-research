# d1ra07020g 的逐元素斜率 n 与 Table 2 热力学

**生成**：`scripts/pe_g132_n_thermo.py`

## 一、逐元素斜率 n（原文逐字）

> 「**For La, Ce, and Pr are all around 2**, indicating that the stoichiometric ratios of the extracted species are **1 : 2**. As for **other lanthanides, the slopes are around 3**; it is demonstrated that **1 : 3** of M:Lᴵᴵ complexes exist in the organic phase.」

**⇒ 同一配体、同一介质、同一酸度、同一浓度下，仅因金属不同，化学计量从 1:2（La/Ce/Pr）变到 1:3（其余 11 元素）**

## 二、n 的依赖维度（现已完整）

| 维度 | 效应 | 出处 |
|---|---|---|
| 酸度 | **几乎不变** | 本项目 28 条方程 |
| 稀释剂 | **2.43 → 3.70（1.52×）** | Kajan 2021（DEC-1115）|
| **金属（逐元素）** | **1:2 → 1:3** | **本文明述** |
| 配体结构 | 小（+0.069）| Kajan / 本项目 |

**⇒ H08 获逐元素直接证据；但 WEAK 等级不变（「不聚集」前提仍未直接检验）。**

**★ 限定**：该文的「1:2 for La/Ce/Pr」**只对 Lᴵᴵ 明说**；DMDODGA 侧只说「2–3 stoichiometry … has also been obtained」（引自 ref 16）⇒ **Lᴵ 侧的逐元素 n 是转引，不是本文新测**。
