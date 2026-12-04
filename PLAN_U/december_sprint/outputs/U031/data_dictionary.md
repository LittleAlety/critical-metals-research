# U031 数据字典

> 与 `source_registry.csv`、`experiment_registry.csv`、`unit_conversion_audit.csv` 配套。

## 口径卡

```
1. 量      ：来源注册、实验注册、单位换算审计、删失状态定义
2. 比较方向：不涉及
3. 符号约定：ΔlogD = logD(轻) − logD(重)
4. 统计    ：无
5. 来源    ：U031 工作包
6. 独立 n  ：见各表说明
7. 阈值    ：见各表 constraint
```

## 1 核心字段

### Source（来源）

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `source_id` | TEXT | 否 | 主键，如 S01 / S02 |
| `doi` | TEXT | 是 | 原始 DOI；专利用专利号 |
| `title` | TEXT | 否 | 原文标题 |
| `year` | INTEGER | 是 | 发表年份 |
| `journal` | TEXT | 是 | 期刊名或专利局 |
| `source_url` | TEXT | 是 | 开放获取链接 |
| `fulltext_status` | ENUM | 否 | FULLTEXT_LOCAL / FULLTEXT_OA / METADATA_ONLY / BLOCKED / UNKNOWN |
| `source_hash` | TEXT | 是 | 本地 PDF SHA-256；无文件则空 |
| `notes` | TEXT | 是 | 条件、证据等级、限制 |

**约束**：`fulltext_status in (FULLTEXT_LOCAL, FULLTEXT_OA, METADATA_ONLY, BLOCKED, UNKNOWN)`

### Experiment（实验）

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `experiment_id` | TEXT | 否 | 主键 |
| `source_id` | TEXT | 否 | 外键 → Source |
| `system_id` | TEXT | 否 | 同一来源内的实验系统编号 |
| `ligand` | TEXT | 是 | 配体名（打印名） |
| `diluent` | TEXT | 是 | 稀释剂 |
| `modifier` | TEXT | 是 | 修饰剂 |
| `temperature_K` | REAL | 是 | 温度（K） |
| `acid_initial_M` | REAL | 是 | 初始酸浓度（mol/L） |
| `acid_type` | TEXT | 是 | 酸类型 |
| `phase_ratio_org_aq` | TEXT | 是 | 相体积比 O:A |
| `metal_feed_basis` | TEXT | 是 | 金属进料基准 |
| `method` | TEXT | 是 | 测量方法 |
| `replicate_count` | INTEGER | 是 | 重复次数 |
| `independence_group` | TEXT | 是 | 独立性分组 |
| `notes` | TEXT | 是 | 条件细节与限制 |

**约束**：同一 `independence_group` 内的实验视为来自同一批/同课题组，不可计为独立重复。

### 单位换算规则

详见 `unit_conversion_audit.csv`。核心原则：

1. **存储时同时保留原值/原单位与归一值/SI 单位**
2. **归一单位**：mol/L、K、s、L、kJ/mol、Å、g/mol
3. **ppm/ppb 必须明确基准**：
   - `ppm (w/v)` = mg/L（水溶液近似）
   - `ppm (w/w)` = mg/L × (density kg/L)⁻¹
   - 未说明基准时，不同解读误差可达 **10–30%**（水溶液密度 1.0–1.3 kg/L）
4. **Ln 原子量**（IUPAC 2021）：La 138.91, Ce 140.12, Pr 140.91, Nd 144.24, Sm 150.36, Eu 151.96, Gd 157.25, Tb 158.93, Dy 162.50, Ho 164.93, Er 167.26, Tm 168.93, Yb 173.05, Lu 174.97

### 删失状态（Measurement.censoring）

| 取值 | 含义 | 处理规则 |
|---|---|---|
| `NONE` | 正常测量值 | 常规处理 |
| `LEFT` | 低于检测限（删失） | 保留原始上界；不得置零；不得替换为任意小数 |
| `RIGHT` | 高于检测限（删失） | 保留原始下界；不得置零 |
| **`D_UNKNOWN`** | **D 定义要求经验证 LOQ，但本项目无 LOQ 数据** | **D=0 会被误读为「数据干净」，实际为「删失状态不可判」** |

**D_UNKNOWN 的使用场景**：
- 原文报告 D=0 但未说明检测限
- 原文报告 D < 某值但未给 LOQ
- 原文仅写 "BDL" 或 "ND" 无数值

**约束**：`censoring ≠ NONE ⇒ detection_limit 必填`；`censoring = D_UNKNOWN` 时必须在 `notes` 中说明「无 LOQ 数据」。

### Measurement（测量）

| 字段 | 类型 | 可空 | 说明 |
|---|---|---|---|
| `measurement_id` | TEXT | 否 | 主键 |
| `condition_id` | TEXT | 否 | 外键 → Condition |
| `metal_id` | TEXT | 否 | 外键 → Metal |
| `distribution_ratio` | REAL | 是 | D 值（线性尺度） |
| `log_distribution_ratio` | REAL | 是 | logD = log10(D) |
| `extraction_efficiency` | REAL | 是 | E%（0–100） |
| `separation_factor` | REAL | 是 | SF = D_A / D_B |
| `separation_factor_with` | TEXT | 是 | 配对金属 ID |
| `uncertainty` | REAL | 是 | 不确定度 |
| `uncertainty_type` | ENUM | 否 | SD / SE / range / unknown |
| `replicate_count` | INTEGER | 是 | 独立重复次数 |
| `censoring` | ENUM | 否 | NONE / LEFT / RIGHT / D_UNKNOWN |
| `detection_limit` | REAL | 是 | 检测限（同一单位） |
| `quality_grade` | ENUM | 否 | L0–L4 |
| `source_grade` | ENUM | 否 | A–E |

**约束**：
1. `separation_factor NOT NULL ⇒ separation_factor_with NOT NULL` 且须同 `condition_id`
2. `censoring ≠ NONE ⇒ detection_limit 必填`
3. `censoring = D_UNKNOWN` 时 `distribution_ratio = 0` 是允许的，但必须标记删失
4. 删失值**不得置零**，**不得替换为 0.0001 之类的任意小数**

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
|---|
| **Q1** | 原始实验值，关键条件完整 |
| **Q2** | 原始实验值，存在少量缺失 |
| **Q3** | 图表数字化值 |
| **Q4** | 二次来源或估算值 |

## 4 五条硬约束

| 编号 | 约束 | 校验函数 |
|---|---|---|
| C1 | 外键完整性：子表 fk 必须存在于父表 | `check_fk()` |
| **C2** | **`separation_factor` 只能由同一 `condition_id` 下两个不同金属的 measurement 构造** | `check_sf_pairing()` |
| C3 | E 级（估算）不得进入实验训练集 | `is_training_ok()` |
| C4 | `composition_status ∈ {PROPRIETARY_BLEND, UNKNOWN}` ⇒ `canonical_smiles` 与 `isomeric_smiles` 必须为空 | `check_composition()` |
| C5 | `censoring ≠ NONE` ⇒ `detection_limit` 必填；删失值**不得置零** | `check_censoring()` |

## 5 商业萃取剂规则

`composition_status` 四个取值：

| 取值 | 含义 | 可否有 SMILES |
|---|---|---|
| `SINGLE_COMPOUND` | 单一化合物 | ✅ |
| `ISOMER_MIXTURE` | 异构体混合物（如 D2EHPA 工业品） | ❌ |
| `PROPRIETARY_BLEND` | 专有混合物（Cyanex 系列） | ❌ |
| `UNKNOWN` | 未知 | ❌ |

**⇒ 只有 `SINGLE_COMPOUND` 允许 SMILES。**
