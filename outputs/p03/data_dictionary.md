# P03 数据字典

> 与 `database_schema.json` 配套。机器读 JSON，人读本文件。

## 口径卡

```
1. 量      ：七表的字段定义与约束
2. 比较方向：不涉及
3. 符号约定：ΔlogD = logD(轻) − logD(重)
4. 统计    ：无
5. 来源    ：本阶段设计
6. 独立 n  ：1 字段 = 1 条
7. 阈值    ：见各表 constraint
```

## 1 七张表

### Source

- 主键：`source_id`

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `source_id` | TEXT | 否 | 主键，如 D01 / D16 / DOI |
| `doi` | TEXT | 是 |  |
| `title` | TEXT | 否 |  |
| `journal` | TEXT | 是 |  |
| `year` | INTEGER | 是 |  |
| `source_url` | TEXT | 是 |  |
| `license` | TEXT | 是 | 如 CC BY 4.0 / 未声明 |
| `access_status` | ENUM | 否 |  |

### Experiment

- 主键：`experiment_id`
- 外键：`source_id`→`Source.source_id`

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `experiment_id` | TEXT | 否 |  |
| `source_id` | TEXT | 否 |  |
| `experiment_type` | ENUM | 否 |  |
| `temperature_K` | REAL | 是 |  |
| `aqueous_phase` | TEXT | 是 |  |
| `organic_phase` | TEXT | 是 |  |
| `diluent` | TEXT | 是 | 商业混合物须标 PRODUCT_LEVEL |
| `modifier` | TEXT | 是 |  |
| `phase_ratio_O_A` | TEXT | 是 | 保留原文写法，如 1:1 / 10:0 |
| `contact_time` | TEXT | 是 | 保留原文单位 |
| `equilibrium_method` | TEXT | 是 |  |
| `analytical_method` | TEXT | 是 |  |

### Ligand

- 主键：`ligand_id`

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `ligand_id` | TEXT | 否 |  |
| `name` | TEXT | 否 |  |
| `cas` | TEXT | 是 |  |
| `canonical_smiles` | TEXT | 是 |  |
| `isomeric_smiles` | TEXT | 是 |  |
| `inchi_key` | TEXT | 是 |  |
| `molecular_weight` | REAL | 是 |  |
| `purity` | TEXT | 是 |  |
| `supplier` | TEXT | 是 |  |
| `composition_status` | ENUM | 否 |  |

**约束**：composition_status in (PROPRIETARY_BLEND, UNKNOWN) => canonical_smiles / isomeric_smiles MUST be NULL

### Metal

- 主键：`metal_id`

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `metal_id` | TEXT | 否 |  |
| `element` | TEXT | 否 |  |
| `oxidation_state` | INTEGER | 是 |  |
| `ionic_charge` | INTEGER | 是 |  |
| `ionic_radius_A` | REAL | 是 |  |
| `coordination_number` | INTEGER | 是 |  |
| `radius_source` | TEXT | 是 | 必须可追溯，如 Shannon 1976 CN=VIII |
| `counterion` | TEXT | 是 |  |

### Condition

- 主键：`condition_id`
- 外键：`experiment_id`→`Experiment.experiment_id`

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `condition_id` | TEXT | 否 |  |
| `experiment_id` | TEXT | 否 |  |
| `pH_initial` | REAL | 是 |  |
| `pH_equilibrium` | REAL | 是 |  |
| `acid_concentration` | REAL | 是 |  |
| `acid_type` | TEXT | 是 |  |
| `extractant_concentration` | REAL | 是 |  |
| `extractant_conc_unit` | TEXT | 是 |  |
| `metal_initial_concentration` | REAL | 是 |  |
| `metal_conc_unit` | TEXT | 是 |  |
| `ionic_strength` | REAL | 是 |  |
| `phase_ratio_O_A` | TEXT | 是 |  |
| `temperature_K` | REAL | 是 |  |
| `missing_reason` | TEXT | 是 | 缺失字段的原因，如'源不提供温度列' |

### Measurement

- 主键：`measurement_id`
- 外键：`condition_id`→`Condition.condition_id`, `metal_id`→`Metal.metal_id`

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `measurement_id` | TEXT | 否 |  |
| `condition_id` | TEXT | 否 |  |
| `metal_id` | TEXT | 否 |  |
| `distribution_ratio` | REAL | 是 |  |
| `log_distribution_ratio` | REAL | 是 |  |
| `extraction_efficiency` | REAL | 是 |  |
| `separation_factor` | REAL | 是 |  |
| `separation_factor_with` | TEXT | 是 | 与哪个 metal_id 配对；SF 非空时必须填 |
| `uncertainty` | REAL | 是 |  |
| `uncertainty_type` | ENUM | 否 |  |
| `replicate_count` | INTEGER | 是 |  |
| `censoring` | ENUM | 否 |  |
| `detection_limit` | REAL | 是 |  |
| `quality_grade` | ENUM | 否 |  |
| `source_grade` | ENUM | 否 |  |

**约束**：separation_factor NOT NULL => separation_factor_with NOT NULL AND the two measurements MUST share the same condition_id

### Evidence

- 主键：`evidence_id`
- 外键：`measurement_id`→`Measurement.measurement_id`, `source_id`→`Source.source_id`

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `evidence_id` | TEXT | 否 |  |
| `measurement_id` | TEXT | 否 |  |
| `source_id` | TEXT | 否 |  |
| `page` | TEXT | 是 |  |
| `table_number` | TEXT | 是 |  |
| `figure_number` | TEXT | 是 |  |
| `supplementary_file` | TEXT | 是 |  |
| `extraction_method` | ENUM | 否 |  |
| `confidence_level` | ENUM | 否 |  |
| `reviewer_status` | ENUM | 否 |  |


## 2 来源等级 A–E

| 级 | 定义 | 可用于 |
|---|---|---|
| **A** | 原始论文表格，实验条件完整 | 核心训练、基准 |
| **B** | 原始补充信息中的数据 | 核心训练、基准 |
| **C** | 图表数字化（必须记录数字化误差） | 训练（须带数字化误差） |
| **D** | 二次引用或整理（仅辅助，除非回溯到原始来源） | 仅辅助，除非回溯原始来源 |
| **E** | 模型估算或理论推算——**绝不进入实验训练标签** | **绝不进入实验训练标签** |

## 3 质量等级 Q1–Q4

| 级 | 定义 |
|---|---|
| **Q1** | 原始实验值，关键条件完整 |
| **Q2** | 原始实验值，存在少量缺失 |
| **Q3** | 图表数字化值 |
| **Q4** | 二次来源或估算值 |

## 4 五条硬约束（必须程序化校验）

| 编号 | 约束 | 校验函数 |
|---|---|---|
| C1 | 外键完整性：子表 fk 必须存在于父表 | `check_fk()` |
| **C2** | **`separation_factor` 只能由同一 `condition_id` 下两个不同金属的 measurement 构造**（`separation_factor_with` 必填，且不得指向自己） | `check_sf_pairing()` |
| C3 | E 级（估算）不得进入实验训练集 | `is_training_ok()` |
| C4 | `composition_status ∈ {PROPRIETARY_BLEND, UNKNOWN}` ⇒ `canonical_smiles` 与 `isomeric_smiles` 必须为空 | `check_composition()` |
| C5 | `censoring ≠ NONE` ⇒ `detection_limit` 必填；删失值**不得置零** | `check_censoring()` |

## 5 单位规则

- 存储时**同时**保留原值/原单位与归一值/SI 单位
- 归一单位：mol/L、K、s、L、kJ/mol、Å、g/mol
- `phase_ratio_O_A` 保留原文写法（`1:1`、`10:0`），不强行转小数

## 6 删失规则

- `censoring = LEFT` 时 `detection_limit` 必填
- **不得置零**
- **不得替换为 0.0001 之类的任意小数**
- 建模时由下游显式处理，**不在数据层做处理**

## 7 商业萃取剂规则

`composition_status` 四个取值：

| 取值 | 含义 | 可否有 SMILES |
|---|---|---|
| `SINGLE_COMPOUND` | 单一化合物 | ✅ |
| `ISOMER_MIXTURE` | 异构体混合物（如 D2EHPA 工业品） | ❌ |
| `PROPRIETARY_BLEND` | 专有混合物（Cyanex 系列） | ❌ |
| `UNKNOWN` | 未知 | ❌ |

**⇒ 只有 `SINGLE_COMPOUND` 允许 SMILES。**
