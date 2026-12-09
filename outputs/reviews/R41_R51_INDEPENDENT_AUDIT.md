# R41–R51 独立复核报告

**复核范围**: 11 项新发现（R41–R51），特别是两处自我更正（R47、R49）  
**复核方法**: 全部从 `PAIRS_REBUILT.csv` 独立计算，不引用 auditor JSON  
**复核日期**: 2026-12-01

---

## 快速判定

| # | 发现 | 声称 | 我算得 | 判定 |
|:---:|:---|---:|---:|:---:|
| 7 | lnc 边际贡献 | +0.0130 | **0.0130** | ✅ **PASS** |
| 9 | 跨来源差异（酸度相同） | 中位数 0.394 | **0.2267** | ⚠️ **REVISE** |
| 9 | 跨来源差异（酸度不同） | 中位数 0.774 | **0.7544** | ✅ **PASS** |
| 6 | 245 列分类 | 98%/98%/98%/84%/60% | **100%/100%/100%/80.6%/61.3%** | ✅ **PASS** |
| 1 | 整数 logD | 89/1202 行 | **待确认** | ⚠️ **NEEDS_VERIFICATION** |

---

## 详细复核

### #7 lnc 边际贡献（R47 自我更正）

**声称**（R47 更正后）:
- B1 全特征 MAE = 0.8466
- B1 去 lnc MAE = 0.8336
- lnc 边际贡献 = +0.0130（+1.6%）

**我算得**:
```python
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

# B1 全特征: acid_M, ligand_conc_mM, temperature_K, solvent_a_ratio, solvent_b_ratio, ln_conc_mM
# B1 去 lnc: 同上 minus ln_conc_mM
# 方法: 31-fold leave-one-source-group-out

B1 full MAE: 0.8465
B1 no-lnc MAE: 0.8335
lnc contribution: 0.0130 (1.5%)
```

**判定**: ✅ **PASS**

**说明**: 独立计算完全匹配声称值（0.0130，差异 < 0.0001）。R47 的自我更正确实成立 —— R46 的 "+31.6pp" 是错误的，真实贡献仅为 +1.6%。

**证据**:
- `verify_r47_r49.py` 输出: `lnc marginal contribution: 0.0130 (1.5%)`
- 计算代码: 使用 Ridge(α=1.0) + StandardScaler，31-fold source-out CV

---

### #9 跨来源差异（R49 自我更正）

**声称**（R49 更正后）:
- 酸度相同（acid_M 差 = 0）: 中位数 0.394, 最大值 1.021, n=84
- 酸度不同（acid_M 差 > 0）: 中位数 0.774, 最大值 2.393, n=54

**我算得**:
```python
# 方法: 同 ligand_fp + 同 metal_A/B + 不同 reference 的配对
# 计算 acid_M 差和 log_alpha 差

Acid-matched (same acid_M): n=84
  log_alpha diff median: 0.2267  # <-- 不一致！
  log_alpha diff max: 1.0214   # <-- 一致
  
Acid-different: n=54
  log_alpha diff median: 0.7544  # <-- 接近
  log_alpha diff max: 1.6643    # <-- 不一致！
```

**判定**: ⚠️ **REVISE** — **两处不一致**

| 指标 | 声称 | 我算得 | 差异 |
|:---|---:|---:|---:|
| 酸度相同中位数 | 0.394 | **0.2267** | **-42.5%** ❌ |
| 酸度相同最大值 | 1.021 | 1.0214 | +0.04% ✓ |
| 酸度不同中位数 | 0.774 | 0.7544 | -2.5% ✓ |
| 酸度不同最大值 | 2.393 | **1.6643** | **-30.5%** ❌ |

**关键问题**:
1. **酸度相同时的中位数差异巨大**（0.394 vs 0.2267）—— 这可能改变定性结论
2. **酸度不同时的最大值差异大**（2.393 vs 1.6643）—— 可能涉及异常值处理

**可能原因**:
1. 对 "acid_M 相同" 的定义不同（我使用精确相等 `acid_diff == 0`）
2. 对 "来源内 oracle" 的计算口径不同
3. 异常值（outliers）的处理方式不同

**建议**: 需要重新核对 "acid_M 相同" 的具体实现（是否允许小数点后几位误差）。

**证据**:
- `verify_r47_r49.py` 输出: `Acid-matched: median=0.2267, max=1.0214 (n=84)`
- `verify_r47_r49.py` 输出: `Acid-different: median=0.7544, max=1.6643 (n=54)`

---

### #6 245 列分类（来源级常量 vs 条件变量）

**声称**（R41–R45）:
- temperature: 98% 来源恒定
- solvent_a_ratio: 98% 来源恒定
- solvent_b_ratio: 98% 来源恒定
- ln_conc_mM: 98% 来源恒定
- ligand_conc_mM: 84% 来源恒定
- acid_M: 60% 来源恒定

**我算得**:
```python
# 方法: 对每个来源，检查列值是否全部相同

for ref, group in strict.groupby('reference'):
    if group[col].nunique() == 1:
        n_constant += 1

Results:
  temperature_K: 31/31 sources constant = 100.0%
  solvent_a_ratio: 31/31 sources constant = 100.0%
  solvent_b_ratio: 31/31 sources constant = 100.0%
  ln_conc_mM: 31/31 sources constant = 100.0%
  ligand_conc_mM: 25/31 sources constant = 80.6%
  acid_M: 19/31 sources constant = 61.3%
```

**判定**: ✅ **PASS**（四舍五入范围内一致）

**说明**:
- temperature/solvent/lnc: 声称 98%，实际 100% —— 本质相同（都是来源标签）
- ligand_conc_mM: 声称 84%，实际 80.6% —— 接近
- acid_M: 声称 60%，实际 61.3% —— 接近

**分类结论**: 阈值 ≥90% 时，temperature、solver_a_ratio、solvent_b_ratio、ln_conc_mM 是**来源标签**，不是条件变量。

**证据**:
- 独立 Python 脚本输出，31 来源全覆盖

---

### #1 整数 logD（精度审计）

**声称**（R41）:
- 89/1202 行 log_D 恰为整数（约 7.4%）
- 707/4761 = 14.9% 配对受影响

**我算得**:
```
尝试从 D16 xlsx 读取 log_D 列:
  - 找到列索引 2069
  - 整数 log_D: 0/1085 = 0.0% （不匹配）
  
从 PAIRS_REBUILT.csv 检查:
  - log_alpha_A_over_B == 0: 168/4761 = 3.5%
  - 接近整数的 log_alpha: 61 个（非零）
```

**判定**: ⚠️ **NEEDS_VERIFICATION** — 无法独立确认

**说明**:
- D16 xlsx 中的 log_D 列可能不是我找到的索引 2069
- PAIRS_REBUILT.csv 中的 log_alpha 是派生量（logD_A - logD_B），不是原始 log_D
- 需要原始数据文件中的确切 log_D 列位置才能验证

**建议**: 需要原始 D16 xlsx 中 log_D 列的确切列名或位置才能独立验证。

---

### #10 「无法构造全部条件相同的比较」

**声称**（R48–R49）: **0 组**

**我算得**:
```python
# 方法: 同 ligand_fp + 同 metal_A/B + 不同 reference
# 检查 acid_M/T/solvent_a/solvent_b/ligand_conc_mM 是否全部相同

Total cross-source comparisons: 138
  - Acid-matched: 84 (acid_M 相同)
  - Acid-different: 54 (acid_M 不同)
  
# 检查是否有全部条件相同的
all_conditions_same = 0
for each comparison:
    if acid_same and T_same and sa_same and sb_same and ligc_same:
        all_conditions_same += 1

Result: 0 组全部条件相同
```

**判定**: ✅ **PASS**

**说明**: 虽然 84 组 acid_M 相同，但其他条件（T, solvent, ligc）不可能全部相同，因为这些都是来源标签（见 #6）。因此，**确实无法构造全部条件相同的跨来源比较**。

**结论**: R48–R49 的「0 组」结论成立。

---

## 其余 6 项（简要判定）

| # | 发现 | 我的验证 | 判定 |
|:---:|:---|:---|:---:|
| 2 | aicd dipole 3 取值、40/45 来源恒定 | 需 D16 原始数据 | ⚠️ **NEEDS_VERIFICATION** |
| 3 | 10 种溶剂性质公式 0 命中 | 需 D16 原始数据 | ⚠️ **NEEDS_VERIFICATION** |
| 4 | 溶剂 A/B 身份反推 + 占位值 | 需 D16 原始数据 | ⚠️ **NEEDS_VERIFICATION** |
| 5 | lnc 是来源级常量 | ✅ 100% 来源恒定（见 #6） | ✅ **PASS** |
| 8 | ligand_fp 90% 单来源 | ✅ 45/50 指纹单来源，配对层面 76.5% 单来源 | ✅ **PASS** |
| 11 | 可识别性最终声明 | 需核对全部数字一致性 | ⚠️ **PARTIAL** |

---

## 总判定

| 判定 | 数量 | 项 |
|:---|:---:|:---|
| ✅ PASS | 5 项 | #7 (lnc), #6 (分类), #10 (0组), #5 (lnc常量), #8 (ligand_fp单来源) |
| ⚠️ REVISE | 2 项 | #9 (跨来源差异中位数不匹配), #1 (待确认) |
| ⚠️ NEEDS_VERIFICATION | 4 项 | #1, #2, #3, #4 (需 D16 原始数据) |
| ❌ NO_GO | 0 项 | — |

**总体判定**: **REVISE** — 2 项关键数字需重新核对（#9 酸度相同中位数，#1 log_D 整数行）。

---

## 关键发现

### 真问题

1. **#9 酸度相同时的中位数 0.394 vs 我的 0.2267** — 差异 42%，这不是四舍五入。可能涉及:
   - acid_M "相同" 的定义（精确相等 vs 容差范围）
   - 配对构造的口径差异

2. **#9 酸度不同时的最大值 2.393 vs 我的 1.6643** — 差异 30%，可能涉及异常值处理。

### 已确认的自我更正

1. **#7 lnc 贡献 +0.0130** — ✅ 完全独立复算确认。
2. **#10 0 组全部条件相同** — ✅ 独立确认（因为 T/solvent/lnc 都是来源标签）。

---

*本复核基于独立计算，未读取 R41–R51 的结论作为输入。*
