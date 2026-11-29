# 数据定位与访问审计（零下载轮）

状态：**进行中（定位完成，下载未开始）**
检索/访问截点：2026-11-28（Asia/Shanghai）。工具轮次内的采样时刻见各条目。
本文件只做**定位、版本、日期、许可、文件清单、上游关系核验**；不含任何原始数据下载或重分发。

审计范围（任务 t3 DATA-01 的两个目标）：
- 目标 (a)：`krishnatheaverage/qsar-landscape-roughness` — QSAR / activity-cliff 方法与基准（方法学仓库，非本项目标签来源）
- 目标 (b)：D02 — *Objective-Dependent Active Learning and Calibrated Uncertainty for Sample-Efficient Discovery of Rare-Earth Extractants*（DOI `10.1021/acsomega.6c07482`）
另按模板补齐 D01、D16 的上游关系行。

对照模板：`templates/DATA_AUDIT.md`；登记表：`datasets/DATASETS.md`；文献矩阵：`references/REFERENCES.md`（R06 ↔ D16 ↔ D02 上游；R07 ↔ D02）。

---

## 一、访问状态总览（先分类，再逐条记录）

### A 类：已定位且可读（已验证内容）
| 入口 | HTTP | 访问时刻 | 说明 |
|---|---|---|---|
| `https://api.github.com/repos/krishnatheaverage/qsar-landscape-roughness/contents/README.md?ref=main` | 200 | 2026-11-28 | README 全文可取，12126 字节 |
| `https://api.github.com/repos/krishnatheaverage/qsar-landscape-roughness` | 200 | 2026-11-28 | 仓库元数据：created 2026-06-08, updated 2026-10-05, pushed 2026-08-18, Python, 8391 KB, default_branch `main` |
| `https://api.github.com/users/krishnatheaverage/repos?per_page=100` | 200 | 2026-11-28 | 该账号 12 个公开仓库全枚举 |
| Crossref `/api/works?query.bibliographic=...`（目标 b 标题） | 200 | 2026-11-28 | 精确题名命中，DOI/作者/卷期页确认 |
| OpenAlex `/works?search=...`（W7172424932） | 200 | 2026-11-28 | `oa_status: gold`、`is_in_doaj: true`、`any_repository_has_fulltext: true` |
| `https://pmc.ncbi.nlm.nih.gov/articles/PMC13491890/` | 200 | 2026-11-28 | PMC 着陆页与全文 HTML 可读 |
| `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=13491890&rettype=xml` | 200 | 2026-11-28 | **全文 JATS XML 可取**，本文件目标 (b) 的多数内容事实来自此处 |

### B 类：已定位但访问受限（BLOCKED，未绕过任何付费墙）
| 入口 | HTTP | 限制性质 | 判定 |
|---|---|---|---|
| `https://pubs.acs.org/acsodf/article-supplement/5238552/pdf/ao6c07482_si_001/` | 403 | Cloudflare `Just a moment...` 主机级拦截 | BLOCKED（主机层，非许可限制） |
| `https://pubs.acs.org/doi/suppl/10.1021/acsomega.6c07482/suppl_file/ao6c07482_si_001.pdf` | 403 | 同上，SI PDF | BLOCKED |
| `https://i.iikx.com/67/22/31107.html` | 200 | 注册/登录墙（"请注册登录后继续浏览"） | BLOCKED（访问受限，非文献缺失） |
| `https://doi.org/10.1021/acsomega.6c07482` | — | `web_fetch` 不自动跟随跨域重定向至 pubs.acs.org | 改用 OA 路线，未绕过 |
| `https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13491890/fullTextXML` | 406 | Not Acceptable（该端点不接受本客户端） | 改用 NCBI efetch 成功 |
| PMC `/pdf/` 路径 | 200 | 返回 JS 重定向桩（"Preparing to download..."），非文件字节 | PDF 二进制未取到 |

**关键澄清（修正此前一处错误结论）**：目标 (b) 本身是**金色开放获取**论文（CC BY-NC-ND 4.0，AuthorChoice v2，DOAJ 收录）。上述 403 是**主机层拦截**，不是许可限制。因此 "BLOCKED" 只适用于被拦截的**具体 URL**，不适用于该文献整体。此前把该论文整体判为付费墙是错的，已作废。

---

## 二、目标 (a)：`krishnatheaverage/qsar-landscape-roughness`

### 定位
- URL：<https://github.com/krishnatheaverage/qsar-landscape-roughness>（分支 `main`）
- HTTP 200，访问时刻 2026-11-28；仓库存在性经 GitHub REST `/repos/` 单独确认。
- 作者关联：GitHub 用户 `krishnatheaverage`（id `163434144`）= Krishna Harish；与目标 (b) 为同一作者（Crossref 姓名与 ORCID 一致）。
- 仓库时间线：created 2026-06-08 / last pushed 2026-08-18 / updated 2026-10-05；主语言 Python；8391 KB。
- 引用：README 自述 Harish, K. 2026 manuscript（预印本/手稿，尚无同行评审版本定位）。
- 登记：`datasets/DATASETS.md` 中此前**无对应行**；本审计建议新增 **D19（等级 C，方法/工具与基准代码）**，理由与边界见下。D01 是 MARIS v1，**不是**本仓库。

### 模板字段（数据集导向字段不适用的标 N/A）
- **Dataset ID / 版本 / 访问日期 / URL / 许可**：D19（建议编号）；版本 = `main` @ pushed 2026-08-18（未取 tag/commit 级版本号，无 commit 固定）；访问日期 2026-11-28；URL 同上；许可 = **代码 MIT；基准数据集按其原始出版方许可，不在本仓库许可范围内**（README 明示）。重分发基准数据需回溯各原始出版方条款。
- **原始文件 / SHA256 / 格式**：README.md（base64 内容经 GitHub API 返回）。README 的 git **blob SHA-1** = `0a439fe852ae771dedc5e2492029d31080b70e0e`，明文长度 12126 字节。⚠️ 该 40 位十六进制是 **git 对象 SHA-1**，**不是**文件内容的 SHA-256；下载后须另行计算 SHA-256 才能写入本表。仓库其余文件清单未逐条枚举（未列 tree，属后续下载轮）。
- **行数 / 唯一结构 / 金属 / 来源 / 实验批次**：**N/A（代码与方法仓库，不含本项目可直接使用的实验标签表）**。其基准为 MoleculeAce 30 个目标 + 2 个物化数据集，来自上游公开基准，非稀土萃取实验。
- **标签定义 / 单位 / 实验条件 / 缺值率**：N/A。
- **原始 DOI 追溯率 / 重复分组策略**：N/A（上游为 MoleculeAce 等既有基准，需在下载轮回溯）。
- **STRICT_MIXTURE / STRICT_SINGLE_PROXY / APPROX 计数**：**全部 0 / N/A** —— 本仓库不提供任何可进入 `measurements` 表的萃取体系测量行，不参与配对分层统计。
- **删失 / 排除 / 转换 / 不确定性**：N/A。
- **允许用途与不能支持的结论**：
  - 允许：借鉴"结构–活性景观粗糙度"描述符体系、向后 oriented 的 AD 构造方式、roughness-conditioned conformal prediction 的设计，作为本项目的**方法学参考**。
  - 不能支持：(1) 不得把 MoleculeAce 上的 R²/coverage 数字当作稀土 logD 上的预期表现；(2) 不得把该仓库的基准数据当成本项目 D01/D02/D16 的候选补充标签（对象分子体系不同，无共享 `original_measurement_id`）；(3) 作者自述为 2026 manuscript，**不可按已发表文献引述其结论强度**（在 REFERENCES 中应标 manuscript 状态）。

### 关键提取事实（来自 README，HTTP 200，2026-11-28）
1. 论文题名：*Structure–Activity Landscape Roughness Predicts Per-Compound QSAR Error Independently of the Applicability Domain*。
2. 方法：构造**局部**结构–活性景观粗糙度（SAL roughness）描述符，并给出**不含活性项**的变体（activity-free variants），以避免描述符与标签泄漏耦合。
3. 基准：**30 个 MoleculeAce 目标 + 2 个物化数据集**。
4. 主要结果：RF 树间方差作为不确定性排序在总体上表现良好，但在 **activity cliff 上仅达随机水平**。
5. AD 方向性发现：AD 应**向后 oriented** —— cliff 密集而非稀疏（即"难"的区域需要被显式纳入，而非当作离群点排除）。
6. 校准：roughness-conditioned conformal predictor 在整体维持 90% 覆盖率的同时，把 **cliff 上的覆盖率推向名义值**。
7. 组合优势：variance + roughness 在 cliff 上优于纯 variance，覆盖 **29/30** 个目标。
8. 稳健性：distinctness 效应在偏相关（partial correlation）与混合效应（mixed-effects）控制后依然成立。
9. 支撑文献：van Tilborg et al., *J. Chem. Inf. Model.* **2022**, 62(23), 5938–5951。

---

## 三、目标 (b)：D02 — 2026 主动学习基准论文

### 3.1 书目定位（已确认，非推测）
- 题名：*Objective-Dependent Active Learning and Calibrated Uncertainty for Sample-Efficient Discovery of Rare-Earth Extractants: A Benchmark on 1,202 Experimental Distribution Coefficients with Prospective Validation*
- DOI：`10.1021/acsomega.6c07482`；SI 组件 DOI：`10.1021/acsomega.6c07482.s001`
- 期刊/卷期页：*ACS Omega* **2026**, 11(32), 48692–48699
- 作者：**单一作者** Krishna Harish；ORCID `0009-0002-4882-1708`；单位 Lawrence E. Elkins High School, Missouri City, Texas 77459, United States；通讯邮箱 krishnaharish2009@gmail.com
- 日期链：received 2026-06-26 / rev-recd 2026-07-23 / accepted 2026-07-24 / online 2026-08-03；PMC release 2026-08-03 / pmc-live 2026-08-21 / last-change 2026-08-26
- 标识：PMCID **PMC13491890**（version 1）；PMID **42626177**
- 访问状态：文章本体 **gold OA, CC BY-NC-ND 4.0**；`free_to_read` 起始 2026-08-03；DOAJ 收录。版权声明：© 2026 The Author. Published by American Chemical Society。
- OpenAlex 记录：W7172424932；`oa_status: gold`；`best_oa_location` = ACS DOI 位置；`any_repository_has_fulltext: true`；DOI 位置许可 `cc-by-nc-nd`、`publishedVersion`；另有两个 OA 位置（PMC landing+pdf；DOAJ 记录），PMID 位置 `is_oa: false`。

### 3.2 数据可用性声明（重要：声明的入口与实际不一致）
论文 data-availability 段原文声明：「All analysis code, recovered group labels, split definitions, and figure- and number-generating scripts are released at `https://github.com/krishnatheaverage/logd-active-learning-benchmark` **and archived on Zenodo** ... The underlying measurements are from ref 2.」

实测结果（访问时刻 2026-11-28）：
- `https://api.github.com/repos/krishnatheaverage/logd-active-learning-benchmark` → **HTTP 404 Not Found**。今日重新探测，仍 404。
- 印刷体拼写 `krishnaheaverage` 同样 404。
- 同一账号 12 个公开仓库全枚举（API 200）：`signal-or-noise`、`qsar-landscape-roughness`、`hacknation-7`、`phantom-traffic-detector`、`spec-to-part`、`asm-mandelbrot`、`interpolators-not-physicists`、`closeback`、`art-cottage-bakery`、`conformal-cell-fate`、`beam2-grounding-audit`、`label-smoothing-conformal`。**无一与稀土萃取、logD 或主动学习相关**。
- Zenodo（`q=extractants active learning`、`q=logd active learning`、`q=Harish`）未检出对应存档。
- **审计判定**：D02 的**代码/分组标签/切分定义入口 = 未定位（BLOCKED / 404）**。论文声称的 Zenodo 存档亦未检出，属**论文声明与公开现状不一致**，需在后续轮次联系作者或复查（私有仓库/未索引存档的可能性无法排除，本审计不断言"不存在"）。
- **数据本体同样未定位**：论文称底层 1,202 条测量来自 ref 2（Liu et al. 2022 = R06/D16），即 D02 不含自采原始数据（唯一例外是后续合成的 4 个配体，见 3.4）。

### 3.3 模板字段（"报道规模"均标 AUTHOR_REPORTED，来源文件标注）
- **Dataset ID / 版本 / 访问日期 / URL / 许可**：
  - Dataset ID = D02（A/B 级，入口未确认 → 现文献本体已读、数据与代码入口仍未定位）。
  - 版本 = ACS Omega 11(32):48692–48699（电子版 2026-08-03）；PMC version 1。
  - 访问日期 2026-11-28。
  - URL = DOI `10.1021/acsomega.6c07482`；可读 OA 副本 `https://pmc.ncbi.nlm.nih.gov/articles/PMC13491890/`；全文 XML `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=13491890&rettype=xml`（本审计内容来源）。
  - 许可 = **CC BY-NC-ND 4.0**（此前 DATASETS.md 记 "许可待核"，现已核结）。注意：**文章 OA ≠ 数据/代码 OA**；数据与代码入口未定位时不得假定可重分发。
- **原始文件 / SHA256 / 格式**：**未下载任何原始文件 → SHA256 无**（零下载轮）。已读取的是 PMC JATS XML 全文（非作者数据文件）。数据矩阵预计为论文所述 released matrix（CSV/数值矩阵，**不含 SMILES**），但该文件本身 404，未能取得。
- **行数 / 唯一结构 / 金属 / 来源 / 实验批次**（全部 **AUTHOR_REPORTED**，来源 = PMC13491890 全文 §2.1 与摘要）：
  - 行数：**1,202** 条实验 log *D* 测量；内部切分 **1,085 训练 + 117 验证**。⚠️ 1,085 + 117 = 1,202，**117 是 1,202 的子集，不是附加量**；三数相加会三重计数（红线）。
  - 唯一配体：**93**（由"相同 ECFP 位向量"识别）。
  - 金属：**14** 个镧系（由金属描述符块识别）。
  - 来源：**45** 个文献来源（由整数 citation index 识别）；每个配体中位数 **14 次测量、9 个不同镧系**。
  - 前瞻验证：**4** 个独立合成配体。
  - 实验批次：论文未以"批"为单位组织；批次信息隐含在 source（文献）与 experimental conditions 字段中。
- **标签定义 / 单位 / 实验条件 / 缺值率**（AUTHOR_REPORTED）：
  - 标签 = 溶剂萃取**分配系数 log *D***（对数标度）；非浓度、非 logβ。
  - 特征：ligand 的 Morgan/ECFP 位向量 + RDKit 物化描述符；实验条件（配体浓度、酸浓度、稀释剂种类/比例、温度）；镧系身份描述符；合计 **2,291 特征/行**。
  - **缺值率：论文未报告**（NaN 比例、censored 值比例均未见）→ 记为**未报告（不得假定为 0）**。
  - 混合体系/浓度缺项处理：论文未报告 → 未报告。
- **原始 DOI 追溯率 / 重复分组策略**：
  - 上游：全部 1,202 条编译自 **ref 2 = Liu, T.; Johnson, K. R.; Jansone-Popova, S.; Jiang, D.-E. "Advancing Rare-Earth Separation by Machine Learning", *JACS Au* 2022, 2, 1428–1434, DOI `10.1021/jacsau.2c00122`, PMID 35783179, PMC9241157** —— 即 **R06 / D16**。
  - 因此 D02 的 `original_measurement_id` 追溯目标 = **R06/D16 的原始表**（D16 的具体表与许可仍需在下载轮核验，见 registry D16 行）。
  - **D02 本身未提供逐行来源 DOI**；45 个来源只有整数索引，需回到 R06 或各原始文献才能完成 DOI 级追溯。当前 **DOI 追溯率 = 无法计算（入口未定位）**。
  - D02 内部恢复出的分组结构：identical ECFP 位向量 → 93 配体；金属描述符块 → 14 镧系；citation index → 45 来源；结构家族 = 凝聚聚类，相似度 ≥0.35 处得 **20 个家族**（用作 scaffold-split 代理）。
- **STRICT_MIXTURE / STRICT_SINGLE_PROXY / APPROX 计数**：**全部待下载后统计，当前为 0/未计算**。理由：数据矩阵入口 404，无法枚举混合体系行、单代理条件行与近似匹配行。**不得以论文的 1,202 反推分层计数。**
- **删失 / 排除 / 转换 / 不确定性**：
  - 删失（censoring）：论文未提及 logD 截尾/检出限 → **未报告**。
  - 排除：未报告被剔除的行数或理由。
  - 转换：log *D* 已为对数标度；未见其他变换说明。
  - 不确定性：**建模层面的不确定性是有报告的**（RF 树间标准差；另测 quantile regression forest、PCA-Gaussian process、gradient boosting；split-conformal 用 nonconformity `|y − ŷ|/σ̂` 于 held-out 校准集；分组条件用 Mondrian conformal）—— 但这是**预测不确定性/校准**，**不是测量不确定性或实验重复性**；二者不可混用。
- **允许用途与不能支持的结论**：
  - 允许：作为**方法学与结论方向的参考**（尤其是"随机拆分高估泛化"的证据，与本项目 STRICT_* 拆分纪律直接相关）；引用其 1,202/93/14/45 等**报道规模**时必须标 AUTHOR_REPORTED。
  - 不能支持：(1) **不得与 R06 的数字相加**（D02 全部衍生自 R06；唯一净新增是 4 个前瞻配体，且论文未给出行级表）；(2) 不得把报告的 R²/RMSE 当成本项目模型的预期；(3) 不得把论文结论当成本项目数据的实测结论；(4) 在数据/代码入口仍 404 期间，不得声称"已获取 D02 数据"。

### 3.4 关键提取事实（来自 PMC13491890 全文 XML，HTTP 200，2026-11-28）
1. **基准规模（AUTHOR_REPORTED）**：1,202 实验 log *D*；93 配体；14 镧系；45 文献来源；前瞻验证 4 个独立合成配体。
2. **随机拆分 vs 泄漏受控拆分（核心发现）**：RF 在**论文原报告的 row-level 验证集**上 R²=0.942、RMSE=0.328，优于原报告的深度网络（R²=0.85、RMSE=0.53）。改用泄漏受控拆分后崩溃：**ligand-disjoint R²=0.20；source-disjoint R²=−0.03；family-disjoint R²=−0.24**（即降至"预测均值"或更差）。随机行级 R² 报为 0.88。
3. **前瞻验证**：用全部 1,202 条训练、施于 4 个新合成配体，R²=0.70 —— 介于两个极端之间；原因是这些新配体与训练化学型相近。
4. **统计口径**：结果为多 seed 统计（文中分别述及 "1 s.d. over six seeds" 与 "Mean over eight seeds"），非单次运行。
5. **"top" 的定义改变排序**：按 condition-specific row / ligand–metal pair / unique ligand 三种单位定义 "top"，策略排序**反转**；exploitation 在 row 层级占优。作者据此强调：不声明单位的单一 "top-10 recall" 会颠倒实践结论。
6. **校准**：单一全局 split-conformal 因子可恢复平均覆盖率，但留下子组不平衡；分组条件（Mondrian）conformal 可减小；**只有非单调校准会改变采集（acquisition）行为**。
7. **强度 ≠ 选择性**：萃取强度（max log *D*）与选择性（跨镧系的 log 分离因子 max–min）仅中度相关；作者给出 Pareto 最优配体。故分离任务应优化选择性而非 log *D* 本身。
8. **AL 协议口径**：pool-based 选择，作用于**已测量的候选**，不是开放式生成式设计；从随机 seed 集迭代成批采集并重训。
9. **局限性（作者自述）**：仅两个独立数据集、特征集不同；**不随基准分发 SMILES**（结构拆分用 ECFP-Tanimoto 家族作 scaffold 代理，而非 Bemis–Murcko）；前瞻验证仅 4 个配体；未做完整多目标（选择性感知）采集循环；结论限于 log *D* 回归，分类任务可能不同。
10. **利益冲突**：作者声明无竞争性经济利益。

### 3.5 SI（补充材料）状态：**BLOCKED**
- 论文声明 SI 免费（"available free of charge at pubs.acs.org"），SI 内容清单可见：两个基准的数据集与特征细节；RF / split-conformal / AL 协议设置；完整 AL 结果表（f-element 与 Lipophilicity 基准）；不确定性校准覆盖表；基线与前瞻验证指标；修订实验（泄漏受控拆分、定义消解发现指标、子组消解校准、模型/不确定性估计器比较）表；code-to-result 复现映射。
- 但**取内容失败**：`pubs.acs.org` SI 相关 URL 均返回 Cloudflare **403**。SI DOI `10.1021/acsomega.6c07482.s001`。
- 镜像 `i.iikx.com` 返回 200 但为注册墙。
- **判定**：Si 清单为 AUTHOR_REPORTED（来自 PMC 全文的 SI 段文字）；**SI 内容本身未读取 → 标 BLOCKED**。未绕过任何墙。

---

## 四、D01（MARIS v1）与 D16（2022 原始 ML 研究）的上游关系行

### D01 MARIS v1
- URL：<https://data.mendeley.com/datasets/v2ntys72b6/1>；DOI `10.17632/v2ntys72b6.1`
- 定位状态：**已定位（下载入口）**；许可 **CC BY 4.0**；具体文件格式未查（registry 自记）。
- 本审计未做下载/内容核验（零下载轮），故行数/唯一结构/金属/来源/批次**沿用 registry 的 AUTHOR_REPORTED 记载，未升级为实测**。
- 上游关系：与 R06/D16、D02 的重叠见 `datasets/audit/dedup_matrix.md`。

### D16 = 2022 原始 ML 研究（R06）
- 题名/出处：Liu, T.; Johnson, K. R.; Jansone-Popova, S.; Jiang, D.-E., *Advancing Rare-Earth Separation by Machine Learning*, *JACS Au* **2022**, 2, 1428–1434；DOI `10.1021/jacsau.2c00122`；PMID 35783179；PMCID **PMC9241157**。
- 访问：PMC `https://pmc.ncbi.nlm.nih.gov/articles/PMC9241157/`（registry 已登记）。
- **关键上游结论**：D02 论文 data-availability 明示 "The underlying measurements are from ref 2"，而 ref 2 即本条目。故 **D16/R06 是 D02 的 100% 上游数据来源**（D02 唯一净新增 = 4 个前瞻合成配体）。因此 **R07 的 1,202 与 R06 的数字禁止相加**（CHANGELOG v0.1 红线，重申）。

---

## 五、审核状态与下一步
- 审核状态：**定位轮完成；两条目标均已定位到文献/仓库层；零数据文件下载。**
- 下一步（需 Lead 确认或后续轮次）：
  1. 目标 (a)：如决定采用其方法，需固定 commit、取完整 tree、算 SHA-256、MIT 许可留档；基准数据须回溯原始出版方许可，不可直接入表。
  2. 目标 (b)：**重新定位代码/数据入口**（作者仓库 404 + Zenodo 未检出）：可尝试联系通讯作者、复查私有/未索引 Zenodo 存档、或在后续轮次对 PMC 全文的 45 个来源索引回溯到 R06 原始表。
  3. 若 SI 需读取：改用非 Cloudflare 路径（如机构镜像）——**须先获用户许可，不主动绕墙**。
  4. 下载轮开始后才可填写 SHA256、行数、唯一结构、分层 STRICT_* 计数与 DOI 追溯率；在此之前这些字段一律为 "未计算"。
  5. 将本文件结论同步回 `datasets/DATASETS.md`（D02 许可已结、D19 新增行）并更新 `MANIFEST.sha256`。

## 六、引用来源
- 目标 (a) README：<https://github.com/krishnatheaverage/qsar-landscape-roughness>（经 GitHub API contents 端点，HTTP 200，2026-11-28）
- 目标 (b) 全文：<https://pmc.ncbi.nlm.nih.gov/articles/PMC13491890/> 与 <https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=13491890&rettype=xml>（HTTP 200，2026-11-28）
- OpenAlex 记录：<https://openalex.org/works/W7172424932>
- DOI：<https://doi.org/10.1021/acsomega.6c07482>；SI DOI：<https://doi.org/10.1021/acsomega.6c07482.s001>
- 上游 R06/D16：<https://doi.org/10.1021/jacsau.2c00122>（PMC9241157）
- 声称但 404 的代码入口：<https://github.com/krishnatheaverage/logd-active-learning-benchmark>（HTTP 404，2026-11-28 复核）