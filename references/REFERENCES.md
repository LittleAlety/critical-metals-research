# 核心文献矩阵

检索截点：2026-11-27。以下为本轮已定位到出版方、DOI 或 PMC 的文献入口；不等于全文逐项复现。R09 的数据规模需回原文进一步审计。

| ID | 文献 | 入口 | 阅读目的 |
|---|---|---|---|
| R01 | IUPAC. Nomenclature for liquid-liquid distribution (solvent extraction), 1993 | [原文/记录](https://doi.org/10.1351/pac199365112373) | 术语与符号；D、分离因子、相体积比。 |
| R02 | Wilson et al. Solvent extraction: the coordination chemistry behind extractive metallurgy. Chem. Soc. Rev., 2014 | [原文/记录](https://doi.org/10.1039/C3CS60275C) | 商业萃取剂的阳离子、阴离子和盐转移机制；内外配位层。 |
| R03 | Xie et al. A critical review on solvent extraction of rare earths from aqueous solutions. Minerals Engineering, 2014 | [原文/记录](https://doi.org/10.1016/j.mineng.2013.10.021) | 稀土分离工业背景及酸性有机磷体系。 |
| R04 | Extraction Behaviors of Heavy Rare Earths with Organophosphoric Extractants: The Contribution of Extractant Dimer Dissociation, Acid Ionization, and Complexation. A Quantum Chemistry Study. J. Phys. Chem. A, 2017 | [原文/记录](https://doi.org/10.1021/acs.jpca.7b01444) | 计算研究：二聚解离、酸电离与配位均可能重要。 |
| R05 | On the Importance of Configuration Search to the Predictivity of Lanthanide Selectivity. JACS Au 5, 631–641 (2025; online 2024) | [原文/记录](https://doi.org/10.1021/jacsau.4c00770) | 三类萃取剂的构型采样；检验配位结构与选择性趋势。 |
| R06 | Liu et al. Advancing Rare-Earth Separation by Machine Learning. JACS Au 2022, 2(6):1428–1434（2022-06-27） | [原文/记录](https://pmc.ncbi.nlm.nih.gov/articles/PMC9241157/) | Tongyu Liu, Katherine R. Johnson, Santa Jansone-Popova, De-en Jiang；DOI 10.1021/jacsau.2c00122（CC BY 4.0），PMCID PMC9241157，PMID 35783179。稀土 logD 原始测量与 ML 建模、含新配体实验；R07 声称的 benchmark 上游数据来源（R07 Methods 2.1 引 ref 2、Data Availability 声明）。**注意：该上游关系为 AUTHOR_REPORTED，2026-11-28 因出版方 403 / Europe PMC 406 未能重取 R07 全文，记录级归属未核**；且 R07 摘要仅称「45 个文献来源」，未称全部来自 R06，两陈述须并列保留。原始数据及 SI 需逐条核 |
| R07 | Krishna Harish. Objective-Dependent Active Learning and Calibrated Uncertainty for Sample-Efficient Discovery of Rare-Earth Extractants. ACS Omega 2026, 11(32):48692–48699 | [原文/记录](https://doi.org/10.1021/acsomega.6c07482) | DOI 10.1021/acsomega.6c07482，CC BY-NC-ND 4.0，PMC13491890。1202 条实验 logD（93 配体、14 镧系、45 文献来源），行级 RF R²=0.94/RMSE=0.33，泄露控制分组 CV R²=0.20~−0.03，1,085 训练 + 117 验证；前瞻验证 4 个合成配体。**原始测量据作者声明来自 R06（ref 2），二者不可相加**（该上游关系为 AUTHOR_REPORTED，记录级未核）；文中声称的代码仓库 404、Zenodo 存档未检出，入口未确认（2026-11-28 核） |
| R08 | Machine-learning-assisted performance prediction and elucidation of governing factors in rare-earth solvent extraction systems (2026) | [原文/记录](https://www.sciencedirect.com/science/article/pii/S1383586626013559) | 3343 数据点的 CatBoost；公开原始表及独立性待确认。 |
| R09 | Predicting rare earth extraction efficiency with organophosphorus ligands: A data-driven machine learning approach. Journal of Rare Earths 2026, **44(7):2204–2214** | [原文/记录](https://doi.org/10.1016/j.jre.2025.09.016) | 有机磷体系汇编超过3500条测量的报道；**卷期页已于 2026-11-28 经 Crossref 确认**。许可为 Elsevier TDM/user license（**非 OA**），故原始表大概率需订阅——下载轮若被墙即 BLOCKED，不绕。与 D04 为同一篇论文的两处口径，不可当两个源相加。 |
| R10 | Zhang et al. First water-to-ligand substitution dictates Co²⁺/Ni²⁺ extraction selectivity. Phys. Chem. Chem. Phys. 2026, 28(25):15215–15221（印刷 2026-07-01） | [原文/记录](https://doi.org/10.1039/d6cp00202a) | 两种有机磷萃取剂 Cyanex 272 与 D2EHPA 的逐步水置换自由能；CC BY 3.0；预印本 10.26434/chemrxiv-2025-kbhj8（2025-11-25，未经同行评审）；仅限该体系，不外推。原"BTP/BEP"为误述，已更正 |
| R11 | Coupling High-Throughput Density Functional Theory, Automated Experimentation, and Adaptive Experimental Design To Achieve Selective Rare-Earth Element Separations. JACS, 2026 | [原文/记录](https://doi.org/10.1021/jacs.6c04301) | 水相 holdback agent 与 D2EHPA 联合；Nd/Eu/Dy/Ho。 |
| R12 | Shannon. Revised effective ionic radii. Acta Cryst. A32, 751–767 (1976) | [原文/记录](https://doi.org/10.1107/S0567739476001551) | 离子半径需注明价态、配位数、自旋及半径定义。 |
| R13 | Bannwarth, Ehlert, Grimme. GFN2-xTB. JCTC 15, 1652–1671 (2019) | [原文/记录](https://doi.org/10.1021/acs.jctc.8b01176) | 半经验紧束缚方法；用于候选构型预筛，不保证金属选择性精度。 |
| R14 | tmQM Dataset—Quantum Geometries and Properties of 86k Transition Metal Complexes (2020) | [原文/记录](https://doi.org/10.1021/acs.jcim.0c01041) | 结构与计算性质辅助集，不是液液萃取实验集。 |
| R15 | AqSolDB, a curated reference set of aqueous solubility and 2D descriptors (2019) | [原文/记录](https://doi.org/10.1038/s41597-019-0151-1) | 9982 个有机化合物的水溶解度资料；不是金属萃取 logD。 |
| R16 | Wilson & Tasker. Exploiting outer-sphere interactions to enhance metal recovery by solvent extraction (2013) | [原文/记录](https://doi.org/10.1039/C2CC37874D) | 外配位层氢键与有机相稳定性；单个金属键不是全貌。 |
| R17 | Third-Phase Formation in Diglycolamides Systems: Extraction and Coordination Chemistry, Colloid Chemistry, and Critical Theory (2026) | [原文/记录](https://doi.org/10.1080/07366299.2026.2720200) | 第三相与聚集、胶体和相行为；综述入口。 |
| R18 | tmQM-RDF Data Set: A Knowledge Graph Representing Transition Metal Complexes (2026) | [原文/记录](https://doi.org/10.1021/acs.jcim.6c01281) | 配合物知识图谱表示；标签不等于萃取性能。 |

## 精读要求
对每篇记录作者、正式卷期、在线日期、研究对象、方法、条件、样本独立单位、主要结果定位（页/表/图）、反例、局限、数据访问与许可。只读摘要时标记 ABSTRACT_ONLY；不要把摘要可见结论扩展为普适规律。下载 SI 时遵守许可。

## 学习顺序
R01–03 → R04、R05、R12、R16 → R06、R07、R08、R09 → R10、R11、R17 → R13–15、R18。

## 补充检索队列（非已验证引文）
- 邻近镧系尺寸识别、配体预组织、不同酸介质的物种平衡。
- Li/Mg 萃取与盐湖分离、Co/Ni 湿法回收、Ga/In 氯化物体系、Pd/Pt 络阴离子分离。
- DGA 第三相、萃取剂溶损及降解、反萃和循环使用。
- 金属配合物生成工具 Architector；先确认软件版本、论文和参数支持再引用。
