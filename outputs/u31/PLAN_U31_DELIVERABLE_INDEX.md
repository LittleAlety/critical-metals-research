# PLAN U 3.1 交付物索引

**生成**：2026-12-08
**总计**：56 个文件，分布在 9 个包目录

---

## 一、最终交付物（`outputs/u31/`）

| 文件 | 内容 |
|---|---|
| **`PLAN_U31_FINAL_REPORT.md`** | **主报告**——六项交付的完整结论 + 五个问题的回答 |
| **`PLAN_U31_FINAL_VERDICT.json`** | **机器可读判定**——所有数字、证据等级、限制 |
| **`PLAN_U31_DELIVERABLE_INDEX.md`** | 本文件 |
| **`PLAN_U31_SHA256SUMS`** | 全部交付物的 SHA256（56 项，已自校验）|
| **`PLAN_U31_REPRODUCIBILITY_REPORT.md`** | 复现步骤与验证方法 |
| **`PLAN_U31_LIMITATIONS.md`** | 全部局限的汇总 |

---

## 二、按交付项组织

### R1：CPFE 数学/代码重审（`outputs/u051_1/`、`outputs/u051_2/`）

| 文件 | 内容 | 关键结论 |
|---|---|---|
| `U051_1_AUDIT.md` | Agent 1 的独立审计 | 发现 `Var(ν)` 遗漏 |
| `U051_1_LEAD_AUDIT.md` | **Lead 独立审计** | 发现自耦合 bug |
| `U051_1_ADJUDICATION.csv` | 对 Agent 1 两个异常的裁决 | `rank_fd=3` 是 FD 噪声 |
| `U051_1_TEST_RESULTS.csv` | 修复前测试 | 高负载误差 10.6% |
| `U051_1_FIXED_VERIFICATION.csv` | **修复后验证**（16 行）| 误差降至 `1.1e−11` |
| `U051_1_RANK1_TEST.csv` | rank-1 结构验证 | σ₂/σ₁ ≈ 4.3e−17 |
| `U051_1_VARIANCE_REGIME.csv` | `Var(ν)` 适用区间 | `C0/L_T > 1e−1` 必须修正 |
| `U051_1_RESPONSE_JAC_AGREEMENT.csv` | 解析 vs FD 一致性 | — |
| `U051_1_FIM_IDENTIFIABILITY.csv` | FIM 初步分析 | 单条件欠定 |
| `U051_1_LEAD_TEST_RESULTS.csv` | Lead 的测试结果 | — |
| `U051_1_VERDICT.json` | Agent 1 判定（含自相矛盾）| 已裁决 |
| **`U051_2_VARBAR_SINGULARITY.md`** | **`Var/ν̄` 奇点分析** | 反例成立但不物理 |

**对应脚本**：
- `scripts/u051_1/u051_1_lead_audit.py`
- `scripts/u051_1/u051_1_variance_regime.py`
- `scripts/u051_1/u051_1_adjudicate.py`
- `scripts/u051_1/u051_1_find_missing_term.py`
- `scripts/u051_1/u051_1_true_bug.py`
- `scripts/u051_1/u051_1_fix_and_verify.py`
- `scripts/u051_2/u051_2_varbar_singularity.py`

### R2：广义多态秩理论（`outputs/u054/`）

| 文件 | 内容 | 关键结论 |
|---|---|---|
| `U054_THEORY.md` | 秩理论 + M1/M2/M3 定义 | **已修正 crossover 错误** |
| `U054_RANK_CONDITIONS.md` | 秩成立/破坏的条件 | `∃(∂lnD_i/∂ε_j)_direct ≠ 0` |
| `U054_MODEL_COMPARISON.csv` | 三模型对比 | M1:28 参数, M2:15, M3:42–56 |
| `U054_VERDICT.json` | Agent 2 判定 | **已修正 `key_findings`** |
| **`U054_CROSSOVER_RESOLUTION.md`** | **矛盾解决** | **两方都错；判据是比值检验** |

**对应脚本**：
- `scripts/u054/u054_ratio_test.py`

### R3：统一 Gibbs 框架（`outputs/u055/`）

| 文件 | 内容 | 关键结论 |
|---|---|---|
| **`U055_THERMO_FRAMEWORK.md`** | **完整框架** | 3 自由度，G 的两项关键修正 |
| **`U055_ACCOUNTING_RULES.md`** | **9 条记账规则** | 可复用，防止重犯 |
| `U055_RANK_FROM_GIBBS.md` | 从 Gibbs 导出秩 | M2/M3 的物理机制 |
| `U055_CONSISTENCY_TESTS.csv` | T1–T4 结果 | **全部 PASS** |
| `U055_T2_RESOLUTION.md` | T2 的三次失败诊断 | 错的全是检验 |
| `U055_GRADIENT_DECOMPOSITION.md` | 梯度误差逐项拆解 | 两项恰好抵消 |
| `U055_VERDICT.json` | 判定 | `COMPUTATIONALLY_SUPPORTED` |

**对应脚本**：
- `scripts/u055/u055_minimal_system.py`（**可复用模块**）
- `scripts/u055/u055_t2_final.py`
- `scripts/u055/u055_grad_decompose.py`

### R4：参数可辨识性（`outputs/u056/`）

| 文件 | 内容 | 关键结论 |
|---|---|---|
| `U056_FIM_BASELINE.csv` | FIM 奇异值 | 单条件秩 14/28 |
| `U056_DESIGN_INFORMATION_GAIN.csv` | 各设计的信息增益 | **数值不可解释（见下）** |
| `U056_MINIMUM_CONDITIONS.md` | 最少条件数 | 2 个 C0 水平 |
| `U056_PROPOSED_EXPERIMENT.md` | 提出的实验方案 | 27 条件，`PROPOSED` |
| `U056_VERDICT.json` | Agent 4 判定 | **已加 Lead 复核** |
| **`U056_INFO_GAIN_BUG.md`** | **负信息增益 bug** | `logdet` 指标误用 |
| **`U056_INFO_GAIN_FIX.md`** | 修正后的分析 | 用秩+谱比值替代 |
| **`U056_VERIFY_FIM_RANK.csv`** | **Lead 独立复核** | 秩确认，加关键限定 |

**对应脚本**：
- `outputs/u056/u056_fim_analysis.py`（Agent 4）
- `scripts/u056/u056_verify.py`（**Lead 独立复核**）
- `scripts/u056/u056_info_gain_fix.py`（**bug 修正**）

### R5：独立实验数据（`outputs/u057/`）

| 文件 | 内容 | 关键结论 |
|---|---|---|
| `U057_DATA_CANDIDATES.csv` | 7 个候选数据集 | — |
| `U057_1970_TERNARY_DEEP_CHECK.md` | 1970 论文深度核查 | Type ②，非 Type ① |
| `U057_PERTURBATION_TAXONOMY.md` | 5 类扰动分类 | — |
| `U057_SEARCH_LOG.md` | 搜索日志 | — |
| `U057_VERDICT.json` | Agent 5 判定 | **已修正为 `APPROXIMATELY_TESTABLE`** |
| **`U057_CORRECTION_TESTABILITY.md`** | **修正说明** | 为什么不是 `NOT_TESTABLE` |

### R6：分子尺度参数桥（`outputs/u058/`）

| 文件 | 内容 | 关键结论 |
|---|---|---|
| `U058_BRIDGE_FRAMEWORK.md` | 5 步转换链 | — |
| `U058_ERROR_PROPAGATION.md` | 误差传播 | `δ(ln K) = 3.19` |
| `U058_STATE_VARIABLE_INTERFACE.md` | 分子描述符 ≠ 状态变量 | `q → ∞` 会架空秩定理 |
| `U058_FEASIBILITY_AUDIT.csv` | 12 个体系的可行性 | — |
| `U058_VERDICT.json` | Agent 6 判定 | `NOT_COMPUTABLE` |
| **`U058_LEAD_VERIFICATION.md`** | **Lead 独立复核** | 算术正确；**误差结构缺失** |

**对应脚本**：
- `scripts/u058/u058_verify.py`

### 独立复核（`outputs/u31_review/`）

| 文件 | 内容 |
|---|---|
| `U31_REVIEW_U051_1.md` | 对 R1 的复核 → **CONFIRMED** |
| `U31_REVIEW_U054.md` | 对 R2 的复核 → **CONFIRMED_WITH_ERROR** |
| `U31_REVIEW_U057.md` | 对 R5 的复核 → **PARTIALLY_CONFIRMED** |
| `U31_REVIEW_VERDICT.json` | 汇总判定 + 3 矛盾 + 3 反例 |

---

## 三、基线冻结（`outputs/u31/baseline/`）

| 文件 | 内容 |
|---|---|
| `BASELINE.json` | 基线元数据 |
| `BASELINE_SHA256SUMS` | 11 个文件的校验和 |
| `GIT_STATE.json` | Git 状态快照 |
| `BASELINE_AUDIT.md` | 基线审计 |
| `DELIVERABLE_INVENTORY.csv` | 28 行交付物清单 |

---

## 四、脚本清单（可执行）

| 脚本 | 用途 | 输出 |
|---|---|---|
| `scripts/cpfe_multimetal.py` | **核心模型**（已修 2 bug + 加 3 断言）| — |
| `scripts/u31_baseline_freeze.py` | 基线冻结 | `outputs/u31/baseline/` |
| `scripts/u051_1/u051_1_lead_audit.py` | Lead 独立审计 | — |
| `scripts/u051_1/u051_1_variance_regime.py` | 方差项区间 | `U051_1_VARIANCE_REGIME.csv` |
| `scripts/u051_1/u051_1_adjudicate.py` | 异常裁决 | `U051_1_ADJUDICATION.csv` |
| `scripts/u051_1/u051_1_find_missing_term.py` | 反推缺失项 | — |
| `scripts/u051_1/u051_1_true_bug.py` | 定位真 bug | — |
| `scripts/u051_1/u051_1_fix_and_verify.py` | 修复验证 | `U051_1_FIXED_VERIFICATION.csv` |
| `scripts/u051_2/u051_2_varbar_singularity.py` | 奇点分析 | `U051_2_VARBAR_SINGULARITY.md` |
| `scripts/u054/u054_ratio_test.py` | 比值检验 | `U054_CROSSOVER_RESOLUTION.md` |
| `scripts/u055/u055_minimal_system.py` | **Gibbs 模块**（T1–T4）| 自检输出 |
| `scripts/u055/u055_t2_final.py` | T2 正确实现 | `U055_T2_RESOLUTION.md` |
| `scripts/u055/u055_grad_decompose.py` | 梯度拆解 | `U055_GRADIENT_DECOMPOSITION.md` |
| `scripts/u056/u056_verify.py` | FIM 独立复核 | `U056_VERIFY_FIM_RANK.csv` |
| `scripts/u056/u056_info_gain_fix.py` | logdet bug 修正 | `U056_INFO_GAIN_FIX.md` |
| `scripts/u058/u058_verify.py` | 误差传播复核 | `U058_LEAD_VERIFICATION.md` |

---

## 五、按证据等级组织

| 等级 | 结论 |
|---|---|
| **`PROVEN`** | `rank(J) = 1`（外积形式，结构性）|
| **`DERIVED`** | `rank(J) ≤ q`；比值检验判据；FIM 秩；误差传播算术 |
| **`COMPUTATIONALLY_SUPPORTED`** | CPFE 修复后的数值精度；Gibbs T1–T4 |
| **`DESCRIPTIVE`** | 1970 数据的扰动分类 |
| **`EXPLORATORY`** | 1970 数据的定量使用 |
| **`NOT_IDENTIFIABLE`** | 单条件下的 `(logK, ν)` |
| **`NOT_TESTABLE`** | — |
| **`APPROXIMATELY_TESTABLE`** | UT07（rank-1 检验）|
| **`NOT_COMPUTABLE`** | 绝对 `K`（分子尺度）|
| **`UNCERTAIN`** | 相对趋势的可靠性 |
| **`REFUTED`** | Agent 2 的「crossover 证伪 M2」；复核者的「crossover 证伪 M1」|

---

## 六、阅读顺序建议

**若只有 10 分钟**：
1. `PLAN_U31_FINAL_REPORT.md` 的「摘要」+「§9 五个问题」

**若有 30 分钟**：
1. 上述内容
2. `U051_1_FIXED_VERIFICATION.csv`（看 bug 修复的实证）
3. `U054_CROSSOVER_RESOLUTION.md`（看三方都错的判据问题）

**若要做后续研究**：
1. `U055_ACCOUNTING_RULES.md`（避免重犯热力学错误）
2. `U056_PROPOSED_EXPERIMENT.md`（下一步实验）
3. `PLAN_U31_LIMITATIONS.md`（知道边界在哪）
4. `U058_LEAD_VERIFICATION.md` §三（误差结构的核心缺失）
