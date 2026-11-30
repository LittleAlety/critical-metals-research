# C212 — 两套数据包整合报告（DATASET_INTEGRATION_REPORT）

- 阶段：v2.1 第一波 / C212（P0）
- 日期：2026-11-30
- 输入：`critical_metals_data_pilot.zip`（包 A）+ `CRST_data_v1.zip`（包 B），**原始归档只读未改**
- 交付：[`FILE_HASHES.csv`](FILE_HASHES.csv)（69 条）· [`DUPLICATE_MAP.csv`](DUPLICATE_MAP.csv) · [`CANONICAL_MEASUREMENTS.csv`](CANONICAL_MEASUREMENTS.csv)（492）· [`CANONICAL_PAIRS.csv`](CANONICAL_PAIRS.csv)（414）· [`DATA_LINEAGE.json`](DATA_LINEAGE.json)
- 脚本：`scripts/c212_integrate.py`

---

## 0. 结论摘要

| 项 | 结论 |
|---|---|
| 两包关系 | **B 是 A 的扩展层，不是第二个独立外部验证集** |
| 文件级重复 | **3 组**（其中 2 组是数据文件，1 组是 README） |
| 记录级重复 | 146/146 条 `record_id` **完全同名同值，0 冲突** |
| 492 拆解 | **逐条验证成立**：146 + 346 = 492，无缺失、无多余、无 ID 交叉 |
| direct vs derived SF | **141 vs 71，不可相加** |
| `single_mixed_matches` | **0 条**（如实报告） |
| `window_observations` | **0 条**（如实报告） |
| canonical 记录 | 测量 492 条、配对 414 条 |

---

## 1. 文件级重复（SHA-256 实证）

对 69 个文件（2 个 ZIP + ZIP 内条目 + 解压副本）计算 SHA-256，发现 **3 组完全相同的文件**：

| SHA-256 | 文件 | 份数 |
|---|---|---:|
| `54881b24d66a3ce63154817087e5f40c2217b7fca762566bd7dc9c03d2e27b1c` | `experimental_logD.csv` = `prior_experimental_logD.csv` | 2 |
| `b4c53659989c8db6e5931f2a1b8775ef03d2c2b0abccb21cecfe25327bba5183` | `selectivity_pairs.csv` = `prior_selectivity_pairs.csv` | 2 |
| （见 `FILE_HASHES.csv`） | `README.md` = `PRIOR_PILOT_README.md` | 2 |

**两个数据文件的哈希与 v2.1 交接包 §3 声称的完全一致 —— 独立复核确认。**

第三组（README）是本次新发现，说明 CRST 包把 pilot 的说明文档也原样搬过来了，进一步佐证"扩展层"关系。

> **处理**：pilot 版本为 canonical；CRST 的 `prior_*` 只作版本追溯，**不重复计数**。两份原始 ZIP 均原样保留。

---

## 2. 记录级重复（146 条逐条比对）

不只比哈希，还逐条比 `record_id` + `D` + `logD` + `metal`：

| 项 | 值 |
|---|---:|
| pilot `record_id` 数 | 146 |
| CRST prior `record_id` 数 | 146 |
| **同 ID 且 D/logD/metal 全同** | **146 / 146** |
| **同 ID 但值冲突** | **0** |

**结论：完全重复，无版本分歧。**

---

## 3. 492 = 146 + 346 的逐条验证

不满足于"数量对上了"，而是用 `measurement_id` 集合运算：

| 检查 | 结果 |
|---|---|
| `pool` 记录数 | 492 |
| `prior` ID 在 pool 中的 | **146 / 146** |
| `new` ID 在 pool 中的 | **346 / 346** |
| `prior ∩ new` | **0**（无 ID 冲突） |
| `prior ∪ new` 应有 | 492 |
| **pool 中缺失的** | **0** |
| **pool 中多余的** | **0** |
| **算术成立** | ✅ **True** |

> **这比"数量对上了"强得多**：它证明了 pool 恰好是 prior ∪ new 的无损并集。
> 但**这不代表 492 是 492 个独立实验** —— 其中 346 条来自**同一篇论文**（Afonin 2024 Tables 1–4）。

---

## 4. 类别分层（17 类，不可混算）

| 类别 | n | 来源文件 | 独立单位 | 红线 |
|---|---:|---|---|---|
| `D_EXPT_LEGACY` | 146 | `experimental_logD.csv` | `record_id` | 人工转录种子，4 个出版物块**不是已证明独立实验室** |
| `D_EXPT_NEW_LOADING` | 346 | `D_new_loading.csv` | `condition_id`(35) | **同一论文来源内系列** |
| `D_POOL_REVIEW` | 492 | `D_combined_review_pool.csv` | = 146+346 | **不是 492 个独立实验** |
| `PAIR_DIRECT_SF` | **141** | `selectivity_pairs.csv`(65) + `pairs_TOMANO_TBP.csv`(76) | 每条一次直接报告 | **与 derived 不可相加** |
| `PAIR_DERIVED_SF` | **71** | `selectivity_pairs.csv` (kind=`derived_from_reported_D`) | 两端 D 已计入 D_EXPT | **与 direct 不可相加** |
| `PAIR_NEW_LOADING` | 202 | `pairs_new_loading.csv` | 从同表行 D 派生 | **与 D_EXPT_NEW_LOADING 不独立** |
| `QUARANTINED_PAIRS` | 42 | `pairs_PC88A_quarantine.csv` | — | PC88A 表格/正文冲突 |
| `QUARANTINED_EXTRACTION` | 8 | `extraction_PC88A_quarantine.csv` | — | 从正文 E 换算 D |
| `CAPACITY` | 9 | `loading_capacity.csv` | 每配方 | **不是 D 标签** |
| `AGGREGATE_D` | 33 | `aggregate_D.csv` | 每条件 | **不拆成单元素** |
| `MISSING_CELLS` | 75 | `missing_cells.csv` | 每缺失格 | **不当成零** |
| `RESPONSE_INTERVAL` | 171 | `response_intervals.csv` | 相邻观测 | 可能跨过缺失点，探索性 |
| `REVERSAL_CANDIDATE` | 14 | `reversal_candidates.csv` | 每对 | 多数至少一端接近零，**不是显著反转** |
| `SINGLE_MIXED_MATCH` | **0** | `single_mixed_matches.csv` | — | **0 条合格匹配** |
| `WINDOW_OBSERVATION` | **0** | `window_observations.csv` | — | **0 条合格窗口标签** |
| `TARGET_SOURCE` | 30 | `target_sources.csv` | — | **30 个待获取目标，不是 30 个已下载数据集** |
| `MODEL_PREDICTION` | 3504 | `oof_predictions.csv` | — | **模型产物，不并入实验标签** |

### 4.1 direct vs derived SF 的精确拆分

`selectivity_pairs.csv` 的 `kind` 列：

| kind | n |
|---|---:|
| `reported_SF` | **65** |
| `derived_from_reported_D` | **71** |
| 合计 | 136 |

加上 `pairs_TOMANO_TBP.csv` 的 **76** 条（该文件无 `kind` 列，全部为 TOMANO3/TBP 论文 Table 2 **直接报告 SF**）：

- **direct SF 合计 = 65 + 76 = 141**
- **derived SF = 71**
- **141 + 71 = 212 ≠ 独立观测数**

> **derived SF 不是独立观测**：它的两端 D 已经在 `D_EXPT_LEGACY` 里计数。
> 把 141 和 71 相加会**双重计数**。v2.1 红线明确禁止。

### 4.2 `pairs_new_loading.csv` 的 202 条同样是派生的

该文件有 `pair_kind` 列而非 `kind` 列，且 202 条全部是从**同一张表**的行内 D 派生。
它们与 `D_EXPT_NEW_LOADING` 的 346 条**不独立**。

---

## 5. canonical 数据层

### 5.1 `CANONICAL_MEASUREMENTS.csv`（492 条）

| 字段 | 说明 |
|---|---|
| `canonical_id` | `CANON_D_<原ID>` |
| `origin_package` | `PILOT` / `CRST` |
| `category` | `D_EXPT_LEGACY` / `D_EXPT_NEW_LOADING` |
| `is_independent` | `YES` / `YES_BUT_SAME_PUBLICATION` |
| `duplicate_of` | 空（pilot 为 canonical 主体） |

### 5.2 `CANONICAL_PAIRS.csv`（414 条）

| category | n | `is_independent_of_D` |
|---|---:|---|
| `PAIR_DIRECT_SF` | 141 | `YES` |
| `PAIR_DERIVED_SF` | 71 | `NO_DERIVED_FROM_D` |
| `PAIR_NEW_LOADING` | 202 | `NO_DERIVED_FROM_D` |

---

## 6. 与 D16（C211）的关系

**两套数据包（pilot + CRST）与 D16 是三个完全不同的来源，任何两个都不可合并：**

| 来源 | 记录 | 金属对 | 是否可与其他合并 |
|---|---:|---:|---|
| **D16**（JACS Au SI） | 1202 logD → 6170 对 | 91 | ❌ 与 pilot/CRST 无共享 measurement ID |
| **pilot** | 146 D + 136 pairs | — | ❌ 与 D16 不可合并 |
| **CRST** | 346 新 D + 202/76 pairs | — | ❌ 含 pilot 的 146（哈希相同），且与 D16 不可合并 |

**三者的 canonical ID 前缀分别是 `D16_` / `CANON_D_` / `CANON_P_`，无重叠。**

> **禁止操作**：把 6170（D16）+ 136（pilot）+ 202（CRST）相加得到"6508 个配对"。
> 这是三个不同数据形态（单金属 logD 派生 / 直接 SF / 同表派生）的混合，没有共同口径。

---

## 7. 验收清单

| 验收项 | 状态 | 证据 |
|---|---|---|
| 对两包重叠用 SHA256 + 记录级键确认 | ✅ | §1 三组文件哈希 + §2 146/146 逐条 |
| 146 D 和 136 pairs 的重复只保留一个 canonical | ✅ | `CANONICAL_MEASUREMENTS.csv` 中 pilot 为唯一 canonical |
| 两份归档仍原样保留 | ✅ | 原始 ZIP 未改动（`FILE_HASHES.csv` 记录归档哈希） |
| 492 拆成 146 + 346，不把同源点当独立来源 | ✅ | §3 集合运算逐条成立；§4 标 `is_independent=YES_BUT_SAME_PUBLICATION` |
| direct SF / derived SF / D / capacity / aggregate / missing / quarantined / response interval 分开 | ✅ | §4 十七类分层 |
| 0 条 strict single-mixed 匹配和 0 条窗口标签如实报告 | ✅ | §4 表格中标 **0**，未省略 |

---

## 8. 未解决项

| ID | 项 | 状态 |
|---|---|---|
| B-21 | 346 条新 D 全部来自同一篇论文（Afonin 2024），独立来源数 = 1 | **结构性**，不可在包内解决 |
| B-22 | pilot 的 4 个"出版物块"不是已证明独立的实验室 | **UNRESOLVED**，需 C213 核原文 |
| B-23 | `single_mixed_matches` 与 `window_observations` 均为 0 | **结构性缺口**，需 C213 定向获取 |
| B-24 | 两包均未做独立数据库审计 | **UNRESOLVED**，转录正确性未验证 |

---

## 9. 可复现

```bash
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
export PYTHONIOENCODING=utf-8
"$PY" scripts/c212_integrate.py
```
