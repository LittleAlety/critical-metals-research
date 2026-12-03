# Ravi et al. 2012/2013 (JRNC)：modifier-free 与「选择性排序反转」

**论文**：J. Ravi, K.A. Venkatesan, M.P. Antony, T.G. Srinivasan, P.R. Vasudeva Rao,
「Tuning the diglycolamides for modifier-free minor actinide partitioning」,
*J. Radioanal. Nucl. Chem.* **2013**, 295, 1283–1292, DOI `10.1007/s10967-012-1905-9`（BARC 印度；scihub 获取）

**体系**：0.03 或 0.1 M DGA / n-十二烷（**无辛醇、无相改性剂**）；
HNO₃ 10⁻³–8 M；¹⁵²+¹⁵⁴Eu / ²⁴¹Am / ⁸⁵+⁸⁹Sr 示踪；O:A=1:1；298 K

## Table 1：分离因子 SF(Eu/Am)（L2）

| [HNO₃] (M) | DHDODGA | TODGA | D²DODGA | D³DODGA |
|---|---|---|---|---|
| 0.1 | 39 | 11 | 38 | 10 |
| 0.5 | 14 | 9 | 21 | 7 |
| 1 | 4 | 5 | 6 | 9 |
| 2 | 1.8 | 2 | 2 | 5 |

## Table 2：D_Am(III)（L2）

| [HNO₃] (M) | [DGA] (M) | DHDODGA | D²DODGA | D³DODGA |
|---|---|---|---|---|
| 1 | 0.03 | 0.1 | 0.24 | 0.02 |
| 1 | 0.1 | 21 | 14 | 1.2 |
| 2 | 0.03 | 5.3 | 10 | 10 |
| 2 | 0.1 | 165 | 158 | 23 |
| 3 | 0.03 | 60 | 84 | 60 |
| 3 | 0.1 | >300 | 285 | 214 |
| 4 | 0.03 | 96 | >300 | 120 |
| 4 | 0.1 | Third-phase | >300 | >300 |

## Table 3：三相形成（0.1 M DGA / n-十二烷，L2）

| DGA | [HNO₃]ini (M) | LOC (M) | CAC (M) |
|---|---|---|---|
| DHDODGA | 4 | 0.08 | 3.2 |
| TODGA | 6 | 0.18 | 5.1 |
| D²DODGA | 7 | 0.20 | 5.6 |
| D³DODGA | 12 | 0.28 | 9.3 |

## Figure 5：配体浓度依赖斜率（L1，图内标注）

| DGA | 斜率(=n) | R² |
|---|---|---|
| DHDODGA | 4 | 0.994 |
| D²DODGA | 3 | 0.998 |
| D³DODGA | 3 | 0.996 |

## 原文关键引述

### order_reversal（印刷 p.1289）

> It is observed that the distribution ratio of Am(III) **increases in the order D³DODGA < D²DODGA < DHDODGA when the concentration of DGA is 0.1 M**. The order **changes to D³DODGA < DHDODGA < D²DODGA when the concentration of DGA is 0.03 M**. … the study thus shows that **depending upon the concentration of DGA employed for extraction, the order of selectivity is different**.

*意义：★★ **配体的选择性排序随配体浓度而反转** ⇒ 「结构 → 选择性」不是单值映射，**必须带上配体浓度这个条件***

### slope_decreases_with_chain（印刷 p.1289）

> the magnitude of slope obtained from such plot (Fig. 5) is regarded as the stoichiometry of metal-solvate complex in organic phase. It is interesting to note that the magnitude of slope **varies in the order D³DODGA (3) = D²DODGA (3) < DHDODGA (4)**. Therefore, the number of DGA molecules associated with Am(III) **increases with decreasing the chain length** attached to DGA.

*意义：★★ **斜率（配位数）随链长下降而升高**：DHDODGA **4** > D²DODGA = D³DODGA **3** ⇒ **n 不是固定物性**（与本项目 Kajan 的稀释剂改变 n 跨度 0.96–1.45 同源）*

### chain_length_suppresses_third_phase（印刷 p.1290）

> the CAC of nitric acid can be increased to higher concentration levels, by simply **increasing chain length of alkyl group attached to amidic nitrogen atom**. The third-phase is observed only when the initial concentration of nitric acid is increased above **3.6, 6, 7, and 12 M in DHDODGA, TODGA, D²DODGA and D³DODGA systems** respectively.

*意义：★★ **用链长抑制三相、无需相改性剂** ⇒ 这是 H12/H14 的**方法学路线***

### LOC_CAC_order（印刷 p.1289-1290）

> It is observed that the LOC of nitric acid **increases with increase in the chain length of alkyl group attached to amidic nitrogen atom in the order DHDODGA < TODGA < D²DODGA < D³DODGA**. At LOC, the stoichiometry of DGA:HNO₃ also increases in the same order DHDODGA < TODGA (1:1) < D²DODGA (1:2) < D³DODGA (1:3).

*意义：★ LOC 随链长单调升高，且 **DGA:HNO₃ 化学计量也随链长从 1:1 → 1:2 → 1:3 变化***

### protonation_stoichiometry（印刷 p.1290）

> Higher stoichiometry observed in D²DODGA and D³DODGA indicates that both the carbonyl groups present in DGA are likely to be **protonated with the increase in alkyl chain length**.

*意义：★★ **链长↑ ⇒ 酰胺羰基质子化程度↑ ⇒ 极性↑** ⇒ 与 DEC-982 的质子化机制一致*

### modifier_free_achievement（印刷 p.1290）

> the study thus indicates that neodymium(III) could be loaded to near stoichiometric levels from 3 to 4 M nitric acid medium in 0.1 M D³DODGA/n-dodecane **without the formation of third-phase**

*意义：★ D³DODGA 在 3–4 M HNO₃ 无相改性剂、无三相、近化学计量装载*

## 对本项目假说的作用

- **H12/H14**：获得**「用链长替代相改性剂」的方法学路线**（CAC 3.2→9.3 M，三相起始酸度 4→12 M）；并与 DEC-982 的质子化机制相互印证
- **H08**：DGA:HNO₃ 化学计量随链长 1:1→1:2→1:3、金属-溶剂合物斜率 3→4 ⇒ **n 对「链长」敏感，对「酸度」不敏感**（两个不同维度）
- **H03**：链长是三相的可控变量；与 Ravi 2016 的「同 C/O 比但行为不同」互补：**亲脂性影响三相，烷基结构影响选择性**
- **H04**：本文链长效应与本项目 SF 链长效应属不同响应量 ⇒ 不可互推

## 局限

- 元素为 Am(III)/Eu(III)/Sr(II)
- 有机相 n-十二烷，**无辛醇、无相改性剂**
- 测 D 与 SF_Eu/Am，非全镧系 SF
- 「0.005–0.1 M 之间」的行为是**文字推断**，Table 2 只给 0.03 与 0.1 M 两点

---

*产物：`ravi2012_table1_SF_Eu_Am.csv`、`ravi2012_table2_D_Am.csv`、`ravi2012_table3_LOC_CAC.csv`、`ravi2012_fig5_slopes.csv`、`ravi2012_key_quotes.csv`*
