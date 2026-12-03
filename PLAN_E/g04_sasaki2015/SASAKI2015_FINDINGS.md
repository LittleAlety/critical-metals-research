# Sasaki et al. 2015：溶解度 × 分配比 × 链长的系统数据

**论文**：Y. Sasaki, Y. Sugo, K. Morita, K.L. Nash, 「The Effect of Alkyl Substituents
on Actinide and Lanthanide Extraction by Diglycolamide Compounds」
*Solvent Extr. Ion Exch.* **2015**, 33(7), 625–641, DOI `10.1080/07366299.2015.1087209`
（Japan Atomic Energy Agency + Washington State University；scihub 获取，37 页）

**规模**：**10 个 DGA × 6 种稀释剂**（CL/DCE/DD/NB/OC/TL），测水与正十二烷溶解度、镧系装载容量、分配比 D、萃取剂浓度依赖斜率
**误差**：放射性计数 2–20%（30000 count/30 min）；D 范围 0.001–1000

## 水溶解度（链长的单调映射，跨 4+ 数量级）

| 配体 | 链长 C | 水溶解度 | 正十二烷溶解度 |
|---|---|---|---|
| TMDGA | 1 | unlimited solubility（无限溶解） | low |
| TEDGA | 2 | unlimited solubility（无限溶解） | low |
| TPDGA | 3 | 57.000 mM | low |
| TBDGA | 4 | 2.300 mM | low |
| TADGA | 5 | 0.270 mM | low |
| THDGA | 6 | 0.110 mM | moderate |
| TODGA | 8 | 0.042 mM | moderate |
| TDDGA | 10 | 0.042 mM | moderate |
| TDdDGA | 12 | quite limited solubility（很有限） | moderate |
| TEHDGA | 8 | quite limited solubility（很有限） | low |
| DMDPDGA | — | quite limited solubility；水与正十二烷中都不溶（π 电子） | insoluble |
| TPhDGA | — | quite limited solubility；水与正十二烷中都不溶（π 电子） | insoluble |

## 六种稀释剂：介电常数与 D(Am) 平均萃取剂依赖斜率

| 缩写 | 名称 | 介电常数 | D(Am)avg 斜率 |
|---|---|---|---|
| NB | nitrobenzene | 35.70 | 2.1 |
| DCE | 1,2-dichloroethane | 10.45 | 2.1 |
| OC | 1-octanol | 10.34 | 2.1 |
| CL | chloroform | 4.90 | 2.5 |
| TL | toluene | 2.24 | 3.5 |
| DD | n-dodecane | 2.02 | 3.4 |

**D 值的溶剂排序：NB > DCE > DD > OC > TL > CL**

## 原文关键引述

### water_solubility_scale（印刷 p.8）

> The solubilities of DGA compounds in water are: TMDGA and TEDGA, unlimited solubility; TPDGA, 57 mM; TBDGA, 2.3 mM; TADGA, 0.27 mM; THDGA, 0.11 mM; TODGA and TDDGA, 0.042 mM

*意义：★ 水溶解度跨 4+ 个数量级（无限 → 0.042 mM），与链长单调对应*

### loading_capacity_order（印刷 p.2（摘要））

> The lanthanide loading capacities of DGA extractants correlate with their alkyl chain lengths according to the following order: TDdDGA > TDDGA > TODGA > TEHDGA

*意义：★ 装载容量与链长相关；TEHDGA（支化）低于 TODGA*

### branching_effect（印刷 p.13）

> It can be seen that the D values of TEHDGA and DMDPDGA (branched or asymmetric amides) are relatively low, compared to those of DGA derivatives that have straight-chained dialkyl amide groups

*意义：★★ **支化/不对称酰胺的 D 明显低于直链** ⇒ H02 的独立证据*

### diluent_order（印刷 p.12）

> the trend in D values for each solvent is NB > DCE > DD > OC > TL > CL

*意义：★ 六种稀释剂的 D 排序（与介电常数大体相关）*

### ML_stoichiometry_self_caveat（印刷 p.12）

> This simplified analysis assumes that the extractants do not aggregate, that the number of metal ions in each complex is 1, and that acid extraction does not have an effect on slopes. Since it is not known whether these conditions are met, determination of the M:L stoichiometry of the complexes must await more detailed equilibrium analysis.

*意义：★★ **作者自我限定**：M:L 化学计量必须等更详细的平衡分析 ⇒ 「斜率 = 配位数」的前提（萃取剂不聚集）未经验证*

### polar_ML_stability（印刷 p.12）

> metal:extractant ratios of 1:1 and 1:2 are stable in polar solvents, and metal:extractant ratios of 1:2, 1:3, and 1:4 are stable in nonpolar solvents

*意义：★ 极性 vs 非极性稀释剂给出不同的 M:L 稳定性 ⇒ 配位数依赖体系*

### D_error_range（印刷 p.7）

> The error for measurement of radioactivity is in the range of 2-20 % (based on counting statistics for 30,000 count/30 min. for each experiment). Distribution ratios were generally maintained in the range of 0.001 to 1000.

*意义：★ 放射性计数误差 2–20%；D 范围 0.001–1000*

## 对本项目假说的作用

| 假说 | 作用 | 判定 |
|---|---|---|
| **H03** | 水溶解度（跨 4 数量级）+ 六稀释剂介电常数 ⇒ 亲脂性成为**可测连续变量** | 维持 PENDING；缺口精确化为「需同一套 DGA 上配对测溶解度与 SF」 |
| **H02** | 支化/不对称的 D **明显低于**直链（TEHDGA、DMDPDGA）；装载容量 TDdDGA>TDDGA>TODGA>**TEHDGA** | 维持 NOT_IDENTIFIABLE；获得**第三个独立支化对照** |
| **H04** | Figure 7 直接给 D(An) vs 链长碳数，支化配体在同图 | 维持 PENDING；缺口为「需 Supplemental Table S1 的 D 绝对值」 |
| **H08** | ★ 原文**自认**「assumes that the extractants do not aggregate… must await more detailed equilibrium analysis」 | **判定依据显著增强**（维持 SUPPORTED_WEAK）—— 三条独立证据表明「不聚集」前提不成立 |
| **H17** | 获得跨 4 个数量级的**定量水溶解度序列** | 维持 NOT_IDENTIFIABLE，但从「无数据」升级为「有序列」 |

---

*产物：`sasaki2015_water_solubility.csv`、`sasaki2015_diluents.csv`、`sasaki2015_ligands.csv`、`sasaki2015_key_quotes.csv`*
