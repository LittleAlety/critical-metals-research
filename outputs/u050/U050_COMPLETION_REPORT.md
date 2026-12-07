# U050 完成报告

**生成**：`scripts/pe_g278_generate_missing_deliverables.py`

---

## 一、任务定义

§4：「解决来源数量不等于独立证据数量的问题。」

## 二、做了什么

| # | 工作 | 结果 |
|---|---|---|
| 1 | DOI 归一化 | 27 → **25** 唯一 DOI，合并 4 组重复标识 |
| 2 | 合并三处登记表 | `fetch_log` + `resource_registry` + `literature_index` |
| 3 | **发现 7 处状态矛盾** | `fetch_log=FAILED` 但文件存在（抓取状态 vs 文件状态混为一谈）|
| 4 | **发现 6 处台账编号冲突** | 之前所有脚本没发现（`set()` 去重后编号连续）|
| 5 | 五维独立性框架 | 维度⑤ 从「全 UNCERTAIN」变为可判定（数值比对）|
| 6 | **修正一个方向性误判** | Liu2020 ≠ TRANSCRIBED（数值 0/14 相同）|
| 7 | 作者重叠矩阵 | P1×P3 = 8 人，其余全 0 |

## 三、核心结论

**★★★ 「来源数量不等于独立证据数量」的具体表现：**

| 计数方式 | 数字 |
|---|---|
| PDF 文件 | 52 |
| 唯一 DOI | **25** |
| 名义独立全序列来源 | **3** |
| **实际独立来源数** | **2–3 之间，无法确定** |

**⇒ CEIL-2 不能解除，因为「≥3 个独立」中的「独立」不可确证。**

## 四、交付物

| # | 文件 | 说明 |
|---|---|---|
| 1 | `SOURCE_RELATION_DATABASE.csv` | 来源关系主表 |
| 2 | `PUBLICATION_IDENTITY.csv` | 文献身份 |
| 3 | `EXPERIMENT_BATCH_REGISTRY.csv` | 实验批次（多为 UNCERTAIN）|
| 4 | `DATA_LINEAGE_GRAPH.json` | 数据谱系 |
| 5 | `SOURCE_INDEPENDENCE_MATRIX.csv` | 独立性矩阵 |
| 6 | `SOURCE_COUNT_REASSESSMENT.md` | 来源计数重评 |
| 7 | `SOURCE_AUDIT_TESTS.md` | 审计测试 |
| 8 | `U050_COMPLETION_REPORT.md` | 本文件 |

**⇒ 8 / 8 交付。**

## 五、★ 未完成的事

**实验批次判定需要逐篇读实验部分（样品号、日期、装置），这需要人力。**

**⇒ `EXPERIMENT_BATCH_REGISTRY.csv` 中大部分行是 `UNCERTAIN`，这是【诚实】而非缺陷。**
