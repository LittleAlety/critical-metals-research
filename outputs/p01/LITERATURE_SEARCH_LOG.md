# P01 补充检索日志

> 通道：Europe PMC REST API（开放、合法）。检索截点 2026-11-30。

## 口径卡

```
1. 量      ：检索命中的文献记录
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：hitCount 与收集数
5. 来源    ：Europe PMC
6. 独立 n  ：1 篇 = 1 条
7. 阈值    ：有 DOI 才可进入核验队列
```

## 检索式与命中数

| 方向 | 检索式 | hitCount | 收集 |
|---|---|---:|---:|
| A_传统萃取 | `(TITLE:"rare earth" OR TITLE:"lanthanide") AND (TITLE:"solvent extraction" OR TITLE:"liquid-liquid" OR TITLE:e` | 58 | 46 |
| A_有机磷 | `(TITLE:"rare earth" OR TITLE:"lanthanide") AND (D2EHPA OR PC88A OR P507 OR Cyanex OR "organophosphorus")` | 131 | 46 |
| B_新型配体 | `(TITLE:lanthanide OR TITLE:"rare earth") AND (TITLE:ligand OR TITLE:diamide OR TITLE:malonamide OR TITLE:digly` | 570 | 49 |
| C_AI_ML | `(TITLE:lanthanide OR TITLE:"rare earth" OR ABSTRACT:"rare earth") AND (TITLE:"machine learning" OR TITLE:"deep` | 144 | 47 |
| D_配位化学 | `TITLE:lanthanide AND (TITLE:coordination OR TITLE:complexation OR TITLE:hydration OR TITLE:"coordination numbe` | 583 | 47 |
| E_热力学 | `(TITLE:lanthanide OR TITLE:"rare earth") AND (TITLE:thermodynamic OR TITLE:"stability constant" OR TITLE:"acti` | 37 | 37 |
| F_计算 | `(TITLE:lanthanide OR TITLE:"rare earth") AND (TITLE:DFT OR TITLE:"density functional" OR TITLE:"molecular dyna` | 128 | 45 |

**去重后共收集 317 条候选。**

其中 **7 条无 DOI**，不能进入 Crossref 核验，已在 `LITERATURE_CANDIDATES.csv` 中保留但标记。

→ `LITERATURE_CANDIDATES.csv`
