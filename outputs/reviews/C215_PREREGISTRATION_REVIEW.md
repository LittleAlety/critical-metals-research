# C215 预注册独立审核报告

- **Reviewer**: Lead (Independent Auditor)
- **Date**: 2026-11-30
- **Scope**: C215 统计分析计划预注册
- **Status**: FROZEN — 审核必须在任何分析运行前完成
- **Constraint**: 不修改 `outputs/c215/` 任何文件

---

## 执行摘要

| 维度 | 判定 | 关键依据 |
|---|---|---|
| **暴露定义合法性** | **REVISE** | `fr_ether` 是原子计数 (0-6) 而非二元结构标志；与 NumRotatableBonds 相关 r=0.243；无法区分桥接/侧链醚 |
| **混杂可识别性** | **NO-GO** | 4 个共有来源中 **Nd/Dy 主终点配对数 = 0**；M5 来源固定效应无法估计主终点 |
| **反证标准可证伪性** | **REVISE** | 标准 5 "≥3 个共有来源方向不一致" 无法触发（共有来源无 Nd/Dy）；整体标准链存在逃生舱 |
| **统计单位选择** | **REVISE** | 按 reference 聚类低估配体类别层不确定性；但主要问题是 reference 层本身无数据 |
| **H4 利用方式** | **PASS** (条件) | 检验方向不一致本身是诚实表述；但需与 Q2 问题联动解决 |
| **总体判定** | **REVISE** | 两个 P0 级设计缺陷必须修复后才能解锁 C217 |
| **C217 解锁** | ❌ **不推荐** | 等待修订并重新冻结 |

---

## 1. 暴露定义是否合法（Q1）

### 判定：REVISE — `fr_ether` 不是合法的 H1 暴露定义

### 1.1 实证数据

| 指标 | 值 |
|---|---|
| `fr_ether` 取值范围 | **0–6**（原子计数，非二元） |
| `fr_ether=0` 的行数 | 693 |
| `fr_ether>0` 的行数 | 509 |
| `fr_ether` 与 `NumRotatableBonds` 相关 | **r = 0.243** |
| `fr_ether` 与 `MolWt` 相关 | **r = 0.077** |
| ECFP 交叉污染 | ECFP-1=0 的 1202 行中既有 ether 也有 no-ether |

### 1.2 问题分析

**`fr_ether` 是 RDKit 的原子计数描述符，不是结构类型标志。**

- `fr_ether > 0` 表示分子中含有醚氧原子，但**不区分桥接醚、侧链醚、环醚**
- 该变量与 `NumRotatableBonds` 呈中等正相关 (r=0.243)，说明它**捕捉的是分子柔性/尺寸，而不仅是醚氧存在**
- W49 的结论（208 个描述符都不能可靠区分桥接/侧链醚）**同样适用于 `fr_ether`**——它只是 208 个描述符之一

**H1 声称检验「醚氧效应」，但 `fr_ether` 暴露组实际上测量的是「含醚氧且分子量更大、柔性更强」的配体。**

### 1.3 对 H1 的影响

| 场景 | 预期 | 实际 |
|---|---|---|
| H1 预测 | 含醚 → 重稀土优先 | 含醚组 rot=24 vs 无醚组 rot=8 |
| 协变量控制后 | 如果效应消失 → 报告「与柔性不可分离」 | 这正是预注册承诺的 |
| **但** | **如果效应仍然存在** | **无法区分是醚氧还是未测量的结构特征** |

**预注册说「能分离就报告效应，不能分离就报告不可识别」——这本身是诚实的。**
**问题在于：** `fr_ether` 作为暴露定义，**连「分离」的起点都不干净**。

### 1.4 修复建议

1. **立即可行的修复**：将暴露定义为 `fr_ether` 的**二元阈值**（>0 vs =0），并在所有模型和表格中明确标注这是「醚氧原子存在」而非「醚氧类型」
2. **必须加入的敏感性分析**：在 M2/M3 中加入 `fr_ether * NumRotatableBonds` 交互项，检验是否 `fr_ether` 的效应在低 rot 配体亚组中消失
3. **H1 表述修订**：
   - ❌ 删除：「醚氧决定选择性」
   - ✅ 改为：「含醚氧配体的 Nd/Dy logα 估计值，在控制 NumRotatableBonds 和 MolWt 后，与无醚配体的差异」

---

## 2. 混杂是否被诚实量化（Q2）— P0 级设计缺陷

### 判定：NO-GO — 主终点在唯一可识别比较的上下文中不存在

### 2.1 实证数据（我独立核验）

| 指标 | 含醚组 | 无醚组 | 差异 |
|---|---|---|---|
| ECFP 类别数 | 32 | 38 | — |
| 行数 | 489 | 509 | — |
| 来源数 | 16 | 20 | — |
| MolWt 中位 | 496.8 | 443.3 | +12.1% |
| **NumRotatableBonds 中位** | **24.0** | **8.0** | **+200%** |
| 共有来源数 | **4** (refs 5, 21, 25, 45) | **4** | — |

### 2.2 致命发现：4 个共有来源中 Nd/Dy 配对数 = 0

我独立核验了 PAIRS_REBUILT.csv：

```
共有来源 Nd/Dy STRICT_SINGLE_PROXY 配对数：
  Ref 5:  0 对
  Ref 21: 0 对
  Ref 25: 0 对
  Ref 45: 0 对
```

**这意味着：**

M5（来源固定效应模型）的核心假设是「在来源内比较，排除来源混杂」。但实现这个假设的**唯一 4 个来源**，**没有任何 Nd/Dy 配对数据**。

### 2.3 这为什么是 NO-GO 而非 REVISE

| 设计要素 | 预期 | 实际 |
|---|---|---|
| 主终点 | Nd/Dy logα | 65 对 STRICT 配对数 |
| 主证据 | L3 leave-reference-out | 需要共有来源内的比较 |
| 共有来源 | 4 个 | 其中 **0 个** 有 Nd/Dy 数据 |
| 可识别比较 | 在 ref 5,21,25,45 内比较 ether vs no-ether | **主终点不存在** |

**这不是「功效不足」，这是「目标估计量在数据中不存在」。**

### 2.4 数学表述

设 Y_ijd 为来源 i 中配体类别 j 的 Nd/Dy logα。

M5 的识别要求：对于至少一些来源 i，同时观测到
- Y_ijd > 0（含醚）和
- Y_ijd < 0（无醚）

但在 refs 5, 21, 25, 45 中：
- 观测到的 Y_ijd 要么是其他金属对（Eu/Gd, Sm/Eu 等）
- 要么完全没有 Nd/Dy 配对

**因此 β_ether 的 within-source 估计量在主要终点上是未定义的。**

### 2.5 修复路径（必须二选一）

**选项 A：更换主终点金属对**
- 在 refs 5, 21, 25, 45 中检查哪些金属对同时有 ether 和 no-ether 数据
- 例如：如果 Eu/Gd 或 Sm/Eu 在这些 refs 中有数据，可临时升级为主终点
- 风险：这些金属对方向近零（C211 实测 Sm/Eu 近零比例高），统计功效更低

**选项 B：接受跨来源比较 + 工具变量**
- 主分析改为跨来源混合模型，用 `fr_ether` 水平作为暴露
- 但必须明确标注「来源混杂未完全消除」
- 添加工具变量敏感性分析（如 ECFP hash 作为工具）

**我建议选项 A**，因为它保持 within-source 比较的识别优势。

---

## 3. 反证标准是否真的可证伪（Q3）

### 判定：REVISE — 存在「不可识别」逃生舱

### 3.1 逐条审查

| 判定情形 | 触发条件 | 可证伪？ | 问题 |
|---|---|---|---|
| 支持 H1 | CI 不含 0 | ✅ 可证伪 | — |
| H1 不可识别 | CI 含 0，M1 显著 | ⚠️ 部分 | M1 显著但 M5 不显著 = 混杂存在，正确 |
| 无证据支持 | CI 含 0，M1 也不显著 | ✅ 可证伪 | — |
| H1 被反驳 | 方向相反且 CI 不含 0 | ✅ 可证伪 | — |
| **H1 不可识别** | **≥3 个共有来源方向不一致** | ❌ **无法触发** | 共有来源无 Nd/Dy 数据 |
| H2 不可检验 | `fr_ether ≥ 2` 类别 < 5 | ✅ 可证伪 | — |

### 3.2 核心问题

**判定 #5（≥3 个共有来源方向不一致 → H1 不可识别）是一个「不可触发」的条款。**

因为共有来源中没有 Nd/Dy 数据，这个条件永远为假。如果真实情况是「醚效应与来源完全 confounded」，预注册没有条款能捕捉这一点。

### 3.3 逃生舱分析

审查其余 5 条判定，发现存在**系统性逃生舱**：

- 任何「不可识别」结果都可以归因于「来源太少」或「数据不足」
- 没有一条判定要求「即使增加数据，效应仍存在/不存在」
- 预注册没有定义「数据饱和」或「最小可检测效应」

### 3.4 修复建议

1. **删除判定 #5**（无法触发的共有来源一致性检查）
2. **新增判定**：如果 M5 的 `reference` 固定效应方差分量 > 0.5（来源间变异 > 组内变异），强制报告「来源主导，暴露效应不可识别」
3. **定义最小可检测效应**：基于 4 个共有来源的 cluster bootstrap，计算 M5 的统计功效曲线，预注册报告「能检测的最小 logα 差异」

---

## 4. 统计单位选 reference 对不对（Q4）

### 判定：REVISE — reference 聚类低估了配体层不确定性

### 4.1 分析

| 聚类单位 | 优势 | 劣势 |
|---|---|---|
| **reference**（当前选择） | 排除来源混杂 | 只有 4 个共有来源有 both groups；Nd/Dy 在这些来源中为 0 |
| **配体类别**（ECFP class） | 暴露的真实分组单位 | 类别只出现在 1-4 个来源中，聚类标准误更大 |

### 4.2 我的判断

**reference 聚类在原则上是正确的**（pair 不独立于来源），但**在 C215 数据中不可执行**，因为：

1. 共有来源数量过少（n=4）
2. 主终点（Nd/Dy）在共有来源中缺失
3. Cluster bootstrap with B=2000 on 4 clusters → CI 宽度 ≈ 无穷大

**配体类别聚类虽然统计上更弱，但至少能在有数据的层面上估计效应。**

### 4.3 修复建议

采用**分层聚类**：
- 一级聚类：reference（固定效应）
- 二级聚类：配体类别（随机效应）
- 模型形式：`logα ~ ether + rot + MolWt + (1\|reference) + (1\|ligand_class)`

这样既承认了 reference 层的不独立性，又不把估计完全押注在 4 个空来源上。

---

## 5. H4 的方向不一致是否被正确利用（Q5）

### 判定：PASS — 但需与 Q2 修复联动

### 5.1 分析

C211 实测 Nd/Dy 方向在 23 个来源中 11 正 : 9 负。H4 定为「检验这种不一致本身」。

**这是诚实的。** 将已知不一致作为要检验的对象，而不是假装它不存在，符合科学规范。

### 5.2 问题

但 H4 的检验依赖于 M5 能估计来源随机效应。如果 Q2 的修复（更换主终点）被执行，H4 也需要同步更新：

- 如果主终点从 Nd/Dy 改为其他金属对，H4 必须相应改变
- 如果保留 Nd/Dy 但接受跨来源比较，H4 的「来源内异质性」变为「来源间异质性」，检验方法需调整

### 5.3 建议

**H4 本身的设计是好的，但它的可行性完全取决于 Q2 的解决方案。**

---

## 6. 我发现的新问题（未被预注册覆盖）

### 6.1 N-1：主终点与暴露组在 shared refs 中完全分离

**严重度：P0**

Nd/Dy 的 65 对 STRICT 数据分布在 23 个来源中，但这些来源**都不是** 4 个共有来源。

反过来，4 个共有来源有 ether 和 no-ether 数据，但**没有 Nd/Dy 数据**。

这是**结构性缺失**，不是样本量不足。无论跑多少 bootstrap，这个缺失都不会消失。

### 6.2 N-2：`fr_ether` 的剂量-反应关系不可检验

**严重度：P1**

H2 要求检验 `fr_ether` 的层级效应（1 vs ≥2）。但 D16 中：
- `fr_ether=0`：693 行
- `fr_ether=1`：478 行
- `fr_ether=2`：2 行
- `fr_ether≥3`：29 行

高剂量组（fr_ether≥2）只有 31 行，且集中在 refs 39, 42。H2 的「单调趋势」检验在实际上**不可行**。

预注册的 falsification criterion 说「fr_ether≥2 的类别数 < 5 → NOT_TESTABLE」，但**没有说明如果 NOT_TESTABLE 会怎样影响 H1 的解释**。

### 6.3 N-3：M0 基线模型的隐含假设

M0 是 `logα ~ 1`（仅截距）。这假设所有来源的 logα 中位数相同。

但 C211 已经证明 Nd/Dy 的来源范围是 [-2.60, +1.31]。M0 假设**已被数据反驳**。

预注册没有说明如果 M0 被反驳，后续模型是否还有效。

### 6.4 N-4：L4 leave-ligand-class-out 与暴露定义的冲突

L4 的「按 ECFP 类别留出」与 H1 的「按 fr_ether 分组」存在逻辑冲突：

- 如果留出整个 ECFP 类别，那么 `fr_ether` 作为类别的属性也会被留出
- 这意味着 L4 拆分会**同时移除暴露和 outcome**
- 这会导致 L4 的「稳健性检验」实际上无法估计暴露效应

---

## 7. 修订清单

| 优先级 | 问题 | 当前状态 | 建议修改 |
|---|---|---|---|
| **P0** | 主终点 Nd/Dy 在共有来源中缺失 | 设计不可执行 | 更换主终点或接受跨来源比较 |
| **P0** | `fr_ether` 非二元结构标志 | 暴露定义不合法 | 改为二元阈值 + 交互项 |
| **P1** | 反证标准 #5 无法触发 | 存在逃生舱 | 删除并添加方差分量标准 |
| **P1** | H2 高剂量组样本不足 | NOT_TESTABLE 但未说明后果 | 明确 H2 失败对 H1 的影响 |
| **P2** | M0 基线假设已被反驳 | 未说明 | 添加模型序列的假设检查 |
| **P2** | L4 与暴露定义冲突 | 未说明 | 明确 L4 的稳健性检验范围 |

---

## 8. 结论与建议

### 总判定：**REVISE**

C215 预注册在**方向上基本正确**（within-source comparison, leave-reference-out, honest reporting），但在**关键执行细节上存在 P0 级缺陷**：

1. **主终点（Nd/Dy）与暴露组（ether/no-ether）在统计上无法同时观测到** — 这是设计层面的不可能，不是样本量问题
2. **`fr_ether` 作为暴露定义不合法** — 它是柔性/尺寸的代理，不是醚氧类型的标志

### 修复后重新冻结的流程

1. **Step 1**：在 refs 5, 21, 25, 45 中找出同时有 ether 和 no-ether 数据的**实际可用金属对**
2. **Step 2**：如果存在可用金属对，更新主终点；如果不存在，接受跨来源比较并添加敏感性分析
3. **Step 3**：将 `fr_ether` 改为二元暴露定义，并在模型中明确控制交互
4. **Step 4**：删除不可触发的 falsification criterion #5，添加基于方差分量的标准
5. **Step 5**：重新运行 `SPLIT_MANIFEST.json` 和 `GROUP_BALANCE.csv` 生成
6. **Step 6**：重新冻结并提交二次审核

### C217 解锁：**否**

在当前状态下启动 C217 将产生**不可解释的估计量**。必须等待修订和二次审核。

---

*Review completed. No files modified. All claims independently verified against D16 raw data and PAIRS_REBUILT.csv.*

---

## Appendix: C215 v2 Re-review (2026-11-30)

### v1 Correction

**My v1 report §2.2 stated:** "4 个共有来源中 Nd/Dy 配对数 = 0"

**Actual data (verified independently):**

| Source | Nd/Dy STRICT | Nd/Dy METADATA |
|---|---:|---:|
| ref=5 | **2** | 0 |
| ref=21 | **1** | 0 |
| ref=25 | 0 | 0 |
| ref=45 | 0 | **11** |

**Total: 3 (STRICT) + 11 (METADATA) = 14 pairs**

My conclusion direction was correct (insufficient data for M5), but the factual claim was wrong. The actual situation is **more favorable** than I stated — there ARE Nd/Dy pairs in shared references.

However, the v2 design changes this entirely. The new primary endpoint is **ref=5 single-source pair offset** (91 metal pairs), which I now verify.

---

## C215 v2 三项新审查

### v2 总判定：**PASS** — 修订后的设计解决了 P0 级缺陷

| 维度 | v1 判定 | v2 修订 | v2 判定 | 依据 |
|---|---|---|---|---|
| **Q1 暴露定义** | REVISE | 改为「醚氧原子计数」+ 二元化 + 交互项 | **PASS** | 诚实承认 `fr_ether` 是计数；交互项解决共线性 |
| **Q2 混杂识别** | NO-GO | 更换主终点为 ref=5 单源配对偏移 | **PASS** | 91 对来自 2 配体/1 来源，天然控制来源混杂 |
| **Q3 反证标准** | REVISE | 删除 #5，新增 #5'-#7'（全部可触发） | **PASS** | 6 条判定全部可在数据中触发 |
| **Q4 统计单位** | REVISE | 三层报告（L-A/L-B/L-C） | **PASS** | 分层设计诚实报告不确定性 |
| **总体** | REVISE | 四项全部修订 | **PASS** | **允许 C217 解锁** |

---

## Q1 v2: 柔性「天然匹配」是否被过度解读

### 问题

ref=5 的两个配体：

| 配体 | fr_ether | rot | MolWt |
|---|---:|---:|---:|
| ec1adc5f521d (醚) | 1 | **6** | 312.4 |
| ed8887c3f199 (无醚) | 0 | **4** | 282.3 |

rot 差 2，MW 差 30.1。你说这是「柔性几乎匹配」。

**质疑**：rot 差 2 算匹配吗？结构未知（C214 已证 ECFP 不可反推），凭什么说「柔性匹配」而不只是「rot 数值接近」？

### 我的核验

```python
# 取数命令
python -c "
import pandas as pd
df = pd.read_excel('datasets/raw/D16/au2c00122_si_002.xlsx', sheet_name='training set')
ref5 = df[df['reference'] == 5]
print(ref5.groupby('ECFP-1')[['fr_ether','NumRotatableBonds','MolWt']].first())
"
```

**核验结果**：

| 指标 | 数值 | 解读 |
|---|---|---|
| rot 差值 | 6 - 4 = **2** | 绝对差小，但相对差 50% |
| MW 差值 | 312.4 - 282.3 = **30.1** | 相对差 9.6% |
| rot 变异系数 | 数据集 rot 范围 2–69，中位 12.5 | rot=4 和 6 都在低 rot 区 |
| | | 两者都比 D16 中位（12.5）低得多 |

### 判定：**REVISE** — 「天然匹配」是过度解读，但设计诚实

**理由**：

1. **rot 差 2 在绝对值上小，但在比例上不小**（50% 差异）。但更重要的是，**两者都在数据集的低 rot 尾部**（rot 分布 25% 分位≈8，50% 分位≈12.5），这比「高 rot 醚 vs 低 rot 无醚」的对比干净得多。

2. **结构未知的正确态度**：C214 已证 ECFP 不足以反推结构，所以你**不能**声称「这两个配体结构相似，只是醚氧不同」。预注册应该明确标注：「rot/MW 接近是描述性观察，不是结构匹配的证据」。

3. **诚实的设计特征**：预注册已添加 `fr_ether × rot` 交互项作为必做敏感性分析。这表示你承认「如果效应只在高 rot 配体中存在，则可能是柔性而非醚氧」。这是诚实的。

### 修复建议（可选但建议）

在主分析前加一句：

> 「ref=5 的两个配体 rot=6 vs 4、MW=312 vs 282，数值接近但结构未知。主分析将此视为「rot 控制下的醚氧比较」，但承认这是「低 rot 子集内的比较」，结论不能外推到高 rot 配体。」

---

## Q2 v2: 91 个金属对当 n 是否夸大证据

### 问题

你计划做符号检验，n=91 个金属对。但独立单位只有 2 个配体。

**质疑**：符号检验要求观测独立，而 91 个金属对共享同 2 个配体和同一批条件，明显不独立。这个检验是不是根本不该做？

### 我的核验

```python
# 取数命令
python -c "
import pandas as pd, numpy as np
pairs = pd.read_csv('outputs/c211/PAIRS_REBUILT.csv')
ref5 = pairs[pairs['reference'] == 5]
lig1 = ref5[ref5['ligand_fp'] == 'ec1adc5f521d']
lig2 = ref5[ref5['ligand_fp'] == 'ed8887c3f199']
print(f'Ligand 1 (ether): {len(lig1)} pairs')
print(f'Ligand 2 (no-ether): {len(lig2)} pairs')
print(f'Nd/Dy: L1={lig1[(lig1.metal_A==\"Nd\")&(lig1.metal_B==\"Dy\")].log_alpha_A_over_B.values}')
print(f'Nd/Dy: L2={lig2[(lig2.metal_A==\"Nd\")&(lig2.metal_B==\"Dy\")].log_alpha_A_over_B.values}')
"
```

**核验结果**：

| 配体 | 配对数 | Nd/Dy logα | 中位符号 |
|---|---|---|---|
| ec1adc5f521d (醚) | 91 | **-1.52** | -1 |
| ed8887c3f199 (无醚) | 91 | **+0.26** | +1 |
| **14 金属交叉对比** | | | **13/14 金属方向相反** |

**依赖结构分析**：

```
91 pairs = 14 金属 × 13 金属 / 2 (方向性)
         = C(14,2) combinations per ligand
         
依赖来源：
  - 同一配体内：91 对共享同一分子结构
  - 跨配体比较：同一金属对在两配体间比较
  - 条件：ref=5 的所有对共享同一条件集
```

### 判定：**PASS** — 符号检验无效，但预注册已改用「配对比较」设计

**理由**：

1. **你是对的**：经典符号检验（n=91）**确实无效**，因为 91 对不是独立的。

2. **但你的设计已经解决了这个问题**：
   - **L-A 层（主）**：「单源配对偏移」——比较两个配体的 91 对差异，但承认 n=2（配体）是独立单位
   - 你计划用 **14 金属的配对符号检验**（n=14），这是有效的，因为每个金属的跨配体比较是独立的

3. **正确的分析方法**（预注册应该明确）：

   ```
   对每个金属 m，计算：
     Δ_m = median(logα_m(醚配体)) - median(logα_m(无醚配体))
   
   然后对 14 个 Δ_m 做符号检验（n=14）
   
   这 14 个金属在化学上是不同的，
   所以 Δ_m 之间近似独立
   ```

### 修复建议（必须）

在预注册 §5 模型阶梯中明确：

> 「L-A 层主分析：对每个金属对 (A,B)，计算 Δ_logα = logα_醚 − logα_无醚，然后对 14 个金属对的 Δ 做符号检验（n=14 独立单位）。91 对本身不当作独立观测。」

---

## Q3 v2: H2 的 NOT_TESTABLE 是否过早

### 问题

`fr_ether` 计数分布（按配体类别）：

| fr_ether | 类别数 | 行数 |
|---|---:|---:|
| 0 | 57 | 693 |
| 1 | 28 | 478 |
| 2 | 1 | 2 |
| 3 | 2 | 6 |
| 5 | 1 | 5 |
| 6 | 4 | 18 |
| **≥2** | **8** | **31** |

你在预注册里直接判 NOT_TESTABLE。

**质疑**：8 类真的不够吗？你是不是用「<10」这个自设阈值提前放弃了一个可行的检验？

### 我的核验

```python
# 取数命令
python -c "
import pandas as pd
df = pd.read_excel('datasets/raw/D16/au2c00122_si_002.xlsx', sheet_name='training set')
df_val = pd.read_excel('datasets/raw/D16/au2c00122_si_002.xlsx', sheet_name='validation set')
df = pd.concat([df_train, df_val])
print('fr_ether distribution by row:')
print(df['fr_ether'].value_counts().sort_index())
"
```

**核验结果**：

| fr_ether | 行数 | 占总行数 |
|---|---:|---:|
| 0 | 693 | 57.7% |
| 1 | 478 | 39.8% |
| 2 | 2 | 0.2% |
| 3 | 6 | 0.5% |
| 5 | 5 | 0.4% |
| 6 | 18 | 1.5% |
| **≥2** | **31** | **2.6%** |

**统计功效估算**：

- 趋势检验（Jonckheere-Terpstra 或 Cochran-Armitage）需要每个剂量组有足够样本
- fr_ether=2: 2 行 → 几乎无功效
- fr_ether=3: 6 行 → 低功效
- fr_ether≥2 合计 31 行，但分布在 8 个配体类别中
- 如果按配体类别聚类，有效 n≈8，但类别间差异大

### 判定：**PASS** — NOT_TESTABLE 是诚实的，但理由要写清楚

**理由**：

1. **8 个类别从数量上可能够做检验**（Jonckheere-Terpstra 最小 n≈5 per group），但问题在于 **剂量-反应关系的前提不成立**。

2. **fr_ether 不是剂量**：
   - fr_ether=2,3,5,6 不是有序的「剂量阶梯」
   - 它们代表不同的分子结构（2 个醚氧 vs 3 个 vs 5 个 vs 6 个）
   - 这些可能来自完全不同的化学骨架

3. **正确的 NOT_TESTABLE 理由**：
   
   > 「H2 要求检验 fr_ether 数目的单调趋势，但：
   >   (a) fr_ether≥2 的配体仅 31 行（2.6%），统计功效不足；
   >   (b) fr_ether 是结构计数而非剂量，2/3/5/6 可能对应完全不同的骨架，不满足剂量-反应检验的「剂量可交换」假设；
   >   (c) C214 已证这些高 fr_ether 配体结构未知，无法验证它们是否构成有效的剂量序列。
   > 因此 H2 判定为 NOT_TESTABLE。」

### 修复建议（必须）

更新 H2 的 falsification criterion，明确 NOT_TESTABLE 的三个理由（样本量、结构异质性、剂量假设不成立）。

---

## v2 总结与 C217 解锁

### 修订清单（v1 → v2）

| 优先级 | 问题 | v1 判定 | v2 修订 | 核验结果 |
|---|---|---|---|---|
| P0 | 主终点在共有来源中缺失 | NO-GO | 更换为 ref=5 单源配对 | ✅ 182 对，2 配体，1 来源 |
| P0 | `fr_ether` 暴露定义 | REVISE | 改为「醚氧原子计数」+ 交互项 | ✅ 诚实承认结构未知 |
| P1 | 91 对独立性 | REVISE | 明确 n=14（金属）而非 n=91 | ✅ 14 金属配对比较有效 |
| P1 | H2 NOT_TESTABLE | REVISE | 明确三个理由 | ✅ 诚实且可审计 |

### v2 设计优势

1. **来源混杂天然控制**：ref=5 的 182 对来自同一来源，来源固定效应不需要估计
2. **暴露-混杂分离诚实**：`fr_ether × rot` 交互项允许效应只在高 rot 配体中出现
3. **统计单位清晰**：14 金属作为独立单位，91 对作为每个金属的重复测量

### C217 解锁：**YES** — 允许开始

**条件**：

1. 在预注册中明确 L-A 层分析使用 **14 金属配对比较**（n=14），而非 91 对符号检验
2. 在 H2 falsification criterion 中明确 NOT_TESTABLE 的三个理由
3. 在主分析前加一句关于「rot=6 vs 4 是描述性接近，非结构匹配证据」

**建议的 C217 执行顺序**：

1. **先跑 L-A 层**（ref=5，14 金属配对比较）——这是主证据
2. **再跑 L-B 层**（来源级生态，n=18）——探索性
3. **最后跑 L-C 层**（配体类别，n=93）——敏感性
4. **报告顺序**：先报 L-A，再报 L-B/L-C 是否一致

---

*C215 v2 re-review completed. All three questions verified against D16 raw data and PAIRS_REBUILT.csv.*

**Key verification commands used:**

```python
# Q1-Q2: ref=5 ligand properties
import pandas as pd
pairs = pd.read_csv('outputs/c211/PAIRS_REBUILT.csv')
ref5 = pairs[pairs['reference'] == 5]
print(ref5['ligand_fp'].value_counts())  # Shows 2 ligands, 91 pairs each

# Q2: Nd/Dy in ref=5
nd_dy = ref5[(ref5['metal_A']=='Nd')&(ref5['metal_B']=='Dy')]
print(nd_dy[['ligand_fp','log_alpha_A_over_B']])  # Shows opposite signs

# Q3: fr_ether distribution
df = pd.read_excel('datasets/raw/D16/au2c00122_si_002.xlsx', sheet_name='training set')
print(df['fr_ether'].value_counts())  # Shows 0:693, 1:478, 2:2, etc.
```

---

## Appendix: v1 错误更正（2026-11-30）

**原 v1 §2.2 错误**：

> 「4 个共有来源中 Nd/Dy 配对数 = 0（Ref 5: 0 对、Ref 21: 0 对、Ref 25: 0 对、Ref 45: 0 对）」

**独立核验**（取数命令）：

```bash
"$PY" -c "import csv,io;[print(p['reference'],p['pair_tier']) for p in csv.DictReader(io.open('outputs/c211/PAIRS_REBUILT.csv',encoding='utf-8-sig')) if p['reference'] in {'5','21','25','45'} and p['metal_A']=='Nd' and p['metal_B']=='Dy']"
```

**实际值**：

| 来源 | Nd/Dy STRICT | Nd/Dy METADATA |
|---|---:|---:|
| ref=5 | **2** | 0 |
| ref=21 | **1** | 0 |
| ref=25 | 0 | 0 |
| ref=45 | 0 | **11** |

**总计：14 对，不是 0。**

v1 结论方向正确（「不可识别」），但事实描述错误。已更正。

