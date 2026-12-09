# 仓库内 L_T 梯度数据搜索

**生成**：`scripts/u062/u062_lead_find_lt_gradient.py`

**目的**：G64-I 是 `BLOCKED_BY_DATA`。核实「到底有没有真实的 L_T 梯度」。

---

## 一、扫描结果

| 项 | 数量 |
|---|---|
| 扫描文件 | 1882 |
| 候选（含配体浓度关键词）| 34 |
| 真梯度候选 | 30 |
| 换配体（非梯度）| 0 |
| 单条件/其他 | 4 |

## 二、逐个验证结果

| 文件 | 配体浓度列 | 水平数 | 判定 |
|---|---|---|---|
| `datasets/raw/D01/ree_lgD_pH_data_clean.csv` | `concentration_M` | 17 | **REAL_GRADIENT** |
| `PLAN_C/normalized/experimental_conditions.csv` | `ligand_M` | 2 | **TWO_LEVELS** |
| `PLAN_C/raw/tables/cross_literature_condition_matrix.csv` | `ligand_concentration` | 0 | **SINGLE_OR_TEXT** |
| `PLAN_C/raw/tables/liu2022_table1_D_condition_aware.csv` | `ligand_concentration_M` | 0 | **SINGLE_OR_TEXT** |
| `PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv` | `ligand_M` | 1 | **SINGLE_OR_TEXT** |
| `PLAN_U/december_sprint/outputs/gregoric_absolute_d.csv` | `ligand_M` | 1 | **SINGLE_OR_TEXT** |
| `PLAN_U/december_sprint/outputs/pointwise_data_quality.csv` | `ligand_M` | 5 | **REAL_GRADIENT** |
| `PLAN_U/december_sprint/outputs/U032/limit_tests.csv` | `L_T` | 3 | **REAL_GRADIENT** |
| `PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv` | `ligand_M` | 23 | **REAL_GRADIENT** |
| `PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_LABELED.csv` | `ligand_M` | 23 | **REAL_GRADIENT** |
| `PLAN_U/december_sprint/outputs_QUARANTINE/gregoric_absolute_d_FABRICATED.csv` | `ligand_M` | 5 | **REAL_GRADIENT** |
| `outputs/c210/IMPACTED_RECORDS.csv` | `ligand_conc_mM` | 18 | **REAL_GRADIENT** |
| `outputs/c211/PAIRS_REBUILT.csv` | `ligand_conc_mM` | 16 | **REAL_GRADIENT** |
| `outputs/c217/CONDITION_EXTRAPOLATION.csv` | `ligand_conc_mM_min` | 2 | **TWO_LEVELS** |
| `outputs/c218/EXPERIMENT_MATRIX.csv` | `ligand_conc_mM` | 1 | **SINGLE_OR_TEXT** |
| `outputs/c218/EXPERIMENT_MATRIX_DGA.csv` | `ligand_conc_mM` | 1 | **SINGLE_OR_TEXT** |
| `outputs/c218/EXPERIMENT_MATRIX_POWERED.csv` | `ligand_conc_mM` | 1 | **SINGLE_OR_TEXT** |
| `outputs/c218/_deprecated/EXPERIMENT_MATRIX_v2.csv` | `ligand_conc_mM` | 1 | **SINGLE_OR_TEXT** |
| `outputs/d01_replication/D01_PAIRS.csv` | `concentration_M` | 13 | **REAL_GRADIENT** |
| `outputs/p01/LITERATURE_CLEAN.csv` | `extractant_concentration` | 0 | **SINGLE_OR_TEXT** |
| `outputs/p01/LITERATURE_DATABASE.csv` | `extractant_concentration` | 0 | **SINGLE_OR_TEXT** |
| `outputs/p01/_deprecated/DEEP_REVIEW.raw.csv` | `extractant_concentration` | 0 | **SINGLE_OR_TEXT** |
| `outputs/p01/_deprecated/LITERATURE_DATABASE.raw.csv` | `extractant_concentration` | 0 | **SINGLE_OR_TEXT** |
| `outputs/p01/_deprecated_broken/DEEP_REVIEW.csv` | `extractant_concentration` | 0 | **SINGLE_OR_TEXT** |
| `outputs/p01/_deprecated_broken/LITERATURE_DATABASE.csv` | `extractant_concentration` | 0 | **SINGLE_OR_TEXT** |
| `outputs/p04/db/Condition.csv` | `extractant_concentration` | 33 | **REAL_GRADIENT** |
| `outputs/u051_1/U051_1_TEST_RESULTS.csv` | `L_T` | 1 | **SINGLE_OR_TEXT** |
| `outputs/u051_1/U051_1_VARIANCE_REGIME.csv` | `L_T` | 8 | **REAL_GRADIENT** |
| `outputs/u057/U057_DATA_CANDIDATES.csv` | `ligand_M` | 4 | **REAL_GRADIENT** |
| `outputs/v6_team/members/tab/mowafy2014_conditions.csv` | `ligand_M` | 1 | **SINGLE_OR_TEXT** |

## 三、结论

**找到 12 个多水平 L_T 梯度。**

**⇒ G64-I 可能不再 `BLOCKED_BY_DATA`，但需核实是否单变量。**
