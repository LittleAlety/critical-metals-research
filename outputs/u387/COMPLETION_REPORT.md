# U387 完成报告（COMPLETION REPORT）

**计划**：PLAN U3.87 — 非线性热力学响应、低秩涌现与稀土萃取统一理论
**前置**：PLAN U3.86，最终 commit `302ec9d5dc46a839bbf5ca0ad95cc7b73ee02de0`，19/19 交付，`PARTIALLY_SUPPORTED`
**分支**：`research/u387-nonlinear-thermodynamic-response`
**最终判定**：**`PARTIALLY_SUPPORTED`**

---

## 1. 任务与执行

| 项 | 计划 | 实际 |
|---|---|---|
| 工作包 | U387-0 / A / B / C / D / E / F / G / H | 0 / A(部分) / B / C / D / G / H **完成**；E / F **未完成** |
| 提交 | 每包一提交 | 9 个提交（见 §7） |
| PR | 创建但不合并 | **未创建**（网络失败） |
| 独立审查 | Reviewer 盲态 + 对抗性 | **完成两轮**，抓到 4 个实质缺陷 |

---

## 2. 核心问题的答案

> **观测到的 Rank2/3 与交互符号翻转，是多个内禀机制造成的，
> 还是单一低维内禀响应经质量守恒热力学非线性映射造成的？**

**答案：在当前证据下不可判定，但可以排除两条错误推理。**

- **「多个内禀机制」**：**无证据**。观测谱结构与纯噪声不可区分
  （σ₂/σ₁ = 0.2911 反而**低于**同尺寸噪声均值 0.856）。
- **「单一低维 + 非线性映射」**：**数学上成立**（λ→0 时额外秩归于机器零，30/30 种子）；
  **幅值上不可判定**（缺独立 lnK′）。
- **符号翻转**：机制成立（605 组独立反例），但仅 2/5 真实对"未被排除"。

**指导原则落实**：统一的是**约束、结构、边界**，不是参数。
本理论**明确不要求**不同体系共享经验参数。

---

## 3. ★ 本阶段最重要的发现：预注册判据无效

`σ₂/σ₁ > 0.05` 被当作"存在第二维"的显著性判据。**该判据假阳性率 100%。**

| 矩阵 | σ₂/σ₁ |
|---|---|
| 纯 iid 噪声 8×8 | 0.790 |
| 纯 iid 噪声 14×14 | **0.871** |
| 纯 iid 噪声 40×40 | 0.941 |
| 真 Rank1 | **1.4e-16** |
| 真 Rank2（500 次抽样） | **0.617 ± 0.157**，范围 [0.223, 0.966] |
| 真实 Stamberga | 0.2911 |

**93% 的真 Rank2 抽样低于 14×14 噪声均值。**
⇒ 该统计量**无法区分「真 Rank2」与「噪声」**，且不是调阈值能修的
（σ₂/σ₁ 主要由 `min(m,n)` 决定，经验律 `1−r = 0.793k^−0.711`）。

**这是本阶段对后续研究最有价值的产出**：避免了用无效判据继续得出结论。

---

## 4. 独立审查（U387-G）

Reviewer 被要求**先盲算、后比对**（未读源码、未读报告即产出 JSON，时间戳早于任务 C）。

### 4.1 第一轮：2 FAIL + 2 CONCERN + 2 PASS

| # | 检验 | 判定 | 后续 |
|---|---|---|---|
| 1 | 守恒残差 < 1e-10 | **FAIL**（55/1800 超标，最坏 1.5e-2） | 已修（C-10） |
| 2 | 边界行为 | **FAIL**（`capacity_limit_D` 丢 φ，最大 900%） | 已修（C-12） |
| 3 | Ω 符号不变性 | PASS | 已冻结约定 |
| 4 | 秩数值稳定性 | CONCERN（真 Rank1 的"不稳定"是噪声/噪声） | 解读修正 |
| 5 | 零填充 vs 掩码 | CONCERN（零填双向有偏） | 已改 ALS |
| 6 | 量纲与对数底 | PASS（跨 12 数量级 8.9e-16） | — |

**额外发现**：`loading_bound_single` **不是上界**（被自身可达构型超出 21 倍）
⇒ 已改为 `2n·[−ln(1−nλφ)]`（C-11）。

### 4.2 第二轮：复核我那 4 条反驳性结论

| 我提出的 | Reviewer 判定 | 说明 |
|---|---|---|
| V1 判据无效 | **CONFIRMED** | 但纠正了我给的噪声闭式（C-13） |
| V2 缺失伪造秩 | **CONFIRMED**（限 MCAR） | 纠正为"仅参差缺失"（C-14） |
| V3 ALS 可修复 | **CONFIRMED** | 补足量化：真实缺失率下低估约 5%（C-15） |
| V4 空间混淆 | **REFUTED** | 我的指控**结构上不可能**成立（C-16） |

---

## 5. ★ 我方自身错误的完整登记（6 处）

| 编号 | 错误 | 撤回方式 |
|---|---|---|
| C-09 | 指控 U387-B 有"D 空间 vs lnD 空间"混淆 | **撤回**——文件存的就是 log10D，我取了 log 致 NaN |
| C-09-R | （撤回 C-09 的空间部分） | 见 §八 |
| C-09-R2 | 又说"同设计 gap 降到数十倍" | **撤回**——那也是用 0.6317 算的；实测 291–8063 倍 |
| C-13 | 噪声标度闭式 `1/√(k−1)` | 错误（预言 0.277，实测 0.869） |
| C-14 | "缺失伪造秩"作为一般命题 | 过度概括，仅"参差缺失"成立 |
| C-16 | 空间混淆的严重性 | 实际比我承认的更严重（结构上不可能） |
| C-17 | "真 Rank2 = 0.561" | 是单次抽样，实为 0.617 ± 0.157 |

**根因高度一致**：`U37_DISTRIBUTION_MATRIX_WIDE.csv` 的值**已是 log10 D**，
我对它再取 `np.log()`。同一 bug 导致**一天内两次方向相反的"更正"**。

**已加入强制防护**：`scripts/u387/u387_data_load_assert.py::assert_log_space()`。

**这是本阶段最值得记录的教训**：复核本身也会制造错误，且比原始错误更难发现，
因为它带着"我已经改正了"的合理性外观。

---

## 6. 交付物清单

### 6.1 计划要求的 10 项

| # | 文件 | 状态 |
|---|---|---|
| 1 | `COMPLETION_REPORT.md` | ✅ 本文件 |
| 2 | `EXECUTIVE_SUMMARY.md` | ✅ |
| 3 | `UNIFIED_THEORY_CURRENT_STATE.md` | ✅ |
| 4 | `THEOREM_AND_HYPOTHESIS_REGISTER.csv` | ✅ |
| 5 | `FINAL_EVIDENCE_MATRIX.csv` | ✅ 32 条 |
| 6 | `ACCEPTANCE_CHECKLIST.csv` | ✅ 36 项 |
| 7 | `REPRODUCIBILITY.md` | ✅ |
| 8 | `FAILURE_AND_CORRECTION_REGISTER.md` | ✅ |
| 9 | `NEXT_STAGE_PLAN.md` | ✅ |
| 10 | `SHA256SUMS` | ✅ |

### 6.2 工作包报告

`U387_00_BASELINE_AUDIT.md`、`U387_00_CORRECTIONS.md`（含 C-01..C-18 + C-09-R/R2）、
`U387_B_LOW_RANK_EMERGENCE.md`、`U387_C_REVERSAL_THEORY.md`、
`U387_D_DIMENSIONLESS_PHASEDAGRAM.md`、`U387_G_REVIEW_AND_ADVERSARIAL.md`、
`U387_H_UNIFIED_THEORY.md`、`PREREGISTRATION.md`。

### 6.3 代码

`src/u387/`：`equilibrium.py`、`rank_analysis.py`、`reversal.py`、`dimensionless.py`
`scripts/u387/`：17 个分析脚本（其中 4 个已作废但保留）
`tests/u387/`：`test_equilibrium.py`（4000 组 + 对抗 + 解析极限，全 PASS）
`outputs/u387/review/`：Reviewer 独立求解器 + 两轮判定 JSON

---

## 7. 提交历史

```
d08cae3 U387-H: unified theory synthesis with full self-correction trail
<next>  U387 r4: accept Reviewer V1-V4 findings, 6 more corrections
<next>  U387-G r3: RETRACT my own C-09 space confound
<next>  U387-G r2: fix capacity_limit_D; fix loading_bound_single; fix test blind spot
<next>  U387-G: independent review findings - 5 substantive defects
<next>  U387-D: fix NaN propagation in masked centring
97e35a2 U387-D: dimensionless phase diagrams, rank-inflation non-monotonicity
123f6f0 U387-C: reversal bounds with corrected multi-metal ligand consumption
7853855 U387-0+A+B: freeze baseline, equilibrium solver, nonlinear rank emergence
```
基线：`302ec9d5`（U3.86 最终）

---

## 8. 未完成项与原因

| 项 | 原因 | 不可代偿性 |
|---|---|---|
| **U387-E**（条件登记 / 数据缺口） | 成员 5 次连续 TIMEOUT | 无法用 B/C/D 的结果替代 |
| **U387-F**（模型族 / 可识别性） | 成员 5 次连续 TIMEOUT | 缺 Fisher / profile likelihood ⇒ 无法给出"需要什么新实验"的定量建议 |
| **独立反例文件**（B/C） | 未产出 | 内容散见于 B 主报告 §三 |
| **PR 创建** | `git ls-remote` RPC curl 56；`git fetch` invalid index-pack | 全部远程操作改用 GitHub API |

**★ 这些是"没做"，不是"做了但没做好"。因此最终判定不能是 `SUPPORTED`。**

---

## 9. 判定汇总

| 判定 | 条目数（`FINAL_EVIDENCE_MATRIX.csv`） |
|---|---|
| `SUPPORTED` | 17 |
| `COMPUTATIONALLY_SUPPORTED` | 3 |
| `REFUTED` | 5 |
| `NOT_IDENTIFIABLE` | 3 |
| `DESCRIPTIVE_ONLY` | 2 |
| `BLOCKED` | 2 |
| **合计** | **32** |

`ACCEPTANCE_CHECKLIST.csv`：**27 PASS / 2 FAIL / 7 BLOCKED**（共 36 项）

---

## 10. 结论

**U387 没有建立一个"统一理论"，但它做到了三件更有价值的事：**

1. **推翻了三条具体推理**（低秩⇒多机制、σ₂/σ₁阈值、总配体级数证伪），
   每一条都给出了可复现的反例或定量依据。
2. **证明了预注册判据无效**，并给出了替代方案（零模型相对判据 + CV 增益）。
   这避免了后续研究在无效判据上继续堆结论。
3. **明确了适用边界**：解析结论 θ ≲ 1%；真实体系 15–20% 在失效区；
   缺独立 lnK′ ⇒ 幅值归因不可判定。

**按 PLAN 的判定词，本轮为 `PARTIALLY_SUPPORTED`：**
数学结构层成立且可证伪；物理约束层成立；但归因层不可判定，
且两个工作包（E/F）未产出。

**★ 最重要的单条建议**：
不要再用 `σ₂/σ₁` 的数值论证秩。
这个统计量对噪声的期望是 0.79–0.94，比真 Rank2 还高——它测的是"谱的平坦程度"，
不是"有几个机制"。
