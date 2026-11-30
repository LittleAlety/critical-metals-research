# C213 — 定向数据获取报告（TARGETED_DATA_ACQUISITION）

- 阶段：v2.1 第一波 / C213（P0）
- 日期：2026-11-30
- 交付：[`TARGETED_DATA_ACQUISITION.csv`](TARGETED_DATA_ACQUISITION.csv)（54 条）· [`ATTEMPT_LOG.csv`](ATTEMPT_LOG.csv)（42 条）· [`BLOCKED_ACCESS_LOG.md`](BLOCKED_ACCESS_LOG.md) · [`GAP_ANALYSIS.md`](GAP_ANALYSIS.md) · [`SOURCE_NOTES/`](SOURCE_NOTES/)（6 个缺口各一份）
- 脚本：`scripts/c213_targeted.py` · `scripts/c213_attempt_fetch.py`

---

## 0. 结论摘要（先说不利结果）

> **本次定向获取没有为任何缺口拿到新的可用数据。**
>
> 六个缺口里：**4 个 NOT_SATISFIED，2 个 PARTIAL（本就部分满足），0 个 SATISFIED**。
>
> 检索命中 54 条，其中 42 条 OA 候选，**实际抓取成功仅 2 篇**，且这 2 篇的逐金属表
> 与醚氧缺口**无关**（一篇是 RNA 适配体、一篇是配位键长/振动频率）。

| 缺口 | 描述 | 状态 | 变化 |
|---|---|---|---|
| **G1** | 无醚 O 给体酰胺的独立实验数据 | **NOT_SATISFIED** | 无变化 |
| **G2** | DOODA / 二酰胺 / 单酰胺 与 DGA 对照 | **PARTIAL** | 无变化 |
| **G3** | 桥接醚 vs 侧链醚 | **NOT_SATISFIED** | 无变化 |
| **G4** | 1/2/3 个醚氧的匹配系列 | **NOT_SATISFIED** | 无变化 |
| **G5** | 同配体多酸度 / 多配体浓度系列 | **PARTIAL** | 无变化 |
| **G6** | 同一真实混合 feed 的单/混合四值 | **NOT_SATISFIED** | 无变化 |

**这不是失败，是必须如实记录的负面结果。** 按 v2.1 红线：
「没有证据」不等于「证明相反」；「本次未获取」不等于「不存在」。

---

## 1. 缺口判定的实证依据（不是凭印象）

### 1.1 现有资产实测盘点

| 资产 | 记录数 | DOI 数 | source_group 数 |
|---|---:|---:|---:|
| pilot | 146 | **4** | 4 |
| CRST 新 D | 346 | **1**（Afonin 2024） | 1 |
| D16 | 1202 | 45（17 可解析） | — |

### 1.2 pilot 的配体全清单（6 个）

| 配体 | n | 家族 | 是否含醚氧 |
|---|---:|---|---|
| `TOMANO3+TBP` | 34 | ionic+neutral blend | 混合体系 |
| `D2EHPA` | 32 | acidic organophosphorus | 无醚 |
| `DMDODGA` | 30 | DGA | **含醚**（DGA 骨架） |
| `TODGA` | 20 | DGA | **含醚** |
| `DDHPA` | 16 | acidic organophosphorus | 无醚 |
| `DGA-LII` | 14 | DGA | **含醚** |

> **关键发现：pilot 的酰胺类配体 100% 是 DGA 骨架，全部含醚氧。**
> 因此 **G1（无醚 O 酰胺）在现有资产中完全不存在** —— 这独立确认了 W54 的判断。
>
> 唯一"无醚"的是 D2EHPA / DDHPA，但它们是**酸性有机磷**，不是 O 给体酰胺，
> **不能用来验证 H_ether**。

### 1.3 为什么 G2 是 PARTIAL 而不是 SATISFIED

pilot 有 `DMDODGA`、`TODGA`、`DGA-LII` 三个 DGA，但：
- 没有 **DOODA**（二氧杂二酰胺）
- 没有**单酰胺**
- 没有**二酰胺**（malonamide）

三个 DGA 之间只能做"同骨架不同取代基"的对照，**不能做"有醚 vs 无醚"的对照**。

### 1.4 为什么 G5 是 PARTIAL

CRST 的 346 条新 D 有 4 种配方浓度 × 35 条条件行，但：
- 酸度覆盖不全（部分 pH 未知）
- 每个 (配体, 金属) 组合的酸度点数不足以画响应曲线

---

## 2. 定向检索结果

### 2.1 检索式与命中

| 缺口 | 检索式数 | 去重命中 |
|---|---:|---:|
| G1 | 3 | 13 |
| G2 | 3 | 10 |
| G3 | 2 | 8 |
| G4 | 2 | 8 |
| G5 | 2 | 10 |
| G6 | 2 | 5 |
| **合计** | **14** | **54** |

### 2.2 真实获取尝试（`ATTEMPT_LOG.csv`，42 条）

| 状态 | n | 含义 |
|---|---:|---|
| `NO_PMCID` | **33** | 不在 Europe PMC，**无法通过 OA 渠道获取**（不等于不存在） |
| `CACHED` | 6 | 之前已缓存 |
| `OK`（新抓取） | **2** | 真正新下载成功 |
| `HTTP_500` | 1 | Europe PMC 服务端错误 |

### 2.3 抓到的 2 篇 + 6 篇缓存，逐金属表扫描

| DOI | PMCID | 表数 | 逐金属表 | 判定 | 表题 |
|---|---|---:|---:|---|---|
| `10.1039/d0ra05182a` | PMC9055307 | 3 | 1 | HAS_PER_METAL | "SF values for extraction by 3a and 3b solutions in F-3" |
| `10.1073/pnas.2410926121` | PMC11551332 | 1 | 1 | HAS_PER_METAL | "Separation factors for LanD–E75Q/E78A…" |
| `10.3390/molecules27123811` | PMC9228681 | 3 | 2 | HAS_PER_METAL | "bond distances and C≡N stretching frequencies" |
| `10.1021/acscentsci.8b00223` | — | 0 | 0 | NO_TABLE | — |
| `10.1021/jacsau.4c00770` | — | 0 | 0 | NO_TABLE | — |
| `10.1038/s41586-023-05840-z` | — | 0 | 0 | NO_TABLE | — |
| `10.1039/c7cs00033b` | — | 1 | 0 | TABLES_NO_METAL | — |

### 2.4 三篇"有逐金属表"的，逐条判定

| DOI | 为什么**不能**用于 H_ether |
|---|---|
| `10.1039/d0ra05182a` | 是 **Cyanex 272 型离子液体**的 SF 表（此前 P04 已抽取过同一篇的 12 条 SF，见 `LITERATURE_RECORDS.csv` R13），**不是无醚酰胺** |
| `10.1073/pnas.2410926121` | 是 **LanD 蛋白/RNA 适配体**的分离因子，**生物体系，不是溶剂萃取** |
| `10.3390/molecules27123811` | 是**键长与 C≡N 振动频率**，属谱学表征，**不是萃取 D/SF** |

**结论：42 条尝试中，0 条能为六个缺口提供新的可用数据。**

---

## 3. 为什么拿不到（分类归因，不是笼统的"没有"）

| 归因 | 条数 | 说明 |
|---|---:|---|
| `NO_PMCID` / `NOT_IN_EPMC` | 33 | 这些期刊（Hydrometallurgy、Sep. Purif. Technol.、Solvent Extr. Ion Exch.、J. Radioanal. Nucl. Chem.、Anal. Sci. 等）**不在 Europe PMC 收录范围**。它们可能在出版商 OA 下可读，但需要逐篇走出版商站点 |
| `HTTP_500` | 1 | Europe PMC 服务端错误，非数据缺失 |
| 有表但非萃取数据 | 3 | 生物/谱学/离子液体，与缺口不匹配 |
| 无表结构 | 4 | 数据在图中 |

### 3.1 环境级受阻（跨阶段）

| 资源 | 现象 | 实测 | 处理 |
|---|---|---|---|
| `api.crossref.org` | 持续 HTTP 429 | 0.7–1.1 s 即拒；45 条查询 25 分钟零进度 | 改用 OpenAlex |
| Europe PMC `fullTextXML` | 单篇 8–64 s | 实测 120,691 B 耗时 56.1 s；2 篇 HTTP_500 | timeout 90 s + 磁盘缓存 |
| **LBNL SAFE** | **LOGIN_REQUIRED** | CRST `target_sources.csv` S02 记录 | **不绕过**，标 BLOCKED |

> **S02（LBNL SAFE）是最大的潜在数据源**：CRST 记录它含 **18,388 条记录、324 个萃取剂、41 个金属**。
> 但它需要登录。按 v2.1 红线「付费墙/登录墙如实 BLOCKED，不绕过」，
> **本次没有尝试获取，记为 BLOCKED，需用户授权或机构访问**。

---

## 4. 这对项目意味着什么

### 4.1 H_ether 的可检验性进一步收窄

| 半边 | 数据来源 | 独立来源数 | 状态 |
|---|---|---:|---|
| 有醚 → 重稀土 | R06/D16（93 配体中大部分含醚） | 1（D16） | 有数据但**单一来源** |
| **无醚 → 轻稀土** | **无** | **0** | **完全缺失** |

**G1 无法通过本次定向获取解决。** 这意味着：
- W54 的结论（「无醚半边只有 R06 一个来源」）在 C213 之后**仍然成立**
- **Gate G-B（机制可区分性）当前不满足** —— 没有 matched ligand series 可以区分醚氧与柔性

### 4.2 对 C215 预注册的直接影响

必须在预注册里明确写出：

1. **H1（醚氧主效应）的主检验只能做"有醚内部"的比较**，不能做"有醚 vs 无醚"
2. **失败标准**：若无法获得无醚 O 酰胺数据，H1 的结论上限是「在有醚子集内，醚氧数目/位置与选择性相关」，**不得外推到无醚**
3. **不得**用 D2EHPA/DDHPA（酸性磷）冒充"无醚酰胺"—— 它们是不同化学类

### 4.3 对 Gate G-A 的影响

C213 的验收标准是「每条记录可定位、数据获取状态真实、未将论文数等同数据数、未绕过访问控制」。

| 验收项 | 状态 |
|---|---|
| 每条记录可定位 | ✅ 54 条均有 DOI + 检索式 |
| 数据获取状态真实 | ✅ `data_obtained` 全部为 `NO`，无一虚报 |
| 未将论文数等同数据数 | ✅ §2.4 明确 0 条可用 |
| 未绕过访问控制 | ✅ SAFE 标 BLOCKED |

**C213 本身 PASS**（流程与诚实性），但**产出为 0 条新数据**（事实）。

---

## 5. 下一步建议（需用户决策）

| 选项 | 成本 | 可能收益 | 风险 |
|---|---|---|---|
| **A. 申请 LBNL SAFE 访问** | 机构权限/时间 | **可能一次性解决 G1/G3/G4/G6**（18,388 条） | 需授权；不确定是否含无醚酰胺 |
| B. 逐篇走出版商 OA 站点 | 高（33 篇 × 手动） | 中（多数是酸性磷/离子液体，非酰胺） | 多数仍需订阅 |
| C. 联系原文作者索取 SI | 高（多轮） | 低-中 | 无响应风险 |
| D. **接受缺口，改为边界研究** | 低 | 高（v2.1 的 stop/pivot 规则已允许） | 结论范围收窄，但诚实 |

> **v2.1 的 Stop/pivot 规则**明确写着：
> 「如果新数据无法提供结构/条件重叠，停止因果语言，改为边界研究。」
>
> 当前 C213 的结果**正好触发这条规则**。建议在 C215 预注册中把研究定位从
> 「检验醚氧因果效应」调整为「在有醚 O 酰胺子集内刻画选择性的可迁移边界」。

---

## 6. 可复现

```bash
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
export PYTHONIOENCODING=utf-8
"$PY" scripts/c213_targeted.py        # → TARGETED_DATA_ACQUISITION.csv, GAP_ANALYSIS.md, BLOCKED_ACCESS_LOG.md
"$PY" scripts/c213_attempt_fetch.py   # → ATTEMPT_LOG.csv, fulltext/*.xml
```
