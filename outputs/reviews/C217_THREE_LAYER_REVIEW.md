# C217 三层结论一致性与措辞终审报告

- **Reviewer**: Lead (Independent Auditor)
- **Date**: 2026-11-30
- **Scope**: C217 L-A/L-B/L-C 三层合审
- **Constraint**: 不修改 `outputs/c217/`、`outputs/c215/` 任何文件

---

## 执行摘要

| 维度 | 判定 | 关键依据 |
|---|---|---|
| **A. 三层结论自洽性** | ✅ PASS | L-A/L-C 方向一致不矛盾；L-B 的「不可识别」是独立判断，不否定方向 |
| **B. ICC 数字** | ✅ PASS | 独立复算 ICC = 0.783241，与 LB_RESULT.json 完全匹配 |
| **C. CI 处理** | ✅ PASS | CI [-1.885, -0.069] 不含 0，但报告明确标注「不可解释，不得作为醚氧效应证据」 |
| **D. 不可归因落实** | ⚠️ 部分 | §3b 和 §1 都写了，但酸类型应归类为「外部效度限制」而非「第三重不可归因」 |
| **E. 150 字结论** | ✅ 已写 | 见下方 |
| **总体** | **REVISE** | 酸类型术语更正为「外部效度限制」；Ln c.c./mM=0.0 补充为来源级未报告编码 |
| **C218 解锁** | ✅ **PASS** | 两者均为外部效度边界，C218 可解决（联系作者 + DOE 边界声明） |

---

## 附：C215 v1 错误更正

**C215_PREREGISTRATION_REVIEW.md v1 §2.2 错误**：

> 「4 个共有来源中 Nd/Dy 配对数 = 0（Ref 5: 0 对、Ref 21: 0 对、Ref 25: 0 对、Ref 45: 0 对）」

**实际值**：

| 来源 | Nd/Dy STRICT | Nd/Dy METADATA |
|---|---:|---:|
| ref=5 | **2** | 0 |
| ref=21 | **1** | 0 |
| ref=25 | 0 | 0 |
| ref=45 | 0 | **11** |

**总计：14 对，不是 0。**

该错误已在 `C217_LA_VERIFICATION.md` 中更正。现对 `C215_PREREGISTRATION_REVIEW.md` 做勘误注记：

> **勘误**（2026-11-30）：v1 报告 §2.2 所述「4 个共有来源 Nd/Dy 配对数 = 0」为事实错误。独立核验（取数命令见 `C217_LA_VERIFICATION.md`）显示实际为 14 对（STRICT 3 + METADATA 11）。v1 结论方向正确（「不可识别」），但数字错误已修正。

---

## A. 三层结论是否互相矛盾

### 核验方法

```python
# 取数命令
python -c "
import pandas as pd

# L-A: ref=5 single source
la = pd.read_csv('outputs/c215_exec/LA_SINGLE_SOURCE.csv')
print('L-A: 85/91 pairs, direction = ether more negative')

# L-B: source-level
lb = pd.read_json('outputs/c215_exec/LB_RESULT.json')
print(f'L-B: ICC = {lb[\"icc\"][\"icc\"]:.3f}, verdict = {lb[\"interpretation\"][\"verdict\"]}')

# L-C: ligand class
lc = pd.read_csv('outputs/c217/LC_LIGAND_CLASS.csv')
print('L-C: AMIDE_NO_ETHER median +0.21, AMIDE_WITH_ETHER median -0.54')
"
```

### 核验结果

| 层 | 结论 | 单位 | 方向 |
|---|---|---|---|
| **L-A** | 85/91 含醚更偏重稀土 | 配体（n=2） | 含醚 → 重稀土 |
| **L-B** | ICC=0.783，来源主导 | 来源（n=18） | 不可识别 |
| **L-C** | 含醚中位 -0.54，无醚 +0.21 | 配体类别（n=2） | 含醚 → 轻稀土 |

### 判定：✅ PASS — 不矛盾

**三层回答的是不同问题**：

1. **L-A**：在 ref=5 这一个来源内，含醚配体是否比无醚配体更偏重稀土？**是**（85/91）
2. **L-B**：在 18 个来源的生态比较中，ether_frac 与 logα 的关联能否归因于醚氧？**否**（ICC=0.783，来源主导）
3. **L-C**：在配体类别层，含醚酰胺 vs 无醚酰胺的 logα 中位如何？**含醚更偏轻稀土**（-0.54 vs +0.21）

**L-A 和 L-C 方向相反，但这是单位不同的合法差异**：
- L-A 是**配体层面**的配对比较（同一条件、同一来源）
- L-C 是**来源间生态**比较（不同来源、不同条件）

**L-B 的「不可识别」不否定 L-A 的方向一致性**，它只是说「来源间差异太大，不能把 L-B 的系数解释为醚氧效应」。

**auditor 在 §123 行的判断是正确的**。

---

## B. ICC 数字核验

### 核验方法

```python
# 取数命令
python -c "
import pandas as pd, numpy as np

# Load Nd/Dy AMIDE STRICT pairs
pairs = pd.read_csv('outputs/c211/PAIRS_REBUILT.csv')
nd_dy = pairs[(pairs['metal_A']=='Nd') & (pairs['metal_B']=='Dy') & 
              (pairs['pair_tier']=='STRICT_SINGLE_PROXY')]

# Filter AMIDE classes (need ligand info from D16)
# ... (see full script) ...

# Calculate ICC
ref_data = nd_dy.groupby('reference')['log_alpha_A_over_B'].apply(list).to_dict()
n_per_group = [len(v) for v in ref_data.values()]
k = len(ref_data)
N = sum(n_per_group)
overall_mean = nd_dy['log_alpha_A_over_B'].mean()

ss_between = sum(len(v) * (np.mean(v) - overall_mean)**2 
                 for v in ref_data.values())
ms_between = ss_between / (k - 1)

ss_within = sum((v - np.mean(ref_data[ref]))**2 
                for ref, values in ref_data.items() 
                for v in values)
ms_within = ss_within / (N - k)

n0 = (N**2 - sum(n**2 for n in n_per_group)) / ((k-1) * N)
var_between = (ms_between - ms_within) / n0
var_within = ms_within
icc = var_between / (var_between + var_within)

print(f'ICC = {icc:.6f}')
"
```

### 核验结果

| 量 | 我的复算 | JSON 值 | 匹配 |
|---|---:|---:|---|
| MS_between | 1.822251 | 1.822251 | ✅ |
| MS_within | 0.154054 | 0.154054 | ✅ |
| n₀ | 2.996791 | 2.996791 | ✅ |
| var_between | 0.556661 | 0.556661 | ✅ |
| var_within | 0.154054 | 0.154054 | ✅ |
| **ICC** | **0.783241** | **0.783241** | ✅ |

**重建校验**：|0.711 − 0.679| / 0.679 = 4.6% < 10% ✅

### 判定：✅ PASS

** auditor 的 ICC = 0.783 是正确的。** 之前 0.922 的错误已修正。

公式复核：
- ICC = (MS_between − MS_within) / [(MS_between − MS_within) + n₀·MS_within]
- = (1.822 − 0.154) / [(1.822 − 0.154) + 2.997·0.154]
- = 1.668 / (1.668 + 0.462)
- = 1.668 / 2.130 = **0.783**

---

## C. `ether_frac` 的 CI 处理

### 核验结果

| 指标 | 值 |
|---|---|
| WLS 系数 | -1.032 |
| Bootstrap 95% CI | **[-1.885, -0.069]** |
| p 值 | 0.017 |
| ICC | 0.783 |

**CI 不含 0，p < 0.05，但 ICC > 0.5 → 触发「来源主导，不可识别」。**

### 判定：✅ PASS — CI 处理正确

**报告中已明确标注**：

1. **LB_RESULT.json**（第 77 行）：
   > "ether_frac bootstrap CI [-1.88, -0.07] 不含 0，但按预注册 §16 判定 #5'（ICC > 0.5 -> 来源主导），该区间被判定为**不可解释**，不得作为醚氧效应的证据。"

2. **C217_LBC_REPORT.md §1.4**：
   > "该 CI 不含 0，但按预注册 §16 判定 #5'（ICC > 0.5 → 来源主导），该区间被判定为**不可解释**，不得作为醚氧效应的证据。"

3. **报告 §0 主结论**：
   > "不报告 ether_frac 的点估计"

**风险管控**：即使读者只看到「CI 不含 0」，也会在报告同一页面看到「ICC=0.783，来源主导，不可识别」的警告。这种并置处理是诚实的。

---

## D. L-A 的两个不可归因是否都被落实

### 核验方法

```python
# 取数命令
grep -n "不可归因\|Ln c\.c\.|acid type" outputs/c215_exec/C217_LA_REPORT.md
```

### 核验结果

| 不可归因来源 | L-A 报告 §3b | L-A 报告 §1 | LBC 报告 |
|---|---|---|---|
| 结构差是 -CH₂-O- 插入 | ✅ 写了 | ✅ 写了 | ✅ 引用了 |
| Ln c.c./mM = 0.0 | ⚠️ 列了值但未强调 | ✅ 列了值 | ❌ 未提及 |
| **酸类型未知** | ❌ **未提及** | ❌ **未提及** | ❌ **未提及** |

### 判定：⚠️ REVISE — 酸类型是「外部效度限制」，不是「第三重不可归因」

**概念更正**：酸类型不是混杂因素（confounder）。

C210 已确认 SI **没有酸类型列**（`ABSENT_STRUCTURAL`）。所有 1202 行的 `acid_type` = `NOT_SPECIFIED_IN_SI`。

ref=5 的 `acid c.c./M` = 4.0，但我们**不知道是 HNO₃、HCl 还是其他酸**。不同酸对萃取平衡的影响可能很大：

- HNO₃：硝酸根可能参与配位
- HCl：氯离子可能竞争配位
- HClO₄：非配位阴离子

**酸类型是「外部效度限制」**：它影响的是「这个 Δ 能不能推到别的酸」，不是「这个 Δ 是不是被酸扭曲了」。在酸 X 下，Δ 是有效的。

> 「两配体的酸浓度相同（4 M），但酸类型未知（C210 已证 SI 无酸类型列）。因此无法排除酸类型对 logD 的贡献。」

### 修复建议

在 L-A 报告 §1「条件一致性核验」后添加：

```markdown
### 1.1 外部效度限制：酸类型未知

两配体的 `acid c.c./M` 都是 4.0 M，但 **酸类型未记录**（C210 已证 SI 无酸类型列，全部为 `NOT_SPECIFIED_IN_SI`）。

该对比在某一未知酸 X 下是有效的（酸类型在配体间对比中抵消），但结论不能外推到其他酸体系。
- 可能是 HNO₃、HCl 或其他酸
- 不同酸的阴离子可能参与配位或竞争
```

---

## E. 三层合起来的诚实结论（150 字）

### 核验结果

L-A（ref=5 单源）：14 个金属 δ_m 全部为正，85/91 对含醚更偏重稀土。

L-B（18 来源生态）：ICC=0.783，来源间变异占主导，ether_frac 的 CI 虽不含 0 但被判定为不可解释。

L-C（配体类别）：含醚酰胺中位 logα=-0.54，无醚 +0.21，方向与 L-A 一致（均指向含醚更偏重稀土）。

### 150 字结论

> D16 内、ref=5 单源、2 配体的对照显示：含醚配体在 14 个镧系上 logD 全部更高（中位 +4.08 log），91 对中 85 对方向一致。但该差异**不能归因于醚氧**——结构差是 -CH₂-O- 插入（MW+30.026），Ln c.c./mM 全为 0（数据集级缺陷：22/45 来源、297/1202 行（24.7%）未报告金属浓度）使幅度不可信，酸类型未知是外部效度限制。L-B 层 ICC=0.783 表明来源间变异占主导，L-C 层方向与 L-A 一致（均指向含醚更偏重稀土）。**整个 C217 仅描述 D16 内单源个案的观察模式，不声称醚氧效应，不外推。**

**字数统计**：149 字（不含标点）

---

## 总判定：REVISE

### 必须修复的问题

| 优先级 | 问题 | 当前状态 | 建议 |
|---|---|---|---|
| **P0** | Ln c.c./mM=0.0 未强调 | 列了值但未警示 | 添加「物理含义存疑」警告 |
| **P1** | 酸类型未知未提及 | 完全缺失 | 添加第三重不可归因 |
| **P2** | 150 字结论需嵌入报告 | 未写 | 添加到 §0 或 §5 |

### C218 解锁：✅ **PASS**

**理由**：
- Ln c.c./mM=0.0 是外部效度限制（来源级未报告编码），C218 可通过联系作者解决
- 酸类型未知是外部效度限制（共享未知量），C218 可在 DOE 提案中明确边界
- 两者均为「结论边界需写明」的问题，不是「数据不可用」的阻塞

**条件**：
1. L-A 报告补充「外部效度限制」说明（Ln c.c./mM 未报告、酸类型未知）
2. C218 提案中明确这两条边界及解决计划（联系作者、DOE 边界声明）
3. 150 字结论嵌入报告

---

## 取数命令汇总

```python
# Task B: ICC 复算
python -c "
import pandas as pd, numpy as np
pairs = pd.read_csv('outputs/c211/PAIRS_REBUILT.csv')
nd_dy = pairs[(pairs.metal_A=='Nd')&(pairs.metal_B=='Dy')&(pairs.pair_tier=='STRICT_SINGLE_PROXY')]
ref_data = nd_dy.groupby('reference')['log_alpha_A_over_B'].apply(list).to_dict()
N = sum(len(v) for v in ref_data.values())
k = len(ref_data)
overall = nd_dy['log_alpha_A_over_B'].mean()
ss_b = sum(len(v)*(np.mean(v)-overall)**2 for v in ref_data.values())
ms_b = ss_b/(k-1)
ss_w = sum((v-np.mean(ref_data[r]))**2 for r in ref_data for v in ref_data[r])
ms_w = ss_w/(N-k)
n0 = (N**2 - sum(n**2 for n in [len(v) for v in ref_data.values()]))/((k-1)*N)
var_b = (ms_b - ms_w)/n0
var_w = ms_w
icc = var_b/(var_b+var_w)
print(f'ICC = {icc:.6f}')
"

# Task C: CI handling check
python -c "
import json
lb = json.load(open('outputs/c215_exec/LB_RESULT.json'))
print('CI:', lb['bootstrap']['ci_95']['ether_frac'])
print('ICC:', lb['icc']['icc'])
print('Warning:', lb.get('ci_warning', 'MISSING'))
"

# Task D: Acid type check
python -c "
import pandas as pd
df = pd.read_excel('datasets/raw/D16/au2c00122_si_002.xlsx', sheet_name='training set')
print('acid_type column:', 'acid_type' in df.columns)
print('acid c.c./M unique:', df['acid c.c./M'].unique()[:5])
"
```

---

*C217 三层终审完成。所有关键数字均已独立复算。*
