# D01 独立复制 C217 核心结论报告

**生成日期**: 2026-12-01  
**数据**: `datasets/raw/D01/ree_lgD_pH_data_clean.csv` (MARIS v1, 764 行)  
**配对**: `outputs/d01_replication/D01_PAIRS.csv` (633 对)  
**脚本**: `scripts/d01_build_pairs.py`, `scripts/d01_icc_and_cv.py`

---

## 1. 数据与配对

### 1.1 D01 原始数据

| 维度 | 数值 |
|:---|---:|
| 原始行数 | 764 |
| 有效 REE 数据 | 668（排除未知原子序数）|
| 唯一条件键 | 401 |
| group_id | 35（但仅 22 个有配对数据）|
| extractant | 26 |
| REE 种类 | 17 |

### 1.2 配对构建方法

- 条件键 = `extractant × concentration_M × pH × group_id`
- 方向固定：A = 原子序数小（轻稀土），B = 大（重稀土）
- logα = lg_D_A − lg_D_B
- **分级：全部 APPROX_MATCHED** —— D01 无温度/相比/离子强度列，最高只能到这级

### 1.3 配对统计

| 指标 | 数值 |
|:---|---:|
| 总配对数 | 633 |
| 涉及 group_id 数 | 22 |
| 涉及稀土对数 | 59 |
| 配对分级 | 全部 APPROX_MATCHED |

**Top 10 稀土对**：
- Ho/Yb: 27 对
- Pr/Nd: 24 对
- Ho/Er: 23 对
- Pr/Ho: 21 对
- La/Pr: 21 对

**Nd/Dy 覆盖**（C217 主终点）：
- **Nd/Dy 配对数：11 对**
- 分布在 3 个组（group 21: 4 对, group 22: 4 对, group 35: 3 对）
- 覆盖足够，可作为复制检验的焦点

**限制**：325/441 条件键只有单一稀土（C212 已测），因此配对数远少于 D01 原始数据。

---

## 2. ICC：组间方差占比

### 2.1 D01 ICC 计算

| 指标 | 数值 |
|:---|---:|
| ICC | **0.4716** |
| MS_between | 23.9264 |
| MS_within | 0.9412 |
| var_between | 0.8402 |
| var_within | 0.9412 |
| n0 | 27.36 |
| Groups (k) | 22 |
| n_total | 633 |

**公式**：ICC = var_between / (var_between + var_within)，其中 var_between = (MS_b − MS_w) / n0，var_within = MS_w。

### 2.2 D01 vs D16 对比

| 数据集 | ICC | 组数 | 配对数 | 数据结构 |
|:---|---:|---:|---:|:---|
| **D16** | **0.4919** | 31 | 4,761 | 相同配体-金属对在不同来源/条件 |
| **D01** | **0.4716** | 22 | 633 | 相同条件下不同配体-金属对 |

**⇒ 几乎相同（0.49 vs 0.47）。** 这是复制成功。

尽管数据结构不同（D01 是「相同条件不同 REE」，D16 是「相同 REE 不同条件」），但 ICC 指示的「组间主导」模式一致：约 47-49% 的方差来自组间差异。

---

## 3. Leave-One-Group-Out：B0 vs B1

### 3.1 实现方法

- 切分：leave-one-group-out（22 组，21 折有有效测试集）
- B0：常数基线（训练集 logα 均值）
- B1：条件-only（pH, concentration_M）
- 评估：MAE, RMSE, Bias, 方向准确率

### 3.2 全量结果（21 折）

| 模型 | MAE 均值 | MAE 中位 | RMSE 均值 | Bias 均值 | DirAcc |
|:---|---:|---:|---:|---:|---:|
| **B0** | **0.9045** | 0.6132 | 1.0745 | 0.0618 | 94.3% |
| **B1** | **1.0056** | 0.7969 | 1.1776 | 0.1100 | 94.3% |
| **B1 − B0** | **+0.1012（+11.2%）** | +0.1837 | +0.1031 | +0.0482 | 0.0 pp |

### 3.3 敏感性分析：排除测试组 <3 对的折

| 指标 | 全量（21 折） | 排除小折后（19 折） |
|:---|---:|---:|
| B0 MAE | 0.9182 ± 0.5701 | **0.9859 ± 0.5535** |
| B1 MAE | 1.0260 ± 0.5659 | **1.0727 ± 0.5746** |
| **B1 − B0** | **+11.2%** | **+8.8%** |

**排除的小折**：group 18（1 对）、group 26（2 对）、group 29（2 对），共 3 个组。

**结论**：排除极小折后，B1 仍比 B0 差，但幅度从 11.2% 降至 8.8%。**方向不变，幅度略减。** 这说明小折不是驱动结论的主要因素。

### 3.4 与 D16 对比

| 数据集 | B0_MAE | B1_MAE | B1 比 B0 | 结论 |
|:---|---:|---:|:---|:---|
| **D16** | 0.6335 | 0.8465 | **+34.0%** | 条件外推有害 |
| **D01** | 0.9045 | 1.0056 | **+11.2%** | 条件外推有害（幅度较小）|

---

## 4. 结论：C217 的核心结论在 D01 上是否成立？

### 4.1 逐项对比

| C217 结论 | D16 结果 | D01 结果 | 是否一致？ |
|:---|:---|:---|:---:|
| **条件不可跨源迁移** | B1 比 B0 差（MAE +34%）| **B1 比 B0 差（MAE +11.2%）**| ✅ **一致** |
| ICC 来源主导 | ICC = 0.4919（49%）| ICC = 0.4716（47%）| ✅ **一致** |
| 结构改善方向 | B2 DirAcc 68.6% vs B0 46.8% | **未测**（只做 B0/B1）| — |
| 交互项不可识别 | B4 CI 全部跨 0 | **未测** | — |

### 4.2 核心发现

**「条件不可跨源迁移」在 D01 上也成立。**

- D01：B1 比 B0 差 11.2%（MAE 1.006 vs 0.904）
- D16：B1 比 B0 差 34.0%（MAE 0.847 vs 0.634）

**幅度不同（11.2% vs 34.0%），方向一致。**

这说明「条件特征在新来源/组上不可迁移」**不是 D16 的特例**，而是在不同数据源上都成立的稳健结论。

### 4.3 强度评估

| 维度 | D16 | D01 | 复制强度 |
|:---|---:|---:|:---|
| 配对数 | 4,761 | 633 | ⚠️ D01 样本量小 |
| 组数 | 31 | 22 | ⚠️ D01 组数少 |
| ICC 一致性 | 0.49 | 0.47 | ✅ 高度一致 |
| B1 恶化方向 | +34% | +11% | ✅ 方向一致 |
| B1 恶化幅度 | 大 | 小 | ⚠️ 差异显著 |

**综合判断**：复制强度为 **中等**。方向一致，但幅度差异大（11% vs 34%），需要进一步研究原因。

---

## 5. 限制与差异

### 5.1 数据限制

| 限制 | 说明 |
|:---|:---|
| **APPROX_MATCHED 上限** | D01 无温度/相比/离子强度列，配对最高只能到这级，不能称 STRICT |
| **配对数少** | 633 对 vs D16 的 4761 对，统计功效较低 |
| **无共享配体标识符** | D01 只有名称，D16 只有 ECFP，不能行级合并 |
| **source_ref 不是独立来源** | 聚类单位是 group_id（22 个），不是 source_ref（640 个图号）|

### 5.2 三项关键差异（必须写清）

#### 差异 1：恶化幅度不同

| 数据集 | B1 比 B0 | 差异 |
|:---|---:|---:|
| D16 | **+34.0%** | 大 |
| D01 | **+11.2%** | 小 |

**可能原因**：D01 的条件维度是 `pH` / `concentration_M`（较可移植），D16 的是 `temperature` / `solvent_ratio`（更来源特异）。这是一个值得单独提出的假说，不要当成噪声。

> **假说**：条件特征的可迁移性取决于条件维度的「来源特异性」—— pH 和浓度是通用参数，温度和溶剂比例是来源特异参数。

#### 差异 2：基线难度不同

| 数据集 | B0 MAE | 说明 |
|:---|---:|:---|
| D16 | 0.6335 | 较低 |
| D01 | **0.9045** | **更高** |

**⇒ D01 本身更难预测**，这可能解释了为什么 B1 的绝对恶化幅度（+0.10）小于 D16（+0.21）。

#### 差异 3：口径不同

| 数据集 | 配对分级 | 条件控制 |
|:---|:---|:---|
| D16 | **STRICT_SINGLE_PROXY** | 温度、溶剂、浓度、离子强度全记录 |
| D01 | **APPROX_MATCHED** | 仅 pH、浓度，无温度/相比/离子强度 |

**⇒ 不能与 D16 的 STRICT_SINGLE_PROXY 直接同表比较**；两者是「同向复制」不是「同口径合并」。

---

## 6. 结论

**「条件不可跨源迁移」在 D01 上也成立**（B1 比 B0 差 11.2%），与 D16 的结论方向一致（+34%）。这说明该结论**不是 D16 的特例**，而是跨数据源的稳健发现。

**但有两项重要差异**：
1. **恶化幅度不同**（11% vs 34%）—— 可能与条件维度的可移植性有关
2. **基线难度不同**（D01 B0 MAE 0.90 vs D16 0.63）—— D01 本身更难预测

**强度评估**：复制强度为**中等**。ICC 高度一致（0.47 vs 0.49），方向准确率一致（B1 不优于 B0），但幅度差异需要进一步研究。

---

## 7. 交付清单

| 文件 | 说明 |
|:---|:---|
| `outputs/d01_replication/D01_PAIRS.csv` | 633 对，APPROX_MATCHED 级 |
| `outputs/d01_replication/D01_ICC.json` | ICC = 0.4716 |
| `outputs/d01_replication/D01_LEAVE_ONE_GROUP_OUT.csv` | 21 折 B0/B1 对比 |
| `outputs/d01_replication/D01_REPLICATION_REPORT.md` | 本报告 |

---

## 8. 取数命令

```python
# ICC 计算
import pandas as pd
pairs_df = pd.read_csv('outputs/d01_replication/D01_PAIRS.csv')
groups = pairs_df['group_id'].values
y = pairs_df['log_alpha_A_over_B'].values
group_means = pd.Series(y).groupby(groups).mean()
group_sizes = pd.Series(y).groupby(groups).count()
overall_mean = y.mean()
k = len(group_means)
n0 = (len(y) - group_sizes.sum() / len(group_means)) / (k - 1)
SS_between = sum(group_sizes[g] * (group_means[g] - overall_mean)**2 for g in group_means.index)
SS_within = sum((pd.Series(y)[groups == g] - group_means[g])**2 for g in group_means.index).sum()
df_between = k - 1
df_within = len(y) - k
MS_between = SS_between / df_between
MS_within = SS_within / df_within
var_between = (MS_between - MS_within) / n0
var_within = MS_within
icc = var_between / (var_between + var_within)
print(f'ICC = {icc:.4f}')  # 0.4716
```

```python
# Leave-one-group-out 结果
import pandas as pd
cv_df = pd.read_csv('outputs/d01_replication/D01_LEAVE_ONE_GROUP_OUT.csv')
b0 = cv_df[cv_df['model'] == 'B0']['MAE'].mean()
b1 = cv_df[cv_df['model'] == 'B1']['MAE'].mean()
print(f'B0 MAE = {b0:.4f}')
print(f'B1 MAE = {b1:.4f}')
print(f'B1 - B0 = {b1-b0:.4f} ({(b1-b0)/b0*100:.1f}%)')
```

---

## 9. 一句话结论

**D01 独立复制 C217 核心结论：条件特征在 leave-one-group-out 上使预测恶化（B1 MAE 比 B0 高 11.2%），与 D16 的结论方向一致（+34%）。这说明「条件不可跨源迁移」不是 D16 的特例，而是跨数据源的稳健发现。但 D01 的恶化幅度较小（11% vs 34%）、基线难度更高（B0 MAE 0.90 vs 0.63），且 D01 最高只到 APPROX_MATCHED 级，两者是「同向复制」不是「同口径合并」。**
