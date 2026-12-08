# SCAN_INVENTORY 重做（Lead 补位）

**生成**：`scripts/u062/u062_lead_fix_scan_inventory.py`

**原因**：Agent D 的版本只有 7 行（U057 旧清单），未扫描 D01，经 3 轮催办未修正。按 ACCEPTANCE.md 转 Lead 补位。

---

## 一、扫描结果

| 项 | 数量 |
|---|---|
| 扫描 CSV 文件 | 484 |
| 有梯度/结构的数据集 | 156 |

## 二、按扰动类型

| 类型 | 数量 |
|---|---|
| descriptive | 6 |
| type_1_metal_feed | 9 |
| type_3_ligand_gradient | 12 |
| type_4_acid_gradient | 29 |
| type_5_composition | 100 |

## 三、关键结论

### Type 1（金属进料扰动）

**找到 9 个候选，需人工核对。**

### 配体浓度梯度（Type 3）

**找到 12 个。U062 的「训练集中也不存在」是错的。**

| 文件 | 行数 | 浓度水平数 | 列 |
|---|---|---|---|
| `PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv` | 73 | **23** | `ligand_M` |
| `PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_LABELED.csv` | 73 | **23** | `ligand_M` |
| `outputs/d01_replication/D01_PAIRS.csv` | 399 | **9** | `concentration_M` |
| `outputs/c210/IMPACTED_RECORDS.csv` | 399 | **8** | `ligand_conc_mM` |
| `datasets/raw/D01/ree_lgD_pH_data_clean.csv` | 399 | **5** | `concentration_M` |
| `PLAN_U/december_sprint/outputs/pointwise_data_quality.csv` | 20 | **5** | `ligand_M` |
| `PLAN_U/december_sprint/outputs_QUARANTINE/gregoric_absolute_d_FABRICATED.csv` | 75 | **5** | `ligand_M` |
| `outputs/p04/db/Condition.csv` | 399 | **5** | `extractant_concentration` |
| `outputs/u057/U057_DATA_CANDIDATES.csv` | 8 | **5** | `ligand_M` |
| `PLAN_U/december_sprint/outputs/U032/limit_tests.csv` | 5 | **4** | `L_T` |
| `outputs/p01/_deprecated_broken/DEEP_REVIEW.csv` | 37 | **3** | `extractant_concentration` |
| `outputs/p01/_deprecated_broken/LITERATURE_DATABASE.csv` | 39 | **3** | `extractant_concentration` |

## 四、对 U062 结论 ⑤ 的修正

| 原 | 改 |
|---|---|
| 「配体浓度梯度在训练集中也不存在」| **错误**。仓库内有 12 个含配体浓度梯度的数据集 |
| 「无 Type 1」| **正确**，维持 |
