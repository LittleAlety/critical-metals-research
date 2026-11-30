# 交付物索引

- 生成日期：2026-12-01
- 仓库：https://github.com/LittleAlety/critical-metals-research
- 远端 main：`6194a8b3fe61`
- 规模：`outputs/` 下 **200 个可读交付文件**，合计约 **9.4 MB**（不含 PDF/XML 全文原件）
- 完整性：**全仓 CSV 列数 100% 一致 · MANIFEST.sha256 0 不匹配 · git tag `p00-baseline` 已建**

---

## 一、先读这三份（如果你只读三份）

| 文件 | 作用 | 大小 |
|---|---|---:|
| **`outputs/DECISION_ONE_PAGER.md`** | **给决策者的一页总结** —— 想回答什么 / 查出什么 / 没证明什么 / 要你决定什么 | 5.9 KB |
| **`outputs/V21_CLOSING_REPORT.md`** | **结项报告** —— 八条实证结论（带强度分级）+ 九条方法论陷阱 | 11.3 KB |
| **`outputs/NAMING_MAP.md`** | **阶段对照** —— zip 的 C210–C218 对应到哪个目录（防误读） | 2.6 KB |
| **`outputs/R41_R67_SYNTHESIS.md`** | **★ R41–R67 的 27 轮综合分析总结** —— 五层递进、12 个文件的核心发现、八次自我更正、可执行规格 | 见文件 |

---

## 二、按阶段索引

| 阶段 | 目录 | 文件数 | 体量 | 核心产出 |
|---|---|---:|---:|---|
| C210 Phase0 冻结 | `outputs/c210/` | 9 | 264 KB | 字段语义审计 · 条件键测试 **10/10 PASS** · 重复行分析 |
| C211 配对重建 | `outputs/c211/` | 5 | 1.9 MB | **6,170 对**重建 · 12/12 验证 · 三层分级 |
| C212 数据整合 | `outputs/c212/` | 6 | 252 KB | 文件哈希 69 · **492 规范测量** · **414 规范配对** · 血缘 |
| C213 定向获取 | `outputs/c213/` | 7 | 71 KB | 54 候选 · 42 次尝试 · 6 缺口（**0 新数据**）· T1 追查 |
| C214 配体身份 | `outputs/c214/` | 3 | 77 KB | **124 条登记**（93 ECFP + 31 命名）· C4 违规 **0** |
| C215 预注册 | `outputs/c215/` | 7 | 36 KB | 5 条假设 · 统计方案 v3 · **可识别性判定 `H1_NOT_IDENTIFIABLE`** |
| **C215-exec 三层** | `outputs/c215_exec/` | 8 | 35 KB | L-A 单源 / L-B 来源级 / L-C 配体类别 |
| **C217 模型阶梯** | `outputs/c217/` | 14 | 327 KB | **B0–B7 全部有结论** · 外推诊断 · **结项裁定** |
| **C218 DOE** | `outputs/c218/` | 20 | 190 KB | 外部验证 · **DGA 实验提案**（待批）· 一页决策摘要 |
| P00 仓库审计 | `outputs/p00/` | 11 | 392 KB | 仓库审计 · **448 条公式审计** · 基线清单 |
| P01 文献审计 | `outputs/p01/` | 33 | 484 KB | 修复后 **42 行数据库** · 25 行深审 · **17/17 PASS** |
| P02 / P03 | `outputs/p02/`, `p03/` | 7 / 6 | 50 / 31 KB | 系统冻结 · 数据库 schema |
| P04 文献抽取 | `outputs/p04/` | 33 | 2.8 MB | **22/22 篇** · 18 条 SF 记录 · 0 REJECT |
| **独立审校** | `outputs/reviews/` | 20 | 2.3 MB | 12 份审校报告 + 最终验收审计 |

---

## 三、关键结论在哪

| 想查什么 | 去这里 |
|---|---|
| **为什么说「现有数据回答不了」** | `c215/IDENTIFIABILITY_CHECK.md` |
| **ICC 双口径（49.2% vs 78.3%）** | `c215_exec/LB_RESULT.json` + `c217/C217_MODEL_REPORT.md` §0 |
| **条件信息为何不可跨源迁移** | `c217/EXTRAPOLATION_DIAGNOSIS.txt` |
| **为什么 C217 无法检验核心假说** | `c217/C217_VERDICT.md` Q1 |
| **配体为什么选 TODGA/TDGA** | `c218/LEAD_RULING_LIGAND_SERIES.md` |
| **实验规模与成本** | `c218/DECISION_SUMMARY.md` + `c218/COST_SAFETY.md` |
| **待批准事项** | `c218/USER_APPROVAL.md`（A1–A8） |
| **全仓数字是否可信** | `reviews/V21_FINAL_ACCEPTANCE_AUDIT.md`（含口径纪律检查表） |
| **方法论陷阱清单（9 条）** | `V21_CLOSING_REPORT.md` §4 |

---

## 四、红线与纪律记录

| 文件 | 内容 |
|---|---|
| `DECISIONS.md` | **491 条决策记录**（DEC-001…DEC-491，无缺号），含每一次修正与其理由 |
| `EVIDENCE_LEDGER.md` | 证据台账（C001… 含 RETRACTED 标记） |
| `MANIFEST.sha256` | 当前状态哈希（**0 不匹配**）；历史版本 `MANIFEST.sha256.p00-baseline` |
| `MANIFEST_README.md` | 说明「清单必然过期」的固有特性 |
| `outputs/REPO_CONSISTENCY_AUDIT.md` | 全仓一致性自检 |
| `outputs/REPO_CLEANUP_PLAN.md` | 冗余文件识别与处置 |

---

## 五、本阶段**没有**做的事（明确记录）

| 未做 | 原因 |
|---|---|
| 任何湿实验 | **未获用户批准**（v2.1 zip 明确禁止） |
| C216 DFT | **Gate G-B 不满足**；强做等于「用计算证明假说」 |
| 采购试剂 / 委托第三方 | 同上 |
| 混合进料数据获取 | 现存数据 **0 条**四值齐备；未找到 |

---

*本索引只列 `.md` / `.csv` / `.json`；PDF 与 XML 全文原件在 `outputs/*/fulltext/`（未计入体量统计）。*
*完整性可用 `python scripts/fix_csv_columns.py` 与 `MANIFEST.sha256` 自检命令复核。*
