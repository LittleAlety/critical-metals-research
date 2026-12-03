# Stamberga et al. 2020 (Inorg. Chem.)：15 DGA × 14 镧系的 SAR 研究

**论文**：D. Stamberga, M.R. Healy, V.S. Bryantsev, C. Albisser, Y. Karslyn,
B. Reinhart, A. Paulenova, M. Foster, I. Popovs, K. Lyon, B.A. Moyer,
S. Jansone-Popova, 「Structure Activity Relationship Approach toward the Improved
Separation of Rare-Earth Elements Using Diglycolamides」, *Inorg. Chem.* **2020**, 59,
DOI `10.1021/acs.inorgchem.0c02861`（scihub 获取；PNNL + 爱达荷国家实验室）

## 体系与规模

| 项 | 内容 |
|---|---|
| 有机相 | 0.1 M DGA / **Isopar L + 30 vol% Exxal 13** |
| 水相 | **3 M HCl** |
| 金属 | **14 个镧系**（除 Pm），示踪 0.5 mM |
| 配体 | **15 个 DGA**（1=TODGA、2=TEHDGA、**3=DMDODGA=本项目 LI**、4–15 为新）|
| 重复 | **全部 triplicate**，图中给误差棒 |
| 指标 | **SF_Lu/La = D_Lu/D_La**（★ 与本项目同一指标）|

## 15 个 DGA（原文 Figure 2）

| # | 缩写 | 身份 | 类别 |
|---|---|---|---|
| 1 | TODGA | N,N,N′,N′-四正辛基 | 对称·直链 |
| 2 | TEHDGA | N,N,N′,N′-四(2-乙基己基) | 对称·支链 |
| 3 | DMDODGA | N,N′-二甲基-N,N′-二正辛基 | 不对称 |
| 4 | — | 二取代基（含 α 位支化） | 支化 |
| 5 | — | 二取代基（含 β 位支化） | 支化 |
| 6 | — | 二取代基（β 位支化，另一变体） | 支化 |
| 7 | — | 二取代基 | 链长 |
| 8 | — | 二取代基（短链 + 短链） | 链长 |
| 9 | — | 二取代基（一端 Me） | 链长 |
| 10 | — | 二取代基（长链） | 链长 |
| 11 | — | 二吡咯烷基（含硫醚，位点远离配位） | 位点远离 |
| 12 | — | 高亲脂性（长链） | 高亲脂 |
| 13 | — | 高亲脂性（3,5,5-三甲基己基） | 高亲脂 |
| 14 | — | 高亲脂性（2 位支化） | 高亲脂 |
| 15 | — | 高亲脂性（4-丁基癸基） | 高亲脂 |

## 关键结论

1. **★ 立体位阻排序：DMDODGA < TODGA < TEHDGA**（位阻越小 ⇒ 结合越强）⇒ **H01「两端取代基均衡」的量化**
2. **★ 缩短链长有两个相反效应**：位阻↓（萃取↑）但溶解度/相分离↓；支化则分散力↑（相分离改善）但太靠近氧则位阻↑ ⇒ **支化位置比支化程度更重要**
3. **★ 非单调**：Fig.5e/f 的取代位置序列均呈非单调
4. **★ 斜率（n）由两个可分离因素决定**：取代基**尺寸** ↑ ⇒ 斜率 ↓；**立体位阻** ↑ ⇒ 斜率 ↓ ⇒ **n 不是固定物性**

## 原文关键引述

### SAR_scope（印刷 p.3）

> we present a structure—activity relationship study of **12 novel differently substituted DGA extracting agents in the separation of 14 lanthanides (excluding promethium) from hydrochloric acid media** and the use of solution-phase extended X-ray absorption fine structure (EXAFS) spectroscopy and density functional theory (DFT) simulations to investigate the coordination structure of the formed complexes.

*意义：★★ **15 个 DGA × 14 个镧系**（除 Pm）—— 本项目 H01 所需的「不对称 DGA × 全镧系」*

### SF_definition（印刷 p.3）

> The selectivity of separating two metal ions is expressed as the separation factor, defined as the distribution ratio of one metal to another; for example, **SF_Lu/La = D_Lu/D_La**

*意义：★★ **与本项目完全相同的指标定义**（SF_Lu/La）*

### triplicate（印刷 p.3）

> All experiments were performed in **triplicate** using compound 1 as a control for all measurements presented in this work. The variance in the results is displayed using the error bar for each average value of triplicate presented in the graphs.

*意义：★ **全部三次平行 + 误差棒** ⇒ 本项目此前最缺的「误差估计」在这里有*

### steric_hierarchy（印刷 p.5）

> the reduction of the steric hindrance around the metal center (**DMDODGA < TODGA < TEHDGA**) results in a dramatic increase in the extraction strength

*意义：★★ **立体位阻的排序：DMDODGA < TODGA < TEHDGA**（越小越强），⇒ 正是 H01「两端取代基均衡」的量化*

### branching_two_factors（印刷 p.3）

> To the best of our knowledge, **N,N′-alkyl substituents with branching only at the nearest two carbon atoms to amide nitrogen (α and β positions) have been investigated in lanthanide(III) extraction** and the interplay between the extractant structure and performance in lanthanide separation from hydrochloric acid is **unexplored**.

*意义：★ 明确指出「α/β 位支化」这一维度此前未被系统研究*

### shortening_double_effect（印刷 p.3）

> It has been shown that the shortening of N,N′-alkyl substituents leads to reduced steric hindrance around the metal binding site, which results in an improved extraction efficiency of lanthanides(III). However, shortening the alkyl substituents can **negatively affect the solubility of DGAs in hydrocarbon solvents and phase disengagement**.

*意义：★★ **缩短链长有两个相反的效应**：位阻↓（萃取↑）但溶解度/相分离↓ ⇒ **这正是 H03「亲脂性 vs 位阻」在原文作者眼中的真实张力***

### branched_improves_disengagement（印刷 p.3）

> The incorporation of branched alkyl substituents, such as 2-ethylhexyl in 2, addresses these shortcomings by virtue of **increased van der Waals dispersion forces, which lead to poor alignment of such molecules in the liquid phase**. However, these spacious groups, if placed too close to the DGA oxygen atoms, **sterically reduce the binding strength**

*意义：★★ **支化的双面性**：改善相分离（分散力↑）但若太靠近氧则位阻↑ ⇒ **支化位置比支化程度更重要** —— 这正是本项目 DEC-957 的外部对应*

## 局限

- 介质是 **3 M HCl**（本项目 3 M HNO₃）⇒ 阴离子不同，**D 不可直接比较**
- 有机相为 Isopar L + 30 vol% Exxal 13（本项目 1-辛醇-煤油）
- 镧系为示踪浓度 0.5 mM；图内数据点为读图（L1）
- **★ 但 SF_Lu/La 的定义与本项目完全一致，且为 triplicate** ⇒ 其**定性趋势**对本项目高度可参照（数值须重算）

---

*产物：`stamberga2020_15_DGA_inventory.csv`、`stamberga2020_fig5_findings.csv`、`stamberga2020_key_quotes.csv`*
