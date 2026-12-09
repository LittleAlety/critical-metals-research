# U050 来源关系数据库（Publication 层）

**生成**：`scripts/pe_g261_u050_source_registry.py`
**★ 本文件是 U050 的【准备性产物】—— U2.1.1 未通过验收前，不宣称 U050 正式启动。**

---

## 一、合并了哪些登记表

| 来源 | 行数 | 内容 |
|---|---|---|
| `PLAN_E/fetch_log.csv` | 16 | 抓取尝试（FAILED/通道/本地路径）|
| `PLAN_E/resource_registry.csv` | 18 | 资源与 access_state |
| `outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv` | 52 | 文件级（52 个 PDF）|
| `outputs/u050/DOI_NORMALIZATION_MAP.csv` | 52 | 归一化后主键 |

**⇒ 归一化后唯一 DOI = 25**

## 二、★★★ 发现的状态矛盾

| DOI | fetch_log | 本地实际 |
|---|---|---|
| `10.1016/j.net.2024.103379` | fetch_log=FAILED | 本地索引有 2 个文件 |
| `10.1039/d1ra07020g` | fetch_log=FAILED | 本地索引有 2 个文件 |
| `10.1080/07366299.2015.1087209` | fetch_log=FAILED | 本地索引有 2 个文件 |
| `10.1007/s10967-012-1905-9` | fetch_log=FAILED | 本地索引有 2 个文件 |
| `10.1080/01496395.2015.1085874` | fetch_log=FAILED | 本地索引有 2 个文件 |
| `10.1515/ract-2014-2189` | fetch_log=FAILED | 本地索引有 1 个文件 |
| `10.1016/j.jece.2013.07.002` | fetch_log=FAILED | 本地索引有 1 个文件 |

**★★ 正确解读**：`fetch_log` 的 FAILED 是【那一次抓取尝试】的状态；后来可能通过其他通道拿到文件。

**⇒ 正确做法：把「抓取尝试状态」与「文件是否存在」分成两列，不合并。**
**★ 这是 §3.3 原则的又一次应用：不同性质的状态不能混在一个字段。**

## 三、五维信号（只填可自动判定的）

| 维度 | 本文件是否填写 | 原因 |
|---|---|---|
| ① Publication identity | **✅ 填了** | DOI 归一化后唯一 |
| ② Experimental independence | **❌ 全部 UNCERTAIN** | **需实验批次证据，无法自动判定** |
| ③ Chemical system | **❌ 全部 UNCERTAIN** | **需配体结构，多数未提取** |
| ④ Local file identity | **✅ 填了** | 同一 DOI 多文件 = 副本 |
| ⑤ Data lineage | **❌ 全部 UNCERTAIN** | **需核查是否转录/引用，无法自动判定** |

**★★ 三个维度全 UNCERTAIN 不是缺陷，而是诚实** —— **它们恰好是【决定独立性的两个关键维度】+ 一个需结构信息的维度。**

**⇒ 因此本文件【不给出独立性结论】。** 独立性判定留待 U050 正式阶段，且必须逐来源人工核定维度 ② 与 ⑤。

## 四、作者重叠矩阵（已知作者 4 篇）

| 代号 | DOI | 机构 | 作者数 |
|---|---|---|---|
| P1 | `10.1007/s10967-020-07242-1` | Harbin Engineering University | 10 |
| P2 | `10.1016/j.seppur.2011.09.015` | Indiana University Southeast | 2 |
| P3 | `10.1039/d1ra07020g` | Harbin Engineering University | 10 |
| P4 | `10.1039/d2nj05663a` | FZ Juelich IEK-6 + U Twente | 8 |

**⇒ 重叠 ≥3 人的对：**

- **P1 × P3 = 8 人重叠**

**★ 注意**：**作者重叠只是【维度 ② 的风险信号】，按 DEC-1397 的五维框架【不能直接判 DEPENDENT】。**
