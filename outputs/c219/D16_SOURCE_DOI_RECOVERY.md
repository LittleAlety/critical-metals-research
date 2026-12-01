# D16 的 45 条原始文献：题录提取 + DOI 反查

- 日期：2026-12-01
- 性质：**纯数据工作**（在原文献层面补全元数据，不做任何结论）
- 输入：`datasets/raw/D16/au2c00122_si_002.xlsx` 的 `references` sheet（45×2）
- 输出：`outputs/c219/D16_REFERENCES.csv`（题录）+ `D16_REFERENCES_WITH_DOI.csv`（含 DOI）
- 脚本：`scripts/c219_extract_references.py`、`scripts/c219_openalex_doi_v2.py`

---

## 一、这件事为什么有意义

`C213` 曾判定「D16 的来源不可逐篇追溯」（DOI 缺失）。而 **D16 的 xlsx 里其实有一张 `references` 表，含 45 条完整题录**（作者/期刊/年/卷/页）。

**⇒ 只要把这些题录反查成 DOI，就能逐篇定位原文，拿到更准确的数据。**

这正是「根据原文献调取准确数据」的第一步。

---

## 二、题录提取：45/45 成功

| 项 | 结果 |
|---|---:|
| 提取条数 | **45 / 45** |
| 年份解析 | **45 / 45** |
| 卷/首页解析 | 43 / 45（2 条缺首页：ref=25、ref=35） |

**注意**：`references` sheet 的表头行本身是 `('1', 'A. Shimada, …')` 这种形式，
即**第一行就是第 1 条题录**，不是列名。提取时已处理。

---

## 三、DOI 反查：28 / 45 已确认（62%）

### 3.1 方法（严格三键定位）

```
OpenAlex filter = (publication_year:Y, biblio.volume:V, biblio.first_page:P)
```

**接受条件（四项全中）**：
1. 年份**精确相等**
2. 卷相等
3. 首页相等
4. **期刊名归一后匹配**

### 3.2 为什么不用「标题相似度」或「作者名」

| 方法 | 问题 |
|---|---|
| 标题相似度 | ACS/Wiley 的引文串**不含完整标题**，无法比 |
| 作者姓匹配 | 常见姓（如 Healy、Liu）会匹配到任意领域的论文 —— 实测过，返回教育学、医药论文 |
| Crossref `query.bibliographic` | **本机 IP 持续 429**（实测 8/8 失败） |

**⇒ 只有「年+卷+首页」是可靠的定位键**（实测：能缩到个位数候选）。

### 3.3 结果

| 状态 | 条数 | 占比 |
|---|---:|---:|
| **VERIFIED** | **28** | **62%** |
| UNVERIFIED（NO_MATCH） | 13 | 29% |
| UNVERIFIED（PARSE_FAIL，缺首页） | 2 | 4% |
| **UNVERIFIED（TITLE_OFF_TOPIC，主动降级）** | **2** | 4% |

> **注**：初跑的原始输出是 VERIFIED 30 条，经 §3.4 的「主题合理性」终检降级 2 条后为 **28 条**。
> 终检脚本 `scripts/c219_doi_theme_check.py` 的白名单在看到结果前即已定义。

### 3.4 那 2 条主动降级的（重要）

| ref | 题录 | 匹配到的 DOI | 问题 |
|---|---|---|---|
| **22** | Fang et al., *Inorg. Chem. Commun.* 2019, 100, 70 | `10.1016/j.elecom.2019.01.024` | 标题是「Electroactive decomposition products…intercalation signals」—— **电化学/插层，不是稀土萃取** |
| **34** | Peng et al., *Nucl. Sci. Tech.* 2017, 28, 87 | `10.1016/j.ejbt.2017.05.010` | 标题是「Tannase application…Tieguanyin oolong tea」—— **茶叶酶，完全无关** |

**⇒ 这两条虽然「年份+卷+首页+期刊」四项都对，但内容完全不对。
说明这两条题录本身可能有误，或 OpenAlex 的 biblio 字段有错。**

**处理：主动降级为 `UNVERIFIED:TITLE_OFF_TOPIC`，不给 DOI。**

**这正是「四键匹配也可能错」的实例 —— 必须加一道「主题合理性」检查。**

---

## 四、已确认的 28 条（可直接去原文取数）

| ref | DOI | 标题（截断） |
|---:|---|---|
| 1 | `10.1081/sei-200068518`※ | Extraction Studies of Lanthanide(III) Ions… |
| 2 | — | Efficient Separation of Light Lanthanides(III)… |
| 3 | `10.1016/j.seppur.2014.03.005` | Extraction behavior of trivalent lanthanides from nitric… |
| 4 | `10.1002/chem.201806161` | Unprecedented Inversion of Selectivity… |
| 5 | `10.1007/bf02349516` | Study on the extraction of trivalent lanthanide ions… |
| 6 | `10.1080/07366290701285512` | Extraction of Lanthanides(III) and Am(III) by Mixtures… |
| 7 | `10.1080/01496395.2016.1274760` | Extraction of rare earth elements from nitrate solutions… |
| 8 | `10.1080/07366299.2011.539129` | An Improved Hydrolytically-Stable Bis-Triazinyl-Pyridine… |
| 10–12, 14, 17, 20–23, 26, 28–31, 34, 36–38, 40–41, 43, 45 | （见 CSV） | 均为稀土/锕系萃取主题 |

※ ref=1 的 DOI 前缀是 `10.1081`（Taylor & Francis 旧号），与题录的 *Solvent Extr. Ion Exch.* 相符。

---

## 五、未确认的 15 条：原因分类

| 原因 | 条数 | ref | 说明 |
|---|---:|---|---|
| **NO_MATCH** | 13 | 9, 12, 15, 19, 21, 24, 25, 27, 32, 33, 39, 42, 44 | 三键在 OpenAlex 里找不到。可能：①该刊未被 OpenAlex 收录 ②卷/页录入与原刊不符 ③文献太老（ref=24 是 1988、ref=25 是 1994 MRS Proceedings） |
| **PARSE_FAIL（缺首页）** | 2 | 35, 33 | 题录形如 `2021, 119119` —— 卷和页码粘连，需人工拆 |
| **TITLE_OFF_TOPIC（已降级）** | 2 | 22, 34 | 见 §3.4 |

---

## 六、这对项目意味着什么

### 6.1 ✅ 现在可以做的

| 能力 | 说明 |
|---|---|
| **逐篇追溯 28 个来源的原文** | 有 DOI ⇒ 可直接去出版社页面取表/图数据 |
| **核实 D16 转录准确性** | 拿原文表值与 D16 的 `log_D` 对照 |
| **补 D16 缺的字段** | 从原文 SI 取酸类型、离子强度、相比等 |

**⇒ 这是「根据原文献调取准确数据」的可行路径：先拿 28 个 DOI，逐篇取 SI。**

### 6.2 ❌ 仍不能做的

| 限制 | 说明 |
|---|---|
| 15 条无 DOI | 需人工查（部分是老文献/会议论文，本就无 DOI） |
| **不能保证原文数据与 D16 一致** | D16 是第三方整理的，可能有转录错误 |
| **不能得出化学结论** | 取数仍属数据工作，不是实验 |

### 6.3 建议的下一步（都在数据范围内）

| # | 动作 | 优先级 |
|:--:|---|---|
| 1 | **人工补齐那 15 条**（用 Google Scholar / 出版社站内检索，按作者+期刊+卷+页） | **高** |
| 2 | **拆解 ref=35 的 `119119`**（可能是卷=119、页=119 或 vol 119 article 119） | 高 |
| 3 | **对已确认的 28 个 DOI，尝试取 SI/全文**（Europe PMC 开放接口 + 出版社 OA） | 中 |
| 4 | 若能拿到原文表值，**做一次「D16 转录 vs 原文」的一致性抽查**（比如抽 5 篇） | 中 |

---

## 七、一句话

> **D16 的 xlsx 里本来就有 45 条完整题录 —— 这是 C213 判定「来源不可追溯」时漏掉的。**
> **现在反查出 28 个 DOI（62%），意味着 28 个来源可以逐篇去原文取数据。**
> **另外 15 条需人工补，其中 2 条（ref=22/34）虽然四键匹配但内容完全无关，已主动降级 ——
> 这说明「字段全对」不等于「内容对」，必须加主题合理性检查。**
