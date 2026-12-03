# Swami et al. 2018 (NJC)：HDEHP「反应性」相改性剂与三相抑制

**论文**：K. Rama Swami, R. Kumaresan, K.A. Venkatesan, M.P. Antony,
「Minimizing the aggregation of diglycolamide reverse micelles in n-dodecane phase
by bis-(2-ethylhexyl)phosphoric acid 'reactive' phase modifier」,
*New J. Chem.* **2018**, 42, 8891–8899, DOI `10.1039/C8NJ01074A`
（RSC Accepted Manuscript，scihub 获取；**BARC 印度，与 Kajan 2021 同实验室群**）

**体系**：0.2 M TEHDGA + HDEHP / n-十二烷，298 K，硝酸萃取

## Table 1：LOC 与 CAC（L2，印刷表格逐格读取）

| 有机相 | HDEHP (M) | 初始 [HNO₃] | LOC (M) | CAC (M) |
|---|---|---|---|---|
| 0.2 M TEHDGA | 0.00 | 4 M | 0.23 | 3.58 |
| 0.2 M TEHDGA + 0.05 M HDEHP | 0.05 | 5 M | 0.29 | 4.49 |
| 0.2 M TEHDGA + 0.1 M HDEHP | 0.10 | 6 M | 0.33 | 5.80 |
| 0.2 M TEHDGA + 0.15 M HDEHP | 0.15 | 7 M | 0.39 | 6.23 |
| 0.2 M TEHDGA + 0.25 M HDEHP | 0.25 | 9 M | 0.52 | 8.14 |

**⇒ 相改性剂浓度 ↑ ⇒ LOC/CAC 单调 ↑ ⇒ 三相被抑制。**

## 原文关键引述

### cac_shift（印刷 p.11）

> addition of 0.1 M HDEHP to 0.2 M TEHDGA/n-DD shifts CAC of nitric acid from 3.58 M (in the absence of HDEHP) to 5.8 M

*意义：★ 相改性剂使三相临界水相浓度提高 3.58 → 5.8 M*

### synergism（摘要）

> employment of about 0.25 M HDEHP in 0.2 M TEHDGA/n-DD not only prevented third phase formation during the extraction of trivalent metal ions from nuclear wastes but also **facilitated the extraction of trivalents into the binary solution, due to synergism**

*意义：★★ **相改性剂同时抑制三相并提高萃取（协同效应）** ⇒ 与本项目 PM24 的「相改性剂使选择性变 8×」方向一致*

### limiting_aggregate_size（摘要）

> The limiting aggregate size for the formation of third phase in 0.2 M TEHDGA/n-DD was determined to be **~30 nm at 1 M nitric acid**

*意义：★ 三相形成的聚集体尺寸阈值（~30 nm @ 1 M HNO₃）*

### self_aggregate_size（印刷 p.12）

> the average aggregate size of TEHDGA in n-DD is ~2 nm … Campbell et al. … reported the self-aggregate size of 1.26 nm for 0.1 M TEHDGA/n-heptane, which is comparable with the self-aggregate size of 2 nm obtained in the present study

*意义：★ 自聚集 ~2 nm（与独立 VPO 测量 1.26 nm 可比）⇒ 提供**独立方法交叉验证***

### protonation_mechanism（印刷 p.12）

> the average aggregate size increases with increase in the concentration of nitric acid. In addition, the full width at half maximum of the aggregate distribution also increases … This is due to the **protonation of TEHDGA molecules by nitric acid**. Protonation of TEHDGA increases the polarity

*意义：★★ **质子化机制**：酸↑ ⇒ 配体质子化 ⇒ 极性↑ ⇒ 聚集尺寸↑ ⇒ 最终三相*

### metal_solvate_polarity（印刷 p.2）

> the metal solvates are more polar as compared to the solvent phase before extraction. In view of this, the inter-particle interaction among metal solvate increases leading to the formation of bigger and swollen aggregates of different sizes

*意义：★ 金属溶剂合物极性↑ ⇒ 聚集体更大更松散 ⇒ 溶胀*

## ★ 与本项目 PM24 发现的对照

| | 本项目 PM24（ACS Omega 2024） | 本文（NJC 2018） |
|---|---|---|
| 相改性剂 | 氯辛烷/辛腈 0–30% | HDEHP 0–0.25 M |
| 主要效应 | **Lu/La 选择性 120 → 15–21（8×）**；内球配位不变 | **CAC 3.58 → 8.14 M（2.28×）**；三相被抑制；萃取协同提高 |
| 含义 | 相改性剂改变选择性而不改内球 | 相改性剂改变聚集/三相 |

**⇒ 两条独立证据共同指向：相改性剂同时作用于「聚集/界面」与「选择性」，而内球配位可以不变。**

**⇒ 为本项目「物种（内球配位）非充分原因」提供又一外部支撑：**
**聚集/界面维度与内球维度可以分离。**

## 机制链条（原文明述）

酸↑ ⇒ **配体质子化**（极性↑）⇒ 聚集尺寸↑ ⇒ 聚集体溶胀 ⇒ 最终三相；
金属溶剂合物极性高于溶剂相 ⇒ 粒子间作用↑ ⇒ 更大更松散的聚集体。

**⇒ 三相是「质子化驱动的聚集溶胀」的结果，而非单纯的浓度过饱和。**

## 局限

- 测的是**硝酸萃取**的三相阈值，不是镧系萃取
- 只有 **Nd(III)** 一个镧系
- 有机相为 n-十二烷 + HDEHP（本项目主实验为 1-辛醇-煤油、无相改性剂）

---

*产物：`swami2018_pm_table1_loc_cac.csv`、`swami2018_pm_key_quotes.csv`*
