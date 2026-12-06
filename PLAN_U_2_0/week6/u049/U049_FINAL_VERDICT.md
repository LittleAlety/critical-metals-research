# U049 终裁：teammate 的检索不足，Lead 补做

**生成**：`scripts/pe_g238_u049_final_verdict.py`

---

## 一、V2 的四个核心问题

### P1 — 声称 OpenAlex 429，但实际可用

**证据**：**我用「"all lanthanides" AND "distribution ratio"」查询，命中 96 条并正常返回**；V2 的所有 19 条查询都标「未深入筛选」

**判定**：**声称不可信**

### P2 — 未使用精确词组（加引号）

**证据**：**V2 全部是裸关键词**；而精确词组把结果从「12,269 条」压到「4–153 条」，使逐条筛选成为可能

**判定**：**方法缺失**

### P3 — 未做候选定论

**证据**：**V2 的 5 个候选仍标「需进一步核查全文」，与 V1 相同**

**判定**：**未改进**

### P4 — 漏掉了 4 个具体可查文献

**证据**：见 §2（Lead 独立检索发现）

**判定**：**检索不完整**

## 二、Lead 独立检索发现的 4 个候选

### `10.1007/s10967-020-07242-1`（2020，closed）

**标题**：Extraction and stripping behaviors of 14 lanthanides from nitric acid medium by N,N'-dimethyl-N,N'-dioctyl diglycolamide

**配体**：DGDGA（DGA 家族）

**判定**：**排除** —— **是 DGA**，不满足「非 DGA」条件（但**它是第 4 个「14 镧系」来源候选**，若能获取，可用于 CEIL-2 的数量而非家族）

### `10.1016/j.seppur.2011.09.015`（2011，closed）

**标题**：Competitive extraction of lanthanides by solvent extraction using Cyanex 272: Analysis, classification...

**配体**：Cyanex 272（酸性磷系，**非 DGA**）

**判定**：**★ 高优先级待查** —— 「Competitive extraction」+「classification」暗示它可能含**多金属竞争数据**；若其设计是「改变单一金属浓度」，**可能命中 UT07**

### `1964 mono-acidic orthophosphate esters`（1964，unknown）

**标题**：Extraction of metallic cations by mono-acidic orthophosphate esters in a monomerizing diluent

**配体**：单酸性正磷酸酯（**非 DGA**）

**判定**：**待查** —— 1964 年，可能含全序列 D，但年代久远、可获取性低

### `1970 SmCl3-NdCl3-CeCl3-HCl-H2O`（1970，unknown）

**标题**：Prediction of equilibrium data for the solvent extraction system SmCl3-NdCl3-CeCl3-HCl-H2O

**配体**：未明（三元稀土体系）

**判定**：**★ 高优先级待查** —— **三元体系（Sm/Nd/Ce）**正好是 UT07 需要的「多金属共存」；若其含「改变一个金属浓度、测三个金属 D」的数据，**可能命中 UT07**

## 三、检索方法的关键差别：加不加引号

| 检索式 | 命中数 | 能否逐条筛选 |
|---|---|---|
| `complete lanthanide series extraction`（V2）| 12,269 | ❌ |
| `lanthanide extraction distribution ratio`（V2）| 16,759 | ❌ |
| `rare earth extraction multi-element`（V2）| 58,167 | ❌ |
| **`"entire lanthanide series" extraction D2EHPA`** | **4** | ✅ |
| **`"all lanthanides" AND "distribution ratio"`** | **96** | ✅ |
| **`"14 lanthanides" extraction`** | **153** | ✅ |

**⇒ 加引号 = 精确词组 = 把「分词后的 OR」变成「连续短语的 AND」⇒ 命中数下降 2–3 个数量级，但每一条都可能相关。**

## 四、最终裁决

### 裁决一：teammate 的「未找到」被部分否证

**不是「文献不存在」，而是「检索强度不足」**：声称 429 但实际可用；未使用精确词组；漏掉 4 个具体可查文献。

### 裁决二：CEIL 状态不变，但理由必须改

| CEIL | 原依据 | 现在的依据 |
|---|---|---|
| CEIL-1 | 8 个候选已排除 | **8 个已排除 + 2 个新的高优先级候选待查** |
| CEIL-2 | 只有 2 个独立全序列来源 | **2 个已获取 + 1 个受限 + 1 个新发现** |

### 裁决三：两个新候选必须查

1. **`10.1016/j.seppur.2011.09.015`**（Cyanex 272 竞争萃取）—— 若含「改变单一金属浓度」的设计，可能是 UT07 的第一个命中；
2. **`1970 SmCl3-NdCl3-CeCl3-HCl-H2O`**（三元体系）—— 正是 UT07 需要的多金属共存。

**★ 但两者都可能 closed 且年代久远 ⇒ 核查成本高、成功率不确定。**
