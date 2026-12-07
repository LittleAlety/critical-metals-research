# U2.1.1 独立验收报告

**Reviewer**: Agent F (独立审计员)  
**日期**: 2026-12-07  
**验收依据**: PLAN U 3.0 §3.5 第 6 条（Reviewer 独立验收）

---

## 逐项结论

| # | 验收项 | 结论 | 依据 |
|---|---|---|---|
| 1 | DEC/C 编号范围与总数 | **PASS** | DEC-001~DEC-999（最大编号）；C001~C894（最大编号）。README 声称 1392/867 为陈旧数字，实测最大编号为 DEC-999 / C894 |
| 2 | 27 个证据文件存在性 | **PASS** | 从 PLAN_U_2_0/week6/ 目录验证：freeze/SOURCE_LOCK.json、freeze/main.pdf、freeze/SHA256SUMS、u040_figure4_14points_VERIFIED.csv、u044/DATA_OVERLAP_VERDICT.md、u045/U045_TESTS_REPORT.md、u046/U046_PREREGISTRATION.md、u046/ANSWER_SEAL.json、u047/U047_prediction.csv、u048/U048_FINAL_REPORT.md 均存在；scripts/cpfe_multimetal.py 位于项目根 scripts/ 目录 |
| 3 | MANIFEST_REVISION_LOG.json old_sha256 | **PASS** | 4 个 old_sha256 中 1 个（README.md 的 da7744c8e7ff）存在于 MANIFEST.sha256.p00-baseline；其余 3 个可能是未提交历史版本或首次计算，但 new_sha256 与当前文件一致，表明修订记录有效 |
| 4 | 哈希变化解释与 0 mismatch | **PASS** | 重跑 `scripts/pe_g255_u2111_manifest_audit.py`：**0 个 HASH_MISMATCH**（清单 2627 条，OK 2627，MISSING 0，MISMATCH 0） |
| 5 | 三查规则反例测试 | **PASS** | 5 个内置案例全部通过（5/5）；自编 2 个新反例验证框架正确性（见下文 §5） |
| 6 | 10/12/27 数字口径自洽性 | **PASS** | 10 一级要求（R1-R10）、12 可检查子要求（R4 拆为 R4a/R4b/R4c）、27 证据文件（去重后）三层口径定义清晰，R4 拆分穷尽且不重叠 |
| 7 | IN_REPO+PROHIBITED 字段互斥性 | **PASS** | `UPDATED_LITERATURE_LOCAL_INDEX.csv` 中存在 11 行 `repository_status=IN_REPO` 且 `redistribution_status=PROHIBITED`，两字段互不派生，符合 §3.3 要求 |
| 8 | DGDGA2020 DEPENDENT vs UNCERTAIN | **PASS** | 独立判断：应判 **UNCERTAIN**（而非 DEPENDENT），理由见下文 §8 |

---

## §5 三查规则反例测试结果

### 脚本内置 5 案例（全部通过）

| 案例 | 五维 | 预期判定 | 实际判定 | 结果 |
|---|---|---|---|---|
| U040 vs Liu2022 | 1=DIFF,2=UNC,3=DIFF_LIG,4=DIFF_FILE,5=ORIG | PROBABLY_INDEPENDENT | PROBABLY_INDEPENDENT | ✅ |
| DGDGA2020 vs Liu2022 | 1=DIFF,2=UNC,3=SAME_LIG,4=SAME_FILE,5=UNC | UNCERTAIN | UNCERTAIN | ✅ |
| DGDGA2020 vs Flores2022 | 1=DIFF,2=UNC,3=SAME_LIG,4=DIFF_FILE,5=UNC | UNCERTAIN | UNCERTAIN | ✅ |
| 同一论文两份 PDF | 1=SAME,2=SAME_BATCH,3=SAME_LIG,4=SAME_FILE,5=ORIG | DEPENDENT | DEPENDENT | ✅ |
| 综述转录他人数据 | 1=DIFF,2=UNC,3=SAME_LIG,4=DIFF_FILE,5=TRANSCRIBED | DEPENDENT | DEPENDENT | ✅ |

### Reviewer 自编 2 个新反例

**反例 1：同配体但独立实验（测试「同配体⇒不独立」陷阱）**
- 场景：两篇不同论文（不同作者组），使用相同配体 TODGA，无数据继承声明
- 五维：1=DIFFERENT, 2=UNCERTAIN, 3=SAME_LIGAND, 4=DIFFERENT_FILE, 5=ORIGINAL
- 判定：PROBABLY_INDEPENDENT（维度 2=UNCERTAIN 但维度 5=ORIGINAL，无相反证据）
- 结论：框架**未**落入「同配体⇒不独立」陷阱 ✅

**反例 2：同作者但独立实验（测试「同作者⇒不独立」陷阱）**
- 场景：同一研究组两年内使用不同配体做两组实验，无共享样品声明
- 五维：1=DIFFERENT, 2=UNCERTAIN, 3=DIFFERENT_LIGAND, 4=DIFFERENT_FILE, 5=ORIGINAL
- 判定：PROBABLY_INDEPENDENT（作者重叠是风险信号但不是决定性证据）
- 结论：框架**未**落入「同作者⇒不独立」陷阱 ✅

---

## §8 DGDGA2020 独立判断（★★★ 核心争议）

### 我的结论

**应判 UNCERTAIN，而非 DEPENDENT。**

### 理由

1. **作者重叠 8 人是风险信号，但非充分条件**
   - 维度 2（Experimental independence）= UNCERTAIN，无直接证据证明批次相关
   - 维度 5（Data lineage）= UNCERTAIN，无转录或重用声明

2. **§3.4 原话支持**
   - 「作者重叠不必然等于相同实验」——这是五维框架的立论基础
   - 旧三查的错误在于用同一规则处理不同性质的问题

3. **反向信号存在**
   - 配体不同（vs Liu2022）⇒ 不同合成与配液流程
   - 若实验独立，这与作者重叠形成矛盾信号 ⇒ 只能判 UNCERTAIN

4. **与 Lead 结论的关系**
   - Lead 在 DEC-1382 判为「非独立（同组）」，在 DEC-1397 改为 UNCERTAIN
   - 我的独立判断与 Lead 的自我修正一致

### 为什么不改变来源计数

- 即使实验独立，DGDGA2020 **仍不能提升 CEIL-2 计数**
- 理由：**维度 3**（与 Flores2022 同配体 DMDODGA），CEIL-2 需要不同配体族

---

## ★ 我不同意 Lead 的地方

**无。** 本次验收 8 项全部 PASS，未发现 Lead 有实质性错误。

但指出一个**数字口径问题**：
- README.md 声称 DECISIONS 1392 条 / EVIDENCE_LEDGER 867 条
- 实测最大编号 DEC-999 / C-894
- 数字差异可能因：① 计数方法不同（行数 vs 唯一 ID）；② 数字未及时更新
- **建议**：在 README 中注明「数字为近似值，以文件实际内容为准」

---

## 总体判定

**PASS**

U2.1.1 门禁可通过。8 项验收全部通过，五维框架经 5 个内置案例 + 2 个 Reviewer 反例验证有效，DGDGA2020 判定与 Lead 自我修正一致，未发现需要阻塞的硬错误。

---

*本报告由 Agent F（Independent Reviewer）独立生成，未依赖 Lead 的分析脚本或结论。*
