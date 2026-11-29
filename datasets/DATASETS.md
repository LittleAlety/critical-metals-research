# 可用数据资源登记（v0.1）

检索截点：2026-11-27。以下为实际定位到的资源入口，未在本包下载或重分发原始数据，也未实测覆盖。A=明确数据入口；B=论文报告数据，需找原始表；C=辅助数据或工具。许可列的“待核”意味着不得先行公开重分发。

| ID / 等级 | 资源及入口 | 数据/性质 | 访问与许可 | 用途及风险 |
|---|---|---|---|---|
| D01 A（**已下载并实测**） | [MARIS v1](https://data.mendeley.com/datasets/v2ntys72b6/1), DOI 10.17632/v2ntys72b6.1 | **实测 764 数据行、10 列、35 group / 191 subgroup、25 个归一体系（26 原始字符串）、17 个 REE（含 Pm 8 行、Sc 8 行）、640 source_ref、441 条件键**；元素、pH、lg_D、浓度、group。**无温度列、无相比列、无离子强度列** | **CC BY 4.0（API `data_licence` 实测）**；v1，publish 2026-09-14T09:32:34Z；单文件 `ree_lgD_pH_data_clean.csv` 53,507 B，**SHA-256 `7123e16d716d745ddb1a89776ae9a8629747259a004111ec3bd1614b97745279`**；本地 `datasets/raw/D01/` | 首轮直接标签。**实测校正 registry 原「20 体系」→ 25 体系**。严格同条件只能定义到 `extractant × concentration × pH`；325/441 条件键仅含单一 REE（覆盖率根因）；7 行为 DERIVED 拟合点须与实测分开；**无删失标记，低于检出被当点值记录**（主要质量风险）。**完全不含 Co/Ni/Li/Mg/Cu/Ga/In/Pd/Pt**。详见 [`datasets/audit/D01_audit.md`](audit/D01_audit.md) 与脚本 [`audit/d01_stats.py`](audit/d01_stats.py) |
| D02 A/B（文献本体已读、数据与代码入口未定位） | [2026 AL benchmark 论文](https://doi.org/10.1021/acsomega.6c07482)；论文给的 GitHub `krishnatheaverage/logd-active-learning-benchmark` 实为 404（2026-11-28 复核仍 404），印刷体拼写 `krishnaheverage` 亦 404；Zenodo 三关键词均未检出。可读 OA 副本：PMC13491890 | 1202 个实验 logD，93 配体、14 镧系、45 文献来源；1,085 训练 + 117 验证（**是 1,202 的子集，勿相加**）；2291 特征/行、不含 SMILES；20 结构家族（ECFP-Tanimoto 相似度≥0.35）作 scaffold 代理。行级 RF R²=0.942/RMSE=0.328；ligand-disjoint R²=0.20、source-disjoint −0.03、family-disjoint −0.24；前瞻 4 个新配体 R²=0.70（均 AUTHOR_REPORTED） | 文章 CC BY-NC-ND 4.0、gold OA、DOAJ 收录（2026-11-28 核结）；**文章 OA ≠ 数据/代码 OA**；数据与代码入口未定位，不得假定可重分发；SI 被 Cloudflare 403，标 BLOCKED 未绕过 | 复现严谨拆分的核心反例；**上游已记录级确认 = R06（C013）**；**论文摘要的「45 个文献来源」即 R06 SI 的 references 45 行（C014），两陈述不矛盾**；**仍禁止与 R06 相加**（同一批数据的加工层）。论文声明的代码/Zenodo 入口与公开现状不一致，需复查或联系作者。定位详情见 `datasets/audit/D01_D02_D16_locate.md` |
| D03 B | [3343 点 CatBoost 研究](https://www.sciencedirect.com/science/article/pii/S1383586626013559) | 稀土分配比与条件 | 原始数据公开性、SI 与许可待核 | 对照与来源检索；不能把论文报告规模当已下载 |
| D04 B | [有机磷配体数据库论文](https://doi.org/10.1016/j.jre.2025.09.016) | 报道 >3500 次 D 测量、43 配体、16 稀土 | 原始表和许可待核，数量需回原文 | 家族专门任务；与 D01–03 去重 |
| D05 C | [NIST SRD46 v8](https://www.nist.gov/srd/nist46) | 水相配位、质子化、形成常数及部分热力学信息 | 历史版下载，Windows；核条款及原格式 | 物种平衡辅助，不是萃取标签 |
| D06 C | [USGS PHREEQC v3](https://www.usgs.gov/software/phreeqc-version-3) | 水相物种、矿物及平衡计算库 | 官方软件及数据库，核各库来源 | 建模工具；稀土/有机配体覆盖需核，不能默认缺项常数 |
| D07 C | [PubChem PUG REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest) | CID、InChIKey、结构、分子量、XLogP等 | API，遵守速率限制与各记录来源条款 | 结构登记和计算描述符，实验属性另查来源 |
| D08 C | [EPA CompTox](https://www.epa.gov/comptox-tools/comptox-chemicals-dashboard) | 物化性质、环境归趋、毒性资料及预测 | 网页与下载，逐文件许可；区分实验/模型 | pKa、logP、水溶解度等辅助筛查；不把预测当事实 |
| D09 C | [AqSolDB 数据](https://doi.org/10.7910/DVN/OVHAW8), [论文](https://doi.org/10.1038/s41597-019-0151-1) | 9982 唯一有机化合物水溶解度及描述符，表格 | Dataverse 下载；逐文件核许可 | 水溶性背景；条件和原始集重复需查，不代表萃取剂溶损 |
| D10 C | [NIST WebBook](https://webbook.nist.gov/chemistry/) | 热化学、谱学、部分流体物性 | 网页；核具体数据条款 | 稀释剂及部分配体性质；不是完整 pKa 库 |
| D11 C | [ThermoML Archive](https://trc.nist.gov/ThermoML/) | 纯物质和混合物实验热物理/热化学 XML | 官方 XML，核记录出处、使用条件 | 密度、黏度等检索；具体萃取体系覆盖不保证 |
| D12 C | [Shannon 半径](https://doi.org/10.1107/S0567739476001551) | 按价态、配位数、自旋的晶体有效半径 | 论文表；核再分发权利 | 同一配位数下金属特征；不是水合半径 |
| D13 C | [tmQM](https://github.com/bbskjelstad/tmqm), [论文](https://doi.org/10.1021/acs.jcim.0c01041) | 86665 单核过渡金属配合物的计算结构/性质（原始版） | 仓库；核数据版本及许可 | 结构生成/特征参考，不覆盖稀土选择性标签 |
| D14 C | [USGS MCS 2026](https://pubs.usgs.gov/publication/mcs2026), [数据发布](https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release) | 产量、储量、供需统计 | 官方报告及数据；版本、口径核验 | 选题背景；不是分子性质或实际萃取成本 |
| D15 C | [IUPAC SC-Database](https://media.iupac.org/publications/scdb/index.html) | 金属配合物稳定常数数据库说明 | 历史入口；当前访问/许可待查 | NIST 的补充检索，不假设独立 |
| D16 A（**已取得原始 SI 并实测**） | [2022 原始 ML 研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC9241157/)，DOI 10.1021/jacsau.2c00122，PMC9241157 | **实测：training set 1,085 行 + validation set 117 行 = 1,202 行**（与 D02 逐字吻合）；`references` sheet **恰 45 行**；**93 个配体**（2048 位 ECFP 指纹去重，与 D02 吻合）；14 镧系（La–Lu 除 Pm）。**条件列全齐**：温度 1,202/1,202（298 K 占 1,057）、两个体积比 1,202/1,202、酸浓度 1,202/1,202、配体浓度 1,202/1,202；**无 pH 列、无离子强度列、无删失标记** | **CC BY 4.0**（Crossref `license` 实测）；获取路径 = **Europe PMC 官方 API** `/europepmc/webservices/rest/PMC9241157/supplementaryFiles` → HTTP 200 ZIP **7,058,917 B**；落盘 `datasets/raw/D16/`：`au2c00122_si_002.xlsx` **9,901,597 B，SHA-256 `e0e5df5a89f724969147062baa5ad89627173fafe92a8326c1c61578c096cde1`**；`au2c00122_si_001.pdf` 710,950 B；`epmc_suppl.zip` 7,058,917 B | **本项目最可靠的稀土 logD 原始表**。严格七元键配对（配体ECFP×配体浓度×酸浓度×温度×两个体积比×来源）：**153 键 / 101 多金属键 / 95.3% 行可配对 / 52 个「14 镧系齐全」键**，等级 **STRICT_SINGLE_PROXY**（非 STRICT_MIXTURE）。**D02 的上游已记录级确认**（C013/C014）。**注意：D01 的「100% 方向一致」在严格键下缩到 1/3–1/30 且 Nd/Dy 方向反转（C017）**。**PMC `instance/bin/` 直链返回 POW 挑战页，不解、改走 EPMC API**（DEC-019）。详见 [`datasets/audit/D16_audit.md`](audit/D16_audit.md) 与脚本 [`audit/d16_stats.py`](audit/d16_stats.py) |
| D17 C | [tmQM-RDF 论文](https://doi.org/10.1021/acs.jcim.6c01281) | 约6万过渡金属配合物知识图谱（报道） | SI/数据入口与许可待核 | 图表示探索，非萃取实验 |
| D18 C | [logK25](https://github.com/YohannLeGuennec-UnivLorraine/logK25) | 水相 logK 汇编与来源记录 | 仓库入口，版本/许可/原始库待核 | 可检索平衡常数；部分条目不是直接热力学常数，先审计 |
| D19 C | [qsar-landscape-roughness](https://github.com/krishnatheaverage/qsar-landscape-roughness)（`main`，pushed 2026-08-18；README 12126 字节，git blob sha `0a439fe8…`，**非 SHA-256**） | SAL 粗糙度描述符 + activity-free 变体；基准为 MoleculeAce 30 目标 + 2 物化数据集。粗糙度条件化 conformal 在保持整体 90% 覆盖的同时改善 cliff 覆盖；variance+roughness 在 29/30 目标优于纯 variance；RF 树间方差在 cliff 上仅达随机水平；AD 应向后 oriented（cliff 密集非稀疏）（均 AUTHOR_REPORTED，README） | 仓库代码 MIT；**基准数据集按原始出版方许可，不在本仓库许可范围内**；作者自述 2026 manuscript，尚无同行评审版本 | 方法学参考（粗糙度描述符、向后 AD、条件化 conformal）；**不得把 MoleculeAce 结果当稀土 logD 预期；不得入 `measurements` 表，与 D01/D02/D16 无共享 `original_measurement_id`**。定位与字段见 `datasets/audit/D01_D02_D16_locate.md` |

## 获取顺序
1. D01、D02、D16：确认文件、哈希、许可证和真实上游测量；禁止把 1202 + 早期数据计成独立标签。定位轮结论见 `datasets/audit/D01_D02_D16_locate.md` 与 `datasets/audit/dedup_matrix.md`。
2. D03、D04：定位补充信息、数据可用性声明及原始 DOI。不能访问时标 BLOCKED，不绕付费墙。
3. D05、D06、D12：仅按选定金属/配体核覆盖。
4. D07–11：先试查代表性配体/稀释剂，统计可用性；别把 9982 等全库规模当项目覆盖量。
5. D13–18：仅在具体问题需要时接入。

## 数据源验收
每个资源须填写版本、发布日期、访问日期、链接、文件清单、许可证、SHA256、数据类型、原始来源、行数、唯一配体数、实验来源数、缺值率、可配对数、保留与排除理由。原始文件不可覆盖；不可自动上传未经许可数据。对来源缺失的记录仅用于探索，不用于正式外部验证。
