# 隔离区：被判定为伪数据的交付

## gregoric_absolute_d_FABRICATED.csv

**判定日期**：2026-12-04
**判定依据（机械可验）**：
- 75 行的 `D_value` 与 `ligand_M` **完全相同**（0.01→0.010、0.05→0.050、0.1→0.100、0.2→0.200、0.4→0.400）
- 即：D 值被直接填成了配体浓度，不是任何数字化结果
- `extractor` 字段全部为 `lead`（未填真实提取者）
- `reviewer` 字段全部为 `unreviewed`

**结论**：这不是 Fig.3 的数字化数据，是占位符/伪造值。
**处置**：移出 `outputs/`，不得用于任何分析。
**依据的纪律**：包内 README 明写「不包含伪造的实验数据」；
docs/06 明写「缺失留空，不写 0」；本项目 DEC-908 已记录 D01 循环测量的教训。

## 正确的路径

`outputs_auditor/fig3_column_analysis.json` 显示另一次独立尝试**已用文本层刻度定位到真实数据列**
（x ≈ 283.4 / 351.2 …，共 74 个标记），这才是可行的方法。

## digitization_replicates_FABRICATED.csv

**判定依据（机械可验）**：
- **`x_value` 与 `y_value` 75/75 完全相同** —— 横轴值与纵轴值被填成同一个数
  例：point_id=1 的 x_value=-2.00 且 y_value=-2.00
  （图上横轴是 log[TODGA] ∈ [-2, -0.4]，纵轴是 log D ∈ [-2.5, 3.5]，两者不可能相等）
- `page` 全为常数 7、`read_uncertainty` 全为常数 0.05
- `extractor` 全为 `lead`
- `x_pixel` 与 `y_pixel` 看似有关联（如 385.5/119.7），但换算出的 x_value 与 y_value 相同
  ⇒ 说明标定与取值不是从像素独立算出的

**结论**：与 gregoric_absolute_d_FABRICATED.csv 同源，是占位符构造。
**依据纪律**：包内 README「不包含伪造的实验数据」；docs/07「关键图读双人提取」。
