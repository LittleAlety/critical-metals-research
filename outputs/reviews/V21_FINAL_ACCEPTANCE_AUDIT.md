# V21 最终验收审计（第一部分：核心数字核实）

> **状态**: 只完成了 §2（核心数字核实）。§1 阶段对照、§3 假数据排查、§4 措辞审计、§5 用户可决策性待后续补充。
> **判定**: REVISE — ICC 和 MANIFEST 行数两项无法复现，需要澄清。

---

## §2 核心数字核实

| # | 项 | 声称 | 我算出 | 一致? | 取数命令 |
|---|---|---:|---:|:---:|---|
| 1 | STRICT_SINGLE_PROXY 对数 | 4761 | **4761** | ✅ | `PAIRS_REBUILT.csv[pair_tier=='STRICT_SINGLE_PROXY'].shape[0]` |
| 2 | 不同 `reference` 数 | 31 | **31** | ✅ | `PAIRS_REBUILT.csv[strict].reference.nunique()` |
| 3 | `log_alpha_A_over_B == 0` | 168 | **168** | ✅ | `(PAIRS_REBUILT.csv[strict]['log_alpha_A_over_B']==0).sum()` |
| 4 | ICC（一元随机效应 ANOVA） | 0.783 | **0.4919** | ❌ | 见下方复现代码 |
| 5 | B0 MAE（source-out） | 0.6335 | **0.6335** | ✅ | 31 折 source-out，每折预测=训练集均值 |
| 6 | B2 MAE（source-out） | 0.6588 | **0.6588** | ✅ | 31 折 source-out，Ridge(α=1.0) |
| 7 | `MANIFEST.sha256` 行数 | 682 | **683** | ❌ | `len(open('MANIFEST.sha256').readlines())` |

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
- **结论**: ✅ PASS

### #4 ICC（一元随机效应 ANOVA）
- **声称**: 0.783
- **复算**: **0.4919**
- **差异**: 0.2911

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
- 声称值 0.783 **无法用任何标准 ICC 公式从当前数据复现**

**可能原因**:
1. 原报告使用了不同的数据子集（如包含 METADATA_MATCHED 层）
2. 原报告使用了不同的 ICC 类型（如 ICC(2) 或 ICC(3)）
3. 原报告计算有误
4. 数据在后处理中被修改

**结论**: ❌ **FAIL** — 差异 0.2911，远超可接受阈值 0.02。需澄清。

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
- **复算**: **683**
- **差异**: +1
- **方法**: `len(open('MANIFEST.sha256').readlines())`
- **结论**: ❌ **FAIL** — 差 1 行。可能是文件被更新后未同步报告数字。

---

## 判定

| 状态 | 数量 | 项 |
|:---|:---|:---|
| ✅ PASS | 5 | #1, #2, #3, #5, #6 |
| ❌ FAIL | 2 | #4 (ICC), #7 (MANIFEST) |

**是否允许进入下一阶段**: **否** — ICC 0.783 是 C217 三层审（L-A/L-B/L-C）的核心证据之一，无法复现意味着该证据链断裂。在 ICC 被澄清或重新计算前，基于 ICC 的后续结论（如「来源间变异主导」「外部有效性限制」）均需重新评估。

**下一步建议**:
1. 提供 ICC 0.783 的原始计算脚本和数据子集
2. 澄清 MANIFEST.sha256 的实际行数（682 vs 683）
3. 若 ICC 确为 0.4919，则 C217 L-B/L-C 报告需修订

---

*本报告只包含 §2 核心数字核实。§1 阶段对照、§3 假数据排查、§4 措辞审计、§5 用户可决策性将在后续补充。*
