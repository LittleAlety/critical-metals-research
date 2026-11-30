# C218 — External Validation Report

**STATUS:** PROPOSAL/REPORT — 未经用户批准，不执行实验

**Date:** 2026-11-30  
**Objective:** 检验结构—条件规律能否在**独立来源、新骨架和真实竞争进料**中成立。

---

## §0 一句话结论

> **独立来源可及性极低；新骨架 matched pair 在二酰胺中不存在、在磷系 Cyanex 272/301/302 中存在但 302 定量数据缺失；真实竞争进料未找到任何四值齐备的数据。**

---

## §1 独立来源（T2）

### 1.1 检索范围

- 检索策略：Europe PMC、OpenAlex、Crossref、Web of Science 等效检索
- 检索词：`Nd/Dy separation`、`Cyanex 272/301/302 lanthanide`、`distribution coefficient lanthanide`
- 时间范围：2016–2026（与 D16 同期）

### 1.2 候选来源统计

| 指标 | 数量 |
|------|------|
| 候选 DOI | 11（见 `EXTERNAL_SOURCES.csv`） |
| OA 候选 | 4 |
| 拿到全文（PDF/XML） | 2（Basualto 2013 扫描 PDF、Hanada 2024 OA XML） |
| 拿到**结构化数据**（逐金属 D/logD） | **0** |

### 1.3 详细表格

| doi | 标题 | 年 | OA | 拿到什么 | data_obtained |
|-----|------|----|----|----------|---------------|
| `10.2139/ssrn.6838143` | Additive-Free Nd-Dy Separation in Ethanol-Water System | 2026 | OA (SSRN) | 摘要/C Crossref 元数据 | NO — precipitation-based, not LLE |
| `10.1039/d4gc01089b` | Hanada 2024 DES | 2024 | OA (Europe PMC) | PMC13725688 XML | NO — SF only, no per-metal D |
| `10.4067/S0717-97072013000200032` | Basualto 2013 Cyanex 272/301 | 2013 | OA (scielo.conicyt.cl) | 4.3 MB scanned PDF | NO — no text layer |
| `10.1039/d5ra06902e` | RSC Adv 2026 DTPhos impurities | 2026 | OA (Europe PMC) | PMC12766893 XML | NO — Mn/Co/Ni/Zn, not REE |
| `10.1016/j.seppur.2017.09.062` | Nd/Dy from waste magnets | 2017 | BLOCKED | — | NO |
| `10.1016/j.mineng.2017.12.018` | Nd/Dy from nitrate solutions | 2018 | BLOCKED | — | NO |
| `10.1021/acs.jpcb.6b09450` | Selective crystallization Nd/Dy | 2016 | BLOCKED | — | NO |

### 1.4 关键事实

- **D16 是 `10.1021/jacsau.2c00122`，目前仍无第二个独立来源能提供同口径 logα。**
- 唯一 OA 的 Nd/Dy 相关论文（SSRN 6838143）是沉淀法，非液液萃取。
- Hanada 2024 虽 OA，但报告 E% 和 SF，无逐金属 D。
- Basualto 2013 有 Cyanex 272 vs 301 同篇对照，但 PDF 为扫描件，无数值可提取。

---

## §2 新骨架（T1）

### 2.1 二酰胺家族：化学不可行

**目标：** 寻找 malonamide 桥上的单原子替换（`−CH₂−` → `−O−`）

**结构分析：**

```
Malonamide (MA):           R₂N−CO−CH₂−CO−NR₂
DOODA (chain extension):   R₂N−CO−CH₂−O−CH₂−CO−NR₂
Anhydride (hypothetical):  R₂N−CO−O−CO−NR₂
```

**结论：**
- **MA → DOODA** 是**链延长**（insert `−CH₂−O−`），MW diff = **+30.026**，rot diff = +2
  - 候选：Narita 2004 (`10.1081/sei-120030389`)，但 Taylor & Francis 付费墙
- **MA → 酸酐** 是单原子替换（`−CH₂−` → `−O−`），MW diff = **+1.97**
  - **化学上不存在**：`R₂N−CO−O−CO−NR₂` 是酸酐，在水-酸体系中水解，无法作为稳定萃取剂

**引用：** `SOURCE_NOTES/T1b_matched_pair_correction.md`

### 2.2 磷系 Cyanex：唯一可行系列

**候选系列：**

| 商品名 | 结构 | MW | rot | 给体集 |
|--------|------|----|-----|--------|
| Cyanex 272 | `R₂P(=O)OH` | 290.43 | 6 | {O,O} |
| Cyanex 302 | `R₂P(=O)SH` | 306.50 | 6 | {O,S} |
| Cyanex 301 | `R₂P(=S)SH` | 322.56 | 6 | {S,S} |

**优势：**
- 同 R 基（bis(2,4,4-trimethylpentyl)）
- 同 rot count（6）
- 单变量 O→S 递进

**同篇对照论文：**

| DOI | 272+301 | +302 | 金属 | 数据 | 状态 |
|-----|---------|------|------|------|-------|
| `10.4067/S0717-97072013000200032` | ✅ | ❌ | La, Ce, Pr, Nd | 扫描 PDF | OA_OBTAINED_BUT_SCANNED |
| `10.1080/07366299608918355` | ✅ | ❌ | Am, Eu, La, Nd | SF reported | BLOCKED |
| `10.1524/ract.2002.90.4_2002.205` | ✅ | ✅ | **Sm, Eu** | D values | **BLOCKED (关键缺口)** |
| `10.1039/c5cp03100a` | ✅ | ❌ | Eu, Am, Cm | Computational | BLOCKED |

### 2.3 关键缺口

**Cyanex 302（{O,S} 中间点）的定量稀土萃取数据在可及文献中缺失。**

- Jensen 2002 是**唯一**含 272/301/302 三配体同篇对照的论文
- 但仅测 Sm、Eu（非 Nd/Dy），且为 Radiochimica Acta 付费墙
- OpenAlex 检查：OA=False，无 OA 副本

**引用：** `CYANEX_SOURCES.csv`、`BLOCKED_LOG.md` §「Critical Gap」

---

## §3 真实竞争进料（T3）

### 3.1 T3 判据（Single_Mixed_Match）

同一篇论文必须同时报告：
1. **D_A(single)** — 金属 A 单独存在时的分布系数
2. **D_B(single)** — 金属 B 单独存在时的分布系数
3. **D_A(mixed)** — A、B 同时存在时金属 A 的分布系数
4. **D_B(mixed)** — A、B 同时存在时金属 B 的分布系数

**四值齐备才能算 `single_mixed_match`。**

### 3.2 检索结果

| 候选 | 状态 | 原因 |
|------|------|------|
| Hanada 2024 (`10.1039/d4gc01089b`) | NOT_FOUND | DES 体系，报告 E% 和 SF，无 single-vs-mixed 四值 |
| Shapiro 2026 (`10.1021/acs.inorgchem.5c03477`) | NOT_FOUND | 配位化学/晶体学研究，非萃取实验 |
| P04 路径 B 22 篇 | NOT_FOUND | 0 篇含四值齐备数据 |

### 3.3 结论

> **混合进料效应目前完全无数据支撑。**

C212 已证 `single_mixed_matches = 0`，本次 C218 扩展检索（Cyanex 系列、DES、沉淀法）也未找到任何满足判据的论文。

---

## §4 对 C217 结论的呼应

### 4.1 C217 关键发现

C217 已证：**条件信息跨来源不可迁移**
- 5/31 来源外推
- 外推来源 MAE 恶化 0.834 vs 非外推 0.023
- r = 0.707

### 4.2 逻辑链条

```
C217: 跨来源条件规律不可迁移（MAE 恶化 0.834）
    ↓
C218: 寻找独立来源验证结构—条件规律
    ↓
C218 结果: 独立来源几乎不可及（0/11 拿到结构化数据）
    ↓
结论: 「从文献汇总数据学条件规律」这条路本身有结构性上限
```

### 4.3 这正是 C218 要设计受控新实验的理由

- **独立来源**：付费墙 + 扫描件 + 格式不兼容 = 无法获取
- **新骨架**：二酰胺化学不可行；磷系 302 数据缺失
- **真实竞争进料**：完全无数据

**因此，受控新实验不是「锦上添花」，而是「唯一出路」。**

---

## §5 数据缺口清单

| 缺口 | 影响 | 能否补 | 怎么补 |
|------|------|--------|--------|
| **独立外部来源** | 无法做真外部验证 | 需作者提供数据 | 联系 Narita 2004、Basualto 2013、Zhu 1996 作者 |
| **Cyanex 302 定量数据** | 三点递进退化为两点 | 需新实验 | 测 Sm/Eu/Nd/Dy 的 D 值 |
| **混合进料数据** | 竞争效应完全未知 | 需新实验 | 单金属 vs 混合金属同条件对比 |
| **酸类型（D16 全缺）** | 条件模型无法用酸类型 | 不可补 | 原始 SI 无酸类型信息 |
| **22/45 来源金属浓度缺失** | 负载效应不可估 | 不可补 | 原始文献未报告 |

---

## §6 方法学附录

### 6.1 SciELO OA 访问技巧

**问题：** `scielo.cl` 常返回 403 Forbidden。

**解决方案：** 使用 legacy 域名 `scielo.conicyt.cl`

```bash
# 失败
https://scielo.cl/pdf/jcchems/v58n2/art32.pdf → 403

# 成功
https://scielo.conicyt.cl/pdf/jcchems/v58n2/art32.pdf → 200, 4.3 MB PDF
```

**注意：** 这是官方旧域名，不是镜像或绕过，合规可用。

### 6.2 Europe PMC fullTextXML 超时处理

```bash
# web_fetch 30s 超时，改用 curl
curl -s "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC{PMCID}/fullTextXML" \
  -o outputs/c218/fulltext/PMC{PMCID}.xml --max-time 90
```

**实测耗时：** 8–64 秒/篇。

### 6.3 Crossref 429 问题

本机持续触发 Crossref 429（Too Many Requests）。

**替代方案：** OpenAlex API

```bash
curl -s "https://api.openalex.org/works/https://doi.org/{DOI}" | python -c "
import json,sys; d=json.load(sys.stdin)
print('OA:', d.get('open_access', {}).get('is_oa'))
print('PDF:', d.get('open_access', {}).get('pdf_url'))
"
```

**Caveat：** OpenAlex 可能标记 OA=True 但不提供 PDF URL（metadata-only）。

### 6.4 扫描件 PDF 处理

**问题：** 部分 OA PDF 是扫描图像，无文本层。

**诊断：**
```bash
pdftotext -layout scanned.pdf → 357 bytes（仅页眉）
pdfimages scanned.pdf → 11 JPEG 流（提取后损坏）
```

**解决方案：**
- OCR（Tesseract 等）
- 或联系作者获取原始数据文件

**状态区分：**
- `页面可访问`：HTML 页面可打开
- `PDF 已下载`：文件在磁盘上
- `文本可解析`：`pdftotext` 输出 >1 KB
- `数据已结构化`：提取出逐金属 D/SF 数值

---

## 引用文件

- `outputs/c218/EXTERNAL_SOURCES.csv` — 11 个候选 DOI
- `outputs/c218/CYANEX_SOURCES.csv` — 7 个 Cyanex 候选
- `outputs/c218/BLOCKED_LOG.md` — 付费墙与关键缺口
- `outputs/c218/CYANEX_NOTES/` — 逐篇分析
- `outputs/c218/SOURCE_NOTES/` — 化学修正与判据
- `outputs/p01/DEEP_REVIEW_EXTRACT.csv` — P04 路径 B 输入

---

## 签署

**Lead Agent:** 2026-11-30  
**Status:** FINAL — 未经用户批准，不执行实验
