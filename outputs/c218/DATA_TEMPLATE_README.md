# C218 数据录入模板 — 字段说明

> 这些说明原先以 `#` 开头写在 `DATA_TEMPLATE.csv` 里，导致该文件不是合法 CSV。
> 已迁到本文件。

## 文件状态

- `DATA_TEMPLATE.csv` — **合法 CSV**：单行表头 **50 列** + 1 行示例（示例行 `record_status=EXAMPLE_DO_NOT_USE`）
- 本文件 — 字段定义与派生公式

## 字段说明（原文）

```
 C218 数据录入模板
 STATUS: PROPOSAL — 未经用户批准，不得执行

 派生列说明：
   logD = log10(D)，D = C_org / C_aq
   SF = D_metal1 / D_metal2（当 metal2 为 "N_A" 时留空）
   stripping_pct = (C_strip / C_loaded) × 100
   mass_balance_pct = (C_org×V_org + C_aq×V_aq) / (C_initial×V_initial) × 100

 对接 LITERATURE_RECORDS.csv 字段口径：
   source_doi → 本实验无 DOI，留空或填 "C218_PROPOSED"
   ref_no → 本实验无 ref，留空或填 "EXP"
   access_level → 本实验无 OA 状态，留空
   experiment_type → BATCH_LLE
   figure_or_table → 留空
   page → 留空
   record_note → 实验备注
   derived_only → False
   confidence → MEDIUM（实验数据）
   second_agent_checked → False
 示例说明：
   blind_id: C218-S01-D1-B01-R01 = 实验S01(272+La, pH4, 298K), 批次B01, 重复R01
   D: C_org/C_aq = 0.51（分配系数）
   logD: log10(0.51) = 0（由 D 计算）
   SF: 单金属模式为 N_A（无 second metal）
   E_pct: 萃取率 %（可空，由 D 和体积比计算）
   stripping_pct: 反萃率 %（可空）
   phase_separation_time_min: 相分离时间（分钟），>30 分钟标记 PHASE_SEPARATION_FAILED
   phase_separation_behavior: clear/emulsion/failed
   mass_balance_pct: 质量平衡 %，90-110% 为 OK
   loading_ratio: 负载量（mol metal / mol ligand），可空
   record_status: OK / MASS_BALANCE_FAIL / PHASE_SEPARATION_FAILED / BELOW_LOD / OUTLIER_FLAGGED / EXAMPLE_DO_NOT_USE
   analytical_flag: 可空，或 REPEAT_DUE_TO_HIGH_RSD / BLANK_CONTAMINATION / INSTRUMENT_FAILURE / QC_FAIL
   source_doi/ref_no: 本实验数据留空或填 C218_PROPOSED/EXP
   experiment_type: BATCH_LLE
   derived_only: False（原始数据）
   confidence: MEDIUM
   second_agent_checked: False
```
