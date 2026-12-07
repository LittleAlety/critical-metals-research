# PLAN U 2.1 最终交付索引（U2.1.1 重建版）

**生成**：`scripts/pe_g259_u2111_closure.py`
**★ 本版按 PLAN U 3.0 §3.2.B 的要求，把交付物分为四类，以解决旧版「16/16 vs 27/27」的口径混用。**

---

## 一、四分类明细

### 原始交付物（13 / 13）

| 文件 | 说明 | 存在 |
|---|---|---|
| `freeze/SOURCE_LOCK.json` | U042：来源冻结锁 | ✅ |
| `freeze/main.pdf` | U042：U040 原始 PDF（1,454,869 字节） | ✅ |
| `freeze/SHA256SUMS` | U042：23 文件校验和 | ✅ |
| `freeze/SOURCE_FREEZE_REPORT.md` | U042：冻结报告 | ✅ |
| `u040_figure4_14points_VERIFIED.csv` | U043：14 点数字化（唯一可用答案） | ✅ |
| `u043_qc/U043_QC_REPORT.md` | U043：QC 报告 | ✅ |
| `u044/DATA_OVERLAP_VERDICT.md` | U044：独立性审计 | ✅ |
| `u045/U045_MODEL_SPEC.md` | U045：CPFE 模型规格 | ✅ |
| `u045/U045_TESTS_REPORT.md` | U045：10/10 测试报告 | ✅ |
| `u046/U046_PREREGISTRATION.md` | U046：预注册 | ✅ |
| `u046/ANSWER_SEAL.json` | U046：答案封存 | ✅ |
| `u047/U047_prediction.csv` | U047：70 行预测 | ✅ |
| `u047/U047_params.json` | U047：参数 | ✅ |

### 后续补充（17 / 17）

| 文件 | 说明 | 存在 |
|---|---|---|
| `u047/U047_VERDICT.md` | U047 最终裁决（M1 artifact 识别） | ✅ |
| `u047/U047_SCORE_REPORT.md` | U047 评分报告 | ✅ |
| `u047/U047_BIAS_DIAGNOSIS.md` | U047 偏差诊断（teammate） | ✅ |
| `u047/U047_BIAS_DIAGNOSIS_REVIEW.md` | U047 偏差诊断复核 | ✅ |
| `u047/U047_BIAS_ADJUDICATION.md` | U047 分歧裁决（原因未定） | ✅ |
| `u049/U049_SEARCH_RESULTS.md` | U049 首版检索（V1） | ✅ |
| `u049/U049_SEARCH_RESULTS_V2.md` | U049 重做版（V2） | ✅ |
| `u049/U049_FINAL_VERDICT.md` | U049 终裁（检索强度不足） | ✅ |
| `u049/U049_CANDIDATE2_1970_VERDICT.md` | 1970 三元体系（UT07 3/7） | ✅ |
| `u049/U049_CANDIDATE_SSW_CYANEX272_VERDICT.md` | Cyanex 272（首个非 DGA） | ✅ |
| `u049/U049_CANDIDATE_DGDGA2020_VERDICT.md` | DGDGA2020（同配体） | ✅ |
| `u049/U049_DGDGA2020_CHECK.md` | DGDGA2020 核查（teammate） | ✅ |
| `u049/U049_DGDGA2020_FINAL_VERDICT.md` | DGDGA2020 重判（同组 8 人） | ✅ |
| `u049/U049_UT07_APPROXIMATE_TEST.md` | UT07 近似秩检验 | ✅ |
| `u049/U049_CROSS_FAMILY_SHAPE_TEST.md` | 跨家族形状检验（r=−0.1457） | ✅ |
| `review/U044_U049_REVIEW.md` | U044/U049 复核裁决 | ✅ |
| `../../PLAN_U/EVIDENCE_STANDARD.md` | 证据标准（含旧三查） | ✅ |

### 汇总报告（5 / 5）

| 文件 | 说明 | 存在 |
|---|---|---|
| `u048/U048_FINAL_REPORT.md` | UT01–UT07 + CEIL 终版 | ✅ |
| `PLANU21_DELIVERY_INDEX.md` | 2.1 交付索引 | ✅ |
| `GOAL_ACCEPTANCE_AUDIT.md` | 12 项验收报告 | ✅ |
| `LITERATURE_INDEX_README.md` | 文献索引说明 | ✅ |
| `LITERATURE_LOCAL_INDEX.csv` | 旧文献索引（6 列） | ✅ |

### 自动化验收证据（1 / 1）

| 文件 | 说明 | 存在 |
|---|---|---|
| `LITERATURE_LOCAL_INDEX.csv` | （同旧索引，由脚本生成） | ✅ |

## 二、口径对照（解决 16 vs 27）

| 数字 | 旧口径 | 本版口径 |
|---|---|---|
| **16** | 「工作包主交付物」| **= 原始交付物（13）+ 部分汇总报告** |
| **27** | 「验收证据文件」| **= 12 子要求的 check 列表去重合计** |
| **本版合计** | — | **见 §一 的各类小计** |

**★ 关键**：**这三个数字测的不是同一个东西，不应相加或互相替代。**

## 三、U2.1.1 新增产物（不属于 2.1，属 3.0）

| 文件 | 用途 |
|---|---|
| `outputs/u2111/BASELINE_AUDIT.md` | §3.1 Git 基线审计 |
| `outputs/u2111/BASELINE_MANIFEST.json` | §3.1 关键文件哈希 |
| `outputs/u2111/GIT_STATE.json` | §3.1 Git 状态机读 |
| `outputs/u2111/MANIFEST_AUDIT.md` | §3.2.E MANIFEST 诊断 |
| `outputs/u2111/MANIFEST_AUDIT.json` | §3.2.E 诊断机读 |
| `outputs/u2111/MANIFEST_REVISION_LOG.json` | §3.2.E 修订日志（旧哈希保留） |
| `outputs/u2111/RECONCILIATION_REPORT.md` | §3.2 数字不一致对账 |
| `outputs/u2111/LITERATURE_INDEX_UPGRADE.md` | §3.3 索引字段拆分说明 |
| `outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv` | §3.3 新索引（13 列） |
| `outputs/u2111/UPDATED_EVIDENCE_STANDARD.md` | §3.4 五维独立性框架 |
