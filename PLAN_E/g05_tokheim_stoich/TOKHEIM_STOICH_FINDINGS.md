# Tokheim et al. 2020：配位数 n 的独立测量（Table 2）

**论文**：B.G. Tokheim, S.S. Kelly, R.C. Ronald, K.L. Nash,
「Synthesis and characterization of new unsymmetrical diglycolamide extractants for
lanthanide ion partitioning: part one—straight-chain alkyl derivatives」
*J. Radioanal. Nucl. Chem.* 2020, DOI `10.1007/s10967-020-07368-2`

## 方法（原文 Eq. 5 与正文）

> The slope (n) of the line fit through all twelve graphed points was **3.10 ± 0.02**,
> which represents a **3:1 ligand to metal center ratio**.

- [UDGA] 扫描：**4 个浓度点 × ≥3 次重复 = 12 点**
- [HNO₃] 固定 **1.004 M**；¹⁵²·¹⁵⁴Eu 放射示踪（10⁻⁵ M 总 Eu）
- log(D_Eu) 对 log[UDGA] 线性拟合 ⇒ **斜率 = n**，截距含 log K_ex + m·log[NO₃⁻]
- 有机相：5% 或 10% v/v 1-辛醇/正十二烷（相改性剂，防三相）
- **误差 ±1σ**

## Table 2（L2，印刷表格逐格读取）

| # | 配体 | 有机相 | log K_ex(Eu) | n（配体:金属） |
|---|---|---|---|---|
| 1 | DHpyrDGA | 5% 1-octanol/n-dodecane | 7.99 ± 0.05 | **3.10 ± 0.02** |
| 2 | DHpipDGA | 5% 1-octanol/n-dodecane | 7.51 ± 0.07 | **3.36 ± 0.04** |
| 4 | DOpyrDGA | 5% 1-octanol/n-dodecane | 8.06 ± 0.27 | **3.21 ± 0.13** |
| 5 | DOpipDGA | 5% 1-octanol/n-dodecane | 6.71 ± 0.12 | **3.04 ± 0.07** |
| — | TODGA | 5% 1-octanol/n-dodecane | 6.26 ± 0.02 | **2.93 ± 0.01** |
| 3 | DHmorDGA | 10% 1-octanol/n-dodecane | 6.44 ± 0.14 | **3.13 ± 0.08** |
| 6 | DOmorDGA | 10% 1-octanol/n-dodecane | 6.85 ± 0.23 | **3.34 ± 0.13** |

**n 范围 2.93–3.36，全部 ≈ 3。**

## ★ 交叉核对：n = 3 的三条独立路径

| 路径 | 方法 | 证据等级 |
|---|---|---|
| 本项目 28 条图内印制方程 | 图内斜率 | L2 |
| Nd 论文 ESI-MS | **直接质谱测定** [Nd+3L+NO₃]²⁺ | L2 |
| Tokheim Table 2 | **配体浓度扫描斜率法**（12 点/配体） | L2 |

## 原文关键引述

### n_from_slope_method（印刷 p.7）

> The slope (n) of the line fit through all twelve graphed points was 3.10 ± 0.02, which represents a 3:1 ligand to metal center ratio.

*意义：★ n 由**配体浓度扫描的线性拟合斜率**得出（非读图），12 个点（4 浓度 × 3 重复）*

### stoich_verified_TODGA（印刷 p.8）

> An experiment was run using TODGA in 5.0% v/v 1-octanol/n-dodecane to confirm these results and the 3:1 stoichiometry was verified.

*意义：★ TODGA 的 3:1 化学计量被**独立实验确证***

### chain_length_effect（印刷 p.8）

> This decrease in Eu(III) extraction with increasing alkyl chain length follows the assertion by Sasaki et al. that longer alkyl chains tend to interfere with metal-ligand complexation.

*意义：★ 链长↑ ⇒ Eu 萃取↓（长链干扰金属-配体络合）*

### ring_size_steric（印刷 p.8）

> The 6-membered morpholinyl ring (–NC4H8O) replaces the third carbon in the piperidinyl ring with an oxygen atom, which should be less sterically hindered and lead to an increase in metal complexation strength. The opposite trend is seen to occur in the data, however, and there is a small decrease in metal extraction from the piperidinyl (2 and 5) to the morpholinyl (3 and 6) derivatives.

*意义：★ **预期与实测相反**：位阻更小的吗啉环反而 D 更低 ⇒ 作者归因于「吗啉的 Lewis 碱性氧与硝酸成氢键 ⇒ 萃取更多硝酸 ⇒ 自由配体浓度下降 ⇒ 抑制金属分配」*

## 局限

- 只有 **Eu(III)** 一个元素
- 有机相含 **5%/10% 1-辛醇**（相改性剂）⇒ 与本项目条件不同，**不可合并入主数据集**
- 其 Eq. 5 的推导**假设「每个配合物含 1 个金属离子」且「忽略水与硝酸的萃取」**
  ⇒ 与 DEC-969 引述的 Sasaki 2015 自我限定同源

---

*产物：`tokheim2020_table2_stoich.csv`、`tokheim2020_fig9_fit.csv`、`tokheim2020_key_quotes.csv`*
