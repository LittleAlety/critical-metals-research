# PE-G01 外部数据源检索结果

**检索入口**：Crossref（带 mailto）+ Europe PMC
**脚本**：`scripts/pe_g01_lit_search.py`（可重跑）

## 执行的查询

| 标签 | 查询串 | HTTP | 命中 |
|---|---|---|---|
| third_phase_dga | `diglycolamide aggregation third phase formation lanthanide americium` | 200 | 40 |
| ether_dga | `diglycolamide ether bonds aggregation third phase extraction` | 200 | 31 |
| dmdodga_vs_todga | `DMDODGA TODGA extraction chromatographic acid dependence` | 200 | 40 |
| tmdga_crystal | `tetramethyl diglycolamide nitrate complexes lanthanides crystal structure` | 200 | 37 |
| dga_kinetics | `kinetic interpretation extractant acid neodymium extraction diglycolamide` | 200 | 36 |
| asym_dga_selectivity | `asymmetric diglycolamide selectivity lanthanide separation factor` | 200 | 27 |
| dga_solubility | `diglycolamide solubility water third phase critical concentration` | 200 | 39 |
| gdox_outer_sphere | `outer sphere complexation diglycolamide lanthanide nitrate anion` | 200 | 30 |
| europium_gadolinium_inversion | `europium gadolinium separation factor inversion solvent extraction` | 200 | 40 |
| dga_water_extraction | `diglycolamide water extraction back extraction strip nitric acid` | 200 | 36 |

## 结果

- 去重 **356** 条
- **有 PMC 全文可取：0 条**
- 其中 Ln 指示符 ≥8（疑似全镧系）：**0 条**


## 局限

- 「含镧系全系列」为**启发式**（标题/摘要 Ln 符号数），需人工确认
- 「表格形式 vs 图」需看正文，全部标 UNKNOWN
- 零命中不证明不存在
