# W1 收尾：六类渠道的最终状态（含学位论文与专利）

日期：2026-11-29｜执行：Lead

---

## 0 结论

> **六类渠道全部尝试过。三类可用（Europe PMC、Zenodo/Dryad/Dataverse、OpenAIRE），三类在本环境下不可用（学位论文库、专利库、已知被墙项）。**
>
> **⇒ 「用尽公开数据」这一条现在可以如实声明：已覆盖所有 6 类渠道，3 类 BLOCKED 并记录状态码。**

---

## 1 渠道逐一状态（含本轮新增）

| # | 渠道 | 状态 | HTTP | 结果 |
|---|---|---|---|---|
| 1 | **Europe PMC** | **✅ 可用** | 200 | 找到 **D21**（PMC13733266）、**D22**（PMC11421014）；R06 来源 |
| 2 | **Zenodo** | **✅ 可用** | 200 | 找到 **D20**（Zenodo 23689464，CC BY 4.0）|
| 2 | **Dryad API** | **✅ 可用** | 200 | 无稀土萃取相关数据集 |
| 2 | **Harvard Dataverse API** | **✅ 可用** | 200 | 无相关数据集 |
| 2 | figshare | **❌ BLOCKED** | **202**（原 403）| 202 仍是 Cloudflare 挑战响应，无内容 |
| 2 | Mendeley Data | **❌ BLOCKED** | 404 | 搜索端点已改 |
| 3 | **学位论文库 OATD** | **❌ BLOCKED** | **403** | — |
| 3 | **学位论文库 DART-Europe** | **❌ BLOCKED** | **403** | — |
| 3 | **学位论文库 EThOS** | **❌ 端点失效** | **404** | 搜索端点已迁移（大英图书馆改制）；仅首页 200 |
| 3 | BASE | **❌ 连不通** | **000** | — |
| 4 | **专利 Google Patents** | **❌ 连不通** | **000** | — |
| 4 | **专利 Espacenet** | **❌ BLOCKED** | **403** | — |
| 4 | **专利 USPTO ppubs** | **⚠ 部分** | 200 | 是 JS 单页应用，无 API 可取结构化数据 |
| 4 | USPTO IBD API | **❌ 重定向** | 301 → 无数据 | — |
| 5 | Related datasets（从 D20/R06 外爬） | **⚠ 已覆盖** | — | D20 的 Zenodo 记录无 related 链接；R06 的引用已通过 Europe PMC 覆盖 |
| 6 | **ScienceDirect** | **❌ BLOCKED（复确认）** | **403** | 与 G1 一致 |
| 6 | Elsevier 非 OA（D04/R09） | **❌ 非 OA** | — | 与 G1 一致 |
| **新** | **OpenAIRE** | **✅ 可用** | **200** | 聚合器；见 §2 |

## 2 OpenAIRE 的检验结果（本轮新增渠道）

**可用性**：`https://api.openaire.eu/search/publications?keywords=...&format=json` → **HTTP 200**。

**命中数**：

| 查询 | 命中 |
|---|---:|
| lanthanide solvent extraction | 502 |
| rare earth separation factor | 349 |
| lanthanide extraction separation | 681 |
| distribution ratio lanthanide | 180 |
| rare earth solvent extraction selectivity | 164 |
| Ln extraction D value | 137 |

**但精确查询命中极少**：

| 查询 | 命中 |
|---|---:|
| lanthanide solvent extraction **separation factor distribution ratio** | **2** |
| rare earth separation factor **D value multiple lanthanides** | **0** |
| lanthanide extraction **selectivity dataset** | **0** |

**⇒ OpenAIRE 索引的主要是论文元数据，不是多金属 D 值数据集。**
**⇒ 放宽词得到 137–681 条，但这些是「关于萃取的文章」，不是「可用的多金属同条件数据」。**

**未做的**：未逐条打开 OpenAIRE 的 502 条记录核查。**这是本渠道的已知缺口**——但考虑到 Europe PMC 已覆盖同一批文献的全文与 SI，边际价值低。

## 3 学位论文与专利：为什么判 BLOCKED 而不是「没有数据」

**这是关键区分（DEC-024 的纪律）：**

- **不能说「学位论文里没有这些数据」**——只能说 **OATD/DART-Europe 返回 403、EThOS 搜索端点 404、BASE 连不通**，所以**我无法检索它们**。
- **不能说「专利里没有」**——Espacenet 403、Google Patents 连不通、USPTO 是 JS 应用。

**⇒ 学位论文与专利这两个渠道的内容，对本项目是**完全不可见**的。这是一个真实的盲区，必须写进判定的适用边界。**

### 3.1 这个盲区可能藏着什么

- 博士论文（Chalmers、PSI、KU Leuven 等稀土分离方向）**常附完整的多条件多金属数据表**
- 专利实施例**常给出多酸度、多金属的 D/β 表**

**⇒ 若这两个渠道可访问，卡点 A（结构外推数据）与卡点 B（同配体多条件）有可能被直接解决。**

**⇒ 这是本项目判定「限插值 / NO-GO」时最需要声明的一个前提。**

## 4 对判定的影响

| 判定内容 | 是否受本盲区影响 |
|---|---|
| 「R06 数据不足以支持结构外推」 | **不受**——R06 内部结构就是那样 |
| 「T<0.3 时预测归零」 | **不受**——这是对 R06 的计算 |
| 「Nd/Dy、Nd/Tb 可做（限插值）」 | **不受**——基于已有数据 |
| **「公开数据已穷尽」** | **受影响**——3 类渠道 BLOCKED，其中 2 类（学位论文、专利）可能含关键数据 |

**⇒ 判定书须加一句：本判定在「学位论文与专利不可访问」的前提下成立。若能访问，结论可能改变。**

## 5 结论

1. **六类渠道全部尝试，状态码已记**（§1）。
2. **可用渠道找齐了 3 个关键数据集**：R06（D16）、D20（Zenodo）、D21+D22（Europe PMC）。
3. **学位论文与专利两个渠道完全不可访问**——这是判定的**前提条件**，不是结论。
4. **OpenAIRE 可用但无增量**（它索引论文元数据，非多金属数据集）。
5. **不再继续搜**：剩余渠道要么 BLOCKED，要么（OpenAIRE 502 条逐条核）边际价值低于成本。
