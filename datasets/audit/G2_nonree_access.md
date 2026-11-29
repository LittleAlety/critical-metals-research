# G2-③ 非稀土对数据可达性

状态：**已完成** ｜ 执行：Lead ｜ 日期：2026-11-28
探测脚本：`datasets/audit/g2_nonree_probe.sh`（可重跑）
探测方式：逐 URL 发 HTTP HEAD/GET，记录状态码与 content-type；**未下载任何大文件，未绕过任何墙**

---

## 0 结论（先给判定）

| 金属对 | 判定 | 依据 |
|---|---|---|
| **Co/Ni** | **有公开入口（文献级，非数据集级）** | Crossref 命中 4 篇直接相关的萃取文献，含 **Cyanex 272 与 D2EHPA 的 Co/Ni 分离**（与 R10 同一体系）；但**未发现配套公开数据集** |
| **Li/Mg** | **有公开入口（综述/论文级）** | Crossref 命中综述与专门论文（含 Separation and Purification Technology 2020/2024）；**未发现公开数据集** |
| **Cu/Ni** | **有公开入口（文献级）** | 命中多篇 Cu/Ni 溶剂萃取分离文献；**未发现公开数据集** |
| **Ga/In** | **有公开入口（文献级，含预印本）** | 命中 **Hydrometallurgy 2023** 与 SSRN 预印本（氯化物介质 D2EHPA 分离）；**未发现公开数据集** |
| **Pd/Pt** | **有公开入口（文献级）** | 命中多篇 Pd/Pt 互分离文献（含 2009 互分离路线）；**未发现公开数据集** |

**核心结论：五个对全部「有文献入口、无现成数据集」。**

这不是「不可做」，而是「**必须自己做数据提取**」——难度与 R06（45 篇文献汇编成 1,202 行）同量级，且**本项目已证明这种编译的产品（D02）存在严格的拆分泄漏问题**。

---

## 1 探测结果明细

### 1.1 通用数据源

| 源 | HTTP | content-type | 判定 |
|---|---|---|---|
| NIST SRD46（形成常数） | **200** | text/html, 82 KB | **可达**（稳定常数，非萃取 logD） |
| IUPAC SC-Database | **403** | text/html, 5.7 KB | **BLOCKED**（禁爬） |
| PHREEQC v3（USGS） | **405** | text/html, 2.1 KB | 405 = 方法不允许（HEAD 被拒），**非墙**；需改用 GET |
| PubChem PUG REST | **200** | application/json, 127 B | **可达**（结构/性质，非萃取数据） |
| EPA CompTox | **200** | text/html, 70 KB | **可达**（物化/毒性，非萃取数据） |
| AqSolDB (Dataverse) | **202** | text/html, 0 B | **可达但需异步**（202 = 已接受，DOI 重定向） |

> **注意**：这些都是**通用**源，提供的是稳定常数/物化性质/结构，**不是溶剂萃取的 logD 实测**。它们能支撑机理与参数，不能直接产生选择性标签。

### 1.2 逐对文献入口（Crossref 实测）

**Co/Ni**（4 条直接命中）
- `10.1081/sei-100107619` — Cobalt–Nickel separation: extraction of Co(II) and Ni(II) with bis(2-ethylhexyl) phosphoric acid
- `10.1080/07366290802672352` — Separation of Cd, Co, Ni by solvent extraction
- `10.1080/07366298408918476` — **Cobalt-nickel separation by solvent extraction with bis(2,4,4-trimethylpentyl)phosphinic acid**（即 Cyanex 272 主成分）
- `10.1080/07366298608917869` — Kinetics of cobalt and nickel extraction using HEHEHP

**Li/Mg**（4 条）
- `10.1016/j.seppur.2020.117807` — Recent advances in magnesium/lithium separation from salt lakes（**综述**）
- `10.1016/j.seppur.2024.127541` — Integrated separation of precipitation and three-liquid-phase extraction for B, Li, Mg
- `10.1021/acs.iecr.8b01147.s001` / `10.1021/acs.iecr.1c01003.s001`（两篇 SI component，机制类）

**Ga/In**（4 条）
- `10.1016/j.hydromet.2023.106035` — **Selective extraction and separation of Ga(III) from In(III) in chloride medium using D2EHPA**
- `10.2139/ssrn.4245559` — 同主题**预印本**（未同行评审）
- `10.1016/s0039-9140(02)00646-x` — Ga/In/Tl 与羧酸类
- `10.1080/00372367308058003` — In(III) 与 Ga(III)/Al(III) 快速分离（1973）

**Pd/Pt**（4 条）
- `10.1080/07366290903408599` — Pd/Pt/Rh 互分离新路线（2009）
- `10.1021/ac60234a051` — Pd(II)/Pt(IV) 与 mesityl oxide
- `10.1080/07366299108918041` — Pd 与 Pt/Ir/Rh 离心萃取分离
- `10.1016/s0003-2670(01)80866-7` — Pt/Pd/Rh/Ir 分离方案

**Cu/Ni**（命中若干，未逐条列）

### 1.3 关键否证：Zenodo / figshare 无对应数据集

| 检索 | 结果 |
|---|---|
| Zenodo `cobalt nickel solvent extraction` | total=75,847（**但全是文献全文匹配，非数据集**） |
| Zenodo `gallium indium extraction` | total=61,101（同上） |
| Zenodo `palladium platinum extraction` | total=62,662（同上，且混入无关物种论文） |
| Zenodo `lithium magnesium brine` | total=13,915（同上） |
| Zenodo `type=dataset` + `solvent extraction database` | total=60,704（**仍全是文献全文，无一条是萃取 logD 汇编**） |
| figshare API | **调用失败**（返回非 JSON，未排查——不影响结论，Zenodo 已足够否证） |

> **判读**：Zenodo 的 total 数字（6–20 万）是**全文索引命中**，不是数据集数量。前三页结果全是论文/学位论文，**没有一个是「Co/Ni 或 Li/Mg 的萃取 logD 汇编数据集」**。这与 R06/D02 的情形形成对比——稀土侧确实有 R06 这样一个 45 篇汇编的成果，非稀土侧**没有找到对应物**。

### 1.4 被墙项（记录，不绕行）

| URL | HTTP | 性质 |
|---|---|---|
| `pubs.acs.org/` | **403** | Cloudflare |
| `sciencedirect.com/.../S1383586626013559`（D03） | **403** | Cloudflare |
| `media.iupac.org/publications/scdb/` | **403** | 禁爬 |
| `api.openalex.org/...` | **429** | 速率限制（非墙，重试可过） |

---

## 2 与方向 C（NO-GO）的关系：**判定不变，但理由要改**

G1 里方向 C 判 NO-GO，理由是「**D01 与 R06 均只含镧系，零覆盖**」。

**这个理由不充分**——它只说明「我们手上的两个数据源没有」，不等于「公开世界没有」。本文件补上了这一层：**公开世界有大量文献，但没有现成汇编数据集。**

所以 C 的判定不变（NO-GO），但**正确理由是**：

> **非稀土对的萃取 logD **没有现成的公开汇编数据集**，只有分散在数百篇文献中的表格与图。要获得可用标签，必须重做一次 R06 级别的文献数据提取（45 篇 → 1,202 行），成本与风险如下：**
> - **成本**：R06 是 4 作者团队的工作量；本项目无此人力预算。
> - **风险**：D02 的教训是——即使有 1,202 行，**严格拆分后 R² 从 0.94 崩到 −0.24**。自建汇编极可能重复同样的问题。
> - **且**：R10 已证明 Co/Ni 的机理核心（首层水置换）是**计算问题**（WT-MetaD），不是数据量问题。多收数据不一定解决机理。

**结论：C 维持 NO-GO，但性质从「无数据」改为「数据需自建且成本/风险不可接受」。** 这是更准确的负面结论。

---

## 3 本文件能支持什么 / 不能支持什么

**能支持**：
1. **五个非稀土对全部有文献级公开入口**（逐条给 DOI，可复核）。
2. **没有找到现成的萃取 logD 汇编数据集**（Zenodo `type=dataset` 检索也未找到）。
3. **被墙项的精确状态码**（pubs.acs.org 403、sciencedirect 403、IUPAC 403、OpenAlex 429）。
4. 通用源（NIST/PubChem/CompTox/AqSolDB）可达，但**提供的是常数/性质，不是选择性标签**。

**不能支持**：
1. **不能说「公开世界没有这些数据」**——只能说「**我们没有找到现成汇编**」。分散文献里肯定有数据。
2. **不能说这些对不可研究**——它们有大量文献，只是需要自建数据。
3. **不能把 Zenodo 的 total 数字当归档数**——那是全文索引命中。
4. **figshare 检索失败未排查**，不能据此说 figshare 没有。

## 4 下一步（进 G2 门报告）

1. **若要复活方向 C**：唯一路径是「选 1 个对 + 限定 1 个配体体系 + 只提 20–30 篇」，做一个**小规模自建汇编**并**立即做严格拆分检验**（用 D02 的方法）。这是 G3 级别的投入，应作为「是否继续」的决策点，不能在 G2 内启动。
2. **优先考虑 Co/Ni**：因为 R10 已给出机理解释（WT-MetaD 首层水置换），且 Cyanex 272 / D2EHPA 两个体系文献最集中（4 篇直接命中），**提取成本最低**。
3. **Li/Mg 次之**：有 2020 综述可直接定位原始文献。
4. **Ga/In 与 Pd/Pt 慎入**：Ga/In 的关键文献在 1973–2002 年，原始数据表可能不含完整条件；Pd/Pt 有慢动力学假选择性风险（G1 已记）。
