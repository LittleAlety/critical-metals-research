# Swami et al. 2018（IECR）：链长 × 聚集 × Nd(III)

**论文**：K.R. Swami, K.A. Venkatesan, M.P. Antony, 「Aggregation Behavior of
Alkyldiglycolamides in n-Dodecane Medium during the Extraction of Nd(III) and Nitric Acid」
*Ind. Eng. Chem. Res.* **2018**, 57(40), 13490–13497, DOI `10.1021/acs.iecr.8b02396`
（Just Accepted 全文，scihub 获取；BARC 印度，Swami 2020 的前作）

**体系**：0.2 M 对称 DGA（THDGA C6 / TODGA C8 / TDDGA C10 / TDdDGA C12）/ n-十二烷；HNO₃ 1–16 M；Nd(III) 1–7 g/L；DLS 重复 ≥5 次，标准偏差 ±5%

## 五条排序（原文结论段逐字）

| 量 | 排序 | 含义 |
|---|---|---|
| self_aggregation_tendency | **THDGA < TODGA < TDDGA < TDdDGA** | 0.2 M DGA/n-DD 自聚集（未载金属/酸） |
| acid_or_Nd_loaded_aggregate_size | **TDdDGA < TDDGA < TODGA < THDGA** | 载有 HNO3/Nd(III) 后的聚集尺寸（**与自聚集方向相反**） |
| dispersion_of_loaded_aggregates | **THDGA < TODGA < TDDGA < TDdDGA** | 载金属后的分散性（与聚集尺寸同向） |
| Nd_loading_in_organic | **TDdDGA < TDDGA < TODGA < THDGA** | **Nd(III) 装载量（短链装载更多）** |
| third_phase_tendency | **TDdDGA < TDDGA < TODGA < THDGA** | 三相倾向（短链更易三相） |

## ★ 核心发现：方向相反的耦合

| 配体链长 | 自聚集 | 载 Nd/酸后聚集尺寸 | Nd 装载 | 三相倾向 |
|---|---|---|---|---|
| C6 THDGA | **最强** | **最大** | **最多** | **最强** |
| C8 TODGA | ↓ | ↓ | ↓ | ↓ |
| C10 TDDGA | ↓ | ↓ | ↓ | ↓ |
| C12 TDdDGA | **最弱** | **最小** | **最少** | **最弱** |

**★ 关键：自聚集与载金属后的聚集排序完全相反。**
短链 DGA 自聚集更强，但一旦载有 Nd(III)/酸，聚集反而**更大**、分散更好、装载更多、也更易三相。

**⇒ 聚集行为不是配体链长的单调函数** ⇒ **H12「聚集非单调」在镧系体系中的直接证据**。

## 三相观察（镧系 Nd(III)，本项目此前缺失的类型）

| 稀释剂 | 配体 | 条件 | 观察 |
|---|---|---|---|
| n-dodecane | THDGA | 1 M HNO3 + 2 g/L Nd(III) | 三相形成 |
| n-dodecane | TODGA | 1 M HNO3 + 7 g/L Nd(III) | 三相形成 |
| n-dodecane | TDDGA | 1 M HNO3 + 7 g/L Nd(III) | **未观察到三相** |
| n-dodecane | TDdDGA | 1 M HNO3 + 7 g/L Nd(III) | **未观察到三相** |
| n-dodecane | THDGA | 2 M HNO3（纯酸） | 三相形成 |
| n-dodecane | TODGA | 5 M HNO3（纯酸） | 三相形成 |
| n-dodecane | TDDGA | 浓硝酸（~16 M） | **未观察到三相** |
| n-dodecane | TDdDGA | 浓硝酸（~16 M） | **未观察到三相** |
| n-dodecane | TDDGA | 7 g/L Nd(III) + 8 M HNO3 | 三相形成 |
| n-dodecane | TDdDGA | 7 g/L Nd(III) + 10 M HNO3 | **未观察到三相** |

## 关键数值

| 量 | 值 | 说明 |
|---|---|---|
| self_aggregate_avg_size_nDD | 2.0 nm | 0.2 M alkyl DGA 自聚集于 n-DD 的平均聚集体尺寸 |
| third_phase_avg_size_at_4M | 25.0 nm | TODGA/n-DD + 4 M HNO3 的平均聚集体尺寸 |
| third_phase_avg_size_at_5M | 45.0 nm | TODGA/n-DD + 5 M HNO3 三相的平均聚集体尺寸 |
| DLS_repeat_count | 5 次 | 散射数据至少记录 5 次 |
| DLS_std_dev | 5.0 % | DLS 数据的标准偏差 |
| PDI_self_aggregation_max | 0.1  | 自聚集样品的 PDI < 0.1 |
| PDI_after_extraction_range | 0.2-0.5  | 载酸/载金属样品的 PDI 范围 |

---

*产物：`swami2018_qualitative_orders.csv`、`swami2018_third_phase_observations.csv`、`swami2018_numbers.csv`*
