# Tokheim et al. 2020：不对称 DGA 的 D_Eu 与酸度依赖斜率

**论文**：B.G. Tokheim, S.S. Kelly, R.C. Ronald, K.L. Nash,
「Synthesis and characterization of new unsymmetrical diglycolamide extractants
for lanthanide ion partitioning: part one—straight-chain alkyl derivatives」
*J. Radioanal. Nucl. Chem.* 2020, DOI `10.1007/s10967-020-07368-2`
（WSU / Nash 组；scihub 获取）

**体系**：0.05 M 不对称 DGA in 5% v/v 1-辛醇/正十二烷；HNO₃ 0.01–3.0 M；
Eu 用 ¹⁵²·¹⁵⁴Eu 放射示踪（tracer）；误差 ±1σ

## 六个新配体

| # | 缩写 | 全名 | 烷基组 | 链长 |
|---|---|---|---|---|
| 1 | DHpyrDGA | N,N-二己基-N'-吡咯烷基二甘醇酰胺 | 二己基 | C6 |
| 2 | DHpipDGA | N,N-二己基-N'-哌啶基二甘醇酰胺 | 二己基 | C6 |
| 3 | DHmorDGA | N,N-二己基-N'-吗啉基二甘醇酰胺 | 二己基 | C6 |
| 4 | DOpyrDGA | N,N-二辛基-N'-吡咯烷基二甘醇酰胺 | 二辛基 | C8 |
| 5 | DOpipDGA | N,N-二辛基-N'-哌啶基二甘醇酰胺 | 二辛基 | C8 |
| 6 | DOmorDGA | N,N-二辛基-N'-吗啉基二甘醇酰胺 | 二辛基 | C8 |

## Table 1：D_Eu（三个不对称二己基 DGA）

| [HNO₃] (M) | DHpyrDGA | DHpipDGA | DHmorDGA |
|---|---|---|---|
| 0.01 | 0.94 ± 0.01 | 1.02 ± 0.08 | 0.04 ± 0.02 |
| 0.10 | 16 ± 2 | 2.53 ± 0.06 | 6.1 ± 0.5 |
| 1.00 | 1000 ± 600 | 150 ± 10 | 2000 ± 1000 |

## ★ 酸度依赖斜率（Figure 8）

| 配体 | 低酸度斜率 | 高酸度斜率 | 备注 |
|---|---|---|---|
| DOpyrDGA | 0.8 ± 0.2 (0.01–0.1 M) | **1.9 ± 0.1** (0.1–3.0 M) | 斜率近化学计量 1；定量萃取在 1.9 与 3.0 M HNO3 |
| DOpipDGA | 0.5 ± 0.1 (0.01–0.1 M) | **2.7 ± 0.2** (0.1–1.9 M) | 高酸度斜率 > 1 |
| DOmorDGA | 0.5 ± 0.1 (0.01–0.1 M) | **5.9 ± 0.7** (0.1–1.9 M) | **超化学计量**；原文归因于「nitric acid-induced structural change (aggregation)」 |

**★ 三个配体只有酰胺环不同（吡咯烷/哌啶/吗啉），斜率却是 1.9 → 2.7 → 5.9。**
原文把 DOmorDGA 的 5.9 ± 0.7 归因于「硝酸诱导的萃取剂结构变化（聚集）」。

## 对本项目的作用

| 假说 | 作用 | 判定 |
|---|---|---|
| **H01** | 提供 6 个不对称 DGA 的直接分配比数据（本项目此前只有 1 对 LI/LII） | 维持 PENDING；缺口精确化为「需在**本项目条件**下测**全镧系** SF」 |
| **H07** | 提供「酸度依赖斜率」新维度，且斜率随酰胺环而变 | 维持 NOT_IDENTIFIABLE；**「平台位置」的表述需修正**——表观斜率 >1 时「n = 配位数」的解读不成立 |
| **H12** | 斜率梯度是聚集程度的直接代理量 | 维持 NOT_IDENTIFIABLE；获得**可测判据** |

## ★ 口径对照（不可合并入本项目数据集）

| 项 | 本项目 | Tokheim 2020 |
|---|---|---|
| 有机相 | 1-辛醇-煤油 / 无辛醇 | 5% v/v 1-辛醇/正十二烷 |
| [HNO₃] | 3 M（主）+ 1/2/6 M | 0.01 / 0.1 / 1.0 M |
| 元素 | 全镧系 14 个 | 仅 Eu(III) |
| 配体链长 | C8/C10/C12（对称） | C6/C8（不对称） |

---

*产物：`tokheim2020_table1_DEu.csv`、`tokheim2020_acidity_slopes.csv`、`tokheim2020_ligands.csv`*
