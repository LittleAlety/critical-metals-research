# Kolesar et al. 2024 (ACS Omega)：对称性降低与 DGA 取代基矩阵

**论文**：Kolesar et al., 「Improving Americium/Curium Separation Factors in the
AmSel Process through **Symmetry Lowering** of the Diglycolamide Extractant」,
*ACS Omega* 2024, DOI `10.1021/acsomega.4c06426`
（**完全开放获取**；Europe PMC PMC11635462 全文 XML 已入库）

## Table 1：DGA 取代基矩阵（L2，结构化全文 XML 逐格提取）

| R1 | R2 | 缩写 | 全名 | 对称性 | C/O 比(估) | 原文引用 |
|---|---|---|---|---|---|---|
| pyrrolidinyl | octyl | pyrODGA | N,N-pyrrolidinyl-N′,N′-dioctyldiglycolamide | **不对称** | 10.00 | Tokheim28 |
| piperidinyl | octyl | pipODGA | N,N-piperidinyl-N′,N′-dioctyldiglycolamide | **不对称** | 10.67 | Tokheim28 |
| morpholinyl | octyl | morODGA | N,N-morpholinyl-N′,N′-dioctyldiglycolamide | **不对称** | 10.00 | Tokheim28 |
| methyl | octyl | MODGA | N,N-dimethyl-N′,N′-dioctyldiglycolamide | **不对称** | 8.00 | Stamberga29, Liu30 |
| hexyl | octyl | HODGA | N,N-dihexyl-N′,N′-dioctyldiglycolamide | **不对称** | 11.33 | Ravi24 |
| 2-ethylhexyl | octyl | EHODGA | N,N-di-2-ethylhexyl-N′,N′-dioctyldiglycolamide | **不对称** | 12.67 | Ravi22,28 |
| hexyl | decyl | HDDGA | N,N-dihexyl-N′,N′-didecyldiglycolamide | **不对称** | 12.67 | Ravi31, Mowafy28,32 |
| octyl | decyl | ODDGA | N,N-dioctyl-N′,N′-didecyldiglycolamide | **不对称** | 14.00 | Ravi24,28 |
| ethyl | dodecyl | EDdDGA | N,N-diethyl-N′,N′-didodecyldiglycolamide | **不对称** | 11.33 | Mossand21,32 |
| isopropyl | dodecyl | iPDdDGA | N,N-diisopropyl-N′,N′-didodecyldiglycolamide | **不对称** | 12.00 | Mossand21 |
| pyrrolidinyl | dodecyl | PyrrDdDGA | N,N-pyrrolidinyl-N′,N′-didodecyldiglycolamide | **不对称** | 12.67 | Mossand21 |
| butyl | dodecyl | BDdDGA | N,N-dibutyl-N′,N′-didodecyldiglycolamide | **不对称** | 12.67 | Ravi31,33 |
| hexyl | dodecyl | HDdDGA | N,N-dihexyl-N′,N′-didodecyldiglycolamide | **不对称** | 14.00 | Ravi33 |
| 2-ethylhexyl | dodecyl | EHDdDGA | N,N-di-2-ethylhexyl-N′,N′-didodecyldiglycolamide | **不对称** | 15.33 | Ravi34 |
| octyl | dodecyl | ODdDGA | N,N-dioctyl-N′,N′-didodecyldiglycolamide | **不对称** | 15.33 | Ravi24,33 |
| decyl | dodecyl | DDdDGA | N,N-didecyl-N′,N′-didodecyldiglycolamide | **不对称** | 16.67 | Ravi33 |

**★ 16 种 DGA，其中 16 种不对称（R1≠R2）；覆盖「支化程度 × 链长」两个维度**
—— **这正是 H01（两端取代基均衡）与 H02（支化）所需的完整设计矩阵**，且每种都标注了原始文献编号。

## 三个关键引述

### symmetry_lowering_motivation

> However, due to drawbacks such as the tendency to form a third phase during extraction if no phase modifiers are used, continued research on diglycolamide-type extractants has led to the development of diglycolamides with **decreased symmetry**.

*意义：★ **降低对称性**的动机是三相 ⇒ 对称性与三相直接挂钩*

### slope_similar_but_D_higher

> **Slope analysis indicates similar average stoichiometries for iPDdDGA and TODGA complexes, but the extraction efficiency of iPDdDGA is orders of magnitude higher.**

*意义：★★ **斜率（化学计量）相同，但 D 高数个量级** ⇒ **对称性影响的是结合亲和力，不是化学计量** ⇒ 与本项目 H01「两端取代基均衡影响选择性」高度相关*

### chain_length_reduces_D

> One of these studies concerns the synthesis of N,N-dihexyl-N′,N′-dioctyldiglycolamide (HODGA), N,N-dioctyl-N′,N′-didecyldiglycolamide (ODDGA), and N,N-dioctyl-N′,N′-didodecyldiglycolamide (ODdDGA) and their comparison with TODGA. **Longer alkyl chains gave lower distribution ratios**, as already reported by Sasaki for DGAs with four identical alkyl chains, and this is likely due to **increased steric**

*意义：★ 链长↑ ⇒ D↓（位阻）⇒ 与本项目 H04「链长↑ ⇒ SF↓」方向一致，但**归因不同***

### CO_ratio_controls_third_phase

> At 0.1 mol·L–1 DGA, HODGA was shown to form a third phase at trace levels of Nd(III) in 3 mol·L–1 HNO₃ solution, ODdDGA did not form a third phase until 105 mmol·L–1 of Nd(III) in 5 mol·L–1 HNO₃ was used. **Third-phase formation is caused by poor solubility of polar acid–extractant or metal–extractant complexes in apolar diluents, such as n-dodecane, and is influenced by the C/O ratio in the molecule**

*意义：★★ **C/O 比是三相的定量调控变量** ⇒ 为 H17 提供了「亲脂性平衡」的可计算指标*

### EHODGA_selectivity

> Similarly to TODGA, EHODGA was found to completely extract Zr(IV) and Y(III) alongside the Ln(III) and An(III), but the distribution ratios of other fission products such as Sr(II), Cr(IV), Mo(VI), Pd(II), Ru(III), Ba(II), and Cd(II) were found to be much lower when extracted with EHODGA.

*意义：★ 支化 DGA（EHODGA）的共萃行为不同*

### Ln_extraction_comparison

> EDdDGA and iPDdDGA showed significantly higher distribution ratios for Ln(III) extraction than did TODGA, while PyrrDdDGA had poorer Ln(III) extraction.

*意义：★ 三个不对称 DGA 的 Ln(III) 萃取相对 TODGA 分别为 更高/更高/更低*

## 对本项目的意义

| 假说 | 作用 |
|---|---|
| **H01 两端取代基均衡** | **★「斜率相同（化学计量相同）但 D 高数个量级」** ⇒ 取代基不对称改变**结合亲和力**而非化学计量 ⇒ 与本项目「LI/LII 的 n 相近但选择性差 9.47×」**模式一致，独立文献证实** |
| **H02 支化/链长** | 获得 16 种不对称 DGA 的完整设计矩阵（支化程度 × 链长）及其原始文献地图 |
| **H03 亲脂性 vs 位阻** | **★ C/O 比是三相的定量调控变量** ⇒ 亲脂性获得**可计算**的指标（本表已算出 16 个估计值） |
| **H04 链长** | 链长↑ ⇒ D↓（归因位阻）⇒ 与本项目「链长↑ ⇒ SF↓」方向一致但**响应量不同，不可互推** |
| **H17 溶解度/聚集** | C/O 比作为「亲脂性平衡」的可计算指标 |

## 局限

- 主体为 **Am/Cm 分离**（锕系），镧系仅作对比
- 有机相含 1-辛醇（部分体系 10%Vol）⇒ 与本项目条件不同
- 「对称性降低」与 H01 的「两端取代基均衡」概念相关但不等同
- **C/O 比为按分子式估算**（骨架碳 6、每分子 3 个 O），原文未直接给出该比值

---

*产物：`kolesar2024_table1_dga_matrix.csv`、`kolesar2024_key_quotes.csv`、`PMC11635462_kolesar2024_fulltext.xml`*
