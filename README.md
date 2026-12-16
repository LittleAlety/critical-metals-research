# Critical Metals Research Observatory

> **最新证据更正（2026-12-14，U396）**：[20轮执行与数据审计](outputs/u396/U396_20_LOOP_REPORT.md)。Baldwin S1/S4 已按样品号关联29/29；旧图像 D 的质量守恒偏差超过10%有11/20，相关 U393–U395 定量反证暂降级为待重新数字化核验。直接水浓度、条件数学结论保留；跨来源验证仍未完成。

> **当前研究入口（2026-12-11；分支 `research/u388-independent-parameters`）**
> - 📌 [U393 最新完成审计](outputs/u393/U393_C17_ONLINE_EXECUTION_RECORD.md) · [阶段状态](outputs/u393/U393_COMPLETION_STATUS.md)
> - 🧪 [U394-A01 多储库平衡求解器](outputs/u394/U394_A01_REPORT.md) · [U394-A02 活度系数](outputs/u394/U394_A02_REPORT.md) · [U394-A03 两相分配](outputs/u394/U394_A03_REPORT.md) · [U394-A04 硝酸根物种与电荷平衡](outputs/u394/U394_A04_REPORT.md) · [U394-A05 全隐式响应](outputs/u394/U394_A05_REPORT.md) · [U394-A06 两相电化学平衡](outputs/u394/U394_A06_REPORT.md) · [U394-A07 Baldwin 可辨识性审计](outputs/u394/U394_A07_REPORT.md) · [U394-A08 独立酸/配体来源](outputs/u394/U394_A08_REPORT.md) · [U394-A09 SI 定位与数据提取门禁](outputs/u394/U394_A09_REPORT.md)
> - 🧮 [C1.7 稳定 SVD 数值结果](outputs/u393/U393_C17_FINITE_STEP_RANK_NODE_RUN.json)
> - 🧪 [Woodhead 酸负载留系列验证](outputs/u393/U393_C21_WOODHEAD_LEAVE_SERIES_OUT_REFIT.json)
> - 💧 [Baldwin 水负载分析](outputs/u393/U393_C22_BALDWIN_GROUPED_LOEO.json)
> - ⚖️ [Baldwin 金属 D—水负载配对检验](outputs/u393/U393_C31_BALDWIN_D_WATER_PAIRED_DIGITIZATION.json)
> - 🧭 **当前阶段：U393 原有 C1.7/C2 与 C3 同源数据恢复已验收；U394-A01–A06 合成模型验证通过，A07/A08 完成真实来源数据与可辨识性审计；A09 已定位 Nobley 官方 SI，PDF 二进制提取仍受阻；真实体系拟合与跨来源预测仍未完成。**
> - ⚠️ [研究分支与 main 的差异](https://github.com/LittleAlety/critical-metals-research/compare/main...research/u388-independent-parameters)；尚未合并 main。
> - ⚖️ [DATA_NOTICE.md](DATA_NOTICE.md)：第三方原始数据不整体再分发；逐表许可与来源信息按研究记录核验。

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
**本句为 v0.3 时期的状态描述，现已过时。**当前实际状态：已完成 PLAN U 1.0 / 2.0 / 2.1（8 个工作包），已获取并冻结 U040 原始来源、完成 14 点数字化与独立性审计、重建 CPFE 多金属求解器（10/10 测试）、执行一次预注册盲预测（**净结果负面**）；详细状态见 [PROJECT_STATE.md](PROJECT_STATE.md)。文献仅完成入口级检查；逐条全文定位、数据许可及真实配对覆盖仍需 Agent 执行。不要把建议和假设当作结果。目录 literature/、chemistry/、reviews/、reports/ 等在后续实际产出时建立。

建议先运行 G0–G1（24轮预算，逐步派活），确认插件工具、数据许可、同条件配对和独立来源后决定是否启动下一阶段。
