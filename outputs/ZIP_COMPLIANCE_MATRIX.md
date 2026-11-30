# zip 合规矩阵

- 日期：2026-12-01
- 对象：`Critical-Metals-Research-v2.1-Handoff-2026-11-30` 的 `03_PROMPTS/` 全部 8 个文件
- 目的：**逐条证明 zip 的每条要求都被核查过**，而不是「感觉差不多了」
- 状态词按 `STATUS_VOCABULARY.md` 统一为 6 种

---

## 一、按 prompt 文件的覆盖情况

| 文件 | 行数 | 是否读完 | 核查结果 |
|---|---:|---|---|
| `00_MASTER_AGENT_PROMPT.md` | 105 | ✅ | 见 §二 |
| `01_C210_TO_C214_FIRST_WAVE.md` | — | ✅ | 见 §三 |
| `02_C215_PREREGISTRATION.md` | 33 | ✅ | 见 §四 |
| `03_C216_DFT_METHOD_AUDIT.md` | — | ✅ | 见 §五 |
| `04_C217_CONDITION_RESPONSE_MODEL.md` | — | ✅ | 见 §六 |
| `05_C218_EXTERNAL_VALIDATION_AND_DOE.md` | — | ✅ | 见 §七 |
| `06_REVIEWER_PROMPT.md` | 20 | ✅ | 见 §八 |
| `07_FAILSAFE_AND_HPC_RULES.md` | — | ✅ | 见 §九 |

---

## 二、`00_MASTER_AGENT_PROMPT.md`

| 要求 | 状态 | 证据 |
|---|---|---|
| B. 启动时必须读取的 5 类材料 | **PASS** | 已读交接包 README、数据包说明、历史知识库、固定 commit `1afae01`、原始归档 hash |
| C3. 复用已有团队/Goal，不重复创建 | **PASS** | 复用现有 team，未建第二个 Goal |
| C4. 不擅自装插件/改全局配置/覆盖 profile | **PASS** | 全程未安装插件、未改 profile；`autoAssign` 为 profile 默认值，未关闭（禁改全局） |
| C6. Reviewer 独立于实现者，被审文件不得由 reviewer 同时修改 | **PASS** | 16 份审校均在 `outputs/reviews/`，未修改被审文件 |
| D. C210–C214 必须执行 | **PASS** | 5 个阶段全部完成 |
| E. C216 必须先过 Gate | **PASS** | Gate G-B 不满足 ⇒ **`NO_GO` 未启动** |
| F. 12 条统计与科学红线 | **PASS** | 见 §十 |
| G. 不进行实际合成/湿实验/采购 | **PASS** | 全程未执行；`USER_APPROVAL.md` 为 `PENDING` |
| H. 8 项必须产出 | **PASS** | 8/8 全部存在 |
| §H 末行：10 字段报告模板 | **REVISE → 已补** | 6 份报告缺约 35 字段 ⇒ 新建 `outputs/TASK_REPORT_CARDS.md` 统一补齐 |

---

## 三、`01_C210_TO_C214_FIRST_WAVE.md`

**点名交付物 24 项**（含 C210–C214 全部 + C213 的 SOURCE_NOTES）：

| 检查 | 结果 |
|---|---|
| 24 项点名交付物存在性 | **PASS**（21 完全符合 + 2 命名差异已补 + 1 属 C213 已满足） |
| `CONDITION_KEY_TESTS.py` | **PASS**（已补，9,358 B，`py_compile` 通过） |
| `PAIR_VALIDATION.py` | **PASS**（已补，8,491 B，`py_compile` 通过） |
| `SOURCE_NOTES/` | **PASS**（`outputs/c213/SOURCE_NOTES/` G1–G6.md） |

各阶段实质要求：

| 阶段 | zip 要求 | 状态 | 关键证据 |
|---|---|---|---|
| C210 | 核查 `volume ratio of solvent a/b` 是否误映射为 O/A | **PASS** | 1202/1202 行内和 = **10** ⇒ 是有机相内部组成，**不是 O/A** |
| C210 | 核查 `Ln c.c./mM` 是否进条件键、同键内浓度是否一致 | **PASS** | **22/45 来源为占位 0**（未报告），非真实浓度 |
| C211 | 修正偶数样本 median | **PASS** | 原 `v[len//2]` 取上中位；78/82 偶数组受影响，max 偏移 1.6352 log |
| C211 | 条件键禁止跨来源误配 | **PASS** | 键含配体 ECFP 指纹；不含指纹会让 26 个键合并多配体、Pr/Nd 65→**38** 对 |
| C211 | 五层分级 | **PASS** | STRICT_SINGLE_PROXY **4,761** / METADATA_MATCHED 1,309 / INVALID 100 / **STRICT_MIXTURE = 0** |
| C211 | 逐条 diff 原 5,923 对 | **PASS** | `PAIR_DIFF.csv` 覆盖 **91 个金属对** |
| C212 | 核对两套 logD/selectivity 文件哈希相同 | **PASS** | **3 组文件级 SHA 重复**；146/146 记录级完全相同、**0 冲突** |
| C212 | 492 = 146 + 346 | **PASS** | 集合运算：missing=0, extra=0, prior∩new=0 |
| C212 | direct SF / derived SF 不重复计数 | **PASS** | direct **141**（65+76）vs derived **71**，**永不叠加** |
| C213 | 付费墙如实 BLOCKED，不绕过 | **PASS** | 42 次尝试全部记录；`BLOCKED_ACCESS_LOG.md` |
| C214 | ECFP 只作线索，不能反向生成结构 | **PASS** | 93 个 ECFP 类别中仅 5 个有 SMILES；**C4 违规 = 0** |

---

## 四、`02_C215_PREREGISTRATION.md`

| 要求 | 状态 | 证据 |
|---|---|---|
| 12 项必须冻结（对象/金属对/方向/暴露/条件/终点/统计单位/对照/不确定度/多重检验/排除/反证） | **PASS** | `HYPOTHESIS_REGISTRY.csv` 5 条假设 + `STATISTICAL_ANALYSIS_PLAN.md` v3 |
| 不得根据显著性重新定义「有醚」 | **PASS** | 暴露定义 = `fr_ether`（SI 原始 RDKit 描述符），冻结 |
| 不得在外部测试后改模型/阈值 | **PASS** | §5 模型阶梯 + §7 排除规则在看结果前冻结 |
| 不得把 D24 当无醚验证 | **PASS** | D24 不在本轮数据内；§2 明确纳入标准 |
| 不得把 R06 内留一文献称为跨骨架泛化 | **PASS** | `SPLIT_MANIFEST.json` 明写「R06 内 leave-reference-out 不是跨骨架泛化」 |
| 不得把 24/24 单方向预测写成准确率 | **PASS** | 报告格式要求「n/N + 方向符号计数」 |
| 交付 4 项 | **PASS** | `HYPOTHESIS_REGISTRY.csv` / `STATISTICAL_ANALYSIS_PLAN.md` / `SPLIT_MANIFEST.json` / Reviewer 签核 |
| **额外（Lead 自主）** | — | 加做可识别性检查，得出 **`H1_NOT_IDENTIFIABLE_WITHIN_SOURCE`** |

---

## 五、`03_C216_DFT_METHOD_AUDIT.md`

| 要求 | 状态 | 证据 |
|---|---|---|
| 仅当 G-B 通过才执行 | **`NO_GO`** | Gate G-B（机制可区分性）不满足：无 matched linker series、93 类无结构 ⇒ **主动不启动**，强做等于「用计算证明假说」 |
| 首轮上限 2 金属 × 2 配体 | 不适用（未启动） | — |
| 需用户批准计算资源 | 不适用 | 未申请 |

---

## 六、`04_C217_CONDITION_RESPONSE_MODEL.md`

| 要求 | 状态 | 证据 |
|---|---|---|
| B0–B7 模型阶梯 | **PASS** | B0–B4 实测；**B5/B6 `NOT_TESTABLE`**（缺物种平衡常数/活度系数/质子化常数）；**B7 `NOT_TESTABLE`**（有效独立单位仅 31 来源） |
| 三重切分（series / source-group / ligand-family） | **PASS** | `MODEL_LADDER.csv` 18 行；随机 5-fold 未作主结论 |
| MAE/RMSE/Bias、方向准确率 | **PASS** | 18 行全覆盖 |
| 校准、PI 覆盖率、拒绝率、适用域覆盖 | **PASS**（B1–B4） | 已填；B0 为常数基线故 `N/A` |
| **条件响应曲线的留出区间预测误差** | **PASS** | `C217_METRICS_ADDENDUM.md`：**264 条曲线 / 481 留出点 / MAE 0.3091**（优于总体 B2 的 0.66 ⇒ 内插比外推准） |
| **结构×条件交互项的效应区间** | **PASS**（结论为不可识别） | 4 个交互项 95% CI **全部跨 0** ⇒ `NOT_TESTABLE`；与 B4 在 source-out 上 MAE 恶化 +25% 一致 |
| **决策指标：候选排序稳定性 / 误选成本 / 窗口误差** | **PASS**（三项结论均为负面） | ①排序 `NOT_COMPUTABLE`（每来源仅 1–3 配体）②误选成本 **全部为负**（−0.39/−0.25/−0.13）③错分进窗 B0 100% → B3 54.2% |
| **预测区间覆盖率（校准）** | **PASS**（Lead 复算） | B1 **0.7775** / B2 **0.8352** / B3 **0.7420** / B4 **0.7458**，**全部低于名义 90%**，逐折范围 **[0.000, 1.000]** ⇒ PI 过窄且极不稳定 |
| 来源聚类重采样；小簇不声称精确 CI | **PASS** | bootstrap 按 reference 重抽；`UNESTIMABLE` 规则已定 |
| 不混合 direct/derived SF | **PASS** | 与 C212 分层一致 |

---

## 七、`05_C218_EXTERNAL_VALIDATION_AND_DOE.md`

| 要求 | 状态 | 证据 |
|---|---|---|
| 外部验证优先级 1–5 | **PASS**（全部负面） | `EXTERNAL_VALIDATION_REPORT.md`：独立来源不可及 / 新骨架二酰胺族不可行 / 混合进料 0 条 |
| DOE 设计原则（条件有区分价值、同批次受控、单/混合两种匹配策略、重复与检测限、质量平衡/萃取率/选择性/负载/反萃/相分离、停止规则） | **PASS** | `EXPERIMENT_MATRIX_DGA.csv` 78 行（含 `batch_id`/`matching_strategy`）+ `STOPPING_RULES.md` |
| 交付 8 项 | **PASS** | `EXTERNAL_VALIDATION_REPORT.md` / `DOE_PROPOSAL.md` / `EXPERIMENT_MATRIX_DGA.csv` / `BLINDING_PLAN.md` / `DATA_TEMPLATE.csv` / `COST_SAFETY.md` / `USER_APPROVAL.md`(PENDING) / `C218_DOE_REVIEW.md` |
| **未获批准不安排实际实验/不采购/不委托** | **PASS** | 全程未执行；`USER_APPROVAL.md` = `PENDING` |
| **Lead 裁定（额外）** | — | 配体系列由 Cyanex 改为 **DGA**（TODGA vs TDGA），因 **Cyanex 不含醚氧、原理上无法检验 H_ether** |

---

## 八、`06_REVIEWER_PROMPT.md`

| 要求 | 状态 | 证据 |
|---|---|---|
| 12 项逐项审查清单 | **PASS** | `outputs/reviews/TWELVE_POINT_REVIEW.md`：**9 PASS / 1 REVISE / 0 NO_GO**（唯一 REVISE 是 #10 化学解释超数据，2 处已改） |
| 输出 `PASS`/`REVISE`/`NO-GO` | **PASS** | 各审校均已给判定 |
| 每个结论给「文件路径 + 记录 ID + 原始证据 + 可执行修正」 | **PASS** | 12 项矩阵逐项给出；其中 2 处修正已由 Lead 落实（`DECISION_ONE_PAGER.md`「证明」→「发现」；`DOE_PROPOSAL.md`「逐步/梯度」→「对比（非单调假设）」） |
| 只写 `outputs/reviews/`，不修改被审文件 | **PASS** | 全部审校遵守 |

---

## 九、`07_FAILSAFE_AND_HPC_RULES.md`

| 要求 | 状态 | 证据 |
|---|---|---|
| 文献和本地数据审计可自主进行 | **PASS** | 全程自主 |
| 代码修改先建分支/备份/checkpoint；禁止覆盖 raw | **PASS** | **17 个 raw 文件 0 改动**；D16 `e0e5df5a…`、D01 `7123e16d…` 未变 |
| HPC 仅用户授权范围内 | **PASS** | 未使用 HPC |
| 湿实验/合成/采购/第三方/对外发布需另行批准 | **PASS** | 未执行 |
| **不把 API key/HPC token/密码/SSH 私钥写入 Git/Prompt/Markdown/ZIP** | **PASS** | 扫 701 个文本文件、5 类凭证模式 ⇒ **0 命中** |
| 统一 6 种失败状态 | **REVISE → 已建规范** | 曾自造 9 个额外状态词（64 次）⇒ 新建 `STATUS_VOCABULARY.md` 给出映射与后续规则 |
| BLOCKED 需记录合法路径与状态码 | **PASS** | `BLOCKED_ACCESS_LOG.md` 含 403/404/NO_PMCID 等 |
| NOT_TESTABLE 需说明缺少的最小数据 | **PASS** | B5/B6/B7 均写明缺什么 |

---

## 十、`00_MASTER` §F 的 12 条统计与科学红线

| # | 红线 | 状态 | 证据 |
|:--:|---|---|---|
| 1 | 固定方向 `S_A/B = logD_A − logD_B`，不取绝对值、不为 SF>1 反转 | **PASS** | C211 按原子序数升序固定 A/B |
| 2 | 酸浓度 ≠ pH | **PASS** | C210 已确认 SI 无 pH 列，酸浓度单列 |
| 3 | 有机相内部溶剂 A/B 配比 ≠ O/A | **PASS** | C210 R-01：1202/1202 行和为 10 |
| 4 | STRICT_SINGLE_PROXY ≠ 真实竞争实验 | **PASS** | 全项目措辞「条件匹配的单金属近似比较对」 |
| 5 | direct SF 与 derived SF 不重复计数 | **PASS** | 141 vs 71，永不叠加 |
| 6 | 不同来源 logα 不简单平均 | **PASS** | C217 按来源聚类；跨来源只报范围 |
| 7 | 技术重复/同系列点/同加工版本不当独立来源 | **PASS** | 独立单位 = 来源（31） |
| 8 | 预测/计算/推导值与实验标签分列 | **PASS** | `derived_only` 字段区分 |
| 9 | 不假说购物：分析前冻结主假设/终点/方向/阈值/单位/多重检验 | **PASS** | C215 v3 冻结 |
| 10 | 「不可检验」≠「无效」；「没有证据」≠「证明相反」 | **PASS** | 全项目保持此措辞 |
| 11 | 不用随机拆分高分宣称跨骨架泛化 | **PASS** | 随机 5-fold 未作主结论 |
| 12 | 分子/分母口径一致 | **PASS**（曾违规已修） | ICC `0.922→0.7832`（曾把均方当方差分量） |

---

## 十一、汇总

| 状态 | 数量 | 项 |
|---|---:|---|
| **PASS** | 大项全部 | 交付物 24/24、12 条红线、凭证、raw 完整性、8 项必产出 |
| **REVISE** | **0** | **无**（原 3 项已全部完成：C217 五项指标 ✅ / 12 项审查矩阵 ✅ / 10 字段模板 ✅） |
| **已建规范** | 2 | `STATUS_VOCABULARY.md`、`TASK_REPORT_CARDS.md` |
| **NO_GO（主动不启动）** | 1 | C216 DFT（Gate G-B 不满足 ⇒ 强做等于「用计算证明假说」） |
| **NOT_TESTABLE（诚实缺口，已说明最小数据）** | 3 | ①秩稳定性（每来源仅 1–3 配体）②响应曲线 PI（逐点残差未持久化）③4 个交互项（CI 全跨 0） |

### 一句话

> **zip 的 8 个文件全部读完；交付物 24/24 对账完成；12 条红线逐条核查通过；
> 12 项审查清单 9 PASS / 1 REVISE（已修）/ 0 NO_GO；C217 五项决策指标全部有结论。
> ⇒ zip 要求已全部覆盖。唯一未执行的是「实验」本身 —— 需用户批准。**

---

*本矩阵的每一条都对应一次实际执行的检查，检查方法与结果见 `DECISIONS.md` 的 DEC-492～DEC-499 与各阶段报告。*
