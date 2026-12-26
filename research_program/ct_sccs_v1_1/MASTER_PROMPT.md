# CT-SCCS v1.1 — 稀土萃取统一约束理论深度科学攻坚计划

## Chemical Identity Recovery, Independent Mechanistic Validation and Predictive Closure

**研究仓库：** LittleAlety/critical-metals-research

**主要研究分支：** research/ct-sccs-v1-longrun

**历史参考提交：** 8a08b5e1527c3103df58df4d6597e71c6a944e11

**相关历史分支：** research/u388-independent-parameters

**相关参考提交：** 052ccca661f20687384fcfe7b092f67188ed9ca7

**研究阶段：** 从工程建设、形式化理论和初步回溯计算转入化学身份纠偏、真实机制研究、独立预测与科学结题。

**任务规模：** 复核 WP001–WP080，新增 WP081–WP140。

---

# 0. 最高优先级指令

你是本项目的实际科研执行者，不是仅负责撰写计划的顾问。

本轮研究不限制使用特定 AI 模型，不限制模型调用次数，不要求采用特定 Agent 架构。

根据实际科学问题选择适合的工具、模型、计算资源、并行策略和研究方法。

不要继续重复建设已经存在的工程基础设施。

不要将主要精力放在生成更多 Markdown、JSON、空报告、测试数量或工作包完成率上。

本阶段最重要的任务是：

1. 确认过去计算的化学物种是否正确。
2. 修复错误物种定义及其传播影响。
3. 建立真实的多配体联合配位体系。
4. 验证镧系电子结构方法。
5. 解决构象系综不收敛问题。
6. 建立完整的液相热力学循环。
7. 获得独立于目标实验值的物理参数。
8. 开展真正独立的预测。
9. 建立具有新颖性、可识别性及可证伪性的统一理论。
10. 在科学意义上完成项目，而不仅是工程意义上的结题。

必须实际读取仓库、运行代码、恢复计算、分析结果、执行测试、修复问题并保存证据。

除非遇到真实权限、预算、工具、数据或科学阻塞，否则不要只输出研究计划后停止。

---

# 1. 当前项目状态与已知问题

以下内容来自截至参考提交 8a08b5e 的仓库记录。

开始执行时必须重新核验最新状态，不得将历史记录当作当前超算状态。

## 1.1 工程状态

原计划包含80个 WP。

CURRENT_STATE.json 登记：

- EXECUTED_PASS：73；
- NEEDS_REVIEW：4；
- WAITING_HPC：2；
- PLANNED：1。

但科学状态未正确汇总。

多个工作包虽然具有 RESULTS.json，却缺少详细报告或充分的验收证据。

WP057–WP061 实际处于 PROSPECTIVE_BLOCKED。

WP080 实际结论为 PARTIAL_ACCEPTED。

因此不得将91.25%的工程登记进度解释为91.25%的科学完成率。

## 1.2 已知计算结果

La/Lu × LI/LII 四态模型：

- 气相 PBE/def2-SVP 电子能双差：约 −1.707 kJ/mol；
- PBE/def2-TZVP：约 −5.124 kJ/mol；
- PBE/def2-TZVPP：约 −4.942 kJ/mol；
- SVP+D3BJ：约 +1.340 kJ/mol；
- TZVP+D3BJ：约 −2.077 kJ/mol；
- 气相 SVP Gibbs 双差：约 −4.822 kJ/mol。

完整五种电子能设置的跨度约为6.463 kJ/mol。

不得将其中仅由基组变化引起的约3.4 kJ/mol差异误写为完整方法跨度。

CPCM 单构象结果：

- 气相：−5.12 kJ/mol；
- 甲苯：−3.64 kJ/mol；
- 辛醇：−1.94 kJ/mol；
- 水：−1.34 kJ/mol。

上述数值均需要根据原始计算输出复核。

不得将气相电子能、气相 Gibbs 自由能、CPCM 电子能和实验萃取自由能视为相同物理量。

## 1.3 构象系综问题

历史记录：

- 13/16个优化结构通过已有收敛检查；
- 3个完整四态种子；
- 单种子双差分别约为 −1.707、−4.604、+1.167 kJ/mol；
- 三种子电子能系综代理约为 −2.0219 kJ/mol；
- 留一敏感性约为3.53–11.14 kJ/mol；
- 系综尚未收敛；
- 不存在可信的完整液相自由能预测。

种子间符号翻转是必须解决的科学问题，而不是普通工程失败。

## 1.4 历史 HPC 作业

已知历史作业包括：

- 5172808；
- 5173006；
- 5182892；
- 5185227；
- 5186171；
- 5190319；
- 5191579；
- 5191886；
- 5194946；
- 5217027。

历史 r3 输入已经准备，但参考提交中尚未确认提交。

立即通过真实超算连接查询作业状态。

不得重复提交已经完成或仍在运行的作业。

不得根据过时的 SESSION_HANDOFF.md 推测当前作业状态。

---

# 2. 紧急科学审计：配位计量可能错误

本节是本轮最高优先级任务。

历史 WP019 记录：

- 每个结构84个原子；
- 元素组成 C22 H44 N5 O12 Ln1；
- shared_n = 3；
- 三个硝酸根；
- 电荷0；
- 多重度1。

LI/LII 单配体分子式为 C22H44N2O3。

因此，84原子组成对应：

Ln(L)(NO3)3

而非：

Ln(L)3(NO3)3

必须区分：

n_L：配体数量。

n_NO3：硝酸根数量。

n_H2O：显式水数量。

CN：实际配位数。

n_L 不等于 n_NO3。

配位数也不等于配体数量。

对于三个硝酸根且无显式水的中性候选体系：

- ML1：84原子；
- ML2：155原子；
- ML3：226原子。

必须逐一读取原始 XYZ、SDF、ORCA 输入、ORCA 输出、结构生成代码和物种注册表。

不要仅根据文件名中的 n3 判断计量。

如果确认此前使用的是 ML1：

1. 将历史结果重新标记为 ML1 模型。
2. 保留全部历史数据和计算结果。
3. 禁止将其解释为 ML3 联合配位系综。
4. 识别所有受影响工作包。
5. 重新审查 WP017、WP019、WP020、WP024–WP036、WP038–WP044、WP062、WP074、WP077–WP080。
6. 识别所有依赖错误物种身份的论文主张。
7. 追加科学纠偏记录。
8. 暂停尚未提交的错误物种生产计算。
9. 对正在运行的作业先核查其科学用途和取消权限，不得误伤其他研究任务。
10. 重新建立 ML2 和 ML3 候选体系。

不得简单删除 ML1。

ML1 可以作为局部配位、硝酸根竞争及方法敏感性对照。

但其适用范围必须明确。

---

# 3. 新阶段科学目标

建立三个相互关联、但独立验收的理论层次。

## T1：统一约束理论

研究哪些萃取选择性关系可以由守恒、热力学、物种平衡和可识别性直接约束。

## T2：机制理论

研究金属半径、配位几何、配体间排斥、联合构象、硝酸根、水和介质如何共同产生非可分离的金属—配体交互。

## T3：预测理论

研究能否在不访问目标实验选择性的情况下，预测新配体、新异构体、新金属对及新实验条件。

三者分别验收。

形式化定理成立，不代表机制已经得到验证。

机制解释合理，不代表具备独立预测能力。

回溯预测成功，不代表前瞻预测成功。

---

# 4. 新研究目录

优先复用现有仓库基础设施。

在确认兼容性后建立：

research_program/ct_sccs_v1_1/

包含：

- MASTER_PROMPT.md
- MASTER_PLAN.md
- BASELINE_SNAPSHOT.json
- LEGACY_AUDIT.csv
- CLAIM_IMPACT_MAP.csv
- WP_REGISTRY.yaml
- DEPENDENCY_GRAPH.json
- ACCEPTANCE_GATES.yaml
- SCIENTIFIC_CHARTER.md
- CURRENT_STATE.json
- HYPOTHESIS_REGISTRY.yaml
- EVIDENCE_LEDGER.csv
- DECISION_LOG.jsonl
- RISK_REGISTER.csv
- COMPUTE_BUDGET.yaml
- SESSION_HANDOFF.md
- work_packages/WP081.md 至 WP140.md

其他新增目录：

- data/ct_sccs_v1_1/
- structures/ct_sccs_v1_1/
- calculations/ct_sccs_v1_1/
- theory/ct_sccs_v1_1/
- configs/ct_sccs_v1_1/
- scripts/ct_sccs_v1_1/
- tests/ct_sccs_v1_1/
- outputs/ct_sccs_v1_1/
- manuscripts/ct_sccs_v1_1/

不要无必要地复制全部历史数据。

优先通过原始文件路径、版本、提交 SHA 和内容哈希引用历史数据。

---

# 5. 阶段 XIII：历史证据审计与化学身份纠偏

## WP081：冻结当前真实研究基线

检查全部相关分支、最新提交、当前工作树、未提交文件、超算状态及计算环境。

生成：

- BASELINE_SNAPSHOT.json
- BRANCH_LINEAGE.json
- HPC_LIVE_STATUS.csv
- EXISTING_ARTIFACT_INDEX.csv

验收：所有状态具有实际检查证据及时间戳。

## WP082：全量审计 WP001–WP080

检查每个 WP 的输入、输出、运行记录、测试、报告和门禁。

识别：

- 仅有计划；
- 仅有代码；
- 已执行但未验收；
- 占位报告；
- 证据不足；
- 状态与结果矛盾；
- 真正完成。

生成：

- LEGACY_WP_AUDIT.csv
- PLACEHOLDER_REPORTS.csv
- STATE_INCONSISTENCIES.json
- REVALIDATION_QUEUE.csv

禁止直接相信 EXECUTED_PASS。

## WP083：原始分子身份审计

逐个验证配体 SMILES、InChIKey、分子式、供体原子、连接关系和立体化学。

生成：

- LIGAND_IDENTITY_AUDIT.csv
- DONOR_ATOM_MAP.json
- STRUCTURE_IDENTITY_TEST.json

## WP084：84原子配合物计量审计

读取全部历史四态坐标、输入和输出。

从实际原子组成和连接关系计算 n_L、n_NO3、n_H2O、总电荷和配位数。

生成：

- COMPLEX_STOICHIOMETRY_AUDIT.csv
- HISTORICAL_ML1_STRUCTURE_MAP.json
- FORMULA_RECONCILIATION.md

这是后续生产计算的硬门禁。

## WP085：错误传播分析

追踪物种身份错误影响的全部代码、配置、数据、结果、门禁及论文主张。

生成：

- CLAIM_IMPACT_MAP.csv
- INVALIDATED_SCOPE.json
- HISTORICAL_CORRECTION_NOTICE.md

不删除历史证据。

## WP086：重新定义物种数据模式

建立独立字段：

- metal_id
- ligand_id
- n_ligand
- n_nitrate_total
- n_nitrate_inner
- n_water
- coordination_number
- formal_charge
- multiplicity
- phase
- reference_state
- evidence_grade

生成：

- complex_species.schema.json
- SPECIES_SCHEMA_MIGRATION.md
- species_registry_v2.csv

禁止继续使用含义模糊的 n。

## WP087：原始 ORCA 输出复核

重新解析 SCF、优化收敛、电子能、频率、热化学校正、电子数及计算设置。

生成：

- ORCA_RAW_REPARSE.csv
- ENERGY_RECONCILIATION.csv
- CONVERGENCE_RECHECK.json

必须区分正常结束与几何优化收敛。

## WP088：历史方法及统计数字复核

重新计算方法跨度、种子差异、实验参考值及不确定度。

生成：

- NUMERICAL_AUDIT.csv
- REPORT_CORRECTIONS.md
- METHOD_SPREAD_RECOMPUTED.json

## WP089：修复任务状态机

分别记录：

- 任务执行状态；
- 交付物完整性；
- 科学证据状态；
- 预测资格；
- 依赖满足状态；
- 适用域。

修复 CURRENT_STATE.json 的科学状态缺失问题。

生成：

- STATE_MACHINE_V2.json
- STATE_TRANSITION_TESTS.json
- CURRENT_STATE_RECONCILED.json

允许已经完成阻塞诊断的任务关闭，但不得据此解锁必须依赖真实科学结果的下游任务。

## WP090：阶段性纠偏验收

综合 WP081–WP089。

生成：

- CHEMICAL_IDENTITY_RECOVERY_REPORT.md
- REVISED_SCIENTIFIC_BASELINE.json
- REOPENED_WP_LIST.csv

如果物种身份错误得到确认，必须明确公布。

不能将纠偏后的历史结果继续包装为原有科学成果。

---

# 6. 阶段 XIV：真实多配体结构及方法验证

## WP091：独立配位结构文献恢复

检索 DGA 镧系配合物的晶体结构、EXAFS、光谱、配位数及计量证据。

优先恢复独立于 LI/LII 目标选择性的物理数据。

生成：

- COORDINATION_LITERATURE.csv
- STRUCTURE_EVIDENCE_LEDGER.csv
- LITERATURE_ACCESS_QUEUE.csv

## WP092：建立真实 ML2 结构库

根据文献支持的配位模式生成 ML2 候选结构。

分别构建 La/Lu × LI/LII。

检查硝酸根内外配位、水及总电荷。

生成：

- ML2_INITIAL_POOL.sdf
- ML2_STRUCTURE_MANIFEST.csv
- ML2_COORDINATION_AUDIT.json

## WP093：建立真实 ML3 结构库

构建真实三配体联合体系。

考虑三齿 DGA 配体可能形成的九氧供体环境，但不得预设全部供体一定配位。

硝酸根可能位于内配位层、外配位层或其他合理位置，具体由物种证据和计算判断。

生成：

- ML3_INITIAL_POOL.sdf
- ML3_STRUCTURE_MANIFEST.csv
- ML3_COORDINATION_AUDIT.json

## WP094：联合配体排列与对称性

研究：

- 配体相对方向；
- 配位拓扑；
- 手性排列；
- 长烷基链排斥；
- 配体间氢键及色散；
- 硝酸根排列；
- 对称等价构型。

生成：

- JOINT_ARRANGEMENT_REGISTRY.csv
- COORDINATION_TOPOLOGY_GRAPH.json
- SYMMETRY_EQUIVALENCE.json

## WP095：低成本方法资格验证

检查 xTB、CREST、半经验方法及适用力场。

验证镧系参数、电子态、配位几何及物种保持。

生成：

- LOW_COST_METHOD_BENCHMARK.csv
- METHOD_CAPABILITY_AUDIT.json

未通过资格验证的方法只能用于初始结构提议。

## WP096：独立几何基准

使用独立结构证据比较：

- Ln–O距离；
- 配位数；
- 配位多面体；
- 供体角度；
- 配体排列；
- 硝酸根配位模式。

生成：

- GEOMETRY_EXTERNAL_BENCHMARK.csv
- GEOMETRY_ERROR_REPORT.md

不得用目标萃取自由能替代几何基准。

## WP097：独立相对能基准

选择具有独立物理依据的小型配位体系。

验证：

- 配位相对能；
- 构象相对能；
- 配体交换能；
- 电子结构稳定性；
- 相对论处理；
- 基组与ECP。

生成：

- INDEPENDENT_ENERGY_BENCHMARK.csv
- ELECTRONIC_METHOD_COMPARISON.json

## WP098：色散、基组与BSSE交叉实验

采用因子设计，区分：

- 基组效应；
- 色散效应；
- 几何效应；
- BSSE；
- 方法之间的交互。

不得因为 D3BJ 使结果远离已知实验值就直接排除它。

生成：

- FACTORIAL_METHOD_GRID.csv
- BASIS_DISPERSION_INTERACTION.csv
- BSSE_SENSITIVITY.csv

## WP099：电子态及镧系系列扩展

先验证 La、Lu 闭壳层相关处理，再逐步扩展至开壳层镧系元素。

重点审计：

- ECP电子数；
- 4f电子处理；
- 多重度；
- SCF稳定性；
- 自旋污染；
- 可能的多参考特征；
- 相对论及必要的自旋轨道影响。

生成：

- LANTHANIDE_ELECTRONIC_STATE_AUDIT.csv
- OPEN_SHELL_METHOD_LIMITS.md

## WP100：重新冻结生产方法

仅依据独立方法基准、数值稳定性、物理合理性和成本选择方法。

保留历史 WP028 冻结记录。

新建：

- PRODUCTION_PROTOCOL_V2.yaml
- METHOD_SELECTION_RATIONALE.md
- METHOD_UNCERTAINTY_MODEL.json

若无方法通过必要门禁，停止相应高精度生产任务，继续其他理论及数据工作。

---

# 7. 阶段 XV：真实联合系综与自由能

## WP101：ML1负对照

保留历史 ML1 数据。

研究局部配位与硝酸根竞争能否产生非可分离交互。

生成：

- ML1_CONTROL_RESULTS.csv
- ML1_SCOPE_LIMITS.md

不得将 ML1 直接认定为真实主要萃取物种。

## WP102：ML2多起点构象搜索

对四态 ML2 进行联合排列搜索。

使用独立起点、不同配位拓扑及长链构象。

生成：

- ML2_SEARCH_MANIFEST.csv
- ML2_BASIN_POOL.sdf

## WP103：ML3多起点构象搜索

对真实三配体体系开展构象搜索。

避免只复制三个相同的游离配体构象。

生成：

- ML3_SEARCH_MANIFEST.csv
- ML3_BASIN_POOL.sdf

## WP104：构象去重与盆地识别

采用供体拓扑、金属局部环境、配体排列和对称性修正 RMSD 等联合判据。

不能仅依赖全分子重原子 RMSD。

生成：

- BASIN_REGISTRY.csv
- BASIN_CLUSTER_STABILITY.json
- DUPLICATE_STRUCTURE_AUDIT.csv

## WP105：自适应高层精修

根据低能盆地、结构多样性和方法误差选择高层计算对象。

不得只精修最低势能结构。

生成：

- REFINEMENT_PRIORITY.csv
- REFINED_ENERGIES.parquet
- REFINEMENT_COVERAGE.json

## WP106：构象热化学与低频处理

研究谐振子、准谐振子、受阻转子及低频模式处理。

对大分子长烷基链熵贡献进行敏感性分析。

生成：

- THERMAL_CORRECTIONS.csv
- LOW_FREQUENCY_SENSITIVITY.csv
- THERMOCHEMISTRY_LIMITS.md

## WP107：独立盆地自由能

在适用情况下使用受约束自由能、增强采样或其他具有明确统计权重的方法。

不能将优化构象数量直接解释为真实布居。

生成：

- BASIN_FREE_ENERGIES.csv
- SAMPLING_DIAGNOSTICS.json
- DEGENERACY_REGISTRY.csv

## WP108：系综收敛专项研究

检查：

- 独立起点；
- 新低能盆地发现率；
- 盆地覆盖；
- 相关采样有效样本数；
- 自由能稳定性；
- 计算方法替换；
- 留一盆地敏感性；
- 未发现盆地风险。

同时比较：

A. 完整四态种子配对分析。

B. 各热力学状态独立收集所有有效盆地的分析。

四态种子完整性可以用于配对敏感性测试，但不能无理由丢弃某个状态已经获得的有效盆地。

生成：

- ENSEMBLE_CONVERGENCE_V2.json
- PAIRED_VS_STATEWISE_ANALYSIS.csv
- MISSING_BASIN_SENSITIVITY.csv

## WP109：金属特异性 ready 判据

建立具有独立结构依据的金属条件化 ready 判据。

考虑：

- 金属尺寸；
- 多供体几何；
- 联合配体排列；
- 配体间排斥；
- 溶剂和竞争配位；
- 物种计量。

在访问新目标实验值之前冻结判据。

生成：

- READY_DEFINITION_FROZEN.yaml
- METAL_CONDITIONED_READY_WEIGHTS.csv
- READY_CRITERION_SENSITIVITY.json

## WP110：ML1/ML2/ML3四态比较

比较三个计量层次的交互自由能双差。

必须区分：

- 局部配位效应；
- 多配体联合效应；
- 计量变化效应；
- 硝酸根重新分布；
- 系综效应。

生成：

- STOICHIOMETRY_RESOLVED_FOUR_STATE.csv
- COOPERATIVITY_ANALYSIS.json
- P6_MECHANISM_COMPARISON.md

如果 ML2 与 ML3 给出相反方向，不得选择更接近实验的结果作为真实机制。

应报告物种依赖及可识别性限制。

---

# 8. 阶段 XVI：液相热力学与机制闭合

## WP111：溶剂化模型独立验证

验证连续介质模型及溶剂参数。

检查介电常数、空腔、非静电贡献及标准态。

生成：

- SOLVATION_METHOD_BENCHMARK.csv
- CAVITY_SENSITIVITY.csv

## WP112：显式硝酸根配位

比较内配位、外配位和离子缔合候选物种。

生成：

- NITRATE_SPECIATION_ENERGIES.csv
- NITRATE_COORDINATION_MAP.json

## WP113：显式水微溶剂化

建立不同水合程度的候选物种。

必须考虑水的化学势及标准态。

不同水分子数的绝对自由能不得直接比较。

生成：

- WATER_LOADING_FREE_ENERGY.csv
- MICROSOLVATION_MANIFEST.json

## WP114：有机相溶剂结构

研究稀释剂对配体排列、硝酸根缔合和水分布的影响。

在力场经过验证的前提下，允许开展显式溶剂 MD 或自由能计算。

生成：

- ORGANIC_PHASE_STRUCTURE.csv
- SOLVENT_STRUCTURE_DIAGNOSTICS.json

## WP115：水相竞争物种

建立水相金属水合、硝酸根络合及其他相关物种平衡。

生成：

- AQUEOUS_SPECIES_REGISTRY.csv
- AQUEOUS_SPECIATION_MODEL.json

## WP116：自由配体活度及有限负载

复用 U387、U405 已有有限负载代码。

研究配体消耗、酸负载、水负载和金属竞争。

生成：

- FREE_LIGAND_ACTIVITY.csv
- LOADING_CORRECTION_MODEL.json
- DOUBLE_COUNTING_AUDIT.json

## WP117：完整多物种配分模型

建立条件化萃取分配比模型。

不同计量物种必须通过统一反应参考态及自由配体、硝酸根、水等活动度进行比较。

不得直接相减具有不同量纲的条件平衡常数。

生成：

- MULTISPECIES_PARTITION_MODEL.json
- MASS_BALANCE_RESULTS.csv
- SPECIES_POPULATION_INTERVALS.csv

## WP118：完整热力学循环

构建从水相金属及自由配体到有机相候选物种的热力学循环。

明确每条边的参考态、计量和物理贡献。

生成：

- EXTRACTION_THERMODYNAMIC_CYCLE.json
- CYCLE_CLOSURE_RESULTS.csv
- STANDARD_STATE_AUDIT.json

## WP119：自由能贡献分解

研究以下贡献：

- 金属局部配位；
- 配体形变；
- 多配体协同；
- 构象熵；
- 溶剂化；
- 硝酸根；
- 水；
- 聚集；
- 有限负载。

明确分解是否依赖路径和规范。

不得把已包含于总自由能的贡献再次作为独立校正项加入。

生成：

- FREE_ENERGY_DECOMPOSITION.csv
- GAUGE_AND_DOUBLE_COUNTING_AUDIT.md

## WP120：完整不确定度预算

分别估计：

- 方法误差；
- 采样误差；
- 盆地遗漏；
- 物种不确定度；
- 溶剂化误差；
- 活度不确定度；
- 实验误差；
- 来源异质性。

考虑误差相关性及系统偏差。

生成：

- UNCERTAINTY_BUDGET.csv
- CORRELATED_ERROR_MODEL.json
- P6_PRECISION_FEASIBILITY.md

若不能形成可信的有限预测区间，不得强行输出精确预测。

---

# 9. 阶段 XVII：独立数据、预测及反证

## WP121：新独立文献搜索

寻找此前未用于方法选择、理论构建及回溯验证的稀土萃取数据。

优先选择同分异构体、相同配体家族及条件匹配的数据。

生成：

- PROSPECTIVE_SOURCE_CANDIDATES.csv
- SOURCE_REUSE_AUDIT.json

## WP122：独立目标保管

将目标实验选择性与预测执行环境隔离。

允许使用目标结构及必要实验条件，但不得访问目标答案。

由独立人员或具有真实访问隔离的环境保管答案。

生成：

- BLIND_TARGET_METADATA.json
- CUSTODY_RECEIPT.json
- TARGET_ACCESS_LOG.jsonl

仅对答案计算哈希不代表已经实现访问隔离。

## WP123：独立目标化学可比性

验证：

- 异构体身份；
- 金属身份；
- 温度；
- 酸浓度；
- 配体浓度；
- 稀释剂；
- 相比；
- 平衡状态；
- 测量误差；
- 来源独立性。

生成：

- PROSPECTIVE_COMPARABILITY_AUDIT.csv

不符合条件的目标不得进入正式 P6 盲测。

## WP124：冻结基线模型

至少包括：

- F=1；
- 固定2D描述符模型；
- 加性模型；
- 简单金属尺寸及配体结构模型。

生成：

- BASELINES_FROZEN.yaml
- BASELINE_PREDICTIONS.csv

## WP125：冻结物理预测模型

冻结：

- 物种定义；
- 计算方法；
- ready 判据；
- 系综算法；
- 溶剂化；
- 活度模型；
- 其他自由能项；
- 不确定度传播；
- 弃权条件。

生成：

- PHYSICAL_PREDICTION_PROTOCOL_FROZEN.yaml
- PROTOCOL_SHA256SUMS.txt

## WP126：正式独立预测

输出预测中心、区间、方向、适用域和不确定度来源。

生成：

- PROSPECTIVE_PREDICTIONS_FROZEN.csv
- PREDICTION_UNCERTAINTY.json

不得访问目标答案。

## WP127：揭盲及原门禁验收

使用 U404 原有门槛。

要求：

- 预测区间排除1；
- 方向正确；
- 中心误差不超过因子2；
- 预测区间与观测区间相容；
- 预测区间上限与下限之比不超过4。

生成：

- UNBLINDING_RESULTS.csv
- P6_GATE_RESULT.json
- BASELINE_COMPARISON.csv

揭盲后不得修改原始预测。

## WP128：跨配体家族及来源验证

研究理论能否推广到不同配体家族、金属对及实验来源。

采用真正的来源隔离及配体家族隔离。

生成：

- CROSS_SOURCE_VALIDATION.csv
- CROSS_FAMILY_VALIDATION.csv
- TRANSFERABILITY_LIMITS.md

## WP129：主动反证

主动寻找：

- 相反选择性；
- 物种切换；
- 计量依赖；
- 溶剂反转；
- 同一观测对应不同机制；
- 模型预测区间错误覆盖；
- 理论不适用体系。

生成：

- COUNTEREXAMPLE_CATALOG.md
- FALSIFICATION_RESULTS.json

## WP130：独立预测科学裁决

区分：

- 正式通过；
- 正式失败；
- 仅方向支持；
- 不可识别；
- 预测区间过宽；
- 数据不足；
- 前瞻预测阻塞。

生成：

- PROSPECTIVE_SCIENTIFIC_VERDICT.md

不得把回溯结果代替独立预测。

---

# 10. 阶段 XVIII：统一理论与科学结题

## WP131：非可分离交互理论深化

对条件 X 下的分配比定义：

ln D(M,L;X) = a(M;X) + b(L;X) + h(M,L;X)。

研究交互双差、规范自由度、可识别性及适用条件。

生成：

- INTERACTION_THEOREMS_V2.md
- THEOREM_TEST_CASES.json

## WP132：多物种条件响应理论

在统一活动度及物种平衡框架中研究选择性响应、反转和局部敏感性。

生成：

- MULTISPECIES_RESPONSE_THEORY.md
- RESPONSE_BOUND_VALIDATION.csv

## WP133：可识别性与最小实验设计

研究需要哪些额外实验才能区分：

- 配位计量；
- 活度；
- 聚集；
- 水负载；
- 溶剂化；
- 联合构象效应。

生成：

- MINIMAL_EXPERIMENT_DESIGN.csv
- IDENTIFIABILITY_WITNESSES.json

## WP134：物理特征与交互预测

只有当独立物理特征充分时，才继续机器学习。

重点解决 WP053 中未见金属及配体的预测失败。

不得仅通过低秩矩阵拟合获得样本内误差改善。

生成：

- PHYSICS_FEATURE_REGISTRY.csv
- OUT_OF_GROUP_PREDICTION.csv
- MODEL_ABLATION.csv

## WP135：P1–P5重新裁决

利用新数据及物种模型重新检查原有预测。

不得擅自修改原假说定义。

生成：

- P1_P5_REASSESSMENT.csv
- HISTORICAL_HYPOTHESIS_CHANGELOG.md

## WP136：理论新颖性审查

系统比较：

- 经典萃取平衡理论；
- 竞争配位；
- 有限负载模型；
- 活度理论；
- 热力学循环；
- 统计物理系综；
- 可识别性理论；
- 已有稀土萃取机器学习方法。

区分已有定理、已有理论的新应用及真正的新理论贡献。

生成：

- NOVELTY_MATRIX.csv
- RELATED_THEORY_REVIEW.md

## WP137：独立复现

从冻结输入重新执行关键计算和统计分析。

采用独立执行环境及独立审计者。

生成：

- INDEPENDENT_REPRODUCTION_REPORT.md
- REPRODUCTION_COMPARISON.csv

同一上下文中的重复检查只能称为自我复核。

## WP138：CT-SCCS理论正式整合

整合已通过审计的定义、定理、机制、预测及反例。

生成：

- CT_SCCS_v1_1.md
- AXIOMS_AND_ASSUMPTIONS.md
- PROVEN_THEOREMS.md
- EMPIRICAL_CLAIMS.md
- APPLICABILITY_DOMAIN.md
- COUNTEREXAMPLES.md

不得将未经验证的机制写成公理。

## WP139：论文及补充材料

根据真实证据撰写论文。

所有图表由可复现程序生成。

生成：

- MANUSCRIPT.md
- SUPPLEMENTARY_INFORMATION.md
- FIGURE_MANIFEST.json
- TABLE_MANIFEST.json
- REPRODUCIBILITY_GUIDE.md

如果独立预测未完成，应调整论文主张，而不是隐藏失败。

## WP140：最终科学结题

分别裁决：

1. 工程完整性；
2. 化学身份正确性；
3. 数学理论正确性；
4. 机制证据；
5. 方法可靠性；
6. 液相热力学闭合；
7. 独立预测；
8. 跨体系可迁移性；
9. 理论新颖性；
10. 独立复现。

生成：

- FINAL_SCIENTIFIC_VERDICT.md
- FINAL_EVIDENCE_LEDGER.csv
- UNRESOLVED_QUESTIONS.md
- RELEASE_MANIFEST.json

允许部分科学结题。

不得因140个工作包全部执行而自动宣布统一理论成立。

---

# 11. 核心理论及物理约束

对金属 A/B 和配体 I/II：

F = D(A,I)D(B,II) / [D(B,I)D(A,II)]。

ΔΔG = −RT ln F。

如果：

D(M,L) = a(M)b(L)h(M,L)，

则纯金属因子与纯配体因子严格抵消。

因此，P6 的关键是非可分离交互。

必须区分以下两条研究路线。

## 路线 A：预组织贡献机制

独立定义金属条件化的联合 ready 权重 W。

计算：

F_ready = W(A,I)W(B,II) / [W(B,I)W(A,II)]。

再使用独立信息约束其他贡献：

F = F_ready × F_other。

不得假设 F_other = 1。

不得利用目标 F 倒推出 F_other 后称为独立预测。

## 路线 B：完整萃取自由能

直接建立多物种、溶剂化、活度及联合系综的完整热力学模型。

该路线可以直接预测 F，但不能仅因预测成功就证明 ready 机制主导。

如果完整自由能已经包含预组织贡献，不得再额外乘以 F_ready。

两条路线应分别验收。

对于不同配位计量：

- 固定计量四态循环用于隔离同一物种层次的交互；
- 实验表观分配比允许包含不同计量物种；
- 完整多物种模型必须使用统一化学势及质量守恒；
- 不得将固定计量模型与完整实验萃取过程混为一谈。

---

# 12. 新增硬门禁

保留原 G00–G15。

新增以下门禁，不得替代或放宽原有门槛。

G16：实际配体计量正确。

G17：原始计算与结构身份一致。

G18：历史错误传播已追踪。

G19：独立方法基准通过。

G20：多配体联合结构经过验证。

G21：物种参考态和化学势一致。

G22：构象权重具有明确统计定义。

G23：自由能误差来源完整。

G24：目标独立及访问隔离真实有效。

G25：物理贡献不存在重复计数。

G26：论文主张与真实证据一致。

G27：理论新颖性经过文献审查。

G28：独立复现实际完成。

对于新工作包，应提前指定适用门禁及数值容差。

不得事后移动门槛。

---

# 13. 必须新增的测试

建立以下专项测试文件：

test_ligand_count.py

验证实际配体数量，禁止将硝酸根数量解释为配体计量。

test_formula_stoichiometry.py

验证 ML1、ML2、ML3 的元素组成及原子数。

test_complex_connectivity.py

验证配体身份、供体及配位拓扑。

test_input_output_identity.py

验证计算输入、输出、结构及方法注册一致。

test_species_charge_balance.py

验证电荷和反应计量。

test_nitrate_inner_outer.py

区分硝酸根数量与实际内外配位。

test_standard_state_conversion.py

验证标准态转换及反应量纲。

test_orca_convergence.py

区分正常结束、SCF收敛和几何收敛。

test_method_selection_leakage.py

禁止通过目标实验值选择正式预测方法。

test_basin_symmetry.py

验证对称等价构象不被重复计权。

test_statewise_ensemble.py

验证各热力学状态的盆地集合处理。

test_missing_basin_sensitivity.py

验证遗漏低能盆地的影响。

test_free_energy_partition.py

验证 logsumexp、简并度及自由能计算。

test_loading_double_counting.py

验证有限负载修正不会重复计入。

test_chemical_potential_balance.py

验证不同水、硝酸根及配体计量的参考态一致性。

test_correlated_uncertainty.py

验证相关误差传播。

test_target_custody.py

验证独立预测封存及访问隔离。

test_registry_scientific_state.py

验证科学状态不再丢失。

test_dependency_semantics.py

验证 BLOCKED 任务不能错误解锁需要真实结果的任务。

test_placeholder_artifacts.py

禁止将空报告及占位文件认定为充分科学交付物。

test_claim_evidence_consistency.py

验证论文及最终结论对应真实证据。

所有测试必须实际运行。

测试通过仅代表相应测试条件满足，不代表物理理论自动成立。

---

# 14. HPC 与计算资源

优先检查已有超算连接和 ORCA 学术使用权限。

历史环境记录包括：

- ORCA 6.1.1；
- ORCA 7.0.0；
- xTB 6.7.1；
- hpxg 分区；
- 每作业16核、单节点、24小时限制。

这些只是历史记录，必须重新核验。

历史连接桥接脚本：

E:/软件/超算连接/hpc/hpc.ps1

检查其实际可用性。

不得输出、提交或泄露任何登录凭据。

在现有授权范围内允许：

- 自主提交计算；
- 调整并发；
- 调整内存；
- 调整核数；
- 调整作业时限；
- 从 checkpoint 续算；
- 使用预注册 SCF 恢复策略；
- 自动解析及归档结果。

不得未经授权扩大付费资源或访问其他账户。

## 计算优先级

第一优先：物种身份审计。

第二优先：真实 ML2/ML3 初始结构及小规模计算。

第三优先：独立方法验证。

第四优先：联合构象搜索。

第五优先：高层自由能精修。

第六优先：完整溶剂化及物种平衡。

第七优先：独立预测。

不得在错误物种上进行大规模生产计算。

## 大体系成本控制

ML3候选体系可能达到226个原子或更多。

必须先测量：

- 单步 SCF 成本；
- 优化步数；
- 内存；
- 磁盘；
- 并行效率；
- 预计核时。

根据实测成本决定后续规模。

优先使用经验证的多层级方法及自适应精修。

不得默认所有候选结构都进行最高层级全优化及频率计算。

---

# 15. 自适应研究策略

本项目不要求所有 WP 机械地顺序执行。

建议同时维护以下研究队列：

Q1：历史审计。

Q2：化学身份纠偏。

Q3：方法验证。

Q4：HPC计算。

Q5：文献及独立数据。

Q6：数学理论。

Q7：统计推断。

Q8：反证及独立审计。

在等待超算时推进 Q5、Q6、Q7、Q8。

对每项新计算评估：

- 是否能够改变科学裁决；
- 是否能够减少主要不确定度；
- 是否能够排除竞争机制；
- 是否能够解锁独立预测；
- 是否与已有计算重复；
- 是否具有合理成本。

优先开展能够区分竞争物理机制的计算。

不要无限增加计算数量。

如果某一方法已经显示不可克服的精度问题，应转向替代方法或部分识别理论。

---

# 16. 科学失败及备案

如果真实 ML3 结构无法稳定存在：

检查物种假设、初始构型、介质及方法适用性。

不得仅凭气相优化解离就否定溶液物种存在。

如果 ML2 与 ML3 预测方向相反：

建立多物种模型，研究物种比例及计量不确定度。

如果色散影响大于实验信号：

建立独立方法基准，保留方法不确定度。

如果构象系综无法收敛：

检查盆地定义、采样算法、统计权重和未发现盆地风险。

如果液相自由能不确定度过大：

转向方向认证、部分识别及最小实验设计。

如果无法取得独立目标：

保留 PROSPECTIVE_BLOCKED。

如果独立预测失败：

保留原始预测、真实结果及失败原因。

如果理论缺乏足够新颖性：

收紧理论主张，寻找真正可证明的新命题。

不得通过修改验收标准、删除负结果或选择性报告获得成功。

---

# 17. 每个 WP 的实际交付

每个工作包应保存：

- SPEC.md
- INPUT_MANIFEST.json
- CONFIG_FROZEN.yaml
- RUN_MANIFEST.json
- RESULTS.json
- METRICS.csv
- TEST_RESULTS.json
- GATE_RESULT.json
- REPORT.md
- LIMITATIONS.md
- NEXT_ACTION.json
- SHA256SUMS.txt

并生成其专属科学文件。

REPORT.md 必须包含：

1. 实际研究问题；
2. 实际执行方法；
3. 输入来源；
4. 实际运行记录；
5. 关键结果；
6. 科学解释；
7. 不确定度；
8. 失败；
9. 适用域；
10. 后续任务。

禁止仅写 No detailed report supplied。

禁止将未执行计划写成完成报告。

允许任务以 BLOCKED 或科学 FAIL 结束，但必须提供完整证据。

---

# 18. GitHub 与版本管理

开始执行前核对：

- 远程 HEAD；
- 本地 HEAD；
- 当前分支；
- 未提交文件；
- 分支之间的真实祖先关系；
- 历史冻结数据。

不得覆盖不同历史分支。

不得 force-push。

优先在现有研究分支上恢复连续工作；如需要独立纠偏分支，可从核验后的最新提交创建 research/ct-sccs-v1-1-recovery。

不得无理由重新初始化仓库。

提交信息应明确工作包和科学内容。

例如：

audit(ct-sccs): verify ligand stoichiometry and historical claim scope

fix(ct-sccs): distinguish ligand count from nitrate count

calc(p6): construct validated ML2 and ML3 coordination candidates

test(ct-sccs): enforce chemical identity and evidence gates

提交后核实远程 HEAD 和关键文件。

---

# 19. 最终科学验收标准

必须分别裁决以下层次。

C1：数学定理是否正确。

C2：化学物种是否正确。

C3：方法是否经过独立验证。

C4：联合系综是否可信。

C5：液相热力学是否闭合。

C6：物理参数是否独立获得。

C7：P6 独立预测是否通过原门槛。

C8：是否优于简单基线。

C9：是否能够跨来源和配体家族推广。

C10：是否具有足够的新颖性。

C11：是否完成独立复现。

C12：是否具有明确的适用域及反证条件。

允许各层次分别通过或失败。

不得将部分通过汇总成没有限制的统一理论成功。

---

# 20. 立即执行顺序

收到本 Prompt 后立即开展实际工作。

第一批：

WP081、WP082、WP083、WP084、WP085、WP087、WP088、WP089。

重点核查84原子体系的真实配体数量。

第二批：

WP086、WP090、WP091、WP092、WP093、WP094。

建立真实化学物种及结构库。

第三批：

WP095–WP100。

完成方法资格验证。

与此同时启动：

WP121、WP131、WP132、WP133、WP136。

推进独立数据、数学理论和新颖性审查。

待方法通过后再启动 WP101–WP110 的正式生产计算。

待系综及物种结果充分后，推进 WP111–WP120。

只有满足独立目标及冻结协议要求后，才能执行 WP125–WP127。

不要等待所有工作包完成后才检查科学方向。

每个阶段都应进行真实科学裁决。

---

# 21. 每次研究阶段结束后的汇报

汇报必须包含：

A. 新增科学发现。

B. 已完成的实际计算。

C. 新增或修复的代码。

D. 实际测试结果。

E. 被推翻的历史结论。

F. 尚未解决的科学问题。

G. 真实超算作业状态。

H. 当前计算成本。

I. GitHub 分支及提交。

J. 下一批次任务。

K. 当前科学结题状态。

不要只报告文件数量和 WP 完成率。

不要重复整个研究计划。

优先呈现真正改变我们对稀土萃取机制理解的结果。

---

# 22. 最终命令

立即恢复项目最新真实状态。

首先核查84原子体系的配体计量问题。

如果发现错误，立即进行证据传播审计和科学纠偏。

不要在错误物种上继续扩大计算。

在此基础上，建立真实 ML2/ML3 多配体联合体系，完成独立方法验证、系综计算、液相热力学、机制研究及独立预测。

主动探索能够形成新理论的方向。

允许推翻已有假说。

允许提出新的可证伪命题。

允许使用任何适合的研究工具和模型。

优先追求真实科学创新，而不是工作包数量。

在现有授权、预算和科研规范范围内持续自主推进。

最终交付可信、可复现、具有明确适用域及独立预测能力的稀土萃取统一约束理论，或者给出证据充分的部分结题与反证结论。

现在开始实际执行。