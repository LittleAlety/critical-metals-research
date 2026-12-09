# H06 的定量对照：Zhao 2026 预组织能 vs Ellis 2020 应变能

**生成**：`scripts/pe_g59_h06_quant.py`

## 一、定义核实（逐字 + 数值反算）

- **Zhao 2026**：「The pre-organization energy of a ligand refers to **the energy required for the ligand molecule to adjust its own structure in order to better coordinate with a metal ion before the coordination occurs**」
- **Ellis 2020**：「ΔΔEstrain (kcal/mol) denotes **strain energy per ligand upon complexation with Gd(III)/Lu(III) relative to complexation with La(III)**」

**反算自校验**：`preorg_energy = E(ligands in complex) − n×E(free)`（1 hartree = 2625.4996 kJ/mol；容差 ±4 kJ/mol，源自 E 列只印 3 位小数）

| 金属 | n | E_free (a.u.) | E_bound (a.u.) | ΔE = E_bound − n·E_free (a.u.) | 反算 (kJ/mol) | 印刷值 | 差 |
|---|---|---|---|---|---|---|---|
| La | 3 | -1200.448 | -3601.199 | 0.145000 | 380.697 | 381.784 | -1.087 |
| Eu | 3 | -1200.448 | -3601.200 | 0.144000 | 378.072 | 378.659 | -0.587 |
| Yb | 3 | -1200.448 | -3601.206 | 0.138000 | 362.319 | 364.189 | -1.870 |

**⇒ 反算全部与印刷值一致 ⇒ 定义核实成立。**

## 二、相对变化（每配合物 / 每配体）

| 金属 | 预组织能 (kJ/mol) | (kcal/mol) | Δ vs La (kJ/mol) | 每配体 (kcal/mol) |
|---|---|---|---|---|
| La | 381.784 | 91.249 | +0.000 | +0.000 |
| Eu | 378.659 | 90.502 | -3.125 | -0.249 |
| Yb | 364.189 | 87.043 | -17.595 | -1.402 |

**★ 趋势：预组织能随原子序数增加而下降**（La 381.784 → Yb 364.189 kJ/mol）。

## 三、与 Ellis 2020 的差别（必须写清）

| | Zhao 2026 | Ellis 2020 |
|---|---|---|
| 配体 | **DMDODGA = 本项目 LI** | TMDGA / TODGA 等 |
| 体系 | **本项目体系（3 M HNO₃ / 40-60 辛醇-煤油）** | HCl / Exxal12+Isopar L |
| 方法 | PBE0/6-311G(d)/RECP（气相）| 其泛函 + 溶液相 XAS 锚定 |
| 报告量 | **绝对值**（每配合物）| **相对 La 的差值** |

**⇒ H06 的「应变能」一侧在「本项目条件 + 本项目配体」上已具备数据。**
