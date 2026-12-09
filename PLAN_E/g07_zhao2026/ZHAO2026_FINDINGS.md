# Zhao et al. 2026 (NET)：DMDODGA 与 La/Eu/Yb 的结构、预组织能与配位机制

**论文**：C. Zhao, J. Song, C. Li, Y. Gao, T. Liu, Y. Zhou, H. Hou, M. Zhang,
C. Jiao, Q. Wu, W. Zheng, 「Study on the structure and coordination properties of
Ln(III) complexes of asymmetric diglycolamide DMDODGA」, *Nuclear Engineering and
Technology* **2026**, 58(2), 103927, DOI `10.1016/j.net.2025.103927`
（**开放获取 CC BY-NC-ND**，从 Koreascience 直接下载；PII S1738573325004954）

**★ 研究的正是本项目的 LI 配体 DMDODGA**

**方法**：¹H NMR 滴定 + 发光光谱 + ESI-MS + DFT（IGMH / EDA / ETS-NOCV）；
Gaussian 16，结构优化 B3LYP/6-311G(d)/RECP（气相，RECP 拟外势），
能量与电荷 PBE0/6-311G(d)/RECP

## Table 1：平均 Ln(III)-O 键长与 Mayer 键级（L2，DFT）

| 元素 | O_ether 平均 Å | O_carbonyl 平均 Å | MBO 平均 |
|---|---|---|---|
| La | 2.724 | 2.507 | 0.208 |
| Eu | 2.548 | 2.396 | 0.215 |
| Yb | 2.464 | 2.316 | 0.221 |

**键长随原子序数单调收缩；MBO 单调上升但仅 0.100–0.321（弱共价）；配位主要经 O_carbonyl。**

## Table 2：预组织能（L2，DFT PBE0）

| 元素 | 自由配体 E (a.u.) | n | 预组织配体 E (a.u.) | 预组织能 kJ/mol |
|---|---|---|---|---|
| La | -1200.448 | 3 | -3601.199 | **381.784** |
| Eu | -1200.448 | 3 | -3601.200 | **378.659** |
| Yb | -1200.448 | 3 | -3601.206 | **364.189** |

**★ 预组织能随原子序数单调下降** ⇒ 重稀土所需构象调整更小。

## ESI-MS 峰位（L1，图内标注）

| 元素 | 自由配体 | 复合物 | Na 背景 |
|---|---|---|---|
| La | 385 ([DMDODGA-H]+) | **668 ([La-L3-NO3]2+)** | 791 ([Na-L3]+) |
| Eu | 385 ([L-H]+) | **672 ([Eu-L3-NO3]2+)** | 791 ([Na-L3]+) |
| Yb | 385 ([L-H]+) | **685 ([Yb-L3-NO3]2+)** | 791 ([Na-L3]+) |

**⇒ DMDODGA 与 La/Eu/Yb 均形成 1:3 复合物。**

## 原文关键引述

### mainly_1to3（摘要）

> The results show that lanthanides with DMDODGA mainly form 1:3 complexes

*意义：★ DMDODGA 主要形成 1:3 复合物*

### esi_ms_1to3（印刷 p.3）

> The peak at m/z = 385 corresponds to [DMDODGA-H]+, while m/z = 668, 672, and 685 correspond to [La-L3-NO3]2+, [Eu-L3-NO3]2+, and [Yb-L3-NO3]2+, respectively. … Thus, it can be concluded that the three metal ions primarily form 3:1 complexes with DMDODGA

*意义：★ ESI-MS 直接测得 **1:3**（La 668、Eu 672、Yb 685）*

### La_2to1_in_extraction（印刷 p.3）

> However, in the previous extraction experiments, it was found through the slope method that DMDODGA forms a **2:1 complex with La**. This may be due to the formation of complexes with various structures in the extraction system. However, during the preparation of the complex for ESI-MS testing, the complex transformed into a more stable **3:1 complex over time**.

*意义：★★ **关键且诚实的表述**：萃取体系中 La 是 2:1，而 ESI-MS 样品制备过程中转化为更稳定的 3:1 ⇒ **同一配体在萃取体系与溶液体系中化学计量不同***

### orbital_mechanism（摘要）

> For light lanthanides, the interaction mainly occurs between the 5d orbitals of the lanthanide and the 2p orbitals of O in DMDODGA, while for heavy lanthanides, it mainly involves the 4f orbitals of the lanthanide and the 2p orbitals of O.

*意义：★★ **轻稀土走 5d、重稀土走 4f** ⇒ H06「镧系收缩 vs 应变」的机制层答案*

### covalency_increases（摘要）

> The coordination covalency between DMDODGA and heavy lanthanides is stronger, so the complexes of DMDODGA with heavy lanthanides is more stable.

*意义：★ 重稀土的配位共价性更强 ⇒ 配合物更稳定*

### preorg_energy_meaning（印刷 p.4）

> The pre-organization energy of a ligand refers to the energy required for the ligand molecule to adjust its own structure in order to better coordinate with a metal ion before the coordination occurs. Therefore, studying the pre-organization energy of ligands can effectively reflect the differences in coordination performance. … as the atomic number of the lanthanide elements increases, the **pre-organization energy required for complex formation decreases**

*意义：★★ **H05「构象预组织」的定量答案**：预组织能随原子序数**单调下降**（381.784 → 378.659 → 364.189 kJ/mol）⇒ 重稀土所需预组织形变更小*

### lanthanide_contraction（印刷 p.4）

> This is due to the lanthanide contraction effect: as the atomic number increases, the ionic radius decreases, the electron cloud contracts, and the charge density increases, meaning that significant conformational adjustments of the ligand are not necessary during coordination.

*意义：★ 镧系收缩 ⇒ 电荷密度升高 ⇒ 配体无需大幅构象调整*

### weak_covalent（印刷 p.4）

> the MBOs values ranging from 0.100 to 0.321 indicate a **weak covalent interaction** between DMDODGA and Ln(III)

*意义：★ 键级 0.100–0.321 ⇒ 弱共价（与本项目 PC05 的「Ln–O 以离子性为主」一致）*

### bond_length_MBO_trend（印刷 p.4）

> the bond lengths of the heavy lanthanide complexes are shorter and the values of MBOs are larger, indicating the complexes formed by heavy lanthanides and DMDODGA are more stable. The bond lengths of O_ether are longer than those of O_carbonyl, and the values of MBOs are smaller, suggesting that coordination in the ligand is mainly through O_carbonyl

*意义：★ 配位主要通过 **O_carbonyl**（键更短、键级更大）⇒ 与本项目 PC05「醚氧配位弱于酰胺氧」一致*

## 局限

- 只有 **La/Eu/Yb 三个元素**（一轻一中一重）
- **结构数据为 DFT 计算值**，不是晶体学实测
- ESI-MS 与 NMR 在**甲醇/乙腈溶液**中，不是萃取体系
- 键长与预组织能**不能直接等同于萃取选择性**

---

*产物：`zhao2026_table1_bondlength_mbo.csv`、`zhao2026_table2_preorg_energy.csv`、`zhao2026_esims_peaks.csv`、`zhao2026_key_quotes.csv`*
