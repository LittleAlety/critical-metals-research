# Critical Metals Research Observatory

> **当前入口：Master Research Plan v1.0**
> - 📋 [**MASTER_RESEARCH_PLAN.md**](MASTER_RESEARCH_PLAN.md) —— 13 阶段总方案（每阶段 9 项：目的/前置/任务/技术路线/文件结构/验收/失败预案/分工/交付物）
> - ▶️ 第一轮执行 Prompt：[P00](prompts/P00/PROMPT.md) · [P01](prompts/P01/PROMPT.md) · [P02](prompts/P02/PROMPT.md) · [P03](prompts/P03/PROMPT.md)
> - 📊 已有证据库：[**判定摘要**](reports/VERDICT_SUMMARY.md) · [判定书 v9](reports/decision.md) · [数据需求书](reports/W5_data_requirements.md)
> - 📜 台账：[DECISIONS](DECISIONS.md)（325 条） · [EVIDENCE_LEDGER](EVIDENCE_LEDGER.md)（236 条）
> - ⚖️ [DATA_NOTICE.md](DATA_NOTICE.md)：本仓库**不重分发**第三方原始数据

---

## 项目概况

v0.3 | 2026-11-29 | 独立预研种子知识库 + Master Plan v1.0（不是已完成的研究报告）

本项目探索稀土与关键金属的选择性分离、配体设计、配位化学、物性、计算化学与 AI 筛选。先积累可核验证据，再选择问题。与其他仓库无研究依赖。

## 启动入口
- [研究范围](RESEARCH_SCOPE.md)；[项目状态](PROJECT_STATE.md)；[决策](DECISIONS.md)；[证据台账](EVIDENCE_LEDGER.md)；[变更记录](CHANGELOG.md)。
- [主 Agent Prompt](agents/START_PROMPT.md)（解压后直接交给 DeepSeek Harness）；[成员简报](agents/ROLE_BRIEFS.md)；[Schedule 指令](agents/SCHEDULE_PROMPTS.md)。
- [团队协议](standards/AGENT_TEAM_PROTOCOL.md)；[证据标准](standards/EVIDENCE_STANDARDS.md)；[权限与预算](standards/SAFETY_AND_BUDGET.md)。
- [任务计划](planning/TASK_QUEUE.md)；[90天路线](planning/90_DAY_ROADMAP.md)；[课题矩阵](planning/RESEARCH_DIRECTION_MATRIX.md)。
- [文献矩阵](references/REFERENCES.md)；[数据资源](datasets/DATASETS.md)；[数据字典](datasets/DATA_DICTIONARY.md)；[术语表](GLOSSARY.md)；[GitHub 初始化](GITHUB_INIT.md)。

## 知识索引（建议依序阅读 01–09，再按需要学习 10–17）
- [溶剂萃取基础](knowledge/01-extraction-basics.md)
- [分配比、萃取率与选择性](knowledge/02-distribution-selectivity.md)
- [萃取自由能、活度与热力学循环](knowledge/03-thermodynamics.md)
- [水相物种、pH、稳定常数与离子强度](knowledge/04-speciation.md)
- [萃取剂家族及分子结构](knowledge/05-extractant-families.md)
- [配位化学、水合与竞争置换](knowledge/06-coordination-hydration.md)
- [稀土化学与镧系选择性](knowledge/07-lanthanides.md)
- [关键金属分离的体系地图](knowledge/08-critical-metal-pairs.md)
- [性质地图：从分子到配方及工艺](knowledge/09-properties.md)
- [量子化学：金属配合物计算与审计](knowledge/10-quantum-chemistry.md)
- [分子动力学、自由能和界面](knowledge/11-molecular-simulation.md)
- [实验测量、误差与机制证据](knowledge/12-experimental-methods.md)
- [数据集构建、来源独立性与质量](knowledge/13-data-construction.md)
- [小数据机器学习与筛选可靠性](knowledge/14-ml-screening.md)
- [主动学习、多目标及实验预算](knowledge/15-active-learning.md)
- [工程与环境约束](knowledge/16-process-sustainability.md)
- [开放问题与可证伪研究构想](knowledge/17-open-problems.md)

## 定量理论增强层（v0.2）

- [12 个公式与理论专题](theory/README.md)
- [综合例题](theory/WORKED_EXAMPLES.md)；[公式采用规范](theory/FORMULA_PROTOCOL.md)；[补充文献](theory/REFERENCES.md)
- [交付检查报告](theory/VALIDATION.md)

## 研究模板
- [文献笔记](templates/LITERATURE_NOTE.md)
- [数据审计](templates/DATA_AUDIT.md)
- [假设卡](templates/HYPOTHESIS_CARD.md)
- [交接与汇报](templates/HANDOFF_AND_REPORT.md)

## 实际状态与限制
本包含原创知识整理、资源链接和执行计划。已在线查找核心来源，未下载原始实验数据，未复现研究模型或计算，未测试本机插件，未创建或修改 GitHub 仓库。文献仅完成入口级检查；逐条全文定位、数据许可及真实配对覆盖仍需 Agent 执行。不要把建议和假设当作结果。目录 literature/、chemistry/、reviews/、reports/ 等在后续实际产出时建立。

建议先运行 G0–G1（24轮预算，逐步派活），确认插件工具、数据许可、同条件配对和独立来源后决定是否启动下一阶段。
