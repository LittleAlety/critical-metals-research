# 任务报告卡（10 字段统一模板）

- 依据：v2.1 zip `00_MASTER_AGENT_PROMPT.md` §H 末行
  > 「每个任务报告：**目标、输入、实际执行命令、版本、独立样本单位、结果、局限、异常、复核人、PASS/REVISE/BLOCKED**。」
- 日期：2026-12-01
- 为什么建这份文件：**现有各阶段报告未统一包含这 10 个字段**（审计发现 6 份报告合计缺约 35 个字段）。
  与其改动 6 份已完成报告（有引入新错误的风险），不如在这里统一补齐。
  各阶段报告仍保留细节，**本文件是字段级的合规汇总**。

---

## C210 — P04 数据语义审计

| 字段 | 内容 |
|---|---|
| **目标** | 逐行检查 D16 SI 的字段定义与代码映射；核查 `volume ratio of solvent a/b` 是否被误映射为 O/A；核查 `Ln c.c./mM` 是否进入条件键 |
| **输入** | `datasets/raw/D16/au2c00122_si_002.xlsx`（SHA `e0e5df5a89f72496…`，1202 行）+ P04 原始脚本 |
| **实际执行命令** | `python scripts/c210_phase0_freeze.py` → `c210_field_semantics.py` → `c210_duplicate_rows.py` → `c210_key_tests.py` |
| **版本** | 脚本 v1（2026-11-30）；数据 D16 v1 |
| **独立样本单位** | **1202 行 × 45 个 source reference**（不是 1202 个独立实验） |
| **结果** | `volume ratio of solvent a/b` 在 **1202/1202 行** 内和为 **10** ⇒ **是有机相内部组成，不是 O/A**；`Ln c.c./mM` 在 **22/45 来源** 为占位 0（未报告）；条件键测试 **10/10 PASS** |
| **局限** | 酸类型全缺（1202 行全 `NOT_SPECIFIED_IN_SI`）；`aicd dipole` 物理意义未知（R-05 **BLOCKED**） |
| **异常** | ① 偶数样本 median 用 `v[len//2]` 取上中位数（78/82 偶数组受影响，max 偏移 1.6352 log）② `fp_hash` 用 `range(1,2049)` 偏移一位，正确为 `range(0,2048)`；唯一指纹 95→**93** |
| **复核人** | reviewer（`outputs/reviews/C210_C214_INDEPENDENT_REVIEW.md`，5×PASS） |
| **状态** | **PASS**（含 2 处 Lead 自查异常，已修） |

---

## C211 — 全量配对重建

| 字段 | 内容 |
|---|---|
| **目标** | 修正偶数 median；重建条件键（禁止跨来源误配）；五层分级；逐条 diff 原 5,923 对 |
| **输入** | D16 1202 行；原 `PAIRS.csv`（5,923 对） |
| **实际执行命令** | `python scripts/c211_rebuild_pairs.py` → `c211_validate.py` |
| **版本** | 脚本 v2（修 solvent ratio=0 与 diff 方向两个 bug） |
| **独立样本单位** | **31 个 source reference**（配对 4,761 对是派生量，**不是** 4,761 个独立实验） |
| **结果** | 重建 **6,170 对**；五层分级：STRICT_SINGLE_PROXY **4,761** / METADATA_MATCHED 1,309 / INVALID 100；`PAIR_DIFF.csv` 覆盖 **91 个金属对**；验证 **12/12 PASS**；**STRICT_MIXTURE = 0** |
| **局限** | 无法证明同键内多金属来自同一次混合实验 ⇒ 只给 `STRICT_SINGLE_PROXY`，**不给 STRICT_MIXTURE** |
| **异常** | ① 初版把 `solvent_b_ratio=0` 当缺失 ⇒ 5,498 对被误降级（修后 STRICT_SINGLE_PROXY 572→4,761）② 新旧 `PAIRS` 的 A/B 方向约定不同（字母序 vs 原子序数），未归一会产生假信号（La/Eu +95 → 归一后 \|Δn\| ≤ 7） |
| **复核人** | auditor（`outputs/reviews/AUDITOR_C211_RECOMPUTE.md`） |
| **状态** | **PASS** |

---

## C212 — 两套数据包整合

| 字段 | 内容 |
|---|---|
| **目标** | 建立 canonical ID / duplicate map；拆解 CRST 492 pool 为 146 + 346；分层 direct/derived SF |
| **输入** | `CRST_data_v1.zip`（SHA `aa8f9a04…`）、`critical_metals_data_pilot.zip`（SHA `9c0d6f29…`） |
| **实际执行命令** | `python scripts/c212_integrate.py` |
| **版本** | 脚本 v1 |
| **独立样本单位** | **4 个独立 DOI**（pilot 侧）；文件数（146/346）**不是**独立来源数 |
| **结果** | 文件哈希 **69** 条；**3 组文件级 SHA 重复**；146/146 记录级完全相同、**0 冲突**；**492 = 146 + 346** 经集合运算验证（missing=0, extra=0, prior∩new=0）；direct SF **141**（65+76）vs derived SF **71**，**永不叠加**；`single_mixed_matches = 0` |
| **局限** | 两源无共享配体标识符（D16 只有 ECFP，D01 只有名称）⇒ **行级匹配不可行** |
| **异常** | 无 |
| **复核人** | reviewer（同 C210–C214 独立评审） |
| **状态** | **PASS** |

---

## C213 — 定向数据获取

| 字段 | 内容 |
|---|---|
| **目标** | 针对 6 个缺口做定向获取；付费墙/登录墙如实 `BLOCKED`，不绕过 |
| **输入** | Europe PMC / OpenAlex / J-STAGE / SciELO；`TARGETED_DATA_ACQUISITION.csv` 54 条候选 |
| **实际执行命令** | `python scripts/c213_targeted.py` → `c213_attempt_fetch.py` |
| **版本** | R1（2026-11-30）+ **R2 重试**（2026-12-01） |
| **独立样本单位** | **来源（DOI）**，不是 PDF 文件数 |
| **结果** | R1：42 次尝试 **0 条新数据**；R2：找到 **1 个化学上正确的 matched series**（`10.15261/serdj.26.21`，TODGA/MIDOA/TDGA，OA，PDF 1,451,269 B 可解析），**但该文 17 金属里稀土只有 Nd 一个** ⇒ **无法算稀土对选择性** ⇒ G2 `R2_PARTIAL`。**6 缺口最终：0 SATISFIED** |
| **局限** | 逐金属 D 多在论文图形里，无法结构化；唯一 OA 候选为扫描件 |
| **异常** | 报告曾出现「§0 说突破 / §2.4 说 0 条」的**内部矛盾**，已加「R1/R2 更新」块修正 |
| **复核人** | Lead 独立核实 DOI 与 PDF（OpenAlex + pdftotext） |
| **状态** | **PASS**（诚实负结果 + 1 个 T1 候选） |

---

## C214 — 配体身份恢复

| 字段 | 内容 |
|---|---|
| **目标** | 从原始 SI / 文献结构图 / 可验证数据库恢复 ligand name/SMILES/InChIKey；ECFP 只作线索 |
| **输入** | D16 RDKit 描述符 93 个 ECFP 类别 + 文献 |
| **实际执行命令** | `python scripts/c214_ligand_identity.py` |
| **版本** | 脚本 v1 |
| **独立样本单位** | **93 个 ECFP 子结构类别**（**不是 93 个配体** —— 9/93 类跨分子量，273 行 = 22.7%，恒定差 112.216 ≈ C₈H₁₆） |
| **结果** | 登记 **124 条** = 93 ECFP + 31 命名；**仅 5 个有 SMILES**（TBP/TODGA/TOPO/CMPO/Neoheptanoic Acid）；**C4 违规 = 0**（商业混合物未赋虚构 SMILES）；TBP RDKit MW **266.32 == SI 描述符 266.32**（交叉验证） |
| **局限** | 88 个类别仍无结构 ⇒ 结构特征只能靠 RDKit 描述符 |
| **异常** | 无 |
| **复核人** | reviewer |
| **状态** | **PASS** |

---

## C215 — 预注册

| 字段 | 内容 |
|---|---|
| **目标** | 把探索性观察冻结为可证伪的确认性检验；防止换阈值/特征/分组追显著 |
| **输入** | C211 配对 6,170；C210 语义审计；C213 缺口；C214 身份 |
| **实际执行命令** | `python scripts/c215_preregister.py` → `c215b_identifiability.py` → `c215c_revise.py` |
| **版本** | **v3**（v1 被 reviewer REVISE → v2 → v3） |
| **独立样本单位** | **来源（reference）**；各层 n 分别标注 |
| **结果** | 5 条假设冻结（H1 主，H2–H5 次/不可测）；**可识别性判定 `H1_NOT_IDENTIFIABLE_WITHIN_SOURCE`** —— 5 个金属对**全部**只有 1 个来源同时含两组（内 2 对）；主拆分 = L3 leave-reference-out；随机拆分禁用；4 个产出哈希已锁 |
| **局限** | H5（混合进料）`NOT_TESTABLE`：`single_mixed_matches = 0` |
| **异常** | v1 的 ICC 用 `MS_b/(MS_b+MS_w)` 得 0.922（错，把均方当方差分量）→ 改为 `(MS_b−MS_w)/n0` 得 **0.7832** |
| **复核人** | reviewer（两轮：v1 REVISE → v2 PASS） |
| **状态** | **PASS**（v3 冻结） |

---

## C217 — 条件响应与物理残差模型

| 字段 | 内容 |
|---|---|
| **目标** | 评价物理信息是否**真正改善**条件外/来源外/配体家族外预测（而非随机拆分 R²） |
| **输入** | `outputs/c211/PAIRS_REBUILT.csv` 的 STRICT_SINGLE_PROXY 层（4,761 对 / 31 来源） |
| **实际执行命令** | `python scripts/c217_model_ladder.py`；`c217_condition_extrapolation.py`；`c217_extrapolation_vs_mae.py` |
| **版本** | 脚本 v2（补三重切分 + PI/拒绝率/AD） |
| **独立样本单位** | **31 个来源**（4,761 对是派生量） |
| **结果** | B0 source-out MAE **0.6335** / series **0.5996** / ligand-family **0.5795**；**B1 条件-only 在 source-out 上 0.8465（比 B0 差 34%）**；B2 方向准确率 **68.6%**；B3/B4 在 source-out 上**更差**（0.812/0.822）但在 series 上更好（0.519/0.511）；**B5/B6 `NOT_FEASIBLE`**（缺物种平衡常数/活度系数/质子化常数）；**B7 `NOT_SUPPORTED`**（有效独立单位仅 31） |
| **局限** | ①外推诊断仅 **5/31 来源**存在外推（中位 **0%**）②**更深层：D16 的温度/溶剂/负载在 98% 来源内是常量，配体浓度 84%，唯一真正变化的是酸浓度**（39%）⇒ `B1_acid_only` 仅 +6.9%；加入 4 个来源级常量后 → **+33.6%**（因共线，单独摘除任一个只挽回很少，`lnc` 仅 +1.6%）。⇒ 准确表述是「D16 几乎没有可迁移的条件信息」，非「条件无用」 |
| **异常** | ① `n_train=31/n_test=4761` 填错（31 是来源数）已修为 4607/154 ② PI/拒绝率/AD 初版全 `N/A` ③ **三项 zip 要求指标（决策指标、条件响应曲线、交互项区间）仍缺**，正在补 |
| **复核人** | reviewer（`C217_MODEL_AUDIT.md` 首版 PASS 但被 Lead 判 **NO-GO**，因它「读 JSON 而非独立复算」；重做后独立复算成功：MAE 差 1.95e-05） |
| **状态** | **REVISE**（三项指标补齐前不完整） |

---

## C218 — 外部验证与 DOE

| 字段 | 内容 |
|---|---|
| **目标** | 检验规律能否在独立来源/新骨架/真实竞争进料中成立，并设计能区分机制的最小新实验 |
| **输入** | C213 检索结果；C212 缺口分析；C217 结论 |
| **实际执行命令** | 无实验执行（**未获批**）；文档产出由团队成员撰写 |
| **版本** | 提案 v0.1-draft（2026-12-01） |
| **独立样本单位** | 拟采 **独立批次（2 个）× 每批 3 重复**；不是「样品个数」 |
| **结果** | `EXTERNAL_VALIDATION_REPORT.md`（三方向全部负面：独立来源不可及 / 新骨架二酰胺族不可行 / 混合进料 0 条）；DOE 提案；**配体系列经 Lead 裁定由 Cyanex 改为 DGA**（TODGA vs TDGA，因 **Cyanex 不含醚氧，无法检验 H_ether**）；矩阵 `EXPERIMENT_MATRIX_DGA.csv` 78 行 |
| **局限** | MIDOA 质子化 ⇒ 退出主梯度，只剩两点；只测 Nd/Dy 一对金属；试剂成本约为 Cyanex 方案 2 倍 |
| **异常** | ① `pH_eq` 曾预填伪造测量值（`4.02/5.01…`）已清空 ② 矩阵 180 行曾因覆盖写丢失（已从 git 恢复）③ `batch_id` 曾按分块填（会与条件混淆）已改为每条件两批 ④ 离子强度第 103 行写 `0.010 M` 漏算 0.09 M NaCl，已修正为 **0.1000 M** |
| **复核人** | reviewer（`C218_CYANEX_VERIFICATION.md` PASS + `C218_DOE_REVIEW.md` REVISE，四项必改已落实） |
| **状态** | **REVISE**（等用户批准实验） |

---

## 汇总

| 阶段 | 状态 | 复核人 |
|---|---|---|
| C210 | **PASS** | reviewer |
| C211 | **PASS** | auditor |
| C212 | **PASS** | reviewer |
| C213 | **PASS** | Lead（DOI/PDF 核实） |
| C214 | **PASS** | reviewer |
| C215 | **PASS** | reviewer（两轮） |
| **C216** | **未启动**（`NO_GO` —— Gate G-B 不满足，强做等于「用计算证明假说」） | — |
| **C217** | **REVISE**（三项决策指标补齐中） | reviewer |
| **C218** | **REVISE**（等用户批准实验） | reviewer |

> 状态词按 `STATUS_VOCABULARY.md` 统一为 6 种：`PASS` / `REVISE` / `BLOCKED` / `NOT_TESTABLE` / `NO_GO` / `FAILED`。

---

*本文件只补齐「10 字段模板」这一项 zip 要求，不替代各阶段报告的细节。*
