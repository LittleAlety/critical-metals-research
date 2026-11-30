STATUS: PROPOSAL — 未经用户批准，不得执行

# C218 跨文档一致性自检（最终复检）

> ## ⚠ 本文档的部分样品数已过时（2026-12-01）
>
> 本文档写于 **R65–R72 的样本量重算之前**。其中出现的旧样品数
> （**24 / 27 / 54 / 66 / 72 / 78**）**已作废** —— 它们对项目目标效应
> （Nd/Dy 的 logα ≈ 0.048）**欠功效**（RSD 10% 时检出力仅 20–30%）。
>
> **现行权威数字：**
>
> | 档 | 样品数 | 说明 |
> |---|---:|---|
> | **P0 预实验** | **42** | 找匹配 pH，与主实验三档不重叠 |
> | **最小档** | **30** | 只回答核心假说 |
> | **推荐档** | **42** | 覆盖 5/6 项 zip 决策指标 |
> | **完整档** | **≈68** | 覆盖 6/6 项 |
>
> **权威出处：** `DESIGN_SPEC_FROM_DATA.md` §三/§九、`DECISION_METRICS_GAP.md` §三、
> `EXPERIMENT_MATRIX_POWERED.csv`（30 行）、`USER_APPROVAL.md`（A3/A12）。
> **读者应以这些文件为准，本文档的旧数字仅作历史记录。**

---



**提案版本**: v0.3-final  
**日期**: 2026-12-01  
**撰写人**: Lead

---

## 一、五组一致性核对（最终复检）

### §一.1 STOPPING_RULES 样本量 vs EXPERIMENT_MATRIX 批次表达

| 文档 | 内容 | 判定 |
|------|------|------|
| `STOPPING_RULES.md` | 结论：「`replicates=3` 足够，但需 **2 个独立批次**」 | ✅ 一致 |
| `EXPERIMENT_MATRIX.csv` | 360 行（180 条件 × 2 批次），每行对应 3 重复，总计 1,080 测量 | ✅ 一致 |

**验证**：
- 矩阵 360 行，每个 exp_id 在 B01 和 B02 中各出现一次
- 批次效应可估计，不与条件效应混淆

### §一.2 DOE_PROPOSAL 样品数 vs EXPERIMENT_MATRIX 行数

| 来源 | 声称 | 实际 | 判定 |
|------|------|------|------|
| `DOE_PROPOSAL.md` §4.1 | 最小可行 54 样品，完整矩阵 1,080 测量 | ✅ | ✅ 一致 |
| `EXPERIMENT_MATRIX.csv` | 180 条件 × 2 批次 × 3 重复 = 1,080 测量 | ✅ | ✅ 一致 |

### §一.3 DATA_TEMPLATE 列 vs EXPERIMENT_MATRIX 列

| 矩阵列 | 模板列 | 状态 |
|--------|--------|------|
| `exp_id` | `exp_id` | ✅ |
| `ligand_id` | `ligand_id` | ✅ |
| `metal` | `metal` | ✅ |
| `mode` | `mode` | ✅ |
| `matching_strategy` | `matching_strategy` | ✅ |
| `temperature_K` | `temperature_K` | ✅ |
| `pH_initial` | `pH_initial` | ✅ |
| `pH_eq` | `pH_eq` | ✅ |
| `pH_eq_measured` | `pH_eq_measured` | ✅ |
| `acid_type` | `acid_type` | ✅ |
| `acid_conc_M` | `acid_conc_M` | ✅ |
| `NaCl_conc_M` | `NaCl_conc_M` | ✅ |
| `metal_conc_single_mM` | `metal_conc_single_mM` | ✅ |
| `metal_conc_each_in_mix_mM` | `metal_conc_each_in_mix_mM` | ✅ |
| `total_metal_load_mM` | `total_metal_load_mM` | ✅ |
| `ligand_conc_mM` | `ligand_conc_mM` | ✅ |
| `O_A_ratio` | `O_A_ratio` | ✅ |
| `ionic_strength_M` | `ionic_strength_M` | ✅ |
| `pH_buffer` | `pH_buffer` | ✅ |
| `replicates` | `replicate` | ⚠️ 语义相同，列名差异，可接受 |
| `analysis_method` | `instrument` | ⚠️ 语义相同，可接受 |
| `purpose` | `record_note` | ⚠️ 语义相同，可接受 |
| `batch_id` | `batch_id` | ✅ |

### §一.4 BLINDING_PLAN 的 blind_id 格式 vs DATA_TEMPLATE

| 项目 | 内容 | 判定 |
|------|------|------|
| `BLINDING_PLAN.md` 代码 | `blind_id = f"C218-{key[0]}-{key[1]}-{rep}"` → `C218-S01-B01-R01` | ✅ |
| `DATA_TEMPLATE.csv` 示例 | `C218-S01-B01-R01` | ✅ |
| 配体映射 | 单独存放于 chain_of_custody 表，分析员不可见 | ✅ |

**结论**：格式统一为 `C218-{exp_id}-{batch}-{rep}`，不含 ligand_id。✅

### §一.5 COST_SAFETY 用量 vs 矩阵样品数 vs 模板体积

| 来源 | 样品数/测量 | 体积假设 | 判定 |
|------|------------|----------|------|
| `COST_SAFETY.md` | 1,080 测量（360 样品 × 3 重复） | 水相 10 mL + 有机相 10 mL | ✅ |
| `EXPERIMENT_MATRIX.csv` | 360 行（180 条件 × 2 批次） | O_A_ratio=1 | ✅ |
| `DATA_TEMPLATE.csv` | — | V_aq_mL=10, V_org_mL=10 | ✅ |

**全矩阵用量**：

| 试剂 | 最小可行（54） | 完整矩阵（1,080） | 倍数 |
|------|---------------|------------------|------|
| Cyanex 272 | ~3.2 g | **~64 g** | ×20 |
| Cyanex 302 | ~3.4 g | **~68 g** | ×20 |
| Cyanex 301 | ~3.5 g | **~70 g** | ×20 |
| 稀释剂 | ~1.2 L | **~24 L** | ×20 |
| 稀土盐（各） | 0.3–0.35 g | **~6–7 g** | ×20 |
| ICP-OES 分析费 | ~5,000–10,000 RMB | **~100,000–200,000 RMB** | ×20 |

✅ COST_SAFETY 已按 1,080 测量正确估算。

---

## 二、三个隐性不一致（修正后）

### §二.1 离子强度

**状态**：✅ 已解决
- 矩阵：NaCl_conc_M = 0.09，acid_conc_M = 0.01
- I = 0.5 × (0.01 + 0.09 + 0.01 + 0.09) = 0.10 M

### §二.2 单金属/混合负载匹配

**状态**：✅ 已记录（设计意图）
- 单金属：5 mM；混合：15 mM
- 设计用于区分「单金属萃取行为」与「竞争萃取行为」

### §二.3 温度控制精度

**状态**：✅ 已解决
- 298.0 ± 0.5 K，313.0 ± 0.5 K

---

## 三、最终一致性结论

| 检查项 | 状态 | 说明 |
|--------|------|------|
| 批次表达 | ✅ 一致 | 360 行 = 180 条件 × 2 批次，每行代表一个条件在一个批次中的样品 |
| 测量数 | ✅ 一致 | 1,080 = 360 样品 × 3 重复，三份文档统一 |
| 列映射 | ✅ 一致 | 矩阵 23 列，模板 25 列，差异为实验后填入列 |
| blind_id 格式 | ✅ 一致 | `C218-{exp_id}-{batch}-{rep}`，不含 ligand_id |
| 用量估算 | ✅ 一致 | COST_SAFETY 按 1,080 测量估算 |
| 离子强度 | ✅ 一致 | 0.01 M HCl + 0.09 M NaCl → I = 0.10 M |
| 负载匹配 | ✅ 一致 | 设计意图明确，单金属基准 vs 混合竞争 |
| 温度精度 | ✅ 一致 | ±0.5 K 已指定 |

---

## 四、已更新的文件清单

| 文件 | 更新内容 |
|------|----------|
| `EXPERIMENT_MATRIX.csv` | 360 行 × 23 列，batch_id、NaCl_conc_M、`replicates=3`（360 × 3 = 1,080 测量） |
| `COST_SAFETY.md` | 明确最小可行 54 样品 vs 完整矩阵 1,080 测量；用量按 ×20 估算；增加删减建议 |
| `DOE_PROPOSAL.md` | §4.1 明确两个层级，批次设计说明，1,080 测量构成 |
| `BLINDING_PLAN.md` | blind_id 统一为 `C218-{exp_id}-{batch}-{rep}` |
| `C218_CROSS_DOC_CONSISTENCY.md` | 最终复检，全部 ✅ |

---

*文档结束。*
