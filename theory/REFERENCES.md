# 新增理论参考与核验入口

检索日期：2026-11-27。下列为本轮在线定位的出版方、标准机构、软件官方文档和原始文献入口。理论章节中的推导是独立教学整理，不是这些来源的逐字翻译；具体实验数字仍需要原文复核。原 v0.1 的 R01–R18 保留，见 [核心文献](../references/REFERENCES.md)。

| ID | 来源及链接 | 用途 |
|---|---|---|
| TREF01 | IUPAC Gold Book：[distribution ratio](https://goldbook.iupac.org/terms/view/D01817)、[partition ratio](https://goldbook.iupac.org/terms/view/P04440)、[separation factor](https://goldbook.iupac.org/terms/view/S05615)、[fraction extracted](https://goldbook.iupac.org/terms/view/F02503)、[extraction factor](https://goldbook.iupac.org/terms/view/E02305)；另见 [液液萃取术语](https://goldbook.iupac.org/terms/view/L03587) | 分配比、萃取因子、同条件分离因子、多次萃取；不混淆单物种常数。 |
| TREF02 | BCcampus Hydrometallurgy, [The Chemistry of Solvent Extraction](https://pressbooks.bccampus.ca/hydrometallurgy/chapter/the-chemistry-of-solvent-extraction/) | 萃取机理、工艺与反萃。 |
| TREF03 | Parkhurst & Appelo, USGS PHREEQC v3 (2013), [DOI 10.3133/tm6A43](https://doi.org/10.3133/tm6A43)；[软件](https://www.usgs.gov/software/phreeqc-version-3) | 质量作用、平衡、物种计算；库覆盖须另外核实。 |
| TREF04 | USGS PHREEQC [SOLUTION_SPECIES](https://water.usgs.gov/water-resources/software/PHREEQC/documentation/phreeqc3-html/phreeqc3-50.htm) | 活度模型和物种常数的输入定义。 |
| TREF05 | Structures of complexes formed by organophosphorus acid extractants and divalent metal ions (2026), [DOI 10.1039/D6RE00061D](https://doi.org/10.1039/D6RE00061D) | 具体二价金属/D2EHPA 与 Ionquest 290 结构研究；配合物随金属、萃取剂和负载而变化；检验简单计量假设。 |
| TREF06 | OpenStax Chemistry 2e [晶体场与磁性](https://openstax.org/books/chemistry-2e/pages/19-3-spectroscopic-and-magnetic-properties-of-coordination-compounds)、[动力学](https://openstax.org/books/chemistry-2e/pages/12-introduction)；Theory of Ionic Hydration: Insights from Molecular Dynamics Simulations and Experiment, [DOI 10.1021/jp9921912](https://doi.org/10.1021/jp9921912) | 配位及速率入门，Born 模型边界。 |
| TREF07 | ORCA 6.1.1 [Thermochemistry](https://orca-manual.mpi-muelheim.mpg.de/contents/structurereactivity/thermochemistry.html) | RRHO、quasi-RRHO 与软件热化学定义。 |
| TREF08 | GROMACS [Free energy calculations](https://manual.gromacs.org/documentation/current/reference-manual/algorithms/free-energy-calculations.html) | FEP/TI/BAR，系综及自由能定义。 |
| TREF09 | GROMACS 2026.4 [Radial distribution functions](https://manual.gromacs.org/documentation/2026.4/reference-manual/analysis/radial-distribution-function.html) | RDF 的统计与归一化。 |
| TREF10 | Kitchin group, [Chemical Unit Operations — Differentiable Flowsheets](https://kitchingroup.cheme.cmu.edu/differentiable-flowsheets/docs/unit-operations-chemical.html) | 线性平衡的 Kremser 理想级方程。 |
| TREF11 | NIST [Combining uncertainty components](https://physics.nist.gov/cuu/Uncertainty/combination.html)；scikit-learn [交叉验证](https://scikit-learn.org/stable/modules/cross_validation.html)、[Gaussian Processes](https://scikit-learn.org/stable/modules/gaussian_process.html) | 协方差误差传播、分组验证与 GP 实现。 |
| TREF12 | Angelopoulos & Bates, Conformal Prediction: A Gentle Introduction (2023), [DOI 10.1561/2200000101](https://doi.org/10.1561/2200000101) | 预测区间、交换性与覆盖率边界。 |
| TREF13 | Snoek, Larochelle & Adams, Practical Bayesian Optimization of Machine Learning Algorithms (2012), [arXiv:1206.2944](https://arxiv.org/abs/1206.2944) | GP 贝叶斯优化、采集策略与成本。 |

## 继续核验的教材级知识

Born–Oppenheimer 与 Kohn–Sham 推导、Eyring 过渡态理论、扩散双膜模型、正则溶液、溶解度–pH 关系、极化率单位及多保真模型：当前为标准理论教学整理。Agent 应为要实际采用的公式补充教材章节或原始来源定位，不能把上表一篇文献当作整个专题的逐项证明。

[返回理论目录](README.md)
