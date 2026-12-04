# 「缺口 × 已有数据」匹配审计

**生成**：`scripts/pe_g119_gap_audit.py`

**方法**：为每个假说的缺口定义关键词集，在 PLAN_E 下全部 `.csv`/`.json` 的**文件名 + 列名 + 前 3 行**中检索，**≥2 个关键词命中**者列为候选。

**★ 本审计只产出候选，不作判定**（自动匹配会有假阳性/假阴性）。

| 假说 | 缺口 | 候选数 | 最强候选 |
|---|---|---|---|
| H01 | 同一配体族内的第二对同分异构体；跨族外推的充分反例集 | 8 | `PLAN_E/g47_terminal/TABLE_hypothesis_terminal.csv`（5 关键词） |
| H02 | 干净的「β→δ→ε 同碳数位置序列」；该对照的 14 镧系 D 序列 | 8 | `PLAN_E/H01_H17_PLAN_D_frozen.csv`（3 关键词） |
| H03 | 本介质下的同 C/O 比系列；「位阻固定时亲脂性单独作用」的另一半 | 4 | `PLAN_E/g10_ravi2016/ravi2016_key_quotes.csv`（4 关键词） |
| H04 | 更密的链长点（C5/C7/C10 甲苯体系）；C14/C16；多金属对 | 5 | `PLAN_E/g02_papers/swami2020_key_quotes.csv`（4 关键词） |
| H06 | 「结合增益」一侧的同体系定量值与本项目 SF 的定量对应 | 0 | — |
| H07 | 第三对同分异构体 + 逐元素峰值酸度 + 曲线各点误差棒 | 0 | — |
| H08 | 「不聚集」前提的直接检验；n 与选择性的定量映射 | 8 | `PLAN_E/g05_tokheim_stoich/tokheim2020_key_quotes.csv`（4 关键词） |
| H10 | 有机相总水含量（内球水一侧已排除） | 2 | `PLAN_E/g04_sasaki2015/sasaki2015_key_quotes.csv`（2 关键词） |
| H13 | 改变进料组成的对照扫描 + 「结构效应分相解释」 | 0 | — |
| H14 | 本项目的实际检测限；「改变辛醇含量时三相边界如何移动」 | 8 | `PLAN_E/g02_papers/swami2020_key_quotes.csv`（4 关键词） |
| H16 | 第二对同分异构体在同一介质下的逐元素交叉区间 | 5 | `PLAN_E/g12_stamberga2020/h16_crossover_isomer_pair_9_10.csv`（4 关键词） |
| H17 | 同条件下的溶解度 × 聚集 × 选择性配对数据 | 6 | `PLAN_E/g02_papers/swami2020_chainlength_aggregation.csv`（2 关键词） |

## 逐条候选

### H01

**缺口**：同一配体族内的第二对同分异构体；跨族外推的充分反例集

- `PLAN_E/g47_terminal/TABLE_hypothesis_terminal.csv`（5 个关键词命中）
- `PLAN_E/g18_h15/H15_contrast_summary.csv`（3 个关键词命中）
- `PLAN_E/g32_cross_check/cross_check.csv`（3 个关键词命中）
- `PLAN_E/g10_ravi2016/ravi2016_key_quotes.csv`（2 个关键词命中）
- `PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv`（2 个关键词命中）
- `PLAN_E/g16_dimension_isolation/dimension_isolation_table.csv`（2 个关键词命中）
- `PLAN_E/g30_h01_pool/pool_check.csv`（2 个关键词命中）
- `PLAN_E/g31_compound_check/strict_compositions.csv`（2 个关键词命中）

### H02

**缺口**：干净的「β→δ→ε 同碳数位置序列」；该对照的 14 镧系 D 序列

- `PLAN_E/H01_H17_PLAN_D_frozen.csv`（3 个关键词命中）
- `PLAN_E/g06_zhao2025/zhao2025_fig6_slopes.csv`（3 个关键词命中）
- `PLAN_E/g06_zhao2025/zhao2025_key_quotes.csv`（3 个关键词命中）
- `PLAN_E/g04_sasaki2015/sasaki2015_key_quotes.csv`（2 个关键词命中）
- `PLAN_E/g10_ravi2016/ravi2016_isomer_set.csv`（2 个关键词命中）
- `PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv`（2 个关键词命中）
- `PLAN_E/g31_compound_check/strict_compositions.csv`（2 个关键词命中）
- `PLAN_E/g47_terminal/TABLE_hypothesis_terminal.csv`（2 个关键词命中）

### H03

**缺口**：本介质下的同 C/O 比系列；「位阻固定时亲脂性单独作用」的另一半

- `PLAN_E/g10_ravi2016/ravi2016_key_quotes.csv`（4 个关键词命中）
- `PLAN_E/g16_dimension_isolation/dimension_isolation_table.csv`（3 个关键词命中）
- `PLAN_E/g47_terminal/TABLE_hypothesis_terminal.csv`（3 个关键词命中）
- `PLAN_E/H01_H17_PLAN_D_frozen.csv`（2 个关键词命中）

### H04

**缺口**：更密的链长点（C5/C7/C10 甲苯体系）；C14/C16；多金属对

- `PLAN_E/g02_papers/swami2020_key_quotes.csv`（4 个关键词命中）
- `PLAN_E/g04_sasaki2015/sasaki2015_key_quotes.csv`（3 个关键词命中）
- `PLAN_E/g05_tokheim_stoich/tokheim2020_key_quotes.csv`（2 个关键词命中）
- `PLAN_E/g11_ravi2012/ravi2012_key_quotes.csv`（2 个关键词命中）
- `PLAN_E/g18_h15/H15_contrast_summary.csv`（2 个关键词命中）

### H06

**缺口**：「结合增益」一侧的同体系定量值与本项目 SF 的定量对应

- ★ 无候选

### H07

**缺口**：第三对同分异构体 + 逐元素峰值酸度 + 曲线各点误差棒

- ★ 无候选

### H08

**缺口**：「不聚集」前提的直接检验；n 与选择性的定量映射

- `PLAN_E/g05_tokheim_stoich/tokheim2020_key_quotes.csv`（4 个关键词命中）
- `PLAN_E/g09_kolesar2024/kolesar2024_key_quotes.csv`（4 个关键词命中）
- `PLAN_E/g04_tokheim2020/tokheim2020_acidity_slopes.csv`（3 个关键词命中）
- `PLAN_E/g07_zhao2026/zhao2026_key_quotes.csv`（3 个关键词命中）
- `PLAN_E/g11_ravi2012/ravi2012_fig5_slopes.csv`（3 个关键词命中）
- `PLAN_E/g11_ravi2012/ravi2012_key_quotes.csv`（3 个关键词命中）
- `PLAN_E/g02_papers/TARGETED_METRICS.csv`（2 个关键词命中）
- `PLAN_E/g05_tokheim_stoich/tokheim2020_fig9_fit.csv`（2 个关键词命中）

### H10

**缺口**：有机相总水含量（内球水一侧已排除）

- `PLAN_E/g04_sasaki2015/sasaki2015_key_quotes.csv`（2 个关键词命中）
- `PLAN_E/g04_sasaki2015/sasaki2015_ligands.csv`（2 个关键词命中）

### H13

**缺口**：改变进料组成的对照扫描 + 「结构效应分相解释」

- ★ 无候选

### H14

**缺口**：本项目的实际检测限；「改变辛醇含量时三相边界如何移动」

- `PLAN_E/g02_papers/swami2020_key_quotes.csv`（4 个关键词命中）
- `PLAN_E/g53_ravi_text/quotes.json`（4 个关键词命中）
- `PLAN_E/g02_papers/TARGETED_METRICS.csv`（3 个关键词命中）
- `PLAN_E/g08_swami2018_pm/swami2018_pm_key_quotes.csv`（3 个关键词命中）
- `PLAN_E/g02_papers/swami2020_table2_LOC_CAC.csv`（2 个关键词命中）
- `PLAN_E/g08_swami2018_pm/swami2018_pm_table1_loc_cac.csv`（2 个关键词命中）
- `PLAN_E/g09_kolesar2024/kolesar2024_key_quotes.csv`（2 个关键词命中）
- `PLAN_E/g11_ravi2012/ravi2012_key_quotes.csv`（2 个关键词命中）

### H16

**缺口**：第二对同分异构体在同一介质下的逐元素交叉区间

- `PLAN_E/g12_stamberga2020/h16_crossover_isomer_pair_9_10.csv`（4 个关键词命中）
- `PLAN_E/g39_core_findings/core_facts.json`（3 个关键词命中）
- `PLAN_E/g32_cross_check/cross_check.csv`（2 个关键词命中）
- `PLAN_E/g35_final/final_cross_check.csv`（2 个关键词命中）
- `PLAN_E/g47_terminal/TABLE_hypothesis_terminal.csv`（2 个关键词命中）

### H17

**缺口**：同条件下的溶解度 × 聚集 × 选择性配对数据

- `PLAN_E/g02_papers/swami2020_chainlength_aggregation.csv`（2 个关键词命中）
- `PLAN_E/g04_sasaki2015/sasaki2015_key_quotes.csv`（2 个关键词命中）
- `PLAN_E/g04_swami2018/swami2018_numbers.csv`（2 个关键词命中）
- `PLAN_E/g04_swami2018/swami2018_qualitative_orders.csv`（2 个关键词命中）
- `PLAN_E/g06_zhao2025/zhao2025_key_quotes.csv`（2 个关键词命中）
- `PLAN_E/g08_swami2018_pm/swami2018_pm_key_quotes.csv`（2 个关键词命中）

