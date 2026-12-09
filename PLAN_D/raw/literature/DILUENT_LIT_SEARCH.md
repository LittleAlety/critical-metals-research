# 稀释剂效应文献的确定性检索（Crossref）

**目的**：判断是否存在含**镧系全系列**（≥10 个 Ln）+ **表格形式**的稀释剂效应数据，以补 PLAN D 遗留的「稀释剂对 Lu/La 选择性」缺口。

**入口**：Crossref REST API（`/works?query.bibliographic=`），带 mailto 走 polite pool，429/503 退避重试。

## 执行的查询（10 条，成功 10 条）

| 标签 | 查询串 | HTTP | 结果 | URL |
|---|---|---|---|---|
| kajan_diluent | `Kajan diluent extraction lanthanide` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=Kajan%20diluent%20extraction%20lanthanide&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |
| kajan_any | `Kajan lanthanide extraction` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=Kajan%20lanthanide%20extraction&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |
| ekberg_diluent | `Ekberg diluent solvent extraction lanthanide` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=Ekberg%20diluent%20solvent%20extraction%20lanthanide&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |
| florianova | `Florianova lanthanide extraction` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=Florianova%20lanthanide%20extraction&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |
| todga_diluent | `TODGA diluent effect` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=TODGA%20diluent%20effect&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |
| dga_diluent | `diglycolamide diluent dependence extraction` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=diglycolamide%20diluent%20dependence%20extraction&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |
| lanthanide_diluent | `lanthanide separation diluent effect alcohol alkane` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=lanthanide%20separation%20diluent%20effect%20alcohol%20alkane&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |
| extraction_diluent_choose | `extractant diluent effect selectivity lanthanides` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=extractant%20diluent%20effect%20selectivity%20lanthanides&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |
| todga_carrier | `TODGA carrier diluent kerosene dodecane toluene` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=TODGA%20carrier%20diluent%20kerosene%20dodecane%20toluene&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |
| lithium_hexafluorophosphate | `LiFOP extractant diluent extraction` | 200 | 40 | `https://api.crossref.org/works?query.bibliographic=LiFOP%20extractant%20diluent%20extraction&rows=40&mailto=criticalmetals%40example.org&select=DOI%2Ctitle%2Ccontainer-title%2Cissued%2Cabstract%2Clicense%2Cauthor` |

## 结果

- 去重后 **285** 条
- 提及稀释剂/载体且 Ln 指示符 ≥8 的**待人工确认候选**：**1** 条

### 候选

| DOI | 标题 | 年 | 期刊 | Ln 指示符 |
|---|---|---|---|---|
| `10.1524/ract.2006.94.8.469` | Determination of stability constants of lanthanide nitrate complex for | 2006 | Radiochimica Acta | Ce;Dy;Er;Eu;Gd;Ho;La;Lu;Nd;Pm;Pr;Sm;Tb;Tm;Yb |

## 判据与局限

- **「含镧系全系列」**：标题+摘要出现 ≥8 个 Ln 元素符号（**启发式，非确认**）
- **表格 vs 图**：Crossref 不索引正文 ⇒ 全部标 UNKNOWN，需人工打开全文
- **误差棒语义**：需看正文，本表未判定
- ★ **零候选不能证明绝对不存在**——关键词检索有召回率上限

## 结论

**发现 1 条待人工确认候选**，需逐篇确认「镧系全系列 + 表格形式 + 有误差棒」。

---
*检索时间：2026-12-03*
*脚本：`scripts/pd_diluent_lit_search2.py`（可重跑）*
*CSV：`PLAN_D/raw/literature\diluent_lit_search.csv`（285 行）*
