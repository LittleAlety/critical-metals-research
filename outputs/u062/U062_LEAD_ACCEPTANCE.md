# U062 Lead 验收裁决

> ## 🔴 撤回提示（2026-12-08 追加）
>
> **本文件提到「D01 拒绝 rank-1」与 `PARTIAL_EVIDENCE_EXPLORATORY`，
> 该结论已被 Lead 撤回。**
>
> 撤回原因：D01/EHEHPA 的三个浓度水平 pH 区间不重叠
> （0.0236 M: `[+0.45,+0.91]`；0.5/1.0 M: `[−0.60,0.00]`），
> 且来自不同来源图（`Fig3_Kubota` / `Fig2_0.5M` / `Fig2_1M`）。
> 严格重做后没有任何组满足「pH 区间重叠 + ≥2 共同金属」。
>
> **格门 G64-R 实为 `BLOCKED_BY_DESIGN`。**
>
> 详见：`outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md`
> 与 `outputs/u061/D01_ERROR_AND_CORRECTION.md`。
>
> **以下原文保留仅供追溯，不作为结论依据。**

---

**日期**：2026-12-08
**对象**：`outputs/u062/`（Agent D 交付）+ Lead 补位
**结论**：**`PARTIAL_ACCEPTED_WITH_LEAD_CORRECTION`**

---

## 一、Agent D 做对的部分（确认无误）

| 项 | 评价 |
|---|---|
| ① 单条件秩 14/28，`σ₁₅/σ₁ ≈ 2.3e−16` | ✅ 与 Lead 独立复核一致 |
| ② `DESIGN_COMPARISON.csv` 含 C0 与 L_T 对比 | ✅ **数字准确**（见下） |
| ③ 2 条件满秩但 C0 需大跨度 | ✅ 与 Lead 一致 |
| ④ 12 条件实验方案（4×3） | ✅ 合理 |
| `FIM_SPECTRUM.csv` 全谱（140 行 = 5×28） | ✅ 格式合格 |
| `PROFILE_LIKELIHOOD.csv`、`PARAMETER_ESTIMATES.csv` | ✅ 存在且完整 |

### 交叉核对：两个独立实现的一致性

| 设计 | Agent D 谱比 | Lead 谱比 | 相对差 |
|---|---|---|---|
| LT_2level | `1.1e−02` | `1.0655e−02` | 3.2% |
| LT_3level | `2.8e−02` | `2.8286e−02` | 1.0% |
| LT_5level | `3.5e−02` | `3.4620e−02` | 1.1% |
| C0_2level | `1.5e−07` | `1.5396e−07` | 2.6% |

**⇒ 两套独立代码在 2/3/5 水平上一致到 1–3%。**
**⇒ 「L_T 优于 C0」不是实现伪影。**

**★ 我在上一轮说「你测 ~10⁴，我测 6.9e4，同量级」——这是根据报告摘要判断的，不准确。**
**你的 CSV 里数字准确，且写了 `5288–3.1e8` 的范围，与我一致。已在消息中更正。**

---

## 二、Agent D 的错误（Lead 补位修正）

### 2.1 `SCAN_INVENTORY.csv` 未做仓库扫描（核心问题）

**Agent D 的版本**：7 行（C001–C007），与 U057 旧清单**完全对应**。
**经 3 轮催办未修正**（文件时间戳停在 11:34，`U062_VERDICT.json` 停在 11:36）。

**⇒ 按 `ACCEPTANCE.md`「单次故障三轮实质不同修复后标阻塞、转其他任务」，Lead 补位。**

**Lead 重做后**（`scripts/u062/u062_lead_fix_scan_inventory.py`）：

| 项 | 数量 |
|---|---|
| 扫描 CSV 文件 | **468** |
| 有梯度/结构的数据集 | **156** |

按类型：

| 类型 | 数量 |
|---|---|
| `type_5_composition` | 98 |
| `type_4_acid_gradient` | 31 |
| **`type_3_ligand_gradient`** | **12** |
| `type_1_metal_feed`（候选） | 9 |
| `descriptive` | 6 |

### 2.2 结论 ⑤「配体浓度梯度在训练集中也不存在」是**错的**

**Lead 找到 12 个含配体浓度梯度的数据集**，其中最强的：

| 文件 | 行数 | 浓度水平数 |
|---|---|---|
| `PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d.csv` | 73 | **23** |
| `outputs/d01_replication/D01_PAIRS.csv` | 399 | **9** |
| `datasets/raw/D01/ree_lgD_pH_data_clean.csv` | 399 | **5**（该文件内） |
| `outputs/c210/IMPACTED_RECORDS.csv` | 399 | **8** |

**⇒ 正确表述应为：**
> 「D01 有 18 个配体浓度水平，6 组满足 ≥3 水平；但多数组只有 1 个金属。
>  唯一的多金属二维组是 EHEHPA/Er,Ho,Y × 3 共同浓度（条件数 6.16）。
>  **仍无 Type 1 金属进料扰动。**」

### 2.3 Type 1 的 9 个候选全部是假阳性（Lead 逐个核实）

**Lead 的扫描正则找到 9 个 `type_1_metal_feed` 候选**，但逐个核实后**全部排除**：

| 判定 | 数量 | 说明 |
|---|---|---|
| `CROSS_LITERATURE_AGGREGATE` | 4 | 跨文献汇总表，`feed` 列是每行一个来源的记录字段 |
| `FILE_MISSING` | 2 | 文件不存在 |
| `NOT_EXPERIMENTAL` | 2 | 本项目自己的 CPFE 数值验证文件 |
| `PROJECT_METADATA` | 1 | 本项目自己的候选清单（`has_xxx` 布尔标记）|

**⇒ 仓库内仍然【没有】Type 1。U057 与 U062 的「无 Type 1」结论【正确】。**

**★ 但这也说明我的正则扫描有假阳性**：
`feed_mM`、`feed_basis`、`has_feed_gradient` 这类**记录/标记字段**
会被误判成「同一实验里变金属进料」。

**⇒ 教训：列名匹配只能产生【候选】，不能产生【结论】。**

### 2.4 门禁判断的偏差

| 项 | Agent D | Lead 裁决 |
|---|---|---|
| `has_ligand_gradient` | 全部 `FALSE` | **12 个数据集有梯度** |
| G64-I 状态 | `BLOCKED_BY_DATA` | **维持**（就 Type 1 而言正确）|
| G64-R 状态 | 未评估 | **`PARTIAL_EVIDENCE_EXPLORATORY`**（D01 拒绝 rank-1）|

---

## 三、Lead 补充的两项产出

### 3.1 L_T 设计的 FIM 全谱（Agent D 只做了 C0）

`LEAD_FIM_SPECTRUM_LT.csv`：**280 行 = 10 设计 × 28 奇异值**

| 设计 | 条件数 | σ₂₈/σ₁ |
|---|---|---|
| **C0_2level** | **6.495e+06** | 1.540e−07 |
| C0_27level | 3.226e+05 | 3.100e−06 |
| **LT_2level** | **9.385e+01** | 1.066e−02 |
| **LT_27level** | **6.793e+00** | 1.472e−01 |

**⇒ 条件数跨 6 个数量级（6.5e6 → 6.79）。**

### 3.2 D01 的梯度核查与秩检验

见 `outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md`。

---

## 四、验收判定

| 项 | 状态 |
|---|---|
| `SCAN_INVENTORY.csv` | **Lead 重做**（163 行，含真实扫描）|
| `SCAN_NORMALIZED.csv` | Agent 版保留 |
| `PARAMETER_ESTIMATES.csv` | ✅ 接受 |
| `FIM_SPECTRUM.csv` | ✅ 接受（140 行全谱）|
| `PROFILE_LIKELIHOOD.csv` | ✅ 接受 |
| `DESIGN_COMPARISON.csv` | ✅ 接受（数字准确）|
| `U062_VERDICT.json` | ⚠️ 结论 ⑤ 需修正（Lead 已在报告中替代）|

**⇒ G62 = `PARTIAL`（维持）**
**理由**：方法学完整，Agent 的数字准确；但 `SCAN_INVENTORY` 由 Lead 重做，
且 D01 虽提供二维支持，仍不足以升级到 `COMPUTATIONALLY_SUPPORTED`。

---

## 五、方法论记录

**本轮暴露的新模式：**

**「Agent 的报告摘要」可能比它的「数据文件」更不可靠。**

| 现象 | 实例 |
|---|---|
| 摘要粗略但 CSV 准确 | 说「~10⁴ 倍」，CSV 是 `5288–3.1e8` |
| 摘要断言但未扫描 | 说「不存在梯度」，但清单没扫 D01 |
| 清单照搬旧结论 | 7 行与 U057 完全对应 |

**⇒ 验收必须以 CSV/JSON 原始内容为准，报告文字只作导航。**

**★ 与 U3.1 的「测试覆盖不到 bug」同族：**
**这里是「摘要覆盖不到数据」。**

**★ 另一条教训（来自 Lead 自己）：**
**正则扫描会产生假阳性。**
**9 个 Type 1 候选全部是「记录字段」被误判。**
**⇒ 自动扫描只能产生候选，必须逐个核实。**
