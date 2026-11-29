# Project state

- Version: **0.3 深化版**（2026-11-29 新目标 goal-596aa483 启动）
- Status: **【进行中 —— 新长期目标 goal-596aa483】核心结论仍是「醚氧决定方向」，但正在做三项深化：(1) 泛化性检验 ✅ 已完成（W41/W42，两项都失败，定位了「R06 化学空间极窄」这一根本限制）；(2) 机制探针 ✅ 已完成（W43，醚 AUC=0.930 主导，芳香环是辛普森悖论）；(3) 找更多受控对照 ⏳ 待做。**
- Scope: 独立关键金属选择性分离研究
- Current gate: **判定 v9（CONDITIONAL）**：有稳健的描述性规律，但机制未验证、化学分类只 DGA 侧独立确认
- Last verified: 2026-11-29（241 文件 sha256 全过）
- Lead session: `session-0a520c9c-b934-4a6c-8b15-d647844eebc0`（root，name=lead）
- Goal status: **`goal-596aa483` 进行中（120 轮上限）**；前序 goal-fcabf95c 已完成
- Runtime / plugin: DSH **0.2.2-rc.5**；`dsh-team-conductor` **v1.8.2**；engine = **session**；compaction 未挂载
- Budget: 24 轮；reviewer 成员 1 名（16 份审校报告）
- Current tasks: **15 个全部 done（t1–t15）**
- 当前数字: DEC **278** 条 / EVIDENCE_LEDGER **206** 条 / W 文档 **41** 篇 / 审校 **16** 份 / 文件 **241**
- Blockers（结项时仍未解）:
  ① **R06 里唯一的有醚/无醚同论文对照只有 1 个**（ref=5）⇒ W37 的 n=1 无法扩展（W38 已证明）
  ② **化学分类只 DGA 侧独立验证**（W29 的 4/4，来自论文 SI 合成路线）；其余四类靠描述符推断
  ③ **机制未解释**——为什么醚氧会改变轻/重稀土偏好，完全空白
  ④ **H_ether 与 H_flexibility 部分混杂**（phi=0.589；W36 匹配后仍成立但不彻底）
  ⑤ **学位论文与专利库 BLOCKED**（6 类渠道，OATD/DART/EThOS/BASE/Google Patents/Espacenet 全 403/404/000）
  ⑥ **幅度不可预测**（动力学主导，D21 已证）
- 新增限制（W41/W42）: **85% 不可能**——R06 的 70 个酰胺配体最大 Tanimoto **中位 0.80**、最小 0.30，71% 观测在 ≥0.7 区 ⇒ **「92.6%」只适用于与 R06 配体 Tanimoto ≥0.7 的新配体，对真正新骨架无信息**；且 LOSO 因 ECFP 单链接 chaining 而完全由阈值决定（不可用）
- 新增机制结论（W43）: **`fr_ether` 单变量 AUC=0.930**；柔性次级（0.75–0.81）；**芳香环是辛普森悖论**（控制醚后四格一致：有醚 −1.19/−1.03、无醚 +0.33/+0.22）；**醚氧数目只有 0/1，无法检验剂量**
- Next action: **目标第 3 项 —— 找更多「同骨架只换连接基」的受控对照**，把 W37 的 n=1 扩大；同时这是唯一能真正扩展化学空间的办法。最小实验设计仍见 `reports/W5_data_requirements.md` v4：
  **2 骨架 × 2 酸度 × 1 对连接基（-CH₂- vs -O-）× 14 金属 = 112 D 值**
- Last checkpoint: 2026-11-29T19:40+08:00（W40 完成，等 REV-16 核 92.6%）

## 结项时的最终证据链

| 层 | 证据 | 强度 | 文件 |
|---|---|---|---|
| 1. 全体关联 | 64 个双酰胺，6/6 金属对显著（p=0.0010–0.0230，cluster-robust permutation） | 强 | W33/W35 |
| 2. 阈值稳健 | ΔlogD 阈值 0.01–0.10 下差距稳定 7–10pp | 强 | W35 |
| 3. 柔性控制 | 8 对匹配对照，8/8 有醚更负（p=0.0078） | 中 | W36 |
| 4. 只换连接基 | 同论文同条件，4/6 对翻转（n=1） | 强（机制）/弱（统计） | W37 |
| 5. 组内一致 | 12 个同论文组，9 个一致 | 中—强 | W38 |
| 6. 范围 | 只适用 O 给体酰胺；菲罗啉/BTP 类不符 | — | W39 |
| 7. 可用性 | **Nd/Dy LORO 92.6%**；Eu/Gd 81.5%、Sm/Eu 79.1%、La/Ce 71.7%、Gd/Tb 65.9%、Pr/Nd 59.6% | — | W40 |

## 交付物

| 文件 | 内容 |
|---|---|
| `reports/VERDICT_SUMMARY.md` | **单页判定摘要**（给读者） |
| `reports/decision.md` | 完整判定书 v9 |
| `reports/W5_data_requirements.md` | 数据需求书 v4（112 D 值最小设计） |
| `datasets/audit/ree_direction.py` | **判断工具**（2 参数规则 + 不适用判定） |
| `datasets/audit/W40_usability.md` | 可用性评估 + LORO 精度 |
| `datasets/audit/CALIBER_CARD.md` | 口径卡（流程约束） |

每轮追加或更新实际任务 ID、产物、证据编号、未解决问题、下一步、资源消耗及是否需暂停。不得将计划填成已完成事实。

## 本轮实际产物（2026-11-28 第二轮+，含 R06 取数与 v3 重判）

| 产物 | 状态 | 性质 |
|---|---|---|
| **`datasets/raw/D16/`（3 文件，17.7 MB）** | **本轮新增：R06 原始 SI** | Europe PMC 官方 API 合法取得；XLSX SHA-256 `e0e5df5a…6cde1` |
| **`datasets/audit/D16_audit.md`** | **本轮新增** | R06 审计 + 严格七元键配对 + **D01 效应缩水判定（措辞已收紧）** |
| **`datasets/audit/d16_stats.py`** | **本轮新增** | 可复算脚本（含配体 ECFP 指纹键） |
| **`reports/gate1.md`（v5）** | **G1 门报告** | ② PASS（STRICT_SINGLE_PROXY）+ 3 条 caveat；修 3 处硬错误 + 撤回错误 ρ 论证 + 方向 B 换理由；**v5 再修口径混用（16 倍→A 为 1.0 倍/B 为 31.9 倍）与 §5.4 交叉引用**；门判定 **PASS-WITH-CAVEAT** |
| `reviews/gate1.md`（218）、`reviews/gate1-v3.md`（154）、**`reviews/gate1-v4.md`（53 行）** | **三轮** reviewer 审校 | REV-01 REVISE（13 条已采纳）；**REV-02 REVISE（9 条，抓到 3 个 Lead 不会发现的错误）**；**REV-03 REVISE（九条确认已改，另抓口径混用 + 交叉引用 2 处，已修）** |
| `datasets/raw/D01/ree_lgD_pH_data_clean.csv` | 已下载 | 764 行，SHA-256 `7123e16d…5279` |
| `datasets/audit/D01_audit.md`、`d01_stats.py` | D01 审计 | 含删失敏感性、Spearman、键敏感性 |
| `chemistry/notes/shannon_radii.md` | R12 取数 | 497 行；查明 Co/Ni 自旋态反转、Pt²⁺ 跨来源 |
| `reports/lead-verification.md` | Lead 核查 | Crossref 6 条 + RT ln10/Davies 复算 |
| `DECISIONS.md` | 更新 | DEC-011~**DEC-024**（含 ρ 口径规则、独立单位 ≤18、配体共线性、**DEC-024 跨口径不可拼接**） |
| `EVIDENCE_LEDGER.md` | 更新 | **新增 C013–C024**（D02 上游记录级确认、45 来源、R06 条件列、严格配对、D01 缩水、ρ 多口径、D01↔R06 边界、**C020 行级匹配不可行、C021 ρ 对集依赖、C022 独立单位≤18、C023 配体共线**） |
| `datasets/DATASETS.md` | 更新 | **D16 从 B 级升 A 级且已实测**；D02 上游记录级确认 |
| `MANIFEST.sha256` | 已重生成 | 见文件 |

## v0.2 理论层更新

已交付 T01–T12、合成例题及公式采用规范。**T05 的金属侧参数缺口已由 `shannon_radii.md` 解除**（配体侧与水合侧仍未解，建议改为 PARTIAL_PARAMETERS——留给 chemistry 成员，Lead 未代改）。TH-01/TH-02 仍为 PLANNED。

## G3 实际产物（2026-11-28）

| 产物 | 性质 |
|---|---|
| `reports/gate3.md`（v2） | **G3 门报告**，判定 PASS-WITH-CAVEAT |
| `datasets/audit/G3_condition_baseline.md` + `g3_condition_baseline.py` | ① 条件基线（C5' 补丁）：结构 6/8 对优于条件 |
| `datasets/audit/G3_multiple_testing.md` + `g3_multiple_testing.py` | ② 多重校正：M=91 存活 4 对；**加 k 惩罚只剩 3 对** |
| `datasets/audit/G3_confound_and_hypothesis.md` + `g3_effect_hypothesis.py` + `g3_sample_size_confound.py` | ③ 样本量混杂排除（T3 p=0.000）；④ C033' 假说（**降为 HYPOTHESIS**） |
| `datasets/audit/G3_leave_one_condition.md` + `g3_leave_one_condition.py` | ① 留一条件：**只有 Nd/Dy 全过**；La/Ce 与 Gd/Tb 的 D2 = 0.0% |
| `reviews/gate3.md`（93 行） | REV-05 独立审议：判 REVISE（窄），5 处论证修正，**门判定本身同意** |
| `DECISIONS.md` | **DEC-034~040**（含 **DEC-038 撤回偏差说、DEC-039 归一化 lift、DEC-040 k 惩罚**） |
| `EVIDENCE_LEDGER.md` | **C034~C040**（含 **C038 RETRACTED、C039 跨对不可比 lift、C040 k 惩罚**） |

## 三次门判定汇总

| 门 | 判定 | 核心正面结论 | 核心负面结论 |
|---|---|---|---|
| **G1** | PASS-WITH-CAVEAT | R06 原始 SI 取得；严格配对可做（153 键/95.3%） | D01 的「100% 方向一致」是方向偏斜 |
| **G2** | PASS-WITH-CAVEAT | Nd/Dy 有样本外方向预测力 | 「真前瞻 4/4」不具判别性；Pr/Nd 无预测力 |
| **G3** | PASS-WITH-CAVEAT | 结构优于条件（6/8）、过 M=91 校正、过样本量置换 | **只有 Nd/Dy 全过四项检验**；C033' 仅中等支持 |
