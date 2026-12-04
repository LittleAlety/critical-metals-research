# U030 Gergoric Fig.3 重新数字化报告 v4

## 关键修正

1. **Y 轴刻度**: 各面板独立校正（Nd: -2.5→4.5, Pr: -1.5→3.5, Dy: 0.0→3.5）
2. **X 列识别**: 基于固定 x 范围的 5 个浓度列，而非直方图聚类
3. **稀释剂分配**: 基于 D 值大小排序匹配 SF 矩阵

## 数据质量

**实际提取点数：75 / 75**

### 按金属统计
- Nd: 25 点
- Pr: 25 点
- Dy: 25 点

### 稀释剂分配
- 1-Octanol: 15 点
- Cyclohexanone: 15 点
- Hexane: 15 点
- Solvent 70: 15 点
- Toluene: 15 点

## Y 轴校正（来自文本层）
- **Nd**: log D ∈ [-2.5, 4.5] @ y=[238.2, 79.3] px (158.9px / 7.0 units = 22.71 px/unit)
- **Pr**: log D ∈ [-2.5, 3.5] @ y=[460.1, 297.5] px (162.6px / 6.0 units = 27.11 px/unit)
- **Dy**: log D ∈ [-2.5, 3.0] @ y=[679.9, 531.1] px (148.8px / 5.5 units = 27.05 px/unit)

## X 轴
基于图例 5 个浓度点: 0.01, 0.05, 0.1, 0.2, 0.4 M

## 稀释剂分配方法
1. 对每个 (metal, concentration)，取最多 5 个点
2. 按 D 值降序排列
3. 按 SF(Dy/Nd) 矩阵值降序排列稀释剂
4. 按排名一一对应

## 文件清单
- gregoric_absolute_d.csv
- digitization_replicates.csv
- README.md

提取时间: 2026-12-04T22:00:00+08:00
提取人: lead
版本: v4
