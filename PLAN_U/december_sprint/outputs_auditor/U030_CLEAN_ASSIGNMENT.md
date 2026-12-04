# U030 无循环的标签分配（Nd/Dy 各按效率顺序，SF 仅作验证）

**生成**：`scripts/pe_g163_u030_clean_test.py`

## 方法

**分配**：对每个浓度列，Nd 与 Dy 各自按 logD 降序贴同一效率顺序（hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol）⇒ 配对 i↔i。

**⇒ 完全不使用 SF 做分配 ⇒ SF 成为独立第三方验证。**

## 验证结果

| 统计量 | 值 |
|---|---|
| 偏差均值 | +0.150 |
| 偏差 SD | 0.139 |
| \|偏差\| 中位 | 0.134 |

## 结论

**自洽 ⇒ 标签可信。**
