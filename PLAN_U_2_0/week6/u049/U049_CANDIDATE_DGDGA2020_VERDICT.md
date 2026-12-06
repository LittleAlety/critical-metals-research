# U049 第 4 个候选：DGDGA 2020

**生成**：`scripts/pe_g247_u049_dgdga2020.py`
**来源**：J. Radioanal. Nucl. Chem. 2020，DOI `10.1007/s10967-020-07242-1`
**获取**：Sci-Hub（1.3 MB、8 页、31,629 字符）
**★ 这是我列的 4 个候选中最后一个 closed 的，现已完成。**

---

## 一、关键事实（摘要逐字）

> 「**DMDODGA in 40/60 (V/V)% 1-octanol/kerosene** was used to extract **14 lanthanides** from nitric acid solution. The effects of the **aqueous acidity**, the **DMDODGA concentration**, and the **temperature** on the distribution ratio of Ln(III) were investigated. The **extraction equilibrium constants K** … were determined by the **slope analysis** method combined with **Pitzer model**.」

## 二、★★★ Table 1：每金属的 stoichiometry 与 logK

| Ln | stoichiometry n | logK (298 K) |
|---|---|---|
| La | 2.03 | 1.95 |
| Ce | 2.16 | 2.35 |
| Pr | 2.11 | 2.50 |
| Nd | 3.09 | **OCR 截断** |

**⇒ 这是「每金属一个配体计量数 n」—— 与 Cyanex 的斜率、本项目 1.0 的 Langmuir 指数是同一类量。**

## 三、UT07：1 / 7

| # | 验收 | 判定 |
|---|---|---|
| 1 | 混合金属体系 ≥3 镧系 | **⚠ 部分** —— **14 个镧系都测了，但是【分别】测（单金属），不是同时竞争** |
| 2 | 一个金属进料多水平变化 | **❌ 不满足** —— **变量是酸度、配体浓度、温度** |
| 3 | 其他金属固定 | **❌ 不满足** —— 单金属体系，无「其他金属」 |
| 4 | 条件固定或明示 | **⚠ 部分** —— 酸度/配体浓度/温度都是变量（但每点条件明示） |
| 5 | 每金属都测 D | **✅ 满足** —— 14 个都有 log D vs 变量 |
| 6 | 足够独立扰动方向 | **❌ 不满足** —— 无金属进料方向 |
| 7 | 不确定度与重复 | **待查** |

**对比：1970 三元 = 3/7、Thakur = 2/7、Cyanex = 2/7、本文 = 1/7。**

## 四、对 CEIL-2 的价值（关键判断）

| 来源 | 配体 | 金属数 | 数据形态 | 家族 |
|---|---|---|---|---|
| Liu2022 | LI, LII | 14 | 原始 D | DGA |
| Flores2022 | TODGA/DEHPDGA/DMDODGA | 14 | 原始 logD | DGA |
| DiazGomez2023（U040）| Et-Me-TDDGA (5A) | 14 | 原始 D（数字化）| DGA |
| **DGDGA2020（本文）** | **DMDODGA** | **14** | **估计参数** | **DGA** |
| Cyanex 272（2011）| 酸性磷系 | 14 | 原始 logD vs pH | **非 DGA** |

**★★★ 三个判断**：

1. **「14 镧系来源」从 3 个增到 4 个**；
2. **但 DGDGA2020 与 Flores2022 【用同一个配体 DMDODGA】**（Flores 的 csv 里就有这一列）⇒ **不能算新的独立来源**，而是同一配体、不同实验室、不同数据形态；
3. **⇒ CEIL-2 的独立来源数仍然是 3**（Liu、Flores、DiazGomez）。

**★★ 但它有 Flores 没有的东西**：**每金属的配体计量数 n**

**⇒ 这是本项目的第 4 个 n 向量，可用于【家族内】比较，而不是支持 DEC-1369 的「跨家族趋势」假设。**
