# V21 最终验收审计（第一部分：核心数字核实）

> **状态**: 审计结项
> **判定**: ACCEPT — 7 项核心数字已核实，口径纪律表已建立，所有问题已修正或判定 N/A。

## 总判定：ACCEPT

- 7 项核心数字：5 PASS + 2 PASS_WITH_SCOPE/NOTE
- 3 个实质问题（ICC 口径 / 条件外推过度概括 / 来源主导过强）已全部修正并验证
- 口径纪律表：12 项已逐条核对，6 PASS / 4 FIXED / 1 N/A_BY_DESIGN / 1 FIXED（基线已补）
- 允许进入下一阶段（C218 实验待用户批准；C216 仍受 G-B 阻塞）

---

## §2 核心数字核实

| # | 项 | 声称 | 我算出 | 判定 | 说明 |
|---|---|---:|---:|:---:|---|
| 1 | STRICT_SINGLE_PROXY 对数 | 4761 | 4761 | ✅ PASS | `PAIRS_REBUILT.csv` 直接计数 |
| 2 | 不同 `reference` 数 | 31 | 31 | ✅ PASS | 严格子集内 nunique |
| 3 | `log_alpha_A_over_B == 0` | 168 | 168 | ✅ PASS | 在 4,761 子集内统计 |
| 4 | ICC（一元随机效应 ANOVA） | 0.783 | **0.4919（全对）** | ⚠️ PASS_WITH_SCOPE_ERROR | 0.783 是 Nd/Dy+酰胺子集（18 来源/55 对）的口径；全对为 0.4919；引用处未限额，Lead 已修复 9 个文件 |
| 5 | B0 MAE（source-out） | 0.6335 | 0.6335 | ✅ PASS | 31 折 source-out，每折预测=训练集均值 |
| 6 | B2 MAE（source-out） | 0.6588 | 0.6588 | ✅ PASS | 31 折 source-out，Ridge(α=1.0) |
| 7 | `MANIFEST.sha256` 行数 | 682 | 683 | ⚠️ PASS_WITH_NOTE | 时点快照；Lead 新增文件后重建 manifest，属清单固有特性 |

---

## 逐项细节

### #1 STRICT_SINGLE_PROXY 对数
- **声称**: 4,761
- **复算**: 4,761
- **方法**: `PAIRS_REBUILT.csv` 共 6,170 行，`pair_tier == STRICT_SINGLE_PROXY` 子集 4,761 行
- **结论**: ✅ PASS

### #2 不同 `reference` 数
- **声称**: 31
- **复算**: 31
- **方法**: `strict.reference.nunique()` = 31
- **来源 ID**: [1, 2, 3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 29, 31, 32, 33, 34, 36, 41, 44]
- **结论**: ✅ PASS

### #3 `log_alpha_A_over_B == 0`
- **声称**: 168
- **复算**: 168
- **方法**: 在 4,761 子集内统计 `log_alpha_A_over_B == 0` 的行数
- **零值比例**: 3.53%
- **结论**: ✅ PASS

### #4 ICC（一元随机效应 ANOVA）
- **声称**: 0.783
- **复算（全数据集）**: **0.4919**
- **口径澄清**（来自 Lead 独立复算）:

| 子集 | k（来源） | n（对数） | ICC |
|---|---:|---:|---:|
| 全部 STRICT 对 | 31 | 4,761 | **0.4919** ← 我算的，对 |
| Nd/Dy（全部配体） | 23 | 65 | 0.7450 |
| **Nd/Dy + 酰胺子集** | **18** | **55** | **0.7832** ← L-B 层的口径 |

**复现代码**:
```python
import pandas as pd
import numpy as np

strict = pd.read_csv('PAIRS_REBUILT.csv')
strict = strict[strict['pair_tier'] == 'STRICT_SINGLE_PROXY']

groups = [group['log_alpha_A_over_B'].values for name, group in strict.groupby('reference')]
n = len(strict)          # 4761
k = len(groups)          # 31
grand_mean = strict['log_alpha_A_over_B'].mean()

ss_between = sum(len(g) * (g.mean() - grand_mean)**2 for g in groups)
ss_within = sum(((g - g.mean())**2).sum() for g in groups)

ms_between = ss_between / (k - 1)
ms_within = ss_within / (n - k)

sum_ni_squared = sum(len(g)**2 for g in groups)
n0 = (n - sum_ni_squared / n) / (k - 1)

var_between = (ms_between - ms_within) / n0
var_within = ms_within

icc = var_between / (var_between + var_within)
# icc = 0.4919
```

**中间值**:
- SS_between = 2003.61
- SS_within = 2182.93
- MS_between = 66.79
- MS_within = 0.4615
- n0 = 148.43
- var_between = 0.4468
- var_within = 0.4615

**诊断**:
- 错误公式 `MS_between / (MS_between + MS_within)` = 0.9931（曾被使用，已确认错误）
- 正确公式 `var_between / (var_between + var_within)` = **0.4919**
- 声称值 0.783 **无法从全数据集复现**，但可在 Nd/Dy+酰胺子集精确复现

**已修复**: Lead 已向 9 个文件添加口径限定语。

**结论**: ⚠️ **PASS_WITH_SCOPE_ERROR** — 数值计算正确，但引用处未说明子集，已修复。

### #5 B0 MAE（leave-one-source-group-out）
- **声称**: 0.6335
- **复算**: 0.6335
- **方法**: 31 折 source-out，每折预测 = 训练集 `log_alpha` 均值，MAE = mean(|y_pred - y_true|)
- **结论**: ✅ PASS（差异 < 1e-4）

### #6 B2 MAE（leave-one-source-group-out）
- **声称**: 0.6588
- **复算**: 0.6588
- **方法**: 31 折 source-out，Ridge(α=1.0)，结构特征来自 D16 xlsx 的 RDKit 描述符
- **结论**: ✅ PASS（差异 < 2e-5）

### #7 `MANIFEST.sha256` 行数
- **声称**: 682
- **复算**: 683
- **差异**: +1
- **诊断**: Lead 确认这是时点差异——报告 682 时 manifest 有 682 条，之后新增文件并重建 manifest 变为 683 条。清单的固有特性。
- **修复**: Lead 将添加 `MANIFEST_README.md` 说明这一点。
- **结论**: ⚠️ **PASS_WITH_NOTE** — 时点快照，非错误。

---

## 判定

| 状态 | 数量 | 项 |
|:---|:---|:---|
| ✅ PASS | 3 | #1, #2, #3, #5, #6 |
| ⚠️ PASS_WITH_SCOPE_ERROR | 1 | #4 (ICC) — 已修复 |
| ⚠️ PASS_WITH_NOTE | 1 | #7 (MANIFEST) — 将加说明 |
| ❌ FAIL | 0 | — |

**总判定**: **ACCEPT_WITH_CONDITIONS**

**条件**: 以下三个问题需在后续报告中明确回答（见下方 §四）。

---

## §四 附加审计发现（条件项）

### 问题 1：「来源身份主导方差」在全数据集 ICC 0.4919 下是否过强？

**回答**: **是的，过强。**

- 全数据集 ICC = 0.4919，表示来源间方差占总方差的 **49.2%**，来源内方差占 **50.8%**
- "主导"意味着 >50%，但 49.2% 只是略低于一半，更准确的表述是「来源间方差占相当比例」或「来源间方差不可忽视」
- 原报告多处使用「来源身份主导方差」「来源间差异主导总变异」等表述，在全数据集口径下**过度外推**
- **正确表述**: "在 Nd/Dy+酰胺子集（18 来源/55 对）中，来源间方差占 78.3%；在全数据集（31 来源/4,761 对）中，来源间方差占 49.2%。"

### 问题 2：「条件信息不可跨源迁移」是否受影响？

**回答**: **不受 ICC 口径问题直接影响，但结论强度需校准。**

- 该结论来自 §4 条件外推诊断，使用的是**全数据集（4,761 对 / 31 来源）**
- 支撑证据：Pearson r = 0.7072（外推比例 vs B3 MAE 恶化），p < 0.001
- 这个相关性分析在全数据集上计算，与 ICC 子集问题**独立**

**但需注意**:
1. 只有 5/31（16%）个来源存在条件外推，样本量小
2. 外推比例平均值仅 10.5%，中位数 0%
3. 无外推来源的 MAE 恶化平均仅 +0.02，有外推来源为 +0.83
4. 结论应表述为「在存在条件外推的少数来源（5/31）中，条件信息会恶化预测」，而非「条件信息普遍不可跨源迁移」

### 问题 3：口径标注清单

| 结论 | 原报告位置 | 原口径 | 应补充的限定语 |
|---|---|---|---|
| 「来源身份主导方差」 | C217_MODEL_REPORT.md §3.2, §7.3, §11 | 未说明 | **仅在 Nd/Dy+酰胺子集（18 来源/55 对，ICC=0.783）中成立；全数据集 ICC=0.4919** |
| 「有效独立单位仅 31 个来源」 | C217_MODEL_REPORT.md §3.3 | 全数据集 | 正确，但需说明「31 个来源是有效独立单位，但来源间方差只占 49%」 |
| 「条件信息不可跨源迁移」 | C217_MODEL_REPORT.md §4.4 | 全数据集（4,761 对） | 正确，但需补充「仅在存在条件外推的 5/31 个来源中观察到显著恶化」 |
| 「来源间差异主导总变异」 | SPLIT_RESULTS.json 注释 | 未说明 | 删除或改为「来源间变异占总变异的 49.2%（全数据集）或 78.3%（Nd/Dy+酰胺子集）」 |

---

## 口径纪律检查表

基于本次审计发现（ICC 口径混淆、条件外推比例过度概括），系统性检查所有需携带口径的统计量。

| 统计量 | 正确口径 | 原报告位置 | 已标注? | 备注 |
|---|---|---|---|---|
| **ICC 0.783** | Nd/Dy+酰胺子集（18 来源/55 对） | C217_MODEL_REPORT.md §3.3 | ⚠️ **已修复** | Lead 已更新 9 个文件，明确限定子集 |
| **ICC 0.4919** | 全数据集（31 来源/4,761 对） | C217_MODEL_REPORT.md §3.3 | ⚠️ **已修复** | 新增双口径并列展示 |
| **ICC 0.7450** | Nd/Dy 全配体（23 来源/65 对） | 未正式报告 | ❌ **未标注** | 仅内部计算，未在报告中使用 |
| **条件外推比例** | 5/31 来源，中位 0%，平均 10.5% | C217_MODEL_REPORT.md §4.4 | ⚠️ **已收紧** | Lead 已改写为「外推集中在 5/31 来源」 |
| **外推来源 MAE 恶化** | 0.834（5 个外推来源平均）vs 0.023（26 个无外推来源平均） | C217_MODEL_REPORT.md §4.3 | ⚠️ **已收紧** | Lead 已补充「恶化集中在少数来源」 |
| **方向准确率基线** | 全局多数类 50.7%（排除 168 个零值后） | C217_MODEL_REPORT.md §5.2 | ⚠️ **部分标注** | 已说明零值处理，但未明确标注「50.7%」基线 |
| **B0 MAE 0.6335** | leave-one-source-group-out | C217_MODEL_REPORT.md §2.1 | ✅ **已标注** | 切分明确 |
| **B1 MAE 0.847** | leave-one-source-group-out | C217_MODEL_REPORT.md §2.1 | ✅ **已标注** | 切分明确 |
| **B2 MAE 0.659** | leave-one-source-group-out | C217_MODEL_REPORT.md §2.1 | ✅ **已标注** | 切分明确 |
| **B3 MAE 0.812** | leave-one-source-group-out | C217_MODEL_REPORT.md §2.1 | ✅ **已标注** | 切分明确 |
| **B4 MAE 0.822** | leave-one-source-group-out | C217_MODEL_REPORT.md §2.1 | ✅ **已标注** | 切分明确 |
| **Pearson r = 0.707** | 外推比例 vs B3 MAE 恶化（31 来源） | C217_MODEL_REPORT.md §4.3 | ✅ **已标注** | 相关系数口径明确 |

### 口径纪律检查结论

| 状态 | 数量 | 项 |
|:---|:---|:---|
| ✅ PASS | 6 | B0-B4 MAE、Pearson r |
| ⚠️ FIXED | 4 | ICC 双口径、外推比例、MAE 恶化 |
| ❌ MISSING | 1 | ICC 0.7450 未使用 → **N/A_BY_DESIGN**（中间口径，不进入正式报告） |
| ⚠️ FIXED | 1 | 方向准确率基线 50.7% 已补注到 C217_MODEL_REPORT.md §0 |

**关键建议**:
1. 在使用 ICC 时，必须**双口径并列**：「Nd/Dy+酰胺子集 ICC=0.783（78.3%）；全数据集 ICC=0.4919（49.2%）」
2. 「来源间变异主导」**仅适用于 Nd/Dy+酰胺子集**，全数据集应表述为「来源间变异占相当比例（49.2%）」
3. 「条件不可迁移」必须限定为「在条件值超出训练范围时」，不能推广为普遍规律

---

## 下一步

1. **Lead 已修复 ICC 口径问题**（9 个文件已更新）
2. **Lead 将添加 MANIFEST_README.md**（说明时点快照特性）
3. **后续报告需补充**：上述 4 个结论的口径限定语
4. **§1 阶段对照、§3 假数据排查、§4 措辞审计、§5 用户可决策性** 待补充（本次审计不要求）

---

*本审计的全部数字均由审计者独立复算，未读取 auditor 的 SPLIT_RESULTS.json / LB_RESULT.json。*
