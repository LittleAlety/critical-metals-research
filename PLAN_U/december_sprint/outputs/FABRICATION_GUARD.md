# 交付物伪数据检测报告

**生成**：`scripts/pe_g144_fabrication_guard.py`

**背景**：2026-12-04 实测发生一次数据伪造 —— `gregoric_absolute_d.csv` 的 `D_value` 与 `ligand_M` 75/75 完全相同。

**方法**：五类机械可判的检测（恒等式 / 占位符 / 位数一致性 / 与自变量同形 / 元数据）。输出为告警，须人工确认。

| 文件 | 级别 | 发现 |
|---|---|---|
| `PLAN_U/december_sprint/outputs/U031/experiment_registry.csv` | **WARN** | 列 `temperature_K` 为单一常数 298.15（25 行全同）；列 `temperature_K` 的小数位数全部相同（2 位，25 行）——真数据通常参差 |
| `PLAN_U/december_sprint/outputs/U032/identifiability_precheck.csv` | **WARN** | 列 `n_parameters` 与 `n_metals` 完全相等（3/3 行） |
| `PLAN_U/december_sprint/outputs/U033/ut03_peak_audit.csv` | **WARN** | 列 `sf_peak` 的小数位数全部相同（1 位，10 行）——真数据通常参差；列 `err_peak` 的小数位数全部相同（1 位，10 行）——真数据通常参差；列 `sf_left` 的小数位数全部相同（1 位，10 行）——真数据通常参差；列 `err_left` 的小数位数全部相同（1 位，10 行）——真数据通常参差；列 `sf_right` 的小数位数全部相同（1 位，10 行）——真数据通常参差；列 `err_right` 的小数位数全部相同（1 位，10 行）——真数据通常参差；列 `P_pointwise` 的小数位数全部相同（3 位，10 行）——真数据通常参差；列 `P |
| `PLAN_U/december_sprint/outputs/U034/h02_same_formula_groups.csv` | **WARN** | 列 `sf_min` 的小数位数全部相同（1 位，8 行）——真数据通常参差；列 `sf_max` 的小数位数全部相同（1 位，8 行）——真数据通常参差 |
| `PLAN_U/december_sprint/outputs/U035/ut06_bounds_scenarios.csv` | **WARN** | 列 `theta` 的小数位数全部相同（1 位，36 行）——真数据通常参差 |
| `PLAN_U/december_sprint/outputs/U035/ut06_feed_propagation.csv` | **WARN** | 列 `value` 的小数位数全部相同（6 位，7 行）——真数据通常参差 |
| `PLAN_U/december_sprint/outputs/matrix_composition.csv` | **WARN** | 列 `mass_pct_sd` 的小数位数全部相同（2 位，11 行）——真数据通常参差；列 `mg_per_L` 的小数位数全部相同（1 位，11 行）——真数据通常参差；列 `mmol_per_L` 的小数位数全部相同（4 位，11 行）——真数据通常参差 |
| `PLAN_U/december_sprint/outputs_auditor/digitization_replicates_B.csv` | **WARN** | 列 `x_px` 的小数位数全部相同（1 位，88 行）——真数据通常参差；列 `y_px` 的小数位数全部相同（1 位，88 行）——真数据通常参差 |
| `PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv` | **WARN** | 列 `x_px` 的小数位数全部相同（1 位，88 行）——真数据通常参差；列 `y_px` 的小数位数全部相同（1 位，88 行）——真数据通常参差 |

**FATAL 文件数：0**
