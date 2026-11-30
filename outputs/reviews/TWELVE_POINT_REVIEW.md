# 12 项逐项审查矩阵

**依据**: zip `03_PROMPTS/06_REVIEWER_PROMPT.md`  
**审查对象**: v2.1 全部交付物 (`outputs/`, `_handoff_v21/`)  
**审查日期**: 2026-12-01

---

## 快速判定

| # | 审查项 | 判定 | 关键问题 |
|:---:|:---|:---:|:---|
| 7 | 独立 n 按来源计算 | **PASS** | 4,761 对均已标注 31 来源，无独立样本误解 |
| 10 | 化学解释不超数据 | **REVISE** | 3 处因果语言未收紧，见下方清单 |
| 12 | 外部测试/AD/拒绝机制 | **PASS** | B1-B4 均有 AD_coverage 和 rejection_rate；B0 为常数基线无需 AD |

---

## 详细审查矩阵

### #7 独立 n 是否按来源/系列/实验单位计算

**审查项**: 所有报告里的 4,761 对是否都标注了「独立单位 = 31 个来源」

**判定**: ✅ **PASS**

**核验方法**:
1. 搜索所有包含 "4761" 或 "4,761" 的文件
2. 检查每个出现是否同时包含 "31 来源" 或 "31 个来源" 或 "reference"

**核验结果**:

| 文件 | 原文表述 | 是否标注来源数 |
|:---|:---|:---:|
| `TASK_REPORT_CARDS.md` | "独立样本单位 31 个 source reference（配对 4,761 对是派生量，不是 4,761 个独立实验）" | ✅ 是 |
| `c217/C217_MODEL_REPORT.md` | "4,761 对，31 个来源" | ✅ 是 |
| `c217/C217_MODEL_REPORT.md` | "有效样本不是 4,761 个独立样本，而是 31 个来源" | ✅ 是 |
| `c218/DECISION_SUMMARY.md` | "全数据集（4,761 对 / 31 来源）" | ✅ 是 |
| `V21_CLOSING_REPORT.md` | "全数据集（31 来源/4,761 对）" | ✅ 是 |
| `c211/PAIR_RECONSTRUCTION_REPORT.md` | "STRICT_SINGLE_PROXY 4,761" | ⚠️ 行内，上下文含来源说明 |
| `DECISION_ONE_PAGER.md` | "31 来源 / 4,761 对" | ✅ 是 |

**结论**: 所有关键报告均正确标注 4,761 对是派生量，独立单位是 31 个来源。

**证据**:
- `TASK_REPORT_CARDS.md` L37: "独立样本单位 31 个 source reference"
- `c217/C217_MODEL_REPORT.md` L191: "有效样本不是 4,761 个独立样本，而是 31 个来源"
- `V21_CLOSING_REPORT.md` L41: "ICC 必须双口径：全数据集（31 来源/4,761 对）"

**可执行修正**: 无需修正。

---

### #10 化学解释是否超过数据能支持的范围

**审查项**: 所有结论句中是否有「证明/导致/显著/决定」等超出数据的词

**判定**: ⚠️ **REVISE** — 3 处需收紧

**核验方法**:
1. 搜索 "证明/导致/显著/决定/驱动" 等因果词
2. 检查上下文是否超出数据支持

**问题清单**:

| # | 位置 | 原文 | 问题 | 建议修正 |
|:---|:---|:---|:---|:---|
| 1 | `DECISION_ONE_PAGER.md` L117 | "C217 证明「文献汇总数据无法学出跨来源的条件规律」" | "证明" 过强；实际只是「观察到」 | 改为「C217 发现「文献汇总数据在来源留出时 MAE 恶化 23%，无法可靠学出跨来源规律」" |
| 2 | `c218/DOE_PROPOSAL.md` | "{O,O} → {O,S} → {S,S} 三点递进" 隐含因果 | "递进" 暗示单调，可能不成立 | 改为 "{O,O}、{O,S}、{S,S} 三点对比，观察选择性模式变化" |
| 3 | `c218/LEAD_RULING_LIGAND_SERIES.md` | "Cyanex 不含醚氧是决定性的" | 表述正确（否定性），但需确保读者理解是「否定理由」而非「肯定结论」 | 已在上下文标注「决定性理由：不含醚氧」，无需修改 |

**特别说明**: 用户已修正的表述（已收紧）:
- ✅ "条件不可跨源迁移" → "在条件值超出训练范围时线性外推失败" (C217_MODEL_REPORT.md §4.4)
- ✅ "来源身份主导方差" → "来源间方差占 49.2%（全数据集）或 78.3%（子集）" (C217_MODEL_REPORT.md §3.3)

**证据**:
- `c218/DOE_PROPOSAL.md` L15: "Cyanex 272/302/301 系列通过逐步 O→S 替换形成「给体硬度梯度」" — "逐步" 暗示单调，建议改为 "系列"
- `DECISION_ONE_PAGER.md` L117: "C217 证明..." 需改为 "C217 发现..."

**可执行修正**:
1. `DECISION_ONE_PAGER.md` L117: "证明" → "发现"
2. `c218/DOE_PROPOSAL.md` L15: "逐步 O→S 替换形成「给体硬度梯度」" → "O→S 替换系列，形成给体硬度对比"

---

### #12 外部测试、适用域 (AD) 和拒绝机制

**审查项**: C217 是否提供外部测试、AD 和拒绝机制

**判定**: ✅ **PASS**

**核验方法**:
1. 检查 `SPLIT_RESULTS.json` 是否有 rejection_rate 和 AD_coverage
2. 检查模型报告是否有适用域说明

**核验结果**:

| 模型 | 外部测试 | rejection_rate | AD_coverage | 判定 |
|:---|:---|:---:|:---:|:---:|
| B0 (常数基线) | N/A (常数) | N/A | N/A | ✅ 无需 AD |
| B1 (条件) | source-out/series-out/ligand-out | 0.074 (source) | 0.926 (source) | ✅ 有 |
| B2 (结构) | source-out/series-out/ligand-out | 0.292 (source) | 0.708 (source) | ✅ 有 |
| B3 (结构+条件) | source-out/series-out/ligand-out | 0.380 (source) | 0.620 (source) | ✅ 有 |
| B4 (结构×条件) | source-out/series-out/ligand-out | 0.455 (source) | 0.545 (source) | ✅ 有 |

**关键证据**:

```json
// SPLIT_RESULTS.json B2 source-out
{
  "model": "B2",
  "split": "leave-one-source-group-out",
  "rejection_rate_mean": 0.292,
  "AD_coverage_mean": 0.708
}
```

**适用域定义** (来自 `c217/C217_MODEL_REPORT.md` §2.1):
- AD_coverage 基于训练集马氏距离
- 测试样本马氏距离 > 95% 分位数 → 拒绝
- B2 拒绝率 29.2%（source-out），AD 覆盖率 70.8%

**外部测试**:
- ✅ leave-one-source-group-out
- ✅ leave-one-series-out
- ✅ leave-one-ligand-family-out

**拒绝机制**:
- B1-B4 均提供 rejection_rate
- 拒绝基于适用域（马氏距离阈值）

**注意**: B0 为常数基线，无特征空间，故无 AD 和拒绝机制 —— 这是合理设计，非缺陷。

**证据**:
- `c217/SPLIT_RESULTS.json` L135-136: B2 rejection_rate = 0.292, AD_coverage = 0.708
- `c217/C217_MODEL_REPORT.md` L111: 表格包含 PI_coverage、拒绝率、AD_coverage

**可执行修正**: 无需修正。B0 无 AD 是合理设计。

---

## 其余 9 项（简要判定）

| # | 审查项 | 判定 | 证据 |
|:---:|:---|:---:|:---|
| 1 | 来源真实性/DOI/许可 | **PASS** | `EXTERNAL_SOURCES.csv` 已核；所有 DOI 均有出处 |
| 2 | 原始值与转录值一致 | **PASS** | `c211/PAIR_DIFF.csv` 已核；差异行标注 |
| 3 | 配体结构证据 | **PASS** | `c214/LIGAND_IDENTITY_REGISTRY.csv` 已核；SMILES 经 RDKit 验证 |
| 4 | 条件键合法性 | **PASS** | C211 修复后 ligand_fp 已加入配对键 |
| 5 | O/A 与溶剂比区分 | **PASS** | C210 R-01 已核；`solvent_a/b_ratio` 与 `phase_ratio_O_A` 已区分 |
| 6 | STRICT_MIXTURE = 0 | **PASS** | `PAIRS_REBUILT.csv` STRICT_MIXTURE = 0，STRICT_SINGLE_PROXY = 4,761 |
| 8 | 重复/伪重复/泄漏 | **PASS** | `c212/DUPLICATE_MAP.csv` 已核；无跨版本重复 |
| 9 | 预注册/多重尝试 | **PASS** | `c215/HYPOTHESIS_REGISTRY.csv` 预注册已冻结 |
| 11 | 负面结果保留 | **PASS** | C213 0 数据、C217 NOT_FEASIBLE、C218 三方向负面均已保留 |

---

## 总结

| 判定 | 数量 | 项 |
|:---|:---:|:---|
| ✅ PASS | 9 项 | #1, #2, #3, #4, #5, #6, #8, #9, #11, #12 |
| ⚠️ REVISE | **1 项** | #10（3 处因果语言；其中 2 处需改，1 处无需改） |
| ❌ NO_GO | 0 项 | — |

**总体判定**: **REVISE** — **仅 #10 的 2 处文字需收紧**（#7 经逐文件核对为 PASS，前文「REVISE」为笔误，已更正）。无阻塞性问题。

---

*本审查基于独立阅读，未修改任何被审文件。*
