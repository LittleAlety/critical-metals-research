# Week 3 ①：条件协调表（六维度）

**生成**：`scripts/pe_g214_week3_harmonize.py`
**Week 3 要求**：Harmonize phase ratio, pH, ionic strength, acid, diluent and feed basis; **recompute D only where valid**

---

## 一、13 个来源的六维度

| 来源 | 酸 | 稀释剂 | 相比 | 离子强度 | pH | 进料基准 |
|---|---|---|---|---|---|---|
| Gergoric2017 | 3 M HNO3 | 5 种（hexane/cyclohexanone/Solvent70/toluene/1-octanol） | 1:1 | 未报告 | —（3 M HNO3） | 质量分数 × 4000 mg/L |
| Liu2022 (d1ra07020g) | HCl 多浓度（见表） | 未明示/kerosene 类 | 未明示 | 未报告 | 未明示 | mol/L |
| Flores2022 (OSTI 1831687) | HCl 与 HNO3（3 M） | 萃取色谱树脂（固相） | 固相（无 A/O） | 未报告 | — | mol/L |
| Turgeon2023 | 未在估计模型中单列 | kerosene | 未明示 | 未报告 | 模型内 | 模型定义 |
| Petraglia2026 | 未明示（酸系） | 未明示 | **变化（A/O 序列）** | 未明示 | 未明示 | mol/L |
| Belfqueh2024 | **1.6 mol/L 乙酸** + NaNO3 | 脂肪族稀释剂 | **变化（A/O 负载序列）** | **NaNO3 盐析** | 酸性 | mol/L |
| Allahkarami2022 | HCl | 未明示 | 未明示 | 未明示 | **变化（pH 序列）** | 未明示 |
| Baldwin2018 | 0.001 M HNO3 + 0.5 M NaNO3 | n-dodecane | 1:1（推定） | **0.5 M NaNO3** | 酸性（0.001 M） | mol/L |
| ORNL-DGA-2021 | HCl 与 HNO3 各 3 M | **萃取色谱树脂（固相）** | 固相 | 未报告（3 M 酸主导） | — | mol/L |
| Thakur1993 | **HCl（Hi 校正，可为负）** | kerosene + 5% isodecanol | 1:1 | 未报告 | 由 Hi 表达 | mol/L |
| Salehi2025 | **1 M HCl** | 未明示（含 TBP 相改性剂） | 未明示 | 未明示 | **≤2 与 ≥3.5 两个区间** | 未明示 |
| Kajan2021 | 4 M HNO3 | **23 种（系统扫描）** | 未明示 | 未报告 | — | — |
| Zhang2020 (综述) | 多 | 多 | 多 | — | 多 | — |

## 二、与 Gergoric 的逐维度可比性

**Gergoric 基准**：TODGA / 3 M HNO₃ / 5 稀释剂 / A/O=1:1 / 4000 mg/L NdFeB 浸出液

| 来源 | 酸同 | 稀释剂同 | 相比同 | 能否直接比 D |
|---|---|---|---|---|
| Liu2022 (d1ra07020g) | ✗ | ✗ | ✗ | ⚠ 仅无量纲量可比 |
| Flores2022 (OSTI 1831687) | ✓ | ✗ | ✗ | ⚠ 仅无量纲量可比 |
| Turgeon2023 | ✗ | ✗ | ✗ | ⚠ 仅无量纲量可比 |
| Petraglia2026 | ✗ | ✗ | ✗ | ⚠ 仅无量纲量可比 |
| Belfqueh2024 | ✗ | ✗ | ✗ | ⚠ 仅无量纲量可比 |
| Allahkarami2022 | ✗ | ✗ | ✗ | ⚠ 仅无量纲量可比 |
| Baldwin2018 | ✗ | ✗ | ✓ | ⚠ 仅无量纲量可比 |
| ORNL-DGA-2021 | ✓ | ✗ | ✗ | ⚠ 仅无量纲量可比 |
| Thakur1993 | ✗ | ✗ | ✓ | ⚠ 仅无量纲量可比 |
| Salehi2025 | ✗ | ✗ | ✗ | ⚠ 仅无量纲量可比 |
| Kajan2021 | ✗ | ✗ | ✗ | ⚠ 仅无量纲量可比 |
| Zhang2020 (综述) | ✗ | ✗ | ✗ | ⚠ 仅无量纲量可比 |

## 三、核心结论

**没有任何一个来源与 Gergoric 在【全部三个关键维度】上同口径。**

- ORNL 有 3 M HNO₃ 但是**固相树脂**（无 A/O）；
- Belfqueh 是 **1.6 M 乙酸**；
- Baldwin 是 **0.001 M HNO₃**（差 3 个数量级）；
- 其余是 HCl 或其他酸。

**⇒ `recompute D only where valid` 的答案：没有一个来源满足「可重算并合并」的条件。**
**⇒ 只能在无量纲量上证比较（SF、logD 相对差、斜率）。**

## 四、重算有效性的逐条判定

| 可能的「重算」 | valid? | 理由 |
|---|---|---|
| SF 反推绝对 D | **❌** | SF 不能单独恢复绝对 D |
| E → D | **⚠ 有条件** | 需 E 定义精确、无沉淀/夹带/体积变化 |
| 跨酸换算 | **❌** | 无跨酸活度系数 |
| 固相 → 液-液 | **❌** | 相结构不同 |
| 估计常数 → D | **❌** | 模型输出不是数据 |
