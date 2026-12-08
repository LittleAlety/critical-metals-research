# Type 3（配体浓度梯度）计数修正

**生成**：`scripts/u062/u062_lead_recount_type3.py`

**背景**：Lead 先前报「12 个数据集有配体浓度梯度」，**该数字高估**。

---

## 逐项血缘

| # | 路径 | 血缘 | 说明 |
|---|---|---|---|
| 1 | `PLAN_U/december_sprint/outputs/U032/limit_tests.csv` | **PROJECT_METADATA** | project sprint intermediate files |
| 2 | `PLAN_U/december_sprint/outputs/pointwise_data_quality.csv` | **PROJECT_METADATA** | project sprint intermediate files |
| 3 | `PLAN_U/december_sprint/outputs_QUARANTINE/gregoric_absolute_d_FABRICATED.csv` | **PROJECT_METADATA** | project sprint intermediate files |
| 4 | `PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv` | **PROJECT_METADATA** | project sprint intermediate files |
| 5 | `PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_LABELED.csv` | **PROJECT_METADATA** | project sprint intermediate files |
| 6 | `datasets/raw/D01/ree_lgD_pH_data_clean.csv` | **PRIMARY_MEASUREMENT** | original D01 experimental compilation |
| 7 | `outputs/c210/IMPACTED_RECORDS.csv` | **DERIVED_FROM_D01** | impacted records derived from D01 |
| 8 | `outputs/d01_replication/D01_PAIRS.csv` | **DERIVED_FROM_D01** | pair table built from D01 |
| 9 | `outputs/p01/_deprecated_broken/DEEP_REVIEW.csv` | **DEPRECATED** | explicitly deprecated directory |
| 10 | `outputs/p01/_deprecated_broken/LITERATURE_DATABASE.csv` | **DEPRECATED** | explicitly deprecated directory |
| 11 | `outputs/p04/db/Condition.csv` | **DERIVED_FROM_D01** | condition database exported from D01 |
| 12 | `outputs/u057/U057_DATA_CANDIDATES.csv` | **PROJECT_METADATA** | U057's own candidate list |

## 去假阳性后

| 类型 | 数量 |
|---|---|
| PROJECT_METADATA | 6 |
| DERIVED_FROM_D01 | 3 |
| DEPRECATED | 2 |
| PRIMARY_MEASUREMENT | 1 |

**⇒ 真正的独立实验测量数据集：1 个（即 D01）。**

## 修正后的正确表述

**Agent 的结论「Type 3 = `BLOCKED_BY_DATA`」在实质上是正确的，但理由不同：**

| 错误理由（Agent 的）| 正确理由 |
|---|---|
| 「没有配体浓度列」| **D01 有 18 个浓度水平** |
| — | **但各浓度的 pH 区间不重叠，且多数组只有 1 个金属** |
| — | **⇒ 不足以构成可用的二维梯度** |

**★ 这是「同一结论、不同理由」的情形。**
**结论对不代表理由对 —— 而理由错会在下一次被错误地使用。**
