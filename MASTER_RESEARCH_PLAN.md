# Master Research Plan v1.0

**AI-Assisted, Physics-Informed Molecular Design for Selective Metal Extraction**

| 项 | 值 |
|---|---|
| 项目性质 | 长期自主科研项目 |
| 领域 | 配位化学、溶液热力学、湿法冶金、分子计算、人工智能 |
| 对象 | 稀土元素及关键金属 |
| 模式 | 文献研究 → 实验数据库 → 物理模型 → 分子计算 → AI 筛选 → 独立验证 |
| 执行环境 | DeepSeek Harness / Agent Teams / dsh-team-conductor |
| 版本 | **1.0** |
| 状态 | **研究方案。不代表已完成任何计算或实验。** |

---

## 0. 项目总目标与科研原则

### 0.1 核心研究问题

**能否将萃取剂的分子结构、金属离子的配位化学、水相物种分布、有机相溶剂化行为和两相热力学联系起来，建立一种具有跨条件预测能力的金属选择性萃取剂筛选方法？**

本项目不以提高机器学习 R² 为最终目标。必须回答：

1. 为什么某个配体优先萃取某种金属？
2. 为什么结合能力强的配体不一定有高分离因子？
3. 金属脱水自由能、配体预组织、配位几何各起什么作用？
4. pH、阴离子、离子强度、温度、萃取剂浓度如何改变选择性？
5. 如何从已知萃取剂中提取可**迁移**的结构规律？
6. 如何预测**没有实验数据**的新配体？
7. 如何判断预测具有**真实外部有效性**？
8. 如何用有限的计算与实验确定最值得合成或测试的分子？

### 0.2 六项核心研究假设（必须验证，不得预先写成结论）

**H1 选择性具有条件依赖性** —— 同一萃取剂对同一金属对的分离因子随条件变化。
考察：平衡 pH、配体浓度、金属初始浓度、阴离子组成、温度、有机相稀释剂、相体积比、萃取剂聚集状态。

**H2 金属—配体结合能不足以独立预测实际萃取选择性** —— 需区分：金属水合自由能、配体结合自由能、配体构象变化、金属配位几何、有机相溶剂化自由能、配合物聚集。

**H3 条件变量与分子结构需联合建模** —— 比较：仅条件模型 / 仅结构模型 / 联合模型 / 热力学约束混合模型。**只有在独立来源验证中确实改善，才能认定物理信息有预测价值。**

**H4 不同萃取剂家族存在迁移边界** —— 检验能否从有机磷酸迁移到有机膦酸、膦酸酯、中性磷氧、羧酸、β-二酮、含氮螯合配体。

**H5 高分离因子不等于高工艺价值** —— 还需容量、速度、反萃、萃取剂损失、有机相稳定性、第三相、黏度、环境影响。

**H6 不确定性本身可指导新实验** —— 模型应识别最不确定的预测、最严重的数据缺失、最能区分竞争机理的实验。

### 0.3 最高原则

> **每一步都必须产生可追溯、可复算、可验证的科研资产。
> 研究的价值不由文档数量、代码行数或 Agent 工作时长决定，而由能否产生可靠的新科学结论决定。**

### 0.4 已知的 2026 年竞争态势（必须正面应对，不能视为空白）

| 已有工作 | 已做到 | 对我们的约束 |
|---|---|---|
| **MARIS**, 2026 | 764 个 REE 萃取实验点，20 种体系 | 不能只做文献自动提取 |
| **CatBoost**, 2026 | 3,343 点，R²=0.96、MAE=0.14，含实验验证 | 不能只做 logD 预测 |
| **CNN**, 2026 | >3,500 点、43 配体、16 稀土元素 | 不能只做分子描述符回归 |
| **AI 配体设计综述**, 2026 | 系统梳理配位化学/热力学/AI 设计 | 必须明确自己的科学问题 |

**⇒ 必须做到：来源去重（DOI 级）、家族留出、条件迁移、独立验证。**

---

## 1. 阶段总览（13 个阶段，逐级解锁）

| 阶段 | 名称 | 解锁条件 |
|---|---|---|
| **P00** | 仓库审计与基线冻结 | 文件与基线明确 |
| **P01** | 文献与创新性审计 | 研究空白**可验证**（非"搜不到"） |
| **P02** | 研究体系选择 | 数据可用性满足阈值 |
| **P03** | 数据规范设计 | Schema 通过检查 |
| P04 | 文献数据收集 | 来源可追溯 |
| P05 | 数据清洗与审计 | 质量与单位通过审计 |
| P06 | 热力学建模 | 物理约束与数值测试通过 |
| P07 | 分子表示与描述符 | 分子身份与描述符可靠 |
| P08 | 量子化学与模拟 | 关键结构与自由能可复核 |
| P09 | 机器学习模型 | 独立验证完成 |
| P10 | 主动学习与分子设计 | 多目标筛选完成 |
| P11 | 验证与实验设计 | 预测得到外部检验 |
| P12 | 论文与结案 | 全部结论完成审计 |

**每阶段必须有：文件交付 + 自动化测试 + Reviewer 报告 + 失败记录 + Git checkpoint + 解锁决定。**

---

# 阶段详细规范

以下每个阶段均按 9 项展开：**①研究目的 ②前置知识 ③具体任务 ④技术路线 ⑤文件结构 ⑥验收标准 ⑦失败预案 ⑧Agent 分工 ⑨交付物**

---

## P00 仓库审计与项目基线冻结

### ① 研究目的
确认现有仓库**究竟已经具备什么**，而不是重新创造已有文件。避免在未知基线上叠加工作。

### ② 前置知识
Git 基础；Markdown 文档结构；Python 环境与依赖管理；本仓库 v0.1/v0.2 历史。

### ③ 具体任务

| ID | 任务 |
|---|---|
| 00-01 | **Git 审计**：仓库地址、默认分支、HEAD、最近 20 次提交、分支列表、未提交修改、README、LICENSE、.gitignore、requirements/environment、GitHub Actions、已有测试 |
| 00-02 | **知识库盘点**：逐个 Markdown 建档——路径、主题、核心公式、参考文献数、是否有原始来源、是否有计算示例、是否重复、是否需修订、是否已审计 |
| 00-03 | **公式审计**：①推导正确性 ②物理意义 ③变量完整性 ④单位一致性 ⑤标准态明确性 ⑥适用条件 ⑦是否存在重复计算自由能 ⑧是否有可复算数值示例 |
| 00-04 | **数据审计**：CSV/TSV/JSON/XLSX/SDF/MOL/CIF/XYZ/ORCA 输入输出/SI；区分「原始实验 / 论文提取 / 计算 / 教学示例 / 模拟」 |

**公式状态码**：`VERIFIED` / `PARTIALLY_VERIFIED` / `UNVERIFIED` / `INVALID`

**数据分类铁律**：**模拟数据绝不可标记为实验数据。**

### ④ 技术路线
`git log` / `git status` / `git ls-files`；`glob` + `grep` 建立索引；Python 脚本解析 CSV/XLSX；公式用 `sympy` 做符号核对或手写数值样例。

### ⑤ 文件结构
```
outputs/p00/
    REPOSITORY_AUDIT.md
    KNOWLEDGE_INVENTORY.csv
    FORMULA_AUDIT.md
    DATA_INVENTORY.csv
    DEPENDENCY_AUDIT.md
    BASELINE_MANIFEST.json
```

### ⑥ 验收标准
- 所有**可访问**文件均已索引；原始文件未被覆盖
- 每种数据有明确分类；公式有独立审计状态
- Git 基线可恢复（tag 或 commit hash 记录）
- **无法访问的内容明确标记 BLOCKED**

### ⑦ 失败预案
| 情形 | 处置 |
|---|---|
| 远程仓库 404 | 依次检查：是否公开 → 连接权限 → 本地 clone → 默认分支与路径；仍不行则 **BLOCKED** |
| 文件无法解析（编码/损坏） | 记录编码与字节数，标 `UNREADABLE`，不猜测内容 |
| 依赖缺失（缺 rdkit/scipy 等） | 记录缺失清单与可用替代，**不得假装已算** |

**禁止假装已经读取仓库。**

### ⑧ Agent 分工
- 执行：**Data Agent**（数据清单）+ **Chemistry Agent**（公式审计）
- 审核：**Reviewer Agent**（独立复核索引完整性）
- 协调：**Orchestrator**（冻结基线）

### ⑨ 交付物
上述 6 个文件 + `git tag p00-baseline`。

---

## P01 文献调查与创新性审计

### ① 研究目的
明确**已经有哪些研究**，避免重复开发普通萃取回归模型。核心是找到**可验证**的研究空白。

### ② 前置知识
文献检索策略（布尔式/引文追踪）；DOI 与 PMC 机制；萃取化学术语；机器学习评价指标；数据泄漏概念。

### ③ 具体任务：七个检索方向

**A 传统溶剂萃取** — 关键词：rare earth solvent extraction / lanthanide separation / acidic organophosphorus extractants / extraction equilibrium / synergistic extraction / solvent extraction selectivity
重点萃取剂：D2EHPA、PC88A、P507、Cyanex 272、Cyanex 572、TBP、Cyanex 923、Versatic 10

**B 新型萃取剂设计** — ligand design / chelating extractants / macrocyclic ligands / phosphine oxide / β-diketone / acylpyrazolone / amide-based
考察：配位原子、齿数、环尺寸、刚性、供体间距、取代基电子效应、疏水性、溶解度

**C AI 与机器学习** — CatBoost / XGBoost / RF / GP / NN / GNN / Molecular Transformer / Active Learning / Bayesian Optimization
**必须查明**：数据规模、数据来源、训练/测试划分、**是否按 DOI 分组**、**是否按家族分组**、是否真实实验验证、是否存在数据泄漏

**D 配位化学** — Ln(III) 配位结构、镧系收缩、水合自由能、配位数、配位多面体、配体交换、电子结构、配体场

**E 热力学与溶液化学** — 形成常数、质子化常数、水解常数、离子活度、分配平衡、混合自由能、有机相聚集、温度依赖

**F 计算化学** — DFT / COSMO-RS / COSMO-SAC / MD / Umbrella Sampling / PMF / FEP / TI

**G 数据集** — MARIS；2026 CatBoost 3343 点；2026 CNN 3500 点级；原始论文与 SI；公开稳定常数库；水溶液物种平衡库；配体结构库；金属配位结构库

### ④ 技术路线
Europe PMC 开放 API（主）；出版社 OA 页面；DOI 解析；引文追踪（前向/后向）。
**每篇文献建立 20+ 字段记录**（见 ⑤）。
**图表数据**：WebPlotDigitizer / Python 图像数字化 / PDF 表格解析 / OCR / 人工复核。

### ⑤ 文件结构
```
outputs/p01/
    LITERATURE_DATABASE.csv
    LITERATURE_MATRIX.xlsx
    AI_RESEARCH_BENCHMARK.md
    DATASET_OVERLAP_AUDIT.md
    RESEARCH_GAP_AUDIT.md
    NOVELTY_ASSESSMENT.md
    RESEARCH_QUESTION.md
    HYPOTHESES.md
```

**文献记录字段**：`paper_id, doi, title, authors, journal, year, research_type, metal_system, extractant, diluent, aqueous_phase, organic_phase, pH_range, temperature, phase_ratio, extractant_concentration, distribution_ratio, separation_factor, mechanism, computational_method, experimental_validation, limitations, data_availability`
**另附**：原始表格编号、图号、页码、SI 文件名、关键条件、是否可下载原始数据。

### ⑥ 五个潜在创新方向

| 编号 | 方向 | 核心问题 |
|---|---|---|
| **G1** | 条件依赖型选择性 | 同一配体为什么在不同条件下改变排序？ |
| **G2** | 热力学分解 | 脱水、配位、有机相溶剂化如何共同决定选择性？ |
| **G3** | 跨家族泛化 | 模型能否预测未见过的萃取剂家族？ |
| **G4** | 预组织与构象 | 配体刚性是否影响选择性及温度依赖？ |
| **G5** | 主动学习 | 如何选择最有价值的下一次实验？ |

每个方向需完成：已有工作 / 代表论文 / 现有方法 / 目前不足 / 可提假设 / 验证所需数据 / **可能失败的原因**。

### ⑦ 验收标准
- ≥ **40 篇**高相关文献初筛
- ≥ **20 篇**完成全文或可获得材料深审
- ≥ **10 篇**形成结构化数据记录
- **2026 年相关 AI 研究必须完成方法对比**
- **MARIS 与其他库的来源重叠得到调查**
- ≥ **3 个**有可验证路径的研究假设

> 数量是初始工作目标，**不是可以降低证据质量来满足的硬指标**。

### ⑧ 失败预案
| 情形 | 处置 |
|---|---|
| 付费墙 | 记录 DOI + 状态码，标 `BLOCKED_PAYWALL`，**不绕过** |
| Cloudflare/JS 墙 | 记录，标 `BLOCKED_JS` |
| 检索量太小就宣称空白 | **明令禁止**：必须检查是否检索式不当、是否只在单一库、是否术语错 |
| 文献互相矛盾 | 并列记录双方与条件，**不取平均** |

### ⑨ Agent 分工
- 执行：**Literature Agent**
- 数据落地：**Data Agent**
- 审核：**Reviewer Agent**（核对 DOI 真实性、抽取是否忠实原文）

### ⑩ 交付物
上述 8 个文件 + 检索式与命中数日志。

---

## P02 金属体系与萃取剂体系选择

### ① 研究目的
选出**最适合首轮完整研究**的金属组合。**Nd/Pr 是候选，但不能现在锁定。**

### ② 前置知识
镧系收缩；相邻元素分离难度；配位化学差异；工业分离现状（P507 体系等）。

### ③ 候选金属组合

| 体系 | 构成 | 研究价值 |
|---|---|---|
| **A** | Nd(III)/Pr(III) | 化学性质相近、分离难度高；检验模型是否真理解相邻镧系差异 |
| **B** | Sm(III)/La(III) | 镧系收缩差异明显；**阳性对照** |
| **C** | Nd(III)/La(III) | 中等难度；与 A 形成难度梯度 |
| **D** | Co(II)/Ni(II) | 电池回收/关键金属；后续跨金属迁移测试 |

### ④ 技术路线：加权评分 + 敏感性分析

| 评价因素 | 权重 |
|---|---|
| 公开实验数据量 | 30% |
| **同条件配对数据** | 20% |
| 独立 DOI 来源数 | 15% |
| 反应机制清晰度 | 15% |
| 科学挑战性 | 10% |
| 工业相关性 | 10% |

$$S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1$$

**必须对权重做敏感性分析**，防止人为偏好决定结果。

### ⑤ 初始萃取剂体系（三层）

| 层 | 萃取剂 |
|---|---|
| 第一层 | D2EHPA、PC88A、Cyanex 272 |
| 第二层 | Cyanex 572、TBP 修饰体系、Cyanex 923 |
| 第三层 | 羧酸类、β-二酮类、含氮螯合配体、大环配体 |

**⚠ 商业萃取剂可能是异构体混合物或专有组成，不得默认其有唯一纯分子结构。**
必须记录：生产商 / 产品名 / CAS（若适用）/ 组成 / 纯度 / 是否含异构体 / 是否含改性组分 / 论文实际批次。
**无法确定组成的产品保留「产品级表示」，不得赋予虚假单分子结构。**

### ⑥ 文件结构
```
outputs/p02/
    METAL_PAIR_COMPARISON.csv
    EXTRACTANT_SHORTLIST.csv
    SYSTEM_SELECTION_REPORT.md
    SYSTEM_FREEZE.json
```

### ⑦ 验收标准（首轮体系冻结）
- ≥ **3 个独立 DOI**
- ≥ **20 组同条件金属配对记录**（目标值）
- ≥ **2 个可比较的萃取剂体系**
- 关键条件覆盖率 ≥ **80%**
- ≥ **1 个**可作阳性对照的金属组合

**若任一不满足**：①检查其他金属组合 → ②扩大到相邻元素 → ③放宽初始规模但**保留明确探索性标签** → ④**禁止用模型生成数据冒充真实配对数据**。

### ⑧ 失败预案
| 情形 | 处置 |
|---|---|
| Nd/Pr 配对数据不足 | 退到体系 B/C 做阳性对照，Nd/Pr 标 `EXPLORATORY` |
| 商业萃取剂组成不明 | 用产品级表示；**不得**虚构单一 SMILES |
| 所有候选都不达标 | 报告「首轮体系不可冻结」，把限制写清，**不硬凑** |

### ⑨ Agent 分工
- 执行：**Literature Agent**（数据量）+ **Chemistry Agent**（机制清晰度）
- 评分与冻结：**Orchestrator**
- 审核：**Reviewer Agent**（复核评分证据、敏感性分析）

### ⑩ 交付物
上述 4 个文件 + 评分原始数据。

---

## P03 实验数据结构设计

### ① 研究目的
建立**能承载来源关系**的数据结构。避免把所有数据压进一张无来源的 CSV。

### ② 前置知识
关系型数据库设计；来源可追溯性；删失数据；不确定度传播。

### ③ 七个核心表

**Source**：`source_id, doi, title, journal, year, source_url, license, access_status`

**Experiment**：`experiment_id, source_id, experiment_type, temperature, aqueous_phase, organic_phase, diluent, modifier, phase_ratio, contact_time, equilibrium_method, analytical_method`

**Ligand**：`ligand_id, name, cas, canonical_smiles, isomeric_smiles, inchi_key, molecular_weight, purity, supplier, composition_status`

**Metal**：`metal_id, element, oxidation_state, ionic_charge, ionic_radius, coordination_number, counterion, aqueous_speciation`

**Condition**：`condition_id, experiment_id, pH_initial, pH_equilibrium, extractant_concentration, metal_initial_concentration, ionic_strength, acid_concentration, phase_ratio, temperature`

**Measurement**：`measurement_id, condition_id, metal_id, distribution_ratio, log_distribution_ratio, extraction_efficiency, separation_factor, uncertainty, replicate_count, detection_limit`

**Evidence**：`evidence_id, measurement_id, source_id, page, table_number, figure_number, supplementary_file, extraction_method, confidence_level, reviewer_status`

### ④ 数据来源等级

| 级 | 定义 | 用途 |
|---|---|---|
| **A** | 原始论文表格，条件完整 | **优先基准** |
| **B** | 原始 SI 数据 | **优先基准** |
| **C** | 图表数字化 | 可用，**必须记录数字化误差** |
| **D** | 二次引用/整理 | 仅辅助，除非回溯原始来源 |
| **E** | 模型估算/理论推算 | **绝不可混入实验训练标签** |

### ⑤ 文件结构
```
data/
    raw/{maris,papers,supplementary,digitized_figures}/
    processed/{normalized,quality_checked,benchmark}/
    metadata/{source,experiment,ligand,metal}_registry.csv
    schema/{data_dictionary.md,database_schema.json}
```

**任何清洗必须保留原始版本。**

### ⑥ 验收标准
- Schema 能表达 A–E 五级来源
- **每个 measurement 可回溯到 source + page/table/figure**
- 单位字段同时保留原值与归一值
- 删失数据有独立标记与检测限字段
- 通过至少 3 个真实数据点的端到端录入测试

### ⑦ 失败预案
| 情形 | 处置 |
|---|---|
| 原文缺关键条件 | 字段留空 + `missing_reason`，**不填补** |
| 同一配体多名称 | 用 InChIKey 归一；无结构时保留多名称并标记 |
| Schema 表达不了某类数据 | 记录为 Schema 缺陷，进 P03 迭代，**不硬塞** |

### ⑧ Agent 分工
- 设计：**Data Agent**
- 化学字段合理性：**Chemistry Agent**
- 审核：**Reviewer Agent**（用真实数据做录入测试）

### ⑨ 交付物
`database_schema.json` + `data_dictionary.md` + 录入测试脚本与结果。

---

## P04 文献数据收集

**①目的**：建立可追溯的原始实验数据库。**②前置**：P03 Schema；图表数字化工具。
**③任务**：MARIS（DOI 10.17632/v2ntys72b6.1，764 点，20 体系）下载→存哈希→核字段→提取来源 DOI→**与其他公开模型的来源重叠检查**；逐篇论文 10 步流程（获取→方法→配体/金属→条件→数据→图表→派生指标→DOI/页码→**第二 Agent 独立复核**→Reviewer 决定纳入）。
**④技术**：Europe PMC API、WebPlotDigitizer、PDF 表格解析、OCR。
**⑤结构**：`outputs/p04/{RAW_DATA_CATALOG.md, EXTRACTION_LOG.csv, SOURCE_COVERAGE.csv, DATASET_VERSION.json}`
**⑥验收**：来源可追溯；A/B 级占比报告；缺失率量化。
**⑦预案**：SI 缺失→降级 C/D 并标注；数字化误差>5%→标记并复核。
**⑧分工**：Data Agent 执行，Reviewer 抽检 20%。
**⑨交付**：上述 4 文件 + 原始文件哈希清单。
**停止条件**：独立来源达标 · 条件覆盖较完整 · 同条件配对足够 · 缺失已量化 · 新增论文边际信息明显下降。

---

## P05 数据清洗、单位统一与统计审计

**①目的**：把原始数据变成可建模、可审计的干净数据集。
**②前置**：化学计量；误差传播；删失数据处理。

**③核心公式**

$$D_M=\frac{C_{M,\mathrm{org}}}{C_{M,\mathrm{aq}}}\quad(\text{平衡浓度})$$

$$E_M=\frac{D_M V_{\mathrm{org}}}{D_M V_{\mathrm{org}}+V_{\mathrm{aq}}}\times100\%$$

$$\alpha_{A/B}=\frac{D_A}{D_B}\quad\Longleftrightarrow\quad \log\alpha=\log D_A-\log D_B$$

**必须使用相同实验条件下的 A、B 数据。禁止拿不同 DOI、不同 pH 的两个 D 值构造实验分离因子。**

**④技术路线** — 单位统一（mol/L、K、s、L、kJ/mol、Å、g/mol、pH 无量纲；**保留原始单位与转换后单位**）

**质量检查 10 项**：D 是否为正 · logD 转换是否正确 · 分离因子方向是否一致 · pH 是否为平衡 pH · 温度是否缺失 · 相比是否混淆 · 萃取剂浓度是否重复换算 · 金属浓度单位 · 是否重复记录 · 是否违反物料守恒

**删失数据**：标左/右删失、保存检测限、**不得置零**、**不得替换为任意极小数**

**不确定度（须考虑协方差）**：
$$\sigma_s^2=\sigma_A^2+\sigma_B^2-2\operatorname{Cov}(\log D_A,\log D_B)$$

**⑤质量等级**：`Q1` 原始值条件完整 / `Q2` 原始值少量缺失 / `Q3` 数字化值 / `Q4` 二次来源或估算。**核心模型优先 Q1。**

**⑥结构**：`outputs/p05/{CLEANING_REPORT.md, UNIT_CONVERSION_AUDIT.md, DUPLICATE_AUDIT.csv, MISSINGNESS_REPORT.md, UNCERTAINTY_REPORT.md, CLEAN_DATASET.csv}`
**⑦验收**：单位 100% 双记录 · 重复记录已识别 · 删失已标记 · 守恒异常已列出 · Q1/Q2 占比报告
**⑧预案**：单位无法确定→标 `UNIT_UNCERTAIN` 并从核心训练集剔除；守恒异常→回原文核对，无法解释则排除并记录
**⑨分工**：Data Agent 执行，Thermodynamics Agent 审守恒，Reviewer 抽检

---

## P06 物种分布与热力学模型

> **这是项目最重要的理论计算阶段。**

**①目的**：不直接从结构预测 logD，而是先回答——给定金属、配体、溶液组成与温度，两相中各有哪些主要物种，如何达平衡。

**②前置**：络合平衡、活度系数、质子化、聚集、质量/电荷守恒、数值求根。

**③任务与公式**

水相：游离离子、水解物种、金属—阴离子络合物、缓冲剂络合物、可能的沉淀、质子化配体、游离阴离子。

$$M^{z+}+jL\rightleftharpoons ML_j^{z-jq},\qquad \beta_j=\frac{a_{ML_j}}{a_M a_L^j},\qquad a_i=\gamma_i\frac{c_i}{c^\circ}$$

**必须区分浓度常数与活度常数。**

配体质子化（多元酸逐级解离）：$H_nL\rightleftharpoons H^+ + H_{n-1}L^-$

萃取剂聚集：
$$2HL_{\mathrm{org}}\rightleftharpoons (HL)_{2,\mathrm{org}},\qquad K_{\mathrm{dim}}=\frac{a_{(HL)_2}}{a_{HL}^2}$$
**不得把总浓度直接当自由单体浓度。**

金属萃取（示例，非唯一）：
$$M^{3+}_{\mathrm{aq}}+3HL_{\mathrm{org}}\rightleftharpoons ML_{3,\mathrm{org}}+3H^+_{\mathrm{aq}}$$
实际可能涉及不同配位数、水分子、阴离子、二聚萃取剂、多种有机相配合物、非整数表观斜率。

完整分配比（**分子分母都含该相所有物种**）：
$$D_M=\frac{\sum_i c_{M,i}^{\mathrm{org}}}{\sum_j c_{M,j}^{\mathrm{aq}}}$$

pH 斜率分析：$\log D \approx \log K_{\mathrm{ex}}+q\log a_{HL}+q\,\mathrm{pH}+\text{修正项}$，**q 取决于实际反应**；只有在自由配体活度近恒定、主物种明确、其他平衡可忽略时，才能用斜率推计量。必须同时检查水解、聚集、多配合物、活度变化、有机相负载。

**④技术路线**：`scipy.optimize` / `numpy` / `pandas` / `sympy`。必须实现：质量守恒、电荷守恒、元素守恒、质子平衡、两相平衡、活度修正、**非负浓度约束**。
**PHREEQC** 可用于有完整热力学库的水相物种，**但不得默认它是液液萃取模拟器**。

**⑤结构**
```
models/equilibrium/
    constants.py  aqueous_speciation.py  ligand_protonation.py
    extractant_aggregation.py  organic_complexation.py
    mass_balance.py  activity_models.py  equilibrium_solver.py  uncertainty.py
```

**⑥验收**：≥1 个完整体系可数值求解；守恒误差在预设容差内；关键物种非负；极限情况符合理论；**能复现一组文献 pH–logD 趋势**；**模型不得靠无物理意义的自由参数强行拟合**

**⑦预案**：常数缺失→用同类体系值并标注 `BORROWED_CONSTANT`，做敏感性分析；不收敛→检查初值/量纲/约束；无法复现→记录为「模型不足」而非「数据错」

**⑧分工**：Thermodynamics Agent 执行，Chemistry Agent 审物种合理性，Reviewer 独立复算

**⑨交付**：求解器代码 + 测试套件 + 至少一个体系的复现报告

---

## P07 分子结构与描述符体系

**①目的**：把萃取剂结构转化为可解释、可计算的特征。
**②前置**：RDKit；构象生成；配位化学。

**③描述符三层**

**基础（RDKit）**：MolWt、TPSA、LogP、HBD、HBA、RotatableBonds、RingCount、FractionCsp3、MolVolume、FormalCharge、AromaticRings

**配位**：O/N/S 供体数、供体间距、潜在齿数、供体局部电子环境、配位环大小、柔性、预组织程度、可能的螯合结构
**必须区分**：计算得到的结构事实 / 基于规则的推测 / 经实验验证的配位结构

**三维**：构象数、构象能量分布、供体空间距离、位点可达性、构象间能量差、结合前后变形

**金属描述符**：电荷、离子半径、配位数、水合自由能、水合结构、电子构型、相关配位结构。**必须来自可追溯来源；不得仅凭原子序数推断所有配位行为。**

**④技术**：RDKit ETKDG 构象采样；`sympy`/几何计算；金属离子半径用 Shannon 数据（须注明配位数与氧化态）

**⑤结构**：`data/structures/{ligand_structures.sdf, ligand_descriptors.csv, metal_descriptors.csv, conformer_registry.csv}`；`models/molecular/{descriptor_pipeline.py, conformer_generation.py, coordination_features.py, descriptor_validation.py}`

**⑥验收**：分子身份唯一（InChIKey）· 结构可重新生成 · SMILES/InChIKey 完整 · 描述符可重复 · **商业混合物不被错误映射为单一分子** · **不使用结果变量构造输入特征**

**⑦预案**：SMILES 缺失→用名称+分子式建「半结构化」条目并标 `NO_STRUCTURE`；构象搜索不收敛→降低收敛判据并记录

**⑧分工**：Molecular Agent 执行，Chemistry Agent 审配位描述符，Reviewer 检查特征泄漏

---

## P08 DFT 与分子模拟

**①目的**：不为所有萃取剂算结合能，而是用**少量**计算回答——哪些结构因素真正改变选择性。

**②启动前提（全部满足才启动）**：首轮金属体系已定 · 配体结构明确 · 目标配位反应明确 · 水合/有机相热力学循环已定义 · 有可比实验数据

**③首轮规模**：2 金属 × 2–3 萃取剂 × 代表构象，**核心配位体系 6–12 个**（视构象与溶剂模型调整）

**④计算内容**：游离配体优化、配合物优化、频率、构象搜索、结合前后比较、键长键角、电荷分布、电子结构、溶剂化自由能

**⑤镧系特别要求**：相对论效应、4f 电子、多种配位构型、大配位数、基组与 ECP。
必须明确：氧化态、自旋态、ECP/相对论处理、基组、泛函、色散修正、隐式溶剂、显式水、反应计量、标准态修正。
**不得直接比较不同计量、不同电荷、不同溶剂环境的孤立结合能。**

**⑥自由能**：尽量用一致热力学循环
$$\Delta G=\Delta G_{\mathrm{dehydration}}+\Delta G_{\mathrm{coordination}}+\Delta G_{\mathrm{reorganization}}+\Delta G_{\mathrm{transfer}}$$
**此式为概念分解；只有建立严格一致循环后才允许各项数值相加。**

**⑦MD 进入条件**：DFT 与实验提示——水合层改变 / 有机相聚集明显 / 构象动态影响大 / 溶剂交换重要 / 静态结构无法解释实验。
MD 必须验证 RDF、配位数、水合结构、稳定性、扩散、必要时 PMF。
**镧系离子不得在未验证力场参数下直接跑大规模生产模拟。**

**⑧结构**
```
calculations/dft/{inputs,outputs,structures,frequencies,energies,manifests}/
calculations/md/{force_fields,equilibration,production,rdf,pmf}/
```

**⑨验收**：输入输出完整 · 结构可追溯 · 无虚频或已合理解释 · 电荷合理 · 自由能用一致反应定义 · **与已有实验趋势比较**

**⑩预案**：算力不足→缩减到 2 体系并标 `PILOT`；SCF 不收敛→换初猜/泛函并记录；结果与实验矛盾→**保留矛盾，作为正式结果**

**⑪分工**：Molecular Agent 执行，Chemistry Agent 审结构，Reviewer 复核输入输出一致性

---

## P09 机器学习与物理约束模型

**①目的**：检验加入分子与热力学信息是否**真正**改善预测。

**②三模型对照**
- **Model A 条件经验**：pH、萃取剂浓度、温度、O/A、金属初始浓度、水相组成 → logD（**基础对照**）
- **Model B 分子结构**：A 的变量 + 分子/金属/配位描述符 → logD、logα
- **Model C 物理+ML 混合**：$\hat y=\hat y_{\mathrm{phys}}+f_{\mathrm{ML}}(x_{\mathrm{residual}})$
**若物理模型无法稳定求解，则不强行使用该结构。**

**③模型选择**：第一轮 Ridge / RF / ExtraTrees / CatBoost / GP；第二轮 XGBoost / LightGBM / GNN / Molecular Transformer（**仅当数据规模与验证支持**）

**④数据划分（必须至少建立）**
| Split | 用途 |
|---|---|
| **A 随机** | 仅诊断，**不作最终泛化结论** |
| **B DOI 留出** | 整个 DOI 不得同时出现在训练与测试 |
| **C 家族留出** | 检验对新家族预测 |
| **D 金属组合留出** | 检验对未见金属竞争组合 |
| **E 时间留出** | 若数据年份足够，用较新研究作外部测试 |

**⑤评价指标**：回归 MAE/RMSE/R²/Bias；排序 Spearman/Kendall/Top-k enrichment；不确定性 PICP/Calibration/Interval Width；决策 候选排序稳定性/最优候选识别率/信息增益

**⑥消融**：逐一去除 pH / 配体结构 / 水合特征 / 配位特征 / 自由能特征 / 有机相特征

**⑦结构**：`models/machine_learning/{dataset_builder.py, split_generator.py, baseline_models.py, molecular_models.py, hybrid_models.py, uncertainty.py, evaluation.py, ablation.py}`；`outputs/p09/{MODEL_COMPARISON.md, GROUP_VALIDATION.md, ABLATION_REPORT.md, UNCERTAINTY_REPORT.md}`

**⑧验收**：独立来源表现合理 · 相比条件基线有**可重复**改善或**明确说明没有** · 家族留出报告性能下降 · 提供不确定度 · **无明显数据泄漏** · 能解释适用范围

**⑨失败预案**：混合模型失败→**保留失败结果**，**不得更换测试集以获取更好指标**；数据量不足→降为交叉验证并标 `EXPLORATORY`

**⑩分工**：ML Agent 执行，Data Agent 供数，Reviewer 检查泄漏

---

## P10 新型萃取剂设计与主动学习

**①目的**：从模型研究进入新分子设计。
**②设计空间（从已知配体出发，非无约束生成）**：供体种类/数量/间距、齿数、环结构、柔性链长、取代基电子效应、疏水基团、刚性、空腔大小

**③设计假设（示例，每条须有理论依据+可算指标+可验证预测+反例条件）**
- H1 适当提高预组织可能降低构象重组代价
- H2 改变供体间距可能改变不同金属的适配程度
- H3 适当疏水性提高有机相稳定性，但过高影响溶解性与传质
- H4 电子结构变化可能同时影响质子化、配位与水相损失

**④候选生成**：RDKit 受约束枚举；每个候选须有唯一 ID、SMILES、结构文件、MolWt、描述符、生成规则、与已知分子相似度、**文献新颖性检查**

**⑤候选过滤**：配位合理性、分子稳定性、溶解性、疏水性、水相损失、合成可行性、原料可得性、毒性/环境风险、预计成本
**任何未测定性质必须标为预测值**

**⑥主动学习**：EI / UCB / Expected Information Gain / Diversity Sampling。**不只选预测值最高的**；同时考虑预测性能、不确定度、化学空间多样性、对机理假设的区分能力、计算成本

**⑦多目标**：
$$\mathbf f(x)=[\log\alpha,\ E_{\mathrm{target}},\ Q_{\mathrm{loading}},\ Q_{\mathrm{stripping}},\ Q_{\mathrm{stability}}]$$
另加黏度、水相溶解损失、第三相风险、环境影响。**用 Pareto Front，不一开始就压成一个加权分。**

**⑧结构**：`outputs/p10/{CANDIDATE_LIBRARY.csv, GENERATION_LOG.csv, FILTERING_REPORT.md, PARETO_FRONT.csv, ACTIVE_LEARNING_BATCH.csv, CANDIDATE_RANKING.md}`
**⑨缺陷**：生成候选若与已知专利/论文高度重合，须标 `KNOWN_LIGAND` 并排除出"新设计"计数
**⑩分工**：Molecular Agent 生成，ML Agent 排序，Chemistry Agent 审合理性，Reviewer 查新颖性

---

## P11 独立验证与实验方案

**①目的**：候选不能只靠模型自评。
**②验证方式（至少一种）**：未参与训练的文献数据 / 独立 DFT / 新实验测量 / 经验证的自由能计算

**③实验设计变量**：金属浓度、萃取剂浓度、pH、温度、O/A、酸根种类、反应时间、有机相组成。**优先小规模 DOE，不一次改所有变量。**

**④对照体系（必须有）**：①已知表现较好 ②已知表现一般 ③空白 ④已知金属竞争组合 ⑤新候选配体

**⑤分析方法**：ICP-OES / ICP-MS / UV-Vis / NMR / FTIR / XPS / EXAFS-XANES / pH / 相分离时间。**按研究问题选，不要求全用。**

**⑥质量控制**：平行次数、标准曲线、检出限、空白、加标回收、相体积变化、金属物料守恒、重复性、温度误差。
**守恒接受区间应在实验前依据方法与 SOP 确定**（可先以 90–110% 作试验性范围，再按方法精度收紧）。

**⑦安全**：查 SDS、评估挥发/毒性、检查腐蚀与反应风险、遵循实验室审批。**未经许可不得自动启动真实化学实验。**

**⑧结构**：`outputs/p11/{VALIDATION_PROTOCOL.md, EXPERIMENT_DESIGN.csv, QUALITY_CONTROL.md, VALIDATION_RESULTS.md}`
**⑨分工**：Chemistry Agent 设计，Reviewer 审对照与统计功效，Orchestrator 管审批

---

## P12 论文与项目结案

**①五类成果**：高质量实验数据集 / 经验证的热力学模型 / 结构—选择性关联模型 / 新候选及其计算证据 / 独立验证与局限分析

**②论文结构**：Introduction（重要性→相邻稀土困难→现有不足→AI 现状→本研究问题）/ Methods（数据、清洗、物种平衡、描述符、DFT、ML、统计）/ Results（数据库、物种分布、热力学模型、结构—性能、模型对比、跨家族、候选）/ Discussion（机制、水合与配位竞争、物理信息实际增益、适用范围、**失败案例**）/ Conclusion（已确认、未确认、工艺意义、后续）

**③结论分类（强制）**

| 码 | 含义 |
|---|---|
| **CONFIRMED** | 直接得到充分证据支持 |
| **SUPPORTED** | 多项证据支持，但仍有边界 |
| **EXPLORATORY** | 有初步结果，尚未充分验证 |
| **NOT_TESTABLE** | 缺乏必要数据 |
| **BLOCKED** | 受资源/技术/数据限制 |

**不允许把 EXPLORATORY 写成 CONFIRMED。**

---

## 2. Agent Teams 组织结构

| Agent | 职责 | 禁止 |
|---|---|---|
| **Orchestrator** | 维护状态、解析依赖、分配任务、版本控制、汇总、控制范围 | **不得代替专业 Agent 伪造专业审计** |
| **Literature Agent** | 文献搜索、DOI 核查、方法提取、文献矩阵、创新性审计 | — |
| **Data Agent** | 数据下载、原始提取、单位转换、DOI 去重、数据库维护、质量报告 | — |
| **Chemistry Agent** | 配位化学、金属物种、配体质子化、络合反应、结构合理性 | — |
| **Thermodynamics Agent** | 质量守恒、活度模型、物种平衡、萃取模型、数值求解 | — |
| **Molecular Agent** | RDKit、描述符、构象、DFT、MD | — |
| **ML Agent** | 数据划分、基线、混合模型、不确定度、主动学习 | — |
| **Reviewer Agent** | 独立检查数据来源、公式、化学合理性、代码、统计、表述 | **不得直接修改原始数据** |

**Agent 交接格式（缺 OUTPUT_FILES 或明确失败报告不得标完成）**
```
TASK_ID / OBJECTIVE / INPUT_FILES / METHOD / ASSUMPTIONS /
RESULTS / OUTPUT_FILES / TESTS / LIMITATIONS / UNRESOLVED_QUESTIONS / STATUS
```

---

## 3. 长期自主运行机制

**状态文件**：`PROJECT_STATE.md` / `TASK_QUEUE.md` / `DECISION_LOG.md` / `RESEARCH_PROGRESS.md` / `BLOCKED_TASKS.md` / `WEEKLY_REPORT.md`

**自动执行循环**：读状态 → 读队列 → 查 Git → 找依赖满足的任务 → 选最高优先级 → 分配 → 执行 → 存中间文件 → 跑测试 → Reviewer 审 → 更新状态 → 下一任务

**任务状态**：`TODO / READY / RUNNING / REVIEW / DONE / BLOCKED / FAILED / DEFERRED`

**可自动进行**：文献调查、DOI 验证、数据整理、代码开发、数值计算、测试、报告生成
**须授权/预算**：大规模 DFT、大规模 MD、超算提交、付费数据库、新实验、外部付费服务、**GitHub main 分支修改与合并**

**Schedule**：每日查队列+推进可独立任务+更新阻塞；每周文献新增+质量审计+回归测试+假设复查+周报；每阶段末完整 Reviewer 审核+Git checkpoint+冻结+解锁决定。**不得重复执行已完成工作。**

**失败处理**：单项任务最多 **3 轮**实质修复；仍失败则 保存错误 → 记录尝试 → 识别原因 → 形成替代路线 → 标 `BLOCKED`/`DEFERRED` → **继续不依赖它的工作**。**不允许无限重复相同操作。**

---

## 4. 第一轮启动范围（**人工审核关口**）

**只允许执行 P00 / P01 / P02 / P03。**

**暂不执行**：大规模 DFT · 大规模 MD · 新分子批量生成 · 大规模神经网络训练 · 大规模实验 · 未经审查的自动论文结论

**第一轮完成后生成**
```
outputs/PHASE_0_1_COMPLETION_REPORT.md
outputs/PHASE_0_1_RECOMMENDATION.md
outputs/PHASE_0_1_BLOCKERS.md
```

**RECOMMENDATION 必须回答 8 问**
1. 应选择哪一对金属？
2. 应选择哪些萃取剂？
3. 哪些公开数据能直接使用？
4. 目前缺少什么关键数据？
5. 热力学模型最先应实现哪一部分？
6. 是否值得启动 DFT？
7. 最有潜力的两个创新假设是什么？
8. 下一轮任务的资源需求？

**等待项目负责人审查后再进入 P04。**

---

## 5. 仓库目标目录结构

```
critical-metals-research/
├── README.md  PROJECT_STATE.md  TASK_QUEUE.md  DECISION_LOG.md  RESEARCH_PROGRESS.md
├── MASTER_RESEARCH_PLAN.md
├── knowledge/{fundamentals,coordination_chemistry,solution_chemistry,thermodynamics,
│            extraction_mechanisms,quantum_chemistry,molecular_dynamics,machine_learning,references}/
├── research/{RESEARCH_QUESTION.md,HYPOTHESES.md,RESEARCH_GAP_AUDIT.md,
│            SYSTEM_SELECTION.md,RESEARCH_ROADMAP.md}
├── literature/{papers.csv,literature_matrix.xlsx,reviews,primary_studies,ai_studies,supplementary}/
├── data/{raw,processed,benchmark,structures,metadata,schema}/
├── models/{equilibrium,speciation,molecular,machine_learning,hybrid,active_learning}/
├── calculations/{dft,md,free_energy}/
├── experiments/{design,protocols,results}/
├── benchmarks/{random_split,doi_holdout,ligand_holdout,metal_holdout,external_validation}/
├── agents/{orchestrator,literature_agent,data_agent,chemistry_agent,
│          thermodynamics_agent,molecular_agent,ml_agent,reviewer_agent}.md
├── tests/{test_units,test_mass_balance,test_speciation,test_equilibrium,
│         test_data_integrity,test_validation_splits}.py
├── prompts/{P00,P01,P02,P03}/   ← 四份独立执行 Prompt
└── outputs/{p00..p12}/
```

---

## 6. 最终阶段验收表

| 阶段 | 必须完成的成果 | 解锁条件 |
|---|---|---|
| P00 | 仓库与知识审计 | 文件和基线明确 |
| P01 | 文献与创新性报告 | 研究空白可验证 |
| P02 | 金属及配体体系冻结 | 数据可用性满足要求 |
| P03 | 数据规范 | Schema 通过检查 |
| P04 | 原始实验数据库 | 来源可追溯 |
| P05 | 标准化数据集 | 质量和单位通过审计 |
| P06 | 热力学模型 | 物理约束和数值测试通过 |
| P07 | 分子表示体系 | 分子身份与描述符可靠 |
| P08 | 计算化学结果 | 关键结构与自由能可复核 |
| P09 | AI 模型 | 独立验证完成 |
| P10 | 新候选分子 | 多目标筛选完成 |
| P11 | 独立验证 | 预测得到外部检验 |
| P12 | 综合研究报告 | 全部结论完成审计 |

**不能只因为任务执行时间长，就宣布阶段完成。**

---

## 7. 本方案相对之前的四个关键改进

### 7.1 把 2026 年已有 AI 工作作为**必须复现的基准**
已有 3,000+ 条实验规模的模型工作。**不能再把普通 logD 回归当创新。** 我们的模型必须首先证明自己在**来源留出、家族留出、条件迁移**上有什么增量。

### 7.2 从单金属预测转向**同条件的金属竞争**
$$\alpha_{\mathrm{Nd/Pr}}=\frac{D_{\mathrm{Nd}}}{D_{\mathrm{Pr}}}$$
同条件配对预测比独立预测两个 D 更直接对应分离任务。**但只有真实同条件配对数据才能作配对实验标签。**

### 7.3 加入**工艺性能**，而不只是结合自由能
已有研究表明 Nd/Pr 萃取行为相近而 Sm/La 差异明显；加入 TBP 修饰剂会改变分离行为。**有机相环境与操作条件必须进入研究。**

### 7.4 把**失败**也变成正式科研成果
DFT 结合能无法预测分离因子 · 加入水合能后模型未改善 · 跨家族预测失败 · 配体柔性未表现预期作用。
**这些都必须保存。若某物理指标不能带来可重复的预测增益，就不应被包装成新指标。**

---

## 8. 第一轮最应关注的三个科学问题

| 优先级 | 科学问题 | 可能成果 |
|---|---|---|
| **1** | 同条件下 Nd/Pr 为什么表现出不同选择性？ | 配位结构与选择性机制 |
| **2** | 脱水、配位、构象重组、有机相转移能否解释实际分离因子？ | 热力学分解模型 |
| **3** | 加入这些物理信息后，能否改善未见萃取剂的预测？ | 物理约束 AI 筛选模型 |

---

## 9. 与既有工作（v0.3 证据库）的关系

本仓库已有一份**已完成的证据库**（v0.3），其结论构成本计划的**起点而非束缚**：

| 已有结论 | 对本计划的意义 |
|---|---|
| 在 O 给体酰胺类中，「有醚/无醚」决定方向（Nd/Dy 等 6 对显著） | 说明**结构特征确实能驱动方向**，但只在窄化学空间内 |
| `fr_ether` AUC=0.930；芳香环是辛普森悖论 | **单变量可能已饱和**——本计划需检验是否还有增量 |
| R06 化学空间极窄（最大 Tanimoto 中位 0.80） | **跨化学空间泛化从未被检验**——这是本计划的核心空白 |
| 「无醚→轻稀土」只有 R06 一个来源 | **双向精度缺失**——需新的独立数据 |
| 机制未解释（无 EXAFS/晶体/DFT） | **P06/P08 要补的正是这一块** |
| 幅度不可预测（动力学主导） | **P09 不应声称能预测幅度** |

**⇒ 本计划不推翻 v0.3，而是把它当作「已知的窄结论」，去检验更广的问题。**

---

**版本**：1.0 ｜ **状态**：研究方案 ｜ **下一动作**：执行 `prompts/P00/` 至 `prompts/P03/`，完成后等待人工审核
