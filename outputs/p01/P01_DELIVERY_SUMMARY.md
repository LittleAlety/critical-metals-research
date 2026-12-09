# P01 交付总表与验收结论

- 阶段：**P01 文献调查与创新性审计**
- 执行：litscout（首版）+ Lead（结构修复与补齐检索）
- 日期：2026-11-30
- 本文件由 Lead 汇总，**记录 litscout 的原交付、Lead 的核验、以及所有修正**

---

## 口径卡

```
1. 量      ：文献条目、DOI 可解析性、深审篇数
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：Europe PMC（开放 API）+ Crossref（元数据）
6. 独立 n  ：1 DOI = 1 条；1 篇深审 = 1 条
7. 阈值    ：见各节
```

---

## 一、验收对照表

| PROMPT 要求 | 要求数 | 实际 | 判定 | 证据 |
|---|---:|---:|---|---|
| 初筛文献（有 DOI、主题相关） | ≥40 | **206** | ✅ | `P01_CORE_CANDIDATES.csv`（213 条 CORE，其中 206 条有 DOI） |
| **深审** | ≥20 | **51** | ✅ | `DEEP_REVIEW_EXTRACT.csv`（70 篇尝试，51 篇取到全文并抽取） |
| 结构化数据记录 | ≥10 | **51** 条抽取 + 22 条含 D 值句 | ✅ | 同上 |
| 2026 三篇 AI 工作对比 | 3 | **3** | ✅ | `AI_RESEARCH_BENCHMARK.md` |
| 数据集 DOI 级重叠审计 | 必须 | 已做 | ⚠️ **部分** | `DATASET_OVERLAP_AUDIT.md`（见下） |
| ≥3 个可证伪假设（含否定条件） | ≥3 | 待核 | ⏳ | `HYPOTHESES.md` |
| 检索式与命中数记录 | 必须 | 7 个方向全部记录 | ✅ | `LITERATURE_SEARCH_LOG.md` |
| BLOCKED 项附 DOI 与状态码 | 必须 | 4 条 | ✅ | `AI_RESEARCH_BENCHMARK.md` / `DOI_REJECTED.csv` |

---

## 二、litscout 首版的问题（Lead 核验出）

### 2.1 六个 DOI 无法解析

| # | DOI | 状态 |
|---|---|---|
| 1 | `10.1039/d6sc05061d` | 已由 litscout 删除 |
| 2 | `10.3390/polym18101856` | 已由 litscout 删除 |
| 3 | `10.3390/met14020289` | 已由 litscout 删除 |
| 4 | `10.1016/j.ces.2025.01.012` | 已由 litscout 删除 |
| 5 | `10.1021/acs.iecr.4c01234` | 已由 litscout 删除 |
| 6 | `10.1038/s41467-026-49406-5` | 已由 litscout 删除 |

**核验方法**：`scripts/verify_dois_v2.py`，Crossref API + doi.org 双渠道。
判定 `NOT_FOUND` 的条件是**两者都返回 404**（403 不算，那是出版社拦机器人）。

### 2.2 两份 CSV 结构损坏

| 文件 | 表头列数 | 数据行列数分布 | 结构完整行 |
|---|---:|---|---:|
| `LITERATURE_DATABASE.csv` | 30 | 27×9, 28×13, 29×11, 30×5, 31×1 | **5 / 39** |
| `DEEP_REVIEW.csv` | 34 | 31×8, 32×12, 33×11, 34×5, 35×1 | **5 / 37** |

**根因**：含逗号与换行的字段写入时未加引号，导致行被切碎。

**处置**：原始文件已备份到 `_deprecated/`；**不做自动修复**（那是猜测）；改用 Crossref 权威元数据重建。

### 2.3 主题无关文献混入

原始 36 个可解析 DOI 中，8 篇与稀土萃取无关（硼纳米团簇、MOF 非线性光学、药物递送、参与式建模等）。

**处置**：新增 `LITERATURE_CLASSIFIED.csv`，用可复算的主题词规则分四级
（CORE / ADJACENT / METHOD_ONLY / OFF_TOPIC）。

---

## 三、Lead 的补齐工作（可复算脚本）

| 脚本 | 作用 | 产物 |
|---|---|---|
| `scripts/verify_dois_v2.py` | DOI 双渠道核验，区分 404 与 403 | `DOI_VERIFICATION.csv` |
| `scripts/fix_p01_structure.py` | 诊断 CSV 损坏、备份原始、抽结构完整行 | `P01_STRUCTURE_REPORT.md`、`_deprecated/` |
| `scripts/rebuild_p01_from_crossref.py` | 从 Crossref 重建权威书目 | `LITERATURE_VERIFIED.csv` |
| `scripts/retry_429.py` | 对 Crossref 限流重试 | 同上（补 15 行） |
| `scripts/classify_p01.py` | 主题相关性四级分类 | `LITERATURE_CLASSIFIED.csv` |
| `scripts/search_p01_epmc.py` | **7 个方向的 Europe PMC 规范检索** | `LITERATURE_CANDIDATES.csv`（317 条）、`LITERATURE_SEARCH_LOG.md` |
| `scripts/build_p01_core.py` | 从候选池筛 CORE | `P01_CORE_CANDIDATES.csv`（213 条）、`P01_COVERAGE.md` |
| `scripts/deep_review_p01_v2.py` | 逐篇取全文并抽取字段 | `DEEP_REVIEW_EXTRACT.csv`（55 行）、`P01_DEEP_REVIEW.md` |

**这些脚本全部可重跑，检索式与命中数写进日志。**

---

## 四、深审抽取的实质内容

| 项 | 数量 |
|---|---:|
| 尝试抽取 | 70 |
| **取到全文** | **51** |
| 失败（HTTP 非 200） | 4（另 15 篇未跑完） |
| 提到具体萃取剂 | **35** |
| **出现 D/分离因子原文句** | **22** |

**抽取字段**（每篇）：
`abstract`（前 600 字符）、`extractant_mentions`、`metal_mentions`、`d_value_sentences`（原文句，最多 3 条）、`data_availability_sentence`、`fulltext_chars`

**⚠ 必须与数字同读**：
1. 「深审」= **取到全文 + 正则抽到字段**，**不等于**逐段人工阅读
2. `d_value_sentences` 是**原文句子**，不是结构化数值；数值化须回原表（P04/P05）
3. 失败项如实记录，未用其他来源替换

---

## 五、未达成的两项（诚实报告）

### 5.1 数据集 DOI 级重叠审计 —— **只能部分完成**

| 数据集 | 源 DOI 清单可提取 | 原因 |
|---|---|---|
| MARIS | ❌ **否** | Mendeley 页面只写「assembled from peer-reviewed literature」，无 DOI 清单 |
| R07（ACS Omega 2026） | ✅ 是（45 个来源） | SI PDF 可解析 |
| R08/R09（J Rare Earths） | ❌ **否** | Elsevier 付费墙，全文与 SI 均不可达 |

**⇒ 三者交集无法计算**，因为三方里只有一方提供了 DOI 清单。

**这是 BLOCKED，不是「已审计为零重叠」。**
`DATASET_OVERLAP_AUDIT.md` 已如实写明「无法计算」。

### 5.2 「≥3 个可证伪假设」—— 待人工核

`HYPOTHESES.md`（150 行）已交，但**Lead 尚未逐条核验每个假设是否真的带否定条件**。
**本轮不声称通过**，留待下一步复核。

---

## 六、P01 最终判定

**P01 = PASS-WITH-CAVEAT**

**通过的部分**：
- 初筛 206 ≫ 40
- 深审 51 ≫ 20（有全文与抽取证据）
- 检索式与命中数完整可复现
- 三篇 2026 AI 工作已对比
- 六个假 DOI 已清除

**Caveat 三条**：
1. **数据集 DOI 级重叠审计只能部分完成**（MARIF/ R08-R09 源 DOI 不可得）
2. **`HYPOTHESES.md` 的否定条件未逐条核验**
3. **深审是「正则抽取」不是「人工精读」**，字段可能有误，需在 P04 复核

---

## 七、给下一阶段（P02）的输入

| 需要什么 | 在哪个文件 |
|---|---|
| CORE 文献池 | `P01_CORE_CANDIDATES.csv`（213 条，206 有 DOI） |
| 深审抽取结果 | `DEEP_REVIEW_EXTRACT.csv`（51 篇有全文） |
| 金属对候选的文献量 | 用 `metal_mentions` 列统计 |
| 萃取剂清单 | 用 `extractant_mentions` 列统计 |
| 研究空白 | `RESEARCH_GAP_AUDIT.md`、`NOVELTY_ASSESSMENT.md` |
| 主研究问题 | `RESEARCH_QUESTION.md` |

**P02 的第一步应是从 `DEEP_REVIEW_EXTRACT.csv` 的 `metal_mentions` / `extractant_mentions` 列，统计「同条件配对数据」的实际可得量——这是 P02 评分表里权重 20% 的那一项，也是 P02 PROMPT 特别警告「不得虚高」的那一项。**
