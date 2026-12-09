# C210 — P04 数据语义审计（SCHEMA_SEMANTICS_AUDIT）

- 阶段：v2.1 第一波 / C210（P0）
- 执行：Lead（Research Director）
- 日期：2026-11-30
- 被审对象：`scripts/p04_build_db.py`、`scripts/p04_pairs.py`、`outputs/p04/db/*.csv`、`outputs/p04/PAIRS.csv`
- 原始数据：`datasets/raw/D16/au2c00122_si_002.xlsx`（SHA-256 `e0e5df5a…`，**本审计未修改**）
- 机器可读证据：[`FIELD_MAPPING.csv`](FIELD_MAPPING.csv) · [`IMPACTED_RECORDS.csv`](IMPACTED_RECORDS.csv) · [`C210_EVIDENCE.json`](C210_EVIDENCE.json) · [`DUPLICATE_ROW_ANALYSIS.md`](DUPLICATE_ROW_ANALYSIS.md)

---

## 0. 结论摘要

v2.1 交接包点名的三个疑点**全部成立**，另外**新发现 3 个 P04 自身缺陷**，其中 1 个是我（Lead）此前未察觉的 **off-by-one 编程错误**。

| 编号 | 风险 | 严重度 | 状态 | 影响面 |
|---|---|---|---|---|
| **R-01** | `volume ratio of solvent a/b` 被误映射为 `phase_ratio_O_A` | **P0** | ✅ 已实证 | 全部 1202 行 |
| **R-02** | `Ln c.c./mM` 未进入条件键 | **P0**（结构性） | ✅ 已实证 | 键定义；当前 0 冲突 |
| **R-03** | 偶数样本用上中位数而非 `statistics.median` | **P0** | ✅ 已实证 | 82 组 / 374 个配对，最大 Δ **1.33** log |
| **R-04** | **ECFP 指纹 off-by-one**：`range(1,2049)` 应为 `range(0,2048)` | **P0** | ✅ **本次新发现** | 配体身份；修正后 93 个指纹（原 95） |
| **R-05** | 同键同金属重复行靠 `aicd dipole` 区分，含义未知 | **P0** | ⚠️ 部分 BLOCKED | 90 个重复组 |
| **R-06** | 溶剂 A/B 身份未进键（可从描述符反查） | P1 | ✅ 已实证 | 1140/1202 行可识别 A |

> **没有任何一项可以留到 C215 之后。** 这些都会改变配对集合与标签值，必须在 C211 重建前修完。

---

## 1. 疑点 1（R-01）：溶剂 A/B 组成比 ≠ O/A 两相体积比

### 1.1 实证

对全部 1202 行（training 1085 + validation 117）统计 `volume ratio of solvent a` + `volume ratio of solvent b`：

| solvent a | solvent b | 和 | 行数 |
|---:|---:|---:|---:|
| 10 | 0 | **10** | 842 |
| 7 | 3 | **10** | 164 |
| 5 | 5 | **10** | 73 |
| 9 | 1 | **10** | 3 |
| 3 | 7 | **10** | 3 |

**和恒为 10，无一例外（1202/1202）。**

### 1.2 语义判定

两列之和恒定为 10，意味着它们描述的是**同一个有机相内部两种溶剂的体积组成**（以 10 份为基准），即"有机相里 A 占几份、B 占几份"。

而 O/A 是**有机相总体积 ÷ 水相总体积**，是两个相之间的比值，与有机相内部组成**完全无关**。

| | 溶剂 A/B 组成比 | O/A 相体积比 |
|---|---|---|
| 参考系 | 有机相内部 | 有机相 ↔ 水相之间 |
| 约束 | A+B = 10（恒和） | 无恒和约束 |
| 量纲 | 体积份（无量纲） | 体积/体积（无量纲，但物理意义不同） |
| SI 是否有此列 | ✅ 有 | ❌ **没有** |

**三者缺一即非同义。这里是「参考系不同」+「约束不同」，判定为 MISMATCH。**

### 1.3 影响

- `Condition.phase_ratio_O_A` 字段：**1202 行全部写入了错误的值**（形如 `10:0`、`7:3`）
- 该字段参与了 D16 的条件键 → 键本身语义错误
- 下游：`p04_pairs.py` 的 `same_condition_key` 标注、`RAW_DATA_CATALOG.md` 的"相比 0% 缺失"结论**全部错误**

> **这是最严重的一项**：它把「SI 没有 O/A」伪装成了「O/A 覆盖率 100%」。
> P04 报告里"D16 相比缺失率 0%"的说法**必须撤回**。

### 1.4 修复建议

1. `Condition.phase_ratio_O_A` → **全部置 NULL**，`missing_reason` 记 `ABSENT_STRUCTURAL: SI 无 O/A 列`
2. 新增两列（或写入 `Experiment`）：`organic_solvent_a_ratio`、`organic_solvent_b_ratio`（单位：体积份/10）
3. 条件键中保留 A/B 组成比，**但不得命名为 O/A**
4. 任何需要 O/A 的公式（如 $E=\frac{D(O/A)}{1+D(O/A)}$）**对 D16 不可用**

---

## 2. 疑点 2（R-02）：金属初始浓度未进入条件键

### 2.1 实证

按 P04 现有键（`ref × 配体指纹 × 配体浓度 × 酸浓度 × T × solvent a × solvent b`）分组，检查同一键下 `Ln c.c./mM` 是否有多个取值：

| 工作表 | 键数 | 键下存在多个金属浓度的键数 |
|---|---:|---:|
| training set | 92 | **0** |
| validation set | 43 | **0** |

**当前数据恰好没有冲突。**

### 2.2 判定：仍然是 P0

「当前数据无冲突」**不等于**「键定义正确」。这是**结构性缺陷**：

- 若换一批 SI 数据，同键不同金属浓度会立刻导致错误合并
- 更根本的是：**金属初始浓度是萃取平衡的热力学变量**（影响负载、活度、乃至 D 本身）。
  两个金属浓度不同的实验，即使其他条件全同，也**不是同一个条件**
- v2.1 架构 §3 明确要求 `Condition` 含"每个金属浓度"

### 2.3 修复建议

条件键加入 `metal_initial_concentration`。这会增加键数（配对数量会变），属于 C211 的重建范围。

---

## 3. 疑点 3（R-03）：偶数样本的中位数算法

### 3.1 实证

P04 的 `p04_pairs.py` 用 `sorted(v)[len(v)//2]`。对偶数样本，这返回**上中位数**（较大的那个），不是中位数。

对 D16 的 `(condition_id, metal)` 分组统计组大小：

| 组大小 | 组数 |
|---:|---:|
| 1 | 1014 |
| 2 | **82** |
| 3 | 8 |

**82 个组是偶数样本，全部受影响。**

### 3.2 偏差量化

| 项 | 值 |
|---|---:|
| 偶数样本组数 | 82 |
| 其中上中位数 ≠ 真中位数的组数 | **78** |
| 单金属 logD 最大移动 | **1.6352** log 单位 |
| 单金属 logD 中位移动 | 0.4762 log 单位 |
| 受影响的配对数（共 5923） | **374** |
| 配对 logα 最大变化 | **1.3341** log 单位 |
| 配对 logα 中位变化 | 0.0812 log 单位 |

### 3.3 为什么 1.6 个 log 单位的偏差不是"舍入误差"

以 `reference=2, La` 为例，同键下两行的 `logD` 是 **2.8587** 与 **0.1430**，相差 2.72 个 log 单位（约 520 倍）。上中位数取 2.8587，真中位数取 1.5009。

**这两个值不可能是技术重复。** 说明同键下存在两套不同实验（见 §5 R-05）。

### 3.4 修复建议

- 改用 `statistics.median`
- **但仅改中位数不够** —— 必须先解决 R-05（同键重复行的真实来源），否则"取两个不同实验的中位数"本身就没有物理意义

---

## 4. R-04：ECFP 指纹 off-by-one（本次新发现）

### 4.1 实证

D16 `training set` 表头：

| index | 列名 |
|---:|---|
| 0 | `ECFP-1` |
| … | … |
| 2047 | `ECFP-2048` |
| 2048 | `MaxEStateIndex` |

**ECFP 位在 index `0..2047`。**

但 `scripts/p04_build_db.py` 的 `fp_hash()` 写的是：

```python
bits = "".join(str(int(float(r[ix[f"ECFP-{i}"]]))) for i in range(1, 2049))
```

`range(1, 2049)` 取的是 **ECFP-2 … ECFP-2048 + MaxEStateIndex**：

- ❌ 漏掉 `ECFP-1`
- ❌ 多算了 `MaxEStateIndex`（一个 RDKit 描述符，不是指纹位）

### 4.2 影响

| 项 | P04 现状（错误） | 修正后 |
|---|---:|---:|
| 唯一"配体指纹"数 | 95 | **93** |
| 与 P01 记录的 93 个配体 | 不符 | ✅ **吻合** |

**修正后恰好等于 P01 独立统计的 93 个配体** —— 这是修复正确性的独立佐证。

### 4.3 为什么这个错误难发现

`MaxEStateIndex` 在同一配体上通常是常数，所以 95 个指纹里绝大多数"碰巧"还是对的。只有少数配体因 `MaxEStateIndex` 或 `ECFP-1` 的差异被误拆/误并。

但**"碰巧对"不等于对**：`ECFP-1` 的缺失是**系统性**丢失一位信息。

### 4.4 修复建议

```python
bits = "".join(str(int(float(r[i]) if r[i] is not None else 0)) for i in range(0, 2048))
```

并在 C211 中重新生成所有 `ECFP2048:<hash>` 的 Ligand ID。

---

## 5. R-05：同键同金属重复行，靠 `aicd dipole` 区分（**部分 BLOCKED**）

### 5.1 现象

按**修正后**的键（含正确的 ECFP-1..2048）分组，同一键下同一金属出现多行：

| 项 | 值 |
|---|---:|
| 重复组总数 | **90** |
| 恰好 2 行 | 82 |
| 3 行及以上 | 8 |

### 5.2 这些行靠什么区分

对每个重复组，逐列比对组内各行，统计"出现差异"的次数：

| 列 | 出现差异的组数 |
|---|---:|
| `log_D` | 94（当然，这是结果） |
| `aicd dipole` | **60** |
| `MolWt` 及 37 个 RDKit 描述符 | **38** |
| `EState_VSA7/8/4/6`、`VSA_EState1/9` | 9–20 |

**没有任何一个条件列（酸浓度、配体浓度、温度、金属浓度、溶剂比例）出现差异。**

### 5.3 `aicd dipole` 是什么？

| 检验 | 结果 | 含义 |
|---|---|---|
| 唯一取值数 | 3（`2.17`/`1.05`/`1.4`） | 取值极少 |
| 同一配体指纹有多个值的 | 7 / 93 | **不是配体描述符** |
| 同一 reference 内有多个值的 | 5 / 45 | 跨文献共现 |
| 同一溶剂组合（Mw+ρ 四元组）有多个值的 | 5 个组合 | **不是溶剂描述符** |

**判定：`aicd dipole` 既不是配体描述符，也不是溶剂描述符，而是行级（实验级）标记。**

### 5.4 物理证据：两套数据的 logD 差 3 个数量级

以 `reference=2` 为例（同配体、同溶剂 Dichloromethane、同酸 0.9 M、同温 298 K、同金属浓度 0.5 mM）：

| 金属 | `aicd=2.17` 组 | `aicd=1.05` 组 | 差值（log 单位） |
|---|---:|---:|---:|
| La | 2.8587 | 0.1430 | **−2.716** |
| Ce | 3.0697 | −0.2007 | **−3.270** |
| Pr | 2.1626 | −0.6383 | **−2.801** |
| Sm | 0.4624 | −1.6990 | **−2.161** |
| Eu | 0.1818 | −2.0000 | **−2.182** |
| Gd | −0.2076 | −1.6990 | **−1.491** |
| Dy | −0.6383 | −2.0000 | **−1.362** |

**最大差 3.27 个 log 单位（约 1860 倍）。**

这不是分析误差、不是技术重复，**必然是两组不同的实验条件**。SI 缺一个能表达该差异的列（可能是稀释剂不同、可能是酸类型不同、可能是批次不同）。

### 5.5 判定

| 项 | 判定 |
|---|---|
| `aicd dipole` 应否进键 | **应当**（否则两套数据被合并） |
| 其物理含义 | **`BLOCKED` —— SI 未说明，无法从数据本身判定** |
| 是否可合并两套 | **不可**（差 3 log 单位） |
| 修复 | 拆键 + 记 `UNKNOWN_BATCH_MARKER`，并列入 C213/C214 的人工核实清单 |

> **按 v2.1 红线「不允许用未知值填补」**：本项不猜含义，只把"它必须进键"这一操作结论落地，
> 物理定义标 `BLOCKED`，需回原文或联系作者。

---

## 6. R-06：溶剂 A/B 身份未进键

### 6.1 实证

SI 的 `organic solvents descriptors` 表给出 16 种溶剂的 `Molar mass` / `density`。
用 `(Molar mass(a), density(a))` 反查可还原溶剂 A 的身份：

| 识别结果 | 行数 |
|---|---:|
| n-dodecane | 151 |
| toluene | 150 |
| Isopar L | 141 |
| CH3Cl | 129 |
| 1-octanol | 109 |
| meta-nitrobenzotrifluoride | 101 |
| Dichloromethane | 75 |
| nitrobenzene | 57 |
| phenyl trifluoromethyl sulfone | 34 |
| chloroform | 23 |
| kerosene | 22 |
| cyclohexanone / benzene | 13 / 13 |
| sulfonated kerosene | 4 |
| TBP | 3 |
| CCl4 | 2 |
| **未能识别** | **62** |

**溶剂 A 可识别 1140/1202（94.8%）；溶剂 B 仅 114/1202（9.5%）。**

未识别的 62 行中，41 行的 `Molar mass(a)=0`（见 §6.2），其余是描述符不在表内的溶剂。

### 6.2 数据质量旁注

41 行的 `Molar mass(a)=0` 且 `density(a)=0`，集中在 `reference` 4、8、45。这些行的溶剂 A 描述符是**占位零值而非真实值**——按"原表横线不等于零"的纪律，应记为 **missing**，不是 0。

### 6.3 影响与建议

- 溶剂身份（稀释剂）是**萃取平衡的关键变量**，不同稀释剂可改变 D 数倍
- 当前 `Experiment.diluent` 只写了 `solvent a/b 体积比 7:3`，**没有溶剂名**
- 建议：`Experiment` 增加 `solvent_a_name` / `solvent_b_name`，来源标注 `DERIVED_FROM_DESCRIPTORS`
- 未识别的 62 行记 `UNKNOWN`，**不猜**

---

## 7. 逐字段映射表（完整版见 `FIELD_MAPPING.csv`）

| 原始列 | 物理定义 | 单位 | 数据库字段 | 进键 | 状态 |
|---|---|---|---|---|---|
| `volume ratio of solvent a` | 有机相内溶剂 A 体积组成 | 体积份/10 | `phase_ratio_O_A` ← **错** | 是 | **MISMATCH** |
| `volume ratio of solvent b` | 有机相内溶剂 B 体积组成 | 体积份/10 | `phase_ratio_O_A` ← **错** | 是 | **MISMATCH** |
| *(不存在)* | O/A 两相体积比 | — | `phase_ratio_O_A` | — | **ABSENT_STRUCTURAL** |
| `Ln c.c./mM` | 每种金属初始浓度 | mmol/L | `metal_initial_concentration` | **否** | **NOT_IN_KEY** |
| `log_D` | 分配比对数 | 无量纲 | `log_distribution_ratio` | — | OK（值本身无误） |
| `acid c.c./M` | 水相酸浓度 | mol/L | `acid_concentration` | 是 | OK |
| *(不存在)* | 酸类型 | — | `acid_type` | 否 | ABSENT_STRUCTURAL（做法正确） |
| `temperature` | 平衡温度 | K | `temperature_K` | 是 | OK（5 个取值） |
| `ligand c.c./mM` | 配体浓度 | mmol/L | `extractant_concentration` | 是 | OK（18 个取值） |
| `ECFP-1..2048` | 配体结构指纹 | 位串 | `organic_phase` | 是 | **OFF_BY_ONE**（见 R-04） |
| *(不存在)* | 平衡 pH | — | `pH_equilibrium` | 否 | ABSENT_STRUCTURAL |
| *(不存在)* | 离子强度 | — | `ionic_strength` | 否 | ABSENT_STRUCTURAL |
| `reference` | SI 内引文序号 1–45 | 序号 | `Source.source_id` | 是 | OK（非 DOI，P04 已反查 17/45） |
| `Molar mass(a)/(b)` + `density(a)/(b)` | 溶剂身份（间接） | — | 仅写了比例 | **否** | **PARTIAL** |
| `aicd dipole` | **未知**（行级标记） | — | 未使用 | **否** | **BLOCKED** |

---

## 8. 对 P04 已发布结论的影响（必须撤回或修正的表述）

| P04 原文表述 | 判定 | 修正 |
|---|---|---|
| "D16 相比缺失率 0%"（`MISSINGNESS.csv`） | ❌ **错误** | SI 无 O/A；实际缺失率 100% |
| "D16 严格层 5923 对配对"（`PAIR_STATS.json`） | ⚠️ **数值待重建** | 键错误（R-01/R-02/R-04/R-05），C211 重建后数字会变 |
| "D16 93 个配体"（`RAW_DATA_CATALOG.md`） | ✅ 数值对，但**实现错** | 数字碰巧对（P01 独立统计也是 93），代码是 95 |
| "14/14 独立核验 PASS"（`VERIFY_REPORT.md`） | ⚠️ **不覆盖语义** | 核验的是行数/FK/哈希，**不检查字段语义**。v2.1 §4 已指出这点 |
| "Q1 数据 1202 条全部来自 D16" | ✅ 成立 | 但其中 90 组重复行的处理需在 C211 重定 |

> **`VERIFY_REPORT.md` 的 14/14 是"结构完整性"核验，不是"语义正确性"核验。**
> 本审计证明了这一点：14 项全过，但字段映射有 6 处问题。

---

## 9. 对抗性测试（`CONDITION_KEY_TESTS.py`）

见 [`CONDITION_KEY_TESTS.py`](CONDITION_KEY_TESTS.py)，共 8 个用例：

| 用例 | 构造 | 期望 |
|---|---|---|
| T1 | 同配体/酸/T/溶剂比，但 `Ln c.c.` 不同 | 必须**不**合并 |
| T2 | 内部溶剂组成比 7:3 vs 5:5 | 必须**不**合并，且**不得**写成 O/A |
| T3 | 溶剂 A 身份不同（甲苯 vs 十二烷）但比例同 | 必须**不**合并 |
| T4 | 同键同金属两行，`aicd dipole` 不同 | 必须**不**合并 |
| T5 | 偶数样本 [1.0, 3.0] | 中位数必须是 **2.0**，不是 3.0 |
| T6 | 酸浓度同但酸类型未知 | 记 `UNKNOWN`，**不**当相同 |
| T7 | ECFP 第 1 位不同（仅 `ECFP-1`） | 必须识别为**不同**配体 |
| T8 | `Molar mass(a)=0` | 记 **missing**，不是 0 |

---

## 10. 验收清单

| 验收项 | 状态 |
|---|---|
| `volume ratio of solvent a/b` 与 O/A 语义分离 | ✅ §1 实证 + T2 |
| 金属初始浓度是否进入 condition key 有逐行实证 | ✅ §2（0 冲突，但键定义缺字段） |
| 溶剂 A/B 的身份/比例是否进入 key | ✅ §6（比例进了，身份没进；可识别 94.8%） |
| 酸类型缺失被如实保留 | ✅ §7（`NOT_SPECIFIED_IN_SI`，做法正确） |
| 原始字段与归一字段可追溯 | ✅ `FIELD_MAPPING.csv` 14 条 + `IMPACTED_RECORDS.csv` 1202 行 |
| 原始文件 hash 不变 | ⏳ 待 C210 收尾复核（见 §11） |
| 每个风险有影响范围和修复建议 | ✅ §1–§6 每项均含影响面与建议 |

---

## 11. 未做 / 待做

| 项 | 状态 | 说明 |
|---|---|---|
| 原始文件哈希复核 | ⏳ 本报告生成后立即执行 | 应仍为 `e0e5df5a…` |
| `aicd dipole` 物理含义 | **BLOCKED** | 需回原文或联系作者；不猜 |
| 修复代码 | **C211** | 本阶段只审计，不改 `p04_build_db.py` |
| 62 行溶剂 A 未识别 | UNRESOLVED | 描述符不在 SI 表内 |
| 41 行 `Molar mass=0` | UNRESOLVED | 占位零值，应按 missing 处理 |

---

## 12. 可复现

```bash
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
export PYTHONIOENCODING=utf-8

"$PY" scripts/c210_phase0_freeze.py       # 阶段 0 冻结
"$PY" scripts/c210_field_semantics.py     # 字段映射 + 三个疑点
"$PY" scripts/c210_duplicate_rows.py      # 重复行来源判定 + 配对影响
"$PY" scripts/c210_key_tests.py           # 8 个对抗性测试
```
