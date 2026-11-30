STATUS: PROPOSAL — 未经用户批准，不得执行

# C218 跨文档一致性自检

**提案版本**: v0.1-draft  
**日期**: 2026-12-01  
**撰写人**: Lead

---

## 一、五组一致性核对

### §一.1 STOPPING_RULES 样本量 vs EXPERIMENT_MATRIX 批次表达

| 文档 | 内容 | 判定 |
|------|------|------|
| `STOPPING_RULES.md` | 结论：「`replicates=3` 足够，但需 **2 个独立批次**」 | ✅ 结论正确 |
| `EXPERIMENT_MATRIX.csv` | **无 `batch_id` 列**；`replicates` 列仅标注数字 `3` | ❌ **不一致** |

**具体问题**：
- STOPPING_RULES 要求「每个关键条件至少 2 个独立批次」
- 矩阵 180 行中 **没有一行标识批次**（B01/B02）
- 这意味着「2 批次」在数据层面**无法实现**，只能靠实验记录本口头约定

**修正方案**：
1. **矩阵增加 `batch_id` 列**（`B01`/`B02`）
2. 将当前 180 行拆分为 **360 行**（每条件 × 2 批次 × 3 重复）
3. 或保留 180 行，但 `replicates` 改为 `6`（3×2），并在 `analysis_method` 或新增列标注批次结构

**建议**：采用方案 1，增加 `batch_id` 列并拆行。这样：
- `BLINDING_PLAN` 的 `C218-{exp_id}-{batch}-{rep}` 格式可直接对接
- `DATA_TEMPLATE` 的 `batch_id` 列有来源
- STOPPING_RULES 的「2 批次」在数据上可验证

### §一.2 DOE_PROPOSAL 样品数 vs EXPERIMENT_MATRIX 行数

| 来源 | 声称 | 实际 |
|------|------|------|
| 用户之前指令 | 最小可行 **54 样品**（3×3×3×2） | — |
| `DOE_PROPOSAL.md` §4.1 | 未明确写出 180 行的构成 | — |
| `EXPERIMENT_MATRIX.csv` | **180 行** | ✅ 准确 |

**具体构成**：

| 组成部分 | 行数 | 计算 |
|----------|------|------|
| 单金属 | 108 | 3 配体 × 6 金属 × 2 温度 × 3 pH × 1 模式 |
| 混合（同总负载） | 36 | 3 配体 × 2 组合(La/Nd/Sm, Dy/Eu/Gd) × 2 温度 × 3 pH × 1 策略 |
| 混合（同每金属负载） | 36 | 同上 × 1 策略 |
| **合计** | **180** | |

**与 54 的关系**：
```
54 = 3 配体 × 3 金属 × 2 温度 × 3 pH
180 = 54 × (6 金属 / 3) × (2 混合组合 / 1) × 2 策略
```
即 180 = 54 × 2 × 2 × 2 / 2 = **54 的 3.33 倍**

**修正方案**：
在 `DOE_PROPOSAL.md` §4.1 后新增一段：

> **矩阵 180 行 = 最小集 54 样品 + 以下扩展**：
> - 金属扩展：54 仅覆盖 3 金属（如 Nd/Dy/Eu），本矩阵扩展至 **6 金属**（+La, +Gd, +Sm）
> - 混合模式：+36 行（同总负载）+36 行（同每金属负载）
> - 批次：当前 180 行未区分批次；若增加 `batch_id`，将扩展为 360 行（×2 批次）

### §一.3 DATA_TEMPLATE 列 vs EXPERIMENT_MATRIX 列

**矩阵列（21 列）**：
`exp_id, ligand_id, metal, metal_conc_single_mM, metal_conc_each_in_mix_mM, total_metal_load_mM, ligand_conc_mM, acid_type, acid_conc_M, pH_initial, pH_eq, pH_eq_measured, temperature_K, O_A_ratio, ionic_strength_M, pH_buffer, mode, matching_strategy, replicates, analysis_method, purpose`

**模板列（50 列）**：
（见 `DATA_TEMPLATE.csv` 第一行）

**映射表**：

| 矩阵列 | 模板列 | 对应关系 |
|--------|--------|----------|
| `exp_id` | `exp_id` | ✅ 完全对应 |
| `ligand_id` | `ligand_id` | ✅ 完全对应 |
| `metal` | `metal` | ✅ 完全对应 |
| `mode` | `mode` | ✅ 完全对应 |
| `matching_strategy` | `matching_strategy` | ✅ 完全对应 |
| `temperature_K` | `temperature_K` | ✅ 完全对应 |
| `pH_initial` | `pH_initial` | ✅ 完全对应 |
| `pH_eq` | `pH_eq` | ✅ 完全对应 |
| `pH_eq_measured` | `pH_eq_measured` | ✅ 完全对应 |
| `acid_type` | `acid_type` | ✅ 完全对应 |
| `acid_conc_M` | `acid_conc_M` | ✅ 完全对应 |
| `metal_conc_single_mM` | `metal_conc_single_mM` | ✅ 完全对应 |
| `metal_conc_each_in_mix_mM` | `metal_conc_each_in_mix_mM` | ✅ 完全对应 |
| `total_metal_load_mM` | `total_metal_load_mM` | ✅ 完全对应 |
| `ligand_conc_mM` | `ligand_conc_mM` | ✅ 完全对应 |
| `O_A_ratio` | `O_A_ratio` | ✅ 完全对应 |
| `ionic_strength_M` | `ionic_strength_M` | ✅ 完全对应 |
| `pH_buffer` | `pH_buffer` | ✅ 完全对应 |
| `replicates` | `replicate` | ⚠️ 列名不同，但语义相同 |
| `analysis_method` | `instrument` | ⚠️ 矩阵写 `analysis_method`，模板写 `instrument` |
| `purpose` | `record_note` | ⚠️ 矩阵写 `purpose`，模板写 `record_note` |

**模板独有列（需实验后填入）**：
- `blind_id`（来自 BLINDING_PLAN）
- `batch_id`（**矩阵缺失**）
- `analyst`
- `analysis_date`
- `V_aq_mL`, `V_org_mL`
- `C_initial_aq_mM`
- `D`, `logD`, `SF`, `SF_with`
- `E_pct`, `stripping_pct`
- `phase_separation_time_min`, `phase_separation_behavior`
- `mass_balance_pct`, `loading_ratio`
- `record_status`, `analytical_flag`, `record_note`
- 对接 LITERATURE_RECORDS 的列：`source_doi`, `ref_no`, `access_level`, `experiment_type`, `figure_or_table`, `page`, `record_note_lit`, `derived_only`, `confidence`, `second_agent_checked`

### §一.4 BLINDING_PLAN 的 blind_id 格式 vs DATA_TEMPLATE

**BLINDING_PLAN 代码片段**：
```python
blind_ids[idx] = f"C218-{key[0]}-{key[1]}-{rep}"
# key[0] = exp_id, key[1] = batch
# rep = R01, R02, R03
```

**生成示例**：`C218-S01-D1-B01-R03`

**模板第一行**：`C218-S01-D1-B01-R01`

**分析**：
- `C218-`：前缀 ✅
- `S01`：exp_id ✅
- `D1`：ligand_id ✅（代码中 `key[1]` 实际是 `batch`，但格式看起来像 ligand_id）
- `B01`：batch ✅
- `R01`：replicate ✅

**问题**：代码注释说 `key[1] = batch`，但示例 ID 的第二段是 `D1`（ligand_id），不是 `B01`（batch）。

**实际代码执行结果**：
```python
key = (exp_id, batch) = ("S01", "B01")
blind_id = f"C218-{key[0]}-{key[1]}-{rep}"
          = "C218-S01-B01-R01"   # 注意：中间是 B01，不是 D1
```

**而模板示例**：`C218-S01-D1-B01-R01`

**两者不一致**：模板示例的 `D1` 段在代码里不会产生。

**修正方案**：
1. **统一为**：`C218-{exp_id}-{batch}-{rep}` → `C218-S01-B01-R01`
2. 或修改代码为：`C218-{exp_id}-{ligand_id}-{batch}-{rep}` → `C218-S01-D1-B01-R01`

**建议**：采用方案 2（包含 ligand_id），这样在盲态下也能初步判断配体类型（虽然分析员不应该知道，但 `blind_id` 本身不包含真实条件信息，只是内部管理用）。

### §一.5 COST_SAFETY 用量 vs 矩阵样品数 vs 模板体积

| 来源 | 样品数 | 体积假设 | 判定 |
|------|--------|----------|------|
| `COST_SAFETY.md` §1.1 | **54** | 水相 10 mL + 有机相 10 mL | ⚠️ 与矩阵 180 行不一致 |
| `EXPERIMENT_MATRIX.csv` | **180** | O_A_ratio=1，但**无绝对体积** | ❌ 无法直接计算用量 |
| `DATA_TEMPLATE.csv` | — | `V_aq_mL`=10, `V_org_mL`=10 | ✅ 示例行有默认值 |

**问题**：
- COST_SAFETY 说「按 54 样品估算」，但矩阵有 180 行
- 若按 180 行计算，用量应为 **54 的 3.33 倍**（180/54=3.33）

**具体修正**：

| 试剂 | 54 样品估算 | 180 样品估算（正确值） |
|------|-------------|----------------------|
| Cyanex 272 | ~3.2 g | **~10.7 g** |
| Cyanex 302 | ~3.4 g | **~11.3 g** |
| Cyanex 301 | ~3.5 g | **~11.7 g** |
| 稀释剂 | ~1.2 L | **~4.0 L** |
| 稀土盐 | 各 0.5–0.7 g | **各 1.7–2.3 g** |

**建议**：COST_SAFETY 改为「按 **180 样品** 估算」，或明确写「按最小可行集 54 样品估算，全矩阵需 ×3.33」。

---

## 二、三个隐性不一致

### §二.1 pH_buffer = none-adjusted-with-NaOH 与 ionic_strength_M = 0.1 的配伍

**问题**：
- 0.01 M HCl 的 pH ≈ 2.0
- 要调到 pH 7.5，需要加入大量 NaOH
- NaOH 加入会**显著改变离子强度**

**计算**：
- 从 pH 2.0 → 7.5，需中和 [H⁺] = 10⁻² − 10⁻⁷·⁵ ≈ 0.01 M
- 10 mL 水相需加入 ~0.1 mmol NaOH
- 0.1 mmol NaOH 在 20 mL 总体积中 → [Na⁺] ≈ 0.005 M
- 原离子强度：0.01 M HCl → I ≈ 0.01 M
- 调整后离子强度：I ≈ 0.01 (HCl 残余) + 0.005 (Na⁺) + 0.005 (Cl⁻ 来自 NaOH 中和) ≈ **0.02 M**

**结论**：`ionic_strength_M = 0.1` **无法维持**，实际会从 0.01 M 漂移到 ~0.02 M，且随 pH 目标不同而变化。

**修正方案**：
1. **在矩阵中移除 `ionic_strength_M` 列**（因为无法控制）
2. 或在 DOE_PROPOSAL 中写明：「离子强度未控制，随 NaOH 加入量变化；分析时作为协变量纳入模型」

**建议**：采用方案 2，保持矩阵结构，但在 `DOE_PROPOSAL.md` 增加：

> **离子强度未控制的风险**：使用 NaOH 调节 pH 会导致离子强度随目标 pH 变化（估算：pH 2→7.5 时 I 从 0.01 M 增至 ~0.02 M）。这引入系统性混杂——高 pH 条件离子强度更高。建议分析时把 `ionic_strength_estimated` 作为协变量，或在解释时注明「选择性差异可能部分源于离子强度差异」。

### §二.2 matching_strategy 的单金属/混合负载匹配问题

**问题**：
- 单金属：`total_metal_load_mM = 5`（La/Nd/Dy/Eu/Gd/Sm 各 5 mM）
- 混合同总负载：`total_metal_load_mM = 15`（但各金属浓度不同，如 La 10 mM, Nd 3 mM, Sm 2 mM）
- 混合同每金属负载：各金属 5 mM，总负载 15 mM

**关键问题**：单金属（5 mM）与混合（15 mM）之间的负载差异**如何解释**？

**修正方案**：
在 `DOE_PROPOSAL.md` 明确写出：

> **单金属与混合进料的负载差异**：
> - 单金属条件：`total_metal_load = 5 mM`
> - 混合条件：`total_metal_load = 15 mM`
> - **这不构成直接比较**——单金属 vs 混合的负载差异是设计的一部分，用于区分「单金属萃取行为」与「竞争萃取行为」
> - 若要比较配体效应，应在**相同总负载**下进行（如都用 5 mM 或都用 15 mM）

### §二.3 温度控制精度

**问题**：STOPPING_RULES 讨论了温度对 ΔH/ΔS 的影响，但**未指定温度控制精度**。

**矩阵**：`temperature_K` = 298 或 313，但无公差

**修正方案**：
在 `STOPPING_RULES.md` 或 `DOE_PROPOSAL.md` 增加：

> **温度控制规格**：水浴/恒温槽精度 **±0.5 K**。样品平衡前预热 30 min。温度日志记录于 `batch_id` 元数据。

---

## 三、修正清单

| 序号 | 问题 | 涉及文档 | 修正动作 | 优先级 |
|------|------|----------|----------|--------|
| 1 | 矩阵无 `batch_id` 列 | `EXPERIMENT_MATRIX.csv` | 增加 `batch_id` 列，拆行为 360 行 | P0 |
| 2 | DOE_PROPOSAL 未说明 180 行构成 | `DOE_PROPOSAL.md` | 在 §4.1 后增加「矩阵 180 行 = ...」 | P0 |
| 3 | blind_id 格式不一致 | `BLINDING_PLAN.md` + `DATA_TEMPLATE.csv` | 统一为 `C218-{exp_id}-{ligand_id}-{batch}-{rep}` | P1 |
| 4 | COST_SAFETY 用量基于 54 样品 | `COST_SAFETY.md` | 改为 180 样品或标注 ×3.33 | P1 |
| 5 | 离子强度无法控制 | `DOE_PROPOSAL.md` | 增加 §5.2 离子强度风险说明 | P1 |
| 6 | 单金属/混合负载差异未解释 | `DOE_PROPOSAL.md` | 在 §4.1 后增加负载匹配说明 | P2 |
| 7 | 温度控制精度未指定 | `STOPPING_RULES.md` 或 `DOE_PROPOSAL.md` | 增加 ±0.5 K 规格 | P2 |
| 8 | matrix `replicates` 列名 vs template `replicate` | `DATA_TEMPLATE.csv` | 统一为 `replicate` | P3 |
| 9 | matrix `analysis_method` vs template `instrument` | `DATA_TEMPLATE.csv` | 统一为 `analysis_method` | P3 |
| 10 | matrix `purpose` vs template `record_note` | `DATA_TEMPLATE.csv` | 统一为 `purpose` | P3 |

---

## 四、修正后核对

### 需要修改的文件清单

1. **`EXPERIMENT_MATRIX.csv`**：
   - 增加 `batch_id` 列
   - 拆为 360 行（×2 批次）
   - 保持 21 列 + 1 = 22 列

2. **`DOE_PROPOSAL.md`**：
   - §4.1 后增加 180 行构成说明
   - §5.2 增加离子强度风险
   - §4.1 后增加负载匹配说明
   - 增加温度控制精度规格

3. **`BLINDING_PLAN.md`**：
   - 修正 blind_id 格式为 `C218-{exp_id}-{ligand_id}-{batch}-{rep}`

4. **`DATA_TEMPLATE.csv`**：
   - 统一列名：`replicate`, `analysis_method`, `purpose`

5. **`COST_SAFETY.md`**：
   - 用量按 180 样品重新计算

---

## 五、关键结论

| 检查项 | 状态 | 说明 |
|--------|------|------|
| 批次表达 | ❌ 不一致 | 矩阵无 batch_id，STOPPING_RULES 要求 2 批次 |
| 样品数 | ⚠️ 需说明 | 180 = 54 × 扩展，需在 DOE_PROPOSAL 明确 |
| 列映射 | ⚠️ 部分不一致 | 列名有差异，需统一 |
| blind_id 格式 | ❌ 不一致 | 模板示例与代码生成规则不符 |
| 用量估算 | ⚠️ 数量级错误 | COST_SAFETY 按 54 估算，应为 180 |
| 离子强度 | ❌ 不自洽 | 0.01 M HCl + NaOH 调 pH 无法维持 I=0.1 |
| 负载匹配 | ⚠️ 需解释 | 单金属 5 mM vs 混合 15 mM 不构成直接比较 |
| 温度精度 | ⚠️ 未指定 | 影响 ΔH 解释，需补充 ±0.5 K |

---

*文档结束。*
