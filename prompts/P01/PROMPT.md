# P01 执行 Prompt：文献调查与创新性审计

> **你正在执行 Master Research Plan v1.0 的 P01 阶段。**
> 目标是找到**可验证**的研究空白——**不是**「我搜不到，所以是空白」。

---

## 0. 硬性约束

1. **不得绕过付费墙。** 遇付费墙/Cloudflare/JS 墙：记录 DOI、状态码、尝试方式，标 `BLOCKED_PAYWALL` / `BLOCKED_JS` / `BLOCKED_CF`。
2. **不得虚构 DOI、作者、期刊、页码。** 每个 DOI 必须能用 `https://doi.org/<doi>` 解析或经 Europe PMC 命中。
3. **不得把「检索结果少」当作「研究空白」。** 空白必须由「已有工作做到了 X，但没做 Y，而 Y 有明确验证路径」来定义。
4. **不得把二次综述当成原始数据来源。** 综述可用于定位，但数据必须回溯到原始论文。
5. **必须记录检索式与命中数**，使他人可复现。
6. **欧洲 PMC 开放 API 是合法通道**，可优先使用；`https://www.ebi.ac.uk/europepmc/webservices/rest/search`

---

## 1. 输入

- `outputs/p00/` 的审计结果（仓库现有文献清单）
- 现有 `references/REFERENCES.md`、`literature/citation_matrix.md`
- Europe PMC API

---

## 2. 七个检索方向（每个都要有独立的检索式与命中数记录）

### A 传统溶剂萃取
```
("rare earth" OR lanthanide) AND ("solvent extraction" OR "liquid-liquid extraction")
("extraction equilibrium" OR "distribution ratio" OR "distribution coefficient")
acidic organophosphorus AND (D2EHPA OR PC88A OR P507 OR "Cyanex 272" OR "Cyanex 572")
synergistic AND extraction AND lanthanide
```

### B 新型萃取剂设计
```
"ligand design" AND (extractant OR chelat*)
(macrocyclic OR "preorganized" OR "pre-organization") AND lanthanide AND extraction
(phosphine oxide OR "β-diketone" OR acylpyrazolone OR amide) AND extraction AND lanthanide
"coordination number" AND lanthanide AND ligand AND selectivity
```

### C AI 与机器学习（**本方向最关键**）
```
(machine learning OR "neural network" OR CatBoost OR XGBoost OR "random forest"
 OR "Gaussian process" OR GNN OR transformer) AND (lanthanide OR "rare earth") AND extraction
"active learning" AND (extraction OR separation)
"data leakage" OR "group split" OR "leave-one-out" AND chemistry AND machine learning
```

**必须逐篇查明：**
- 数据规模（点数、配体数、金属数）
- 数据来源（多少篇原始论文、DOI 列表）
- 训练/测试划分方式（**随机？按 DOI？按配体？按金属？按时间？**）
- **是否按 DOI 分组**（若未分组，几乎必有泄漏）
- 是否做了真实实验验证（几个新分子？）
- 报告的指标（R² / MAE / RMSE / Spearman）
- **声称的适用范围**

### D 配位化学
```
lanthanide AND ("coordination structure" OR "coordination polyhedron" OR "coordination number")
"lanthanide contraction" AND selectivity
"hydration free energy" AND lanthanide
"ligand exchange" AND lanthanide
```

### E 热力学与溶液化学
```
("formation constant" OR "stability constant") AND lanthanide
("protonation constant" OR pKa) AND (extractant OR ligand)
("activity coefficient" OR "ionic strength") AND extraction
("aggregation" OR "dimerization") AND organophosphorus AND organic phase
```

### F 计算化学
```
DFT AND lanthanide AND ("complexation energy" OR "binding energy")
"COSMO-RS" OR "COSMO-SAC" AND extraction
"molecular dynamics" AND lanthanide AND ("potential of mean force" OR "umbrella sampling")
"free energy perturbation" OR "thermodynamic integration" AND metal AND ligand
```

### G 数据集（**必须逐个核实**）
```
MARIS dataset rare earth extraction
"distribution ratio" dataset lanthanide extraction
```

**必须核实的具体对象：**
1. **MARIS**（Mendeley Data，报告 764 点 / 20 体系）→ 找到确切 DOI、下载、读字段说明
2. **2026 CatBoost 3343 点研究** → 找到原文，核实数据来源 DOI 数
3. **2026 CNN 3500 点级研究** → 同上
4. IUPAC 稳定常数数据库
5. NIST / JESS 水溶液物种平衡
6. PubChem / CAS 配体结构
7. CSD（若可获得）

---

## 3. 数据重叠审计（**本阶段的独立产出，不是附属任务**）

**核心问题：MARIS、CatBoost 数据集、CNN 数据集，它们的数据来源是否重叠？**

做法：
1. 从每个数据集中提取其引用的 DOI 列表
2. 做 DOI 交集
3. 报告：单库 DOI 数 / 两两交集 / 三者交集
4. **若交集很大，明确写出「这三者不能互为独立验证集」**

输出到 `DATASET_OVERLAP_AUDIT.md`，必须含 DOI 级明细（不是只有计数）。

---

## 4. 每篇文献的记录字段

`LITERATURE_DATABASE.csv`：
```
paper_id,doi,title,authors,journal,year,research_type,metal_system,extractant,
diluent,aqueous_phase,organic_phase,pH_range,temperature,phase_ratio,
extractant_concentration,distribution_ratio,separation_factor,mechanism,
computational_method,experimental_validation,limitations,data_availability,
table_number,figure_number,page,supplementary_file,key_conditions,
raw_data_downloadable,access_status
```

- `research_type` ∈ `EXPERIMENT` / `COMPUTATION` / `ML` / `REVIEW` / `METHOD`
- `access_status` ∈ `OA_FULL` / `OA_SUPPLEMENT` / `ABSTRACT_ONLY` / `BLOCKED_PAYWALL` / `BLOCKED_JS`
- **`ABSTRACT_ONLY` 的记录不得用于数据抽取**，只能用于方法定位

---

## 5. 五个创新方向（每个都要写「可能失败的原因」）

| 编号 | 方向 | 核心问题 |
|---|---|---|
| **G1** | 条件依赖型选择性 | 同一配体为什么在不同条件下改变排序？ |
| **G2** | 热力学分解 | 脱水、配位、有机相溶剂化如何共同决定选择性？ |
| **G3** | 跨家族泛化 | 模型能否预测未见过的萃取剂家族？ |
| **G4** | 预组织与构象 | 配体刚性是否影响选择性及温度依赖？ |
| **G5** | 主动学习 | 如何选择最有价值的下一次实验？ |

每个方向必须含：
```
已有工作（列具体论文 + DOI）
现有方法
目前不足（具体到「做到了 X，没做 Y」）
可提出的假设（可证伪）
验证所需数据（数量级 + 类型）
可能失败的原因（至少 2 条）
```

---

## 6. 输出文件（全部新建在 `outputs/p01/`）

- `LITERATURE_DATABASE.csv` — 上述字段
- `LITERATURE_MATRIX.xlsx` — 方向 × 文献 的矩阵视图（无 openpyxl 则用 CSV 并说明）
- `AI_RESEARCH_BENCHMARK.md` — **2026 年 AI 工作的逐项对比表**：数据规模 / 来源 DOI 数 / 划分方式 / 泄漏风险 / 实验验证 / 指标 / 适用范围
- `DATASET_OVERLAP_AUDIT.md` — DOI 级重叠明细
- `RESEARCH_GAP_AUDIT.md` — 每个候选空白的「已做到 X / 未做 Y / Y 的验证路径 / Y 的风险」
- `NOVELTY_ASSESSMENT.md` — 五个方向逐条评估
- `RESEARCH_QUESTION.md` — 最终收敛出的 1 个主问题 + 2–3 个子问题
- `HYPOTHESES.md` — 可证伪假设（含否定条件）

---

## 7. 验收标准

- [ ] ≥ **40 篇**高相关文献**初筛**（有标题、DOI、access_status）
- [ ] ≥ **20 篇**完成全文或可获得材料**深审**（有方法、条件、数据摘要）
- [ ] ≥ **10 篇**形成**结构化数据记录**（字段完整度 ≥ 80%）
- [ ] **2026 年 AI 工作全部完成方法对比**（至少 3 篇，含 MARIS/CatBoost/CNN）
- [ ] **数据集重叠已做 DOI 级审计**
- [ ] ≥ **3 个**有可验证路径的假设，每个都有**否定条件**
- [ ] 每个 `BLOCKED` 项都有 DOI + 状态码 + 尝试方式
- [ ] 检索式与命中数全部记录

> **数量是工作目标，不是可以降低证据质量来满足的硬指标。**
> **若某方向确实文献稀少，写明「检索式 + 命中数 + 是否换过同义词」，而不是直接宣布空白。**

---

## 8. 失败预案

| 情形 | 处置 |
|---|---|
| 检索命中极少 | 换同义词、换数据库（PubMed/Crossref/Google Scholar 摘要）、追踪引文；**记录每次尝试** |
| 全部付费墙 | 只用摘要做方法定位，标 `ABSTRACT_ONLY`；**不得从摘要抽取数值数据** |
| 数据集无法下载 | 记录 DOI + 需注册/需申请，标 `BLOCKED_ACCESS`，不影响其他部分 |
| 发现研究问题已被完全解决 | **这是成功不是失败**——立即写进 `RESEARCH_GAP_AUDIT.md`，并建议改题 |
| 文献相互矛盾 | 并列双方 + 各自条件 + 各自样本量，**不取平均、不选边站** |

---

## 9. 完成后必须回答的问题（写在 `NOVELTY_ASSESSMENT.md` 末尾）

1. **2026 年的三篇 AI 工作，各自最不能做什么？**
2. **MARIS 与其他数据集是否可互为独立验证？**（给 DOI 交集数字）
3. **在 G1–G5 中，哪一个方向的「未做 Y」最可能被验证？为什么？**
4. **如果主问题已被部分解决，我们的剩余价值在哪？**
5. **本阶段发现的最大风险是什么？**

---

## 10. 禁止事项

- ❌ 用「AI 快速发展」「研究尚不充分」这类空话替代具体文献与 DOI
- ❌ 把综述里的一句话当作原始实验数据
- ❌ 声称「首次」而不做充分检索
- ❌ 为了凑够 40 篇而纳入低相关文献（**宁可少，不可滥**）
