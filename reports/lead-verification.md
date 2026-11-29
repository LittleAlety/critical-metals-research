# Lead 独立核查：核心引用元数据 + 公式量纲/量级

日期：2026-11-28｜执行：Lead（root session）｜性质：**元数据级 + 数学校验**，不含任何全文读取

## 0 本文能支持什么 / 不能支持什么

- **能支持**：卷期页、在线/印刷日期、许可、题名是否逐字一致（Crossref REST API，逐条实测）；公式的**量纲与量级自洽**。
- **不能支持**：任何页级/表级结论、任何实验数值、任何"已读全文"声明。元数据正确 ≠ 结论正确。
- 本文是 `literature/citation_matrix.md`（单一代理由 literature 编制）的**第二方独立元数据交叉核对**，仅覆盖可机器核对的字段，不替代其对正文的定位判断。

## 1 Crossref 实测（`api.crossref.org/works/<DOI>`，2026-11-28）

| ID | DOI | 题名逐字 | 期刊 | 卷/期/页 | 日期 | 许可 | 判定 |
|---|---|---|---|---|---|---|---|
| R06 | 10.1021/jacsau.2c00122 | Advancing Rare-Earth Separation by Machine Learning | JACS Au | 2 / 6 / 1428–1434 | online 2022-06-15；print 2022-06-27 | **CC BY 4.0** | 与 `references/REFERENCES.md:12` 完全一致 |
| R07 | 10.1021/acsomega.6c07482 | Objective-Dependent Active Learning and Calibrated Uncertainty for Sample-Efficient Discovery of Rare-Earth Extractants: A Benchmark on 1,202 Experimental Distribution Coefficients with Prospective Validation | ACS Omega | 11 / 32 / 48692–48699 | online 2026-08-03；print 2026-08-18 | **CC BY-NC-ND 4.0** | 与 REFERENCES.md:13 一致；**1,202 出现在标题本身**，AUTHOR_REPORTED 得到独立佐证 |
| R10 | 10.1039/d6cp00202a | First water-to-ligand substitution dictates Co²⁺/Ni²⁺ extraction selectivity | Phys. Chem. Chem. Phys. | 28 / 25 / 15215–15221 | issued 2026（print 字段空） | **CC BY 3.0** | 与 REFERENCES.md:16 一致；C006 的 REFUTED 判定不受影响（配体名属正文内容，非元数据） |
| R12 | 10.1107/S0567739476001551 | Revised effective ionic radii and systematic studies of interatomic distances in halides and chalcogenides | Acta Cryst. Section A | **32 / 5 / 751–767** | print 1976-09-01 | IUCr copyright policy | 与 REFERENCES.md:18 一致；**supplement issue 5 得到确认**（此前只写 A32） |
| R09 | 10.1016/j.jre.2025.09.016 | Predicting rare earth extraction efficiency with organophosphorus ligands: A data-driven machine learning approach | Journal of Rare Earths | **44 / 7 / 2204–2214** | issued+print 2026-07 | Elsevier TDM/user license（**非 OA**） | 卷期页已确认；与 REFERENCES.md 原"正式卷期须确认"相比为**新增事实** |

**方法论说明**：Crossref 的 `license` 字段是出版方登记的机器可读许可，属**独立来源**（与 OpenAlex/DOAJ 不同管道）。R07 的 CC BY-NC-ND 4.0 因此有两条互不依赖的来源支持（OpenAlex + Crossref），可把 `datasets/audit/D01_D02_D16_locate.md` §3.1 的许可结论从单源提升为双源。
**反向注意**：R12 的许可字段是 IUCr 版权政策页而非 CC 许可——**Shannon 1976 不是开放许可**，其表格数值属合理引用范围，不得整表重分发。

## 2 公式量纲与量级自检（Python，可在本机复算）

```
R = 8.31446261815324e-3 kJ/(mol·K), T = 298.15 K
RT·ln10 = 5.708010 kJ/mol     ← 与 chemistry/notes/formula_readiness.md 引用的 5.708010 逐位一致
ln10 = 2.302585
```

Davies 方程 `log10 γ = −A z² (√I/(1+√I) − 0.3 I)`，取 A = 0.509：

| z | I=0.01 | I=0.1 | I=1.0 |
|---|---|---|---|
| 1 | γ=0.902 | γ=0.782 | γ=0.791 |
| 2 | γ=0.662 | γ=0.373 | γ=0.392 |
| 3 | γ=0.396 | **γ=0.109** | γ=0.121 |

**三条可用的结构判断**（不是新证据，是既有公式的边界确认）：

1. **三价稀土在 I=0.1 时 γ≈0.11**——即活度系数带来约 0.96 个 log 单位的偏移。这意味着任何把 logD 当"浓度比"直接比较的跨离子强度做法都会产生量级错误。这正是 `datasets/audit/dedup_matrix.md` 要求「同一离子强度」作为严格配对条件的定量理由，此前只是定性纪律。
2. **Davies 在 I→1 处不单调**（z=1 从 I=0.1 的 0.782 回升到 0.791；z=2 从 0.373 回到 0.392）——这是 Davies 项 `−0.3I` 在高离子强度下的已知失效形态。**因此 Li/Mg 盐湖体系（I 常 >1）不能用 Davies**，`chemistry/notes/speciation_map.md` 标注的「需 SIT/Pitzer」得到算式层面的确认，而非仅引用教科书。
3. **单价 vs 三价在 Davies 下的偏移差约 0.85–0.96 log 单位**（z=3 的 −0.96 对 z=1 的 −0.11）——跨价态比较（Li⁺/Mg²⁺、Ga³⁺/In³⁺ 属同价，但 Li/Mg 是 1 vs 2）必须先统一到同一活度基准，否则"选择性"可能是活度系数的假象。

## 3 与成员产出的交叉结论

| 项 | 成员结论 | Lead 独立核对 | 状态 |
|---|---|---|---|
| R07 许可 CC BY-NC-ND 4.0 | data（OpenAlex/DOAJ/PMC）+ literature（Crossref） | Crossref `license` 直接确认 | **双源确认** |
| R06 许可 CC BY 4.0 | REFERENCES.md:12 | Crossref 确认 | **确认** |
| R12 卷期页 A32, 751–767 | REFERENCES.md:18 | Crossref 确认 32(5) | **确认，并补 issue 号** |
| `ref 2 = R06` 上游关系 | literature 判 AUTHOR_REPORTED + 记录级未核 | Crossref 无法判定（属正文内容） | **维持 AUTHOR_REPORTED，不入证据层** |
| R10 配体 = Cyanex 272 + D2EHPA | literature 摘要级 | Crossref 题名不含配体名 | **只能靠摘要，维持 ABSTRACT_ONLY 更稳妥** |
| RT ln10 = 5.708010 | chemistry 引用 | 逐位复算一致 | **确认** |
| Davies A≈0.509 | chemistry 引用 | 量级与失效形态复算 | **确认，并给出失效阈值** |

## 4 未决

- 本文全部为元数据；R06/R07/R10/R09 的**正文与 SI 仍未读取**（403/406 或订阅墙），页级结论一律不成立。
- R12 表 1 的实际数值未取（由 t5 / CHEM-03 负责）。
- R09 卷期页已确认，但**许可非 OA**：其 >3,500 条原始测量表大概率不可合法下载，D04/R09 很可能永久停在 AUTHOR_REPORTED——这直接影响 G1「严格配对覆盖率」能否覆盖该源，需在 gate1 明确写为数据可得性限制。
