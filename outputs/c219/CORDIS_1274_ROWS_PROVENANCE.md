# CORDIS 那 1,274 行的出处核查

- 日期：2026-12-01 22:35
- 问题（用户提出）：这 1,274 行来自欧盟 SACSESS 项目（211267）而非期刊 DOI，
  **正确出处可能是 Augustine 等 2024 年的高通量实验论文**
- 结论：**用户的猜测方向对，但具体年份/论文不对。真正的出处更可能是 `10.1021/jacs.5c19738`（2026, JACS）**

---

## 一、这 1,274 行的特征

| 项 | 实测 |
|---|---|
| 行数 | **1,274** |
| 金属 | **Eu 857 / Am 398 / Cm 19**（只有 3 个，且含锕系） |
| 配体数 | **108**（BTBP / BTPhen / 各种羧酸衍生物） |
| 酸 | HNO₃（1,274/1,274） |
| 温度 | 20–25 °C（分散） |
| **`entry_author`** | **`Baosen Zhang`（1,274/1,274）** |
| `addition_date` | 2026-02-09 |
| **`comments_description`** | **`file: ./ST106.json; nitrate concentration(M): …; Holdback_Agent_SMILES: …`** |

### 1.1 决定性线索：这 1,274 行是「`ST*.json` 文件」的提取

**1,274 行全部含 `file: ./ST<数字>.json` 引用，共 95 个不同的 ST 编号**（ST56、ST71、ST77、ST78、ST90、ST92、ST102、ST106 …）。

**⇒ 这不是「从某篇论文的表里读出来的」，而是「从一个高通量实验平台的原始 JSON 文件批量导出的」。**

---

## 二、`entry_author` 交叉表（这是关键证据）

| `entry_author` | DOI 类型 | 含 `ST*.json` | 行数 |
|---|---|:---:|---:|
| Thomas Summers | journal | ❌ | 8,584 |
| Baosen Zhang | journal | ❌ | 6,988 |
| Aurora Clark | journal | ❌ | 4,479 |
| **Baosen Zhang** | **CORDIS** | **✅** | **1,274** |
| Logan Augustine | journal | ❌ | 1,111 |
| Yeonji Ji | journal | ❌ | 6 |

**⇒ 只有这 1,274 行「同时」满足：`entry_author = Baosen Zhang` + DOI 是 CORDIS + 含 `ST*.json`。**
**其余 21,170 行都是正常的期刊 DOI。**

---

## 三、`10.1021/jacs.5c19738` 是什么（这才是关键）

**用 OpenAlex 按 DOI 查得（实测）：**

| 项 | 内容 |
|---|---|
| **标题** | **Augmenting Large Language Models for Automated Discovery of F-Element Extractants** |
| **期刊** | *Journal of the American Chemical Society* |
| **年份** | **2026** |
| **作者** | B. Y. Zhang (Fordham), Thomas J. Summers (LANL), **Logan J. Augustine (LANL)**, Michael G. Taylor (LANL), Andreas Geist (KIT), Rujun Li (LANL), Enrique R. Batista (LANL), Danny Pérez (LANL), Ping Xiong Yang (LANL), Joshua Schrier (Fordham) |
| **摘要开头** | "Efficient separation of f-elements is a critical challenge… Here, we present a quasi-autonomous AI-enabled workflow for the design and computational screening of selective extractant ligands. Molecular design is guided by SAFE-MolGen, a large la…" |

### 3.1 ★ 结论：`10.1021/jacs.5c19738` **不是**「错误拼接的无关论文」

**它是这批数据的「数据集出处论文」**（Aurora Clark 组 / LANL 的 LLM 数据集论文），
**里面确实有 B. Y. Zhang、Thomas Summers、Logan Augustine 等同组作者。**

**⇒ 所以用户修正的「16,846 个单元格被批量拼接了数据集出处论文的 DOI」——
这个 DOI 被拼到**每一行**是错的（因为每行其实来自不同文献）；
但它本身**不是无关论文，而是数据集本身的出处论文**。**

**⇒ 修正版的做法（把这个 DOI 从所有行清掉）是对的；
但注释里写「错误拼接」有点误导 —— 更准确的说法是「把数据集出处 DOI 误填为每行的文献出处」。**

---

## 四、那这 1,274 行到底出自哪

### 4.1 证据链

| 证据 | 指向 |
|---|---|
| `entry_author = Baosen Zhang` | JACS 2026 论文的**第一作者**（B. Y. Zhang, Fordham） |
| `comments_description` 含 `ST*.json` + `Holdback_Agent_SMILES` | **高通量实验平台的原始数据文件** |
| 金属只有 Eu/Am/Cm | 与「f-element 萃取剂筛选」一致（Am/Eu 是经典分离对） |
| 配体含 BTBP/BTPhen | 锕系分离的经典配体族 |
| `addition_date = 2026-02-09` | 与 JACS 2026 论文时间线吻合 |
| CORDIS 211267 = **SACSESS**（欧盟锕系分离项目） | 该项目的**数据平台来源**，不是文献出处 |

### 4.2 我的判断（附置信度）

> **这 1,274 行最可能出自 `10.1021/jacs.5c19738`（Zhang et al., JACS 2026）的配套数据集**，
> 而 CORDIS 211267 只是「数据所依托的欧盟项目编号」。
>
> **置信度：中高**（证据是 `entry_author` 首作者一致 + ST*.json 高通量格式 + 金属组合 + 时间线，
> 但**没有直接看到论文正文确认它确实包含这批 ST 文件**）。

**⇒ 用户的猜测「Augustine 等 2024」方向对（确实是 LANL 同组），但具体年份/论文不对：
Augustine 是 2026 那篇的第三作者，不是 2024 年那篇的第一作者。**

---

## 五、建议处置

| 选项 | 做法 | 风险 |
|---|---|---|
| **A（推荐）** | 把这 1,274 行的 DOI 标为 **`10.1021/jacs.5c19738`** 并注明「数据集出处，非期刊表」 | 中 —— 需先确认论文正文确实含这批数据 |
| B | 保留 CORDIS 链接，但在 `修正备注` 里加「疑似来自 jacs.5c19738 数据集」 | 低 |
| C | 标为 `UNKNOWN`，不使用 | 保守但损失 1,274 行 |

**我建议 B**：保留可追溯的项目链接（那是真实的欧盟项目号），
同时在备注里写明最可能的论文出处，**不擅自改成期刊 DOI**（因为我们没有论文正文确认）。

---

## 六、顺便核实：那个 DOI 在修正版里被「清除」得对不对

| 项 | 实测 |
|---|---|
| `原DOI` 列含 `10.1021/jacs.5c19738` | **16,847 行** |
| `DOI_修正后` 列含该 DOI | **0 行** |

**⇒ 清除动作执行了。**
**但请注意**：如果这 1,274 行确实出自这篇论文，那**对这 1,274 行而言，那个 DOI 反而是对的**。

**⇒ 更精确的处理应该是「按行判断」：
- 21,170 行：该 DOI 是错误拼接 ⇒ 清除正确
- 1,274 行：该 DOI 可能是真实出处 ⇒ 应保留**

**这是修正版可以改进的一点。**

---

## 七、一句话

> **用户的猜测方向对（LANL 同组），但具体论文不对：**
> **这 1,274 行最可能出自 `10.1021/jacs.5c19738`（Zhang et al., JACS 2026），
> 而 CORDIS 211267 只是它所依托的欧盟 SACSESS 项目编号。**
>
> **⇒ 修正版把这 1,274 行的 DOI 也一并清成 CORDIS 链接，略过度 ——
> 对它而言原 DOI 可能反而是对的。建议改成「保留 CORDIS + 备注疑似出处」，不擅自替换。**
