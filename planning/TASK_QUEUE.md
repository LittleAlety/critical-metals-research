# 初始任务计划（Conductor 种子，不是第二个运行态任务板）

状态：SEEDED（首轮已建）。Lead 创建实际任务后记录 project ID ↔ conductor ID。依赖使用实际返回 ID。每项验收须可从文件核查。禁止把下表写成“已完成”。

## 首轮实际映射（2026-11-27）

| project ID | conductor ID | 实际 owner | 状态 | 备注 |
|---|---|---|---|---|
| SYS-01 | t1 | lead (claim) | **done** | 2026-11-28T02:44Z Lead complete；reports/setup.md + toolProbe 更正 + DEC-005~010 + 本映射 |
| LIT-01 | t2 | literature (assign) | in_progress | 2026-11-27T18:39Z 曾被 chemistry **auto** 认领（rev 5，角色越界）；2026-11-28T02:43Z Lead 改派回 literature（rev 6，claimKind=assign）；`literature/citation_matrix.md` 已落盘待提交审议 |
| DATA-01 | t3 | data (assign) | in_progress | 两个交付物已落盘（locate 186 行 + dedup 77 行），待成员 complete；rev 2 |
| CHEM-01 | t4 | chemistry (claim) | **done** | 2026-11-27T20:59Z Lead 审议通过；rev 4 |
| CHEM-03 | t5 | chemistry (assign) | **done** | R12 Shannon 半径表取数；Lead 代为执行，`chemistry/notes/shannon_radii.md`；rev 3 |
| DATA-02 | t6 | data (assign) | **done** | D01 MARIS v1 **首个真实下载轮**；764 行、SHA-256 可复算；`datasets/audit/D01_audit.md`；rev 3 |
| REV-01 | t7 | reviewer (assign) | **done** | G1 独立审校（v1），判 **REVISE**；`reviews/gate1.md` 218 行；13 条必改项已全部采纳；rev 4 |
| DATA-03 | — | lead | **已由 t6 吸收** | D01 严格配对覆盖率即 `D01_audit.md` §3 |
| **DATA-05** | — | lead | **本轮新增（无板任务，Lead 直接执行）** | **D16/R06 原始 SI 取数 + 严格七元键配对**：`datasets/raw/D16/`（3 文件 17.7 MB）+ `datasets/audit/D16_audit.md` + `d16_stats.py`。**这是 G1 通过的决定性一步** |
| **REV-02** | t8 | reviewer (assign) | in_progress | G1 **v3** 复审（R06 取数后重判）；输出 `reviews/gate1-v3.md`，不覆盖 v1 版 |
| DIR-01 | — | lead | **已由 `reports/gate1.md` v3 承担** | 判定 **PASS**（v2 CONDITIONAL → v3 PASS），撤回 DEC-014 降级请求 |

**产物路径以实际建团时任务详情为准**（t2=t2 详述引用 literature/citation_matrix.md；t3/t4 同）。下表“交付与验收”为种子计划，实际以 conductor task details/acceptance 为准；冲突时以 conductor 为准并在此登记。

**已登记的文件名分歧**（种子计划名 vs 实际交付物名，均以实际盘上文件为准）：
- LIT-01：计划 `literature/verification.md` → 实际 `literature/citation_matrix.md`
- DATA-01：计划 `datasets/audit/access.md` → 实际 `datasets/audit/D01_D02_D16_locate.md` + `datasets/audit/dedup_matrix.md`
- CHEM-01：计划 `chemistry/speciation-audit.md` → 实际 `chemistry/notes/speciation_map.md` + `chemistry/notes/formula_readiness.md`
- DATA-03（计划 `paired-coverage.md`）已被 DATA-02（t6）的「严格同条件配对覆盖率」吸收，不单独立项；TH-01/TH-02 仍 PLANNED。

**autoAssign 误派已实测发生一次**（t2 于 2026-11-27T18:39Z 被 chemistry 自动 claim，见 DEC-006/DEC-008）。缓解：每建任务立即显式 assign，每轮 `team_task_list` 复核归属，误派即 release+改派。

| ID | Priority | Owner | Dependencies | Files（独占） | 交付与验收 |
|---|---:|---|---|---|---|
| SYS-01 | 100 | Lead | 无 | reports/setup.md | 实际 DSH/插件版本、engine、九个核心工具、Goal/权限、预算；测试创建→审议与拒绝路径 |
| LIT-01 | 95 | literature | SYS-01 | literature/verification.md | 核 R01–18 的 DOI/标题、卷期及来源；每条记录可访问程度，纠错与反例 |
| DATA-01 | 95 | data | SYS-01 | datasets/audit/access.md | D01/D02/D16 文件、许可、hash；原始上游依赖；不可获取明确标记 |
| CHEM-01 | 90 | chemistry | SYS-01 | chemistry/speciation-audit.md | 核查公式及反应电荷、参考态、pH、单位；记录必要修订 |
| LIT-02 | 80 | literature | LIT-01 | literature/critical-metal-map.md | Co/Ni、Li/Mg、Ga/In、Cu/Ni、Pd/Pt 分别查机制及数据；无则记录检索式与限制 |
| DATA-02 | 85 | data | DATA-01 | datasets/audit/schema.md | 原始字段与字典映射、重复/缺失/条件风险；源文件保留 |
| DATA-03 | 80 | data | DATA-02 | datasets/audit/paired-coverage.md | 严格同条件/单金属 proxy/近似配对计数、来源独立组；不得猜数 |
| DATA-04 | 70 | data | DATA-02 | datasets/audit/properties.md | 10 个结构可核配体试查 pKa/logP/水溶性，区分实测预测，统计缺失 |
| CHEM-02 | 70 | chemistry | CHEM-01,LIT-01 | chemistry/mechanism-map.md | 比较至少两个竞争解释，标出可测变量、最接近研究与反例 |
| TH-01 | 88 | chemistry | CHEM-01 | chemistry/theory-verification.md | 核验 T01–T04 与所选 T05–T10 的计量、标准态、单位和极限；独立复算 EX01–EX05，登记问题及证据定位 |
| TH-02 | 75 | data | DATA-02,TH-01 | datasets/audit/formula-feasibility.md | 按 T01–T12 筛选真实可获得参数；区分物性、实验标签、模型量，检查 EX06–08 与误差/分组设计 |
| REV-01 | 65 | reviewer | LIT-01,DATA-03,CHEM-01,TH-01,TH-02 | reviews/gate1.md | 独立检查来源/配对/公式；PASS/REVISE/NO-GO，每项理由 |
| DIR-01 | 60 | Lead | REV-01,LIT-02,DATA-04,CHEM-02 | reports/gate1.md | 比较不少于3个可检验方向（证据不足可少于3并解释），明确研究对象、指标、资源、失败门；等待后续范围批准 |

首轮只创建 SYS-01 与三个初始并行任务，其余按依赖逐步加入。预算不足则优先 DATA-01 和 LIT-01，不硬凑论文数量。所有成员 complete 必须带文件路径、来源、验证方式、未解决事项，Lead 审议前重新打开产物。Reviewer 不直接改他人结论，先报告问题。
