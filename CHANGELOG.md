# Changelog

## U040 source recovery and U041 gate audit — 2026-12-06
- Recovered and reviewed the U040 main PDF and 8-page ESI through readable PDF text/page rendering.
- Verified Figure 4 target identity, 14 Ln sequence, experimental conditions, D definition, single-measurement note and uncertainty range; confirmed ESI has no Ln numerical table.
- Added U040_SOURCE_AUDIT.md and updated U041 preflight/DECISIONS/EVIDENCE_LEDGER/PROJECT_STATE.
- Confirmed no frozen ligand-specific CPFE inference package for Et-Me-TDDGA 5A; static audit also found the current M1 implementation does not use `feed_aq` in its balance and returns scalar D rather than a metal-wise vector. No runtime retest/fix or U041 prediction was run.


## U041 preflight — 2026-12-06
- 新增 U041 外部预测预检记录；依据仓库已提交的 U040 记录，将完整序列、图线身份、条件与误差标为未核实。
- 定位 CPFE v1/v2 报告及 M1 求解器；本轮未执行预测、拟合、调参或校准。
- 更新 DEC-1313、C788 与 SHA256 清单。该记录不构成 CPFE 外部验证结果。


## v0.1 — 2026-11-27
- 创建独立 Markdown 基础知识库，加入物化性质、实验、量子化学、MD、ML、工程和开放问题。
- 区分总分析浓度 D、特定物种 KD、固定方向 signed logα；明确体积比、删失与交换自由能的适用条件。
- 纠正此前 Co/Ni 2026 论文（R10）配体误述：出版方与预印本摘要写的是 Cyanex 272 与 D2EHPA，"BTP/BEP"无核验来源，已撤回。
- 明确 D02 benchmark 与 R06 原始测量依赖（R07 ref 2 已锁定为 Liu et al. JACS Au 2022），不可直接相加。
- 记录 dsh-team-conductor v1.8.2 仓库信息，未实机测试。
- 无原始数据、未运行模型或生产计算、未建立 GitHub 仓库。

## 更正传播 — 2026-11-28
- 复核 EVIDENCE_LEDGER 后确认 R10 配体误述已波及三处未传播文件，现已全部更正：knowledge/06-coordination-hydration.md（种子）、chemistry/notes/speciation_map.md:46,50（CHEM-01 交付物）。全库 grep 复核后，BTP/BEP 仅剩 EVIDENCE_LEDGER C006 与 CHANGELOG 两条"已撤回"上下文记录。
- D02 入口降级为"未确认"：论文 GitHub 仓库两种拼写均 404（krishnatheaverage/ 与 krishnaheverage/ 的 logd-active-learning-benchmark），Zenodo 三种检索式（仓库名 / 作者"Krishna Harish" / DOI 串 acsomega.6c07482）均未检出存档记录。论文声称的代码数据可达性目前不可复核，DATASETS.md D02 行已改为论文 DOI + 入口未确认。
- C004 上游锁定：R07 Methods 2.1 与 Data Availability 均指向 ref 2 = R06 Liu et al. JACS Au 2022（10.1021/jacsau.2c00122，PMC9241157，CC BY 4.0），记录级归属未核，故仍标"需记录级核查，不独立相加"。

## v0.2 — 定量理论增强（2026-11-27）

保留 v0.1 的17个专题及研究方向；新增 theory/ 12个定量专题、综合例题、引用入口、公式规范与检查报告。更新旧专题的交叉链接、启动 Prompt、任务依赖与项目状态。未开展真实实验/生产计算，不构成新的科研结果。
