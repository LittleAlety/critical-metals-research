# Zhao et al. 2025 (NET)：不对称 DGA 的斜率、热力学与支链位置效应

**论文**：C. Zhao, H. Zhou, C. Li, Y. Gao, T. Liu, Y. Zhou, H. Hou, M. Zhang,
C. Jiao, Q. Wu, W. Zheng, 「Experimental and theoretical study of lanthanides
extraction by diglycolamides with branched chains」, *Nuclear Engineering and
Technology* **2025**, 57(5), 103379, DOI `10.1016/j.net.2024.103379`
（**开放获取 CC BY-NC-ND**；从 Koreascience 直接下载全文；Harbin Engineering + CIAE，**与 Liu2022 同课题组**）

**配体**：

- **Lᴵ = N,N′-二甲基-N,N′-二(1-乙基己基) 二甘醇酰胺（DMDEHDGA）** — α-位支化
- **Lᴵᴵ = N,N′-二甲基-N,N′-二(2-乙基己基) 二甘醇酰胺（DMD2EHDGA）** — β-位支化

**条件**：40/60 (v/v)% 辛醇/煤油、[HNO₃] = 3 M、O:A = 1:1、[L] = 0.02 M、25 °C、Ln(III)init = 3 mmol/L、**三次平行、RSD < 5%**
**★ 与本项目 Liu2020 的条件基本一致**（辛醇/煤油、3 M HNO₃、O:A=1:1）

## Figure 6：配体浓度依赖斜率（L1，图内拟合方程）

| 金属 | Lᴵ 斜率 | Lᴵ R² | Lᴵᴵ 斜率 | Lᴵᴵ R² |
|---|---|---|---|---|
| La | **2.31** | 0.99 | **1.76** | 0.98 |
| Pr | **1.94** | 0.99 | **2.01** | 0.97 |
| Eu | **2.03** | 0.98 | **2.04** | 0.99 |
| Tb | **2.03** | 0.99 | **2.01** | 0.98 |
| Er | **2.09** | 0.98 | **2.02** | 0.97 |
| Yb | **2.11** | 0.99 | **2.03** | 0.99 |

## 三个关键结论

1. **斜率全部 ≈ 2**（12 个值，范围 1.76–2.31）⇒ 2:1 复合物；与本项目 n(La/Ce/Pr) ≈ 2（Liu2020：La 2.0339、Ce 2.1590、Pr 2.1132）**一致**
2. **★ Lᴵᴵ 的斜率高度整齐（跨度 0.28），而 Lᴵ 的 La 斜率 2.31 明显偏离其余（其余 1.94–2.11）** ⇒ 与本项目「LI 的三个轻稀土 n 各不相同」对应
3. **酸度依赖：D 随酸度先升后降，峰值在 3–4 M** ⇒ 「平台/最优酸度」的直接实测

## 原文关键引述

### branch_position_effect（印刷 p.3）

> The results indicate that the Lᴵ (branched chain in the α-position) outperforms ligand Lᴵᴵ (branched chain in the β-position) in extraction performance.

*意义：★ 支链位置（α vs β）改变萃取性能 ⇒ H02「支化」的可分离性得到直接检验*

### slope_is_2（印刷 p.4）

> Slope analysis reveals n is approximately equal to 2, indicating a 2:1 complex formation with Ln(III).

*意义：★ 斜率 ≈ 2 ⇒ 2:1 复合物，与本项目 n(La/Ce/Pr) ≈ 2 一致*

### no_aggregation_assumption（印刷 p.4）

> Previous studies have shown that organic phases and metal ions do not aggregate when lanthanide ions are extracted by DGA ligands.

*意义：★ 原文引用「有机相与金属离子不聚集」的既有结论 ⇒ 与 DEC-969/973 的「该前提未被独立验证」形成对照*

### charge_distribution（印刷 p.4）

> In Lᴵ, with an α-ethylhexyl alkyl chain, the charge distribution between the two O_amide atoms is relatively uniform. However, in Lᴵᴵ, with a β-ethylhexyl alkyl chain, it is not uniform.

*意义：★ 支链位置改变两端酰胺氧的电荷分布 ⇒ H01「两端取代基均衡」的**机制层解释***

### ESP_explanation（印刷 p.4）

> the average ESP values for the O_amide atoms of the Lᴵ ligand are higher than those of the Lᴵᴵ ligand, which may partly explain why the extraction performance of Lᴵ is superior to that of Lᴵᴵ

*意义：★ 静电势差 ⇒ 支链位置的效应经由**配体极性/电荷分布**传递*

### acid_dependence（印刷 p.3）

> the distribution ratio of Ln(III) for both ligands increase and then decrease with rising acidity, with optimal extraction at 3-4 mol/L

*意义：★ **D 随酸度先升后降，峰值在 3–4 M** ⇒ 这是「平台/最优酸度」的直接实测证据*

## 局限

- 斜率为**图内拟合方程标注**（L1），非印刷表格
- 只有 **6 个镧系**（La/Pr/Eu/Tb/Er/Yb），非全镧系
- 有机相 [L] = **0.02 M**（本项目 Liu2020 为 0.024 M，接近但不等）
- D 的绝对数值在 Fig.4/5 中为图，未给印刷表

---

*产物：`zhao2025_fig6_slopes.csv`、`zhao2025_key_quotes.csv`*
