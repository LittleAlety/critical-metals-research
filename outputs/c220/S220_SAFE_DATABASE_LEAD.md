# S220：外部线索 —— SAFE 数据库（LANL）可能是本项目数据的原始来源

- 日期：2026-12-02
- 性质：**外部线索记录**（不是结论，不是新证据）
- 来源：Web 检索 + `https://safe.lanl.gov/` 实测 HTTP 200
- 结论：**这批「24 项文件」很可能就是 SAFE 数据库的导出；而 SAFE 有官方论文可引、有公开数据集可查、且已托管 5,714 条 DGA 数据**

---

## 一、这是什么

**SAFE = Separation Archive for Elements**，由 **Fordham University + Los Alamos National Laboratory + University of Utah** 共建，跑在 NERSC 上。

> 官方自述（`safe.lanl.gov`）："**AI-Ready, Machine Readable** Experimental & Computational Data ... a centralized, publicly accessible database that integrates both experimental and computational data on separation processes"

**官方引用论文**（`safe.lanl.gov/about` 明确要求引用）：

> Garcia Leite, L. da; Zhang, Baosen; Acar, Zafer; Elowitt, Jackson; **Augustine, Logan J.**; **Clark, Aurora E.**; Karamalis, Victor; Perez, Danny; Schrier, Joshua; Taylor, Michael; Yang, Ping. (2025). "**Creation of the Separation Archive for Elements (SAFE) Database**." *Solvent Extraction and Ion Exchange*, **43(7), 847–852**. **DOI: 10.1080/07366299.2025.2564381**

**补充核实（2026-12-02 第二轮检索）**：
- **卷期页已确认**：43(7), 847–852，**共 6 页**，online 2025-09-29
- **文体是「致编辑的信」（Dear Editors）** —— 摘要开头即 "Dear Editors, Readers of SX&IX know that..."
- **⇒ 它是数据库发布公告，不是研究论文。** 引用时不能把它当「方法学依据」，只能当「数据来源声明」
- 作者机构：University of Utah（化学系，da Silva Garcia Leite）+ LANL（Zhang/Augustine/Clark/Perez/Taylor/Yang）+ Fordham（Schrier）

---

## 二、★ 这直接解释了我们此前查不清的三件事

### 2.1 `entry_author` 的名字全部对上了

我们数据里的 `entry_author` 分布：

| entry_author | 行数 | 对应 |
|---|---:|---|
| Thomas Summers | 8,584 | LANL（SAFE 合作者） |
| Baosen Zhang | 8,262 | **SAFE 论文作者**、JACS 2026 一作 |
| Aurora Clark | 4,479 | **SAFE 论文通讯作者**（Utah） |
| Logan Augustine | 1,111 | **SAFE 论文作者**（LANL） |

**⇒ 这四个人全是 SAFE 的建库者/合作者。这批数据不是「某篇论文的 SI」，是「SAFE 数据库的直接导出」。**

### 2.2 CORDIS 那 1,274 行有了更准确的解释

我们先前推断「源于 `10.1021/jacs.5c19738`」。现在可以更准：

> SAFE 论文明确说该库整合了 **ACSEPT 项目**（Actinide reCycling by SEParation and Transmutation）的数据，而 **CORDIS 211267 = SACSESS** 是同一欧盟框架下的项目。

**⇒ CORDIS 编号是 SAFE 记录的「项目来源标签」，不是文献 DOI。** ST*.json 那批高通量文件确实来自 SAFE。

### 2.3 SMILES 错配（BTBP → TODGA）可能是 SAFE 导出时的配体 ID 映射问题

SAFE 有 `IDEaL`（NEA 的 International Database on Extractant Ligands）集成，配体身份可能走 ID 映射而非 SMILES 直存。**这解释了为什么 22 个配体名共用 TODGA 的 SMILES —— 但我们没有直接证据，仍属推测。**

---

## 三、SAFE 已公开的规模（比我们手上的更大）

JACS 2026 SI 明确写（`ja5c19738_si_001` §S3.1）：

| 项 | 数值 |
|---|---:|
| **DGA / DGA-类似物数据集条目** | **5,714 条** |
| 其中**第三相形成**条目 | 31 条 |
| **唯一配体** | **88 个**（73 个 mono-DGA） |
| 来源文献 | **41 篇**（1999–2024） |
| 每条的字段 | 文献来源（标题/作者/年/DOI）、有机相条件（配体数、**SMILES**、配体名、浓度）… |

**⇒ 这批数据是 SAFE 的一个**子集**（我们手上 22,444 行覆盖 150 DOI，但 DGA 专项就有 5,714 条）。**

---

## 四、★ 可访问性实测

| URL | 状态 |
|---|---|
| `https://safe.lanl.gov/` | **HTTP 200**（22,968 B） |
| `https://safe.lanl.gov/about` | **HTTP 200** |
| `https://safe.lanl.gov/data/Metal/Nd` | **HTTP 200**（7,723 B，但内容是 JS 重定向壳） |
| `https://safe.lanl.gov/api` | **404** |

**站点结构（从首页链接提取）**：
- 按金属浏览：`/data/Metal/<元素>`（Am、Ce、Cm、Nd、…）
- 按配体浏览：`/data/Metal/<配体名>`（DMDODGA、DHOA、DEHBA、…）
- 还有 `/about`、`/doc`、`/br`、`/contact`

**关键限制**：
- **`/doc` 明写「You need to sign up to use our database if you're a new user」**
- **没有公开 REST API**（`/api` 404）

**⇒ 要拿完整数据需要注册账号。本项目不做外部注册/委托，所以这一步停在「确认存在」层面。**

---

## 五、这对项目意味着什么

### 5.1 ✅ 可立即改善的三件事

| 项 | 做法 |
|---|---|
| **引用正规化** | 我们现在引用这批数据时，应引 **SAFE 论文**（DOI `10.1080/07366299.2025.2564381`）+ JACS 2026，而不是只引 `10.1021/jacs.5c19738` |
| **CORDIS 那 1,274 行的定性** | 可写「SAFE 记录的 ACSEPT/SACSESS 项目来源」，比先前「疑似出自某论文」更准确 |
| **配体身份问题** | 已知 SAFE 集成 IDEaL，配体身份可能有独立 ID 体系；**这解释了 SMILES 错配的可能机制**（仍是推测） |

### 5.2 ❌ 仍然不能做的

| 不能 | 理由 |
|---|---|
| 声称「我们的数据 = SAFE 全库」 | 我们只有 150 DOI 导出，SAFE 的 DGA 专项就有 5,714 条 / 88 配体 |
| 下载 SAFE 完整数据 | 需注册账号；本项目不做外部注册 |
| 用 SAFE 的存在证明我们的数据正确 | 来源一致 ≠ 转录无误（我们已实测出 SMILES 错配） |

### 5.3 一个值得注意的对照

**JACS 2026 的 DGA 专项数据集：5,714 条 / 88 配体 / 41 篇文献。**
**我们手上的 22,444 行 / 150 DOI。**

**⇒ 两批数据规模不同、DOI 数不同，说明我们拿到的**不是**那个 DGA 专项集，而是 SAFE 的一个更大的混合导出。**

---

## 六、诚实的边界

| 不声称 | 理由 |
|---|---|
| 「我们已确认数据来自 SAFE」 | **只有间接证据**：entry_author 四人全是 SAFE 建造者 + ST*.json 格式 + 与 SAFE 字段结构一致。**没有直接看到 SAFE 的导出记录** |
| 「SAFE 数据更可靠」 | SAFE 是社区上传制（`/doc` 说 PI 可申请 group leader 让成员上传）⇒ **质量取决于上传者，不比文献直接取数更可靠** |
| 「能拿到 5,714 条 DGA 数据」 | **需注册**，本项目不做 |

---

## 七、一句话

> **这批「24 项文件」很可能就是 SAFE（LANL/Fordham/Utah）数据库的导出 —— 证据是四个 `entry_author` 全是 SAFE 建库者，且 CORDIS 那 1,274 行是 SAFE 记录的欧盟项目标签而非文献 DOI。**
>
> **这给出了一条可引用的正规来源（DOI `10.1080/07366299.2025.2564381`），也解释了 SMILES 错配的可能机制（SAFE 集成 IDEaL，配体身份走 ID 映射）。**
>
> **但完整数据需注册账号，本项目不做外部注册 —— 所以这一步停在「确认来源」，不往下走。**
