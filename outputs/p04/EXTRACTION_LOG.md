# P04 抽取日志（EXTRACTION_LOG）

- 生成时间：2026-11-30
- 覆盖范围：本阶段实际抽取过的每一个数据单元
- 相关文件：[`RAW_DATA_CATALOG.md`](RAW_DATA_CATALOG.md) · [`SOURCE_COVERAGE.csv`](SOURCE_COVERAGE.csv) · [`MISSINGNESS.csv`](MISSINGNESS.csv) · [`VERIFY_REPORT.md`](VERIFY_REPORT.md)

---

## 一、本日志的定位

P04 PROMPT 要求的「逐篇论文 10 步流程」有两个数据来源：

| 路径 | 内容 | 本日志状态 |
|---|---|---|
| **路径 A：已下载的原始表** | D01 MARIS + D16 JACS Au SI | ✅ **已完成**（见 §二） |
| **路径 B：51 篇全文 CORE 文献逐篇抽取** | `outputs/p01/DEEP_REVIEW_EXTRACT.csv` 中 22 篇报 D 值 | ⏳ **进行中**（见 §三） |

**路径 A 是路径 B 的前置**：只有先把已下载的两张原始表按 Schema 落库、把配对规则钉死、
把来源可追溯性量化，路径 B 抽出来的数据才有地方放、才有口径可比。

---

## 二、路径 A：原始表抽取（已完成）

### A-1 D01 MARIS v1

| 步骤 | 动作 | 结果 | 产物 |
|---|---|---|---|
| ① 获取 | 本地已有 `datasets/raw/D01/ree_lgD_pH_data_clean.csv` | 53,507 B，SHA-256 `7123e16d…` | `RAW_HASH_MANIFEST.csv` |
| ② 方法 | 列结构实测 | 10 列，无温度/相比/离子强度/金属浓度列 | `FIELD_CHECK.csv` |
| ③ 配体/金属 | 分组统计 | 26 个 extractant 字符串、17 个金属 | `FIELD_CHECK.csv` |
| ④ 条件 | 逐列唯一值 | 308 个 pH、17 个浓度、92 行浓度缺失 | `MISSINGNESS.csv` |
| ⑤ 数据 | 764 行全部录入 | logD ∈ [−10.79, +6.49] | `db/Measurement.csv` |
| ⑥ 图表定位 | `source_ref` 全部是图表标签 | 640 个唯一标签 | `D01_SOURCE_REFS.csv` |
| ⑦ 派生指标 | 未在源内构造 SF | 见 `PAIRS_D01_APPROX.csv` | `PAIRS_D01_APPROX.csv` |
| ⑧ DOI/页码 | **无 DOI、无页码** | 0/640 含 DOI | `D01_SOURCE_REFS.csv` |
| ⑨ 第二 Agent 复核 | Lead 独立重算 | 14/14 PASS | `VERIFY_REPORT.md` |
| ⑩ Reviewer 决定 | **纳入，降级 D 级** | `source_grade=D`, `quality_grade=Q3` | `db/Measurement.csv` |

**关键判断：为什么给 D 级而不是 B 级**

`source_ref` 形如 `Fig1_Ce_EHEHPA`、`Table1_HBTMPP_ClO4present_La_pH1`。
它是**作者从原始论文图表里数字化时的标签**，不是文献标识符。
MARIS 数据集**没有提供来源文献列表**（这一点已在 `datasets/DATASETS.md` 与 `D01_audit.md` 中确认）。

因此：数据本身可信（作者是领域内团队，CC BY 4.0 公开），但**本项目无法回溯到原始论文核对**。
按 P04 的 A/B/C/D/E 分级定义，这只能是 D 级（二次来源）。
**这不是数据质量差，是「可追溯性」缺失**——两者必须分开报。

**异常值处理：33 行 logD < −6、7 行 logD > 5**

这些行集中在 `HBTMPP (ClO4 present/absent)` 体系，pH 1–2 时 La/Pr 的 logD 低至 −9.76，
pH 4 时 Yb 的 logD 高至 +6.49。**没有剔除，也没有截断**——它们是真实测量值，
只是该体系在这些 pH 下 D 跨越 16 个数量级。记录在案，交给 P05 判断是否影响建模。

### A-2 D16 JACS Au 2022 SI

| 步骤 | 动作 | 结果 | 产物 |
|---|---|---|---|
| ① 获取 | 本地已有 `au2c00122_si_002.xlsx` | 9,901,597 B，SHA-256 `e0e5df5a…` | `RAW_HASH_MANIFEST.csv` |
| ② 方法 | 6 个工作表，2293 列（前 2048 为 ECFP） | training 1085 + validation 117 | `FIELD_CHECK.csv` |
| ③ 配体/金属 | 93 个 ECFP 指纹、14 个镧系 | **无名称、无 SMILES** | `db/Ligand.csv` |
| ④ 条件 | 温度/相比/酸浓度/配体浓度/金属浓度 **全部齐全** | 缺失率 0% | `MISSINGNESS.csv` |
| ⑤ 数据 | 1202 行全部录入 | logD ∈ [−4.00, +3.59] | `db/Measurement.csv` |
| ⑥ 图表定位 | `training set` / `validation set` 工作表 | 逐行标注 | `db/Evidence.csv` |
| ⑦ 派生指标 | 严格同条件配对 | **5923 对** | `PAIRS.csv` |
| ⑧ DOI/页码 | 45 条 references 反查 | **17 条 MATCHED** | `D16_REFERENCES.csv` |
| ⑨ 第二 Agent 复核 | Lead 独立重算 | 14/14 PASS | `VERIFY_REPORT.md` |
| ⑩ Reviewer 决定 | **纳入，B 级 Q1** | `source_grade=B`, `quality_grade=Q1` | `db/Measurement.csv` |

**关键判断：为什么 93 个指纹必须各自成条**

D16 的配体**只有 2048 位 ECFP 指纹**。如果把它们全塌成一个 `UNKNOWN_LIGAND`，
条件键就会把 93 个不同配体混在一起——这正是 `D16_audit.md` 警告过的错误。

处理：每个指纹的 2048 位串做 SHA-256 取前 12 位，作为 `ECFP2048:<hash>` 登记为独立 Ligand。
结果：`Ligand` 表 119 条 = D01 的 26 个萃取剂字符串 + D16 的 93 个指纹。
`Condition` 从 59 条（无指纹键）变为 **153 条**（含指纹键），配对数从 3533 变为 **5923**。

> **如果不加指纹进条件键，会少算 2390 对配对（40%）**。这是一个实测的数量级差异，
> 不是细节。记录在此以防后续阶段重犯。

**DOI 反查：37.8% 是真实上限，不是懒惰**

| 方法 | 结果 | 失败原因 |
|---|---|---|
| Crossref `query.bibliographic` | **0/45** | 判据用标题相似度 → ACS 引文串不含标题 → 全灭 |
| Crossref + 年/卷/页判据 | 后台跑 25 分钟**零进度** | 本机 IP 对 `api.crossref.org` 持续 429（0.7–1.1 s 即拒） |
| **OpenAlex `filter=year,raw_author_name`** | **17/45 MATCHED + 2 AMBIGUOUS** | 有效；剩余 26 条作者名解析不全或文献无 DOI |

**未使用任何宽松判据凑数**。24 条 `NO_ACCEPTABLE_MATCH` 保留候选供人工核，
2 条 `AMBIGUOUS` **明确不赋 DOI**（多候选同时通过年+作者+卷页，无法判定）。

---

## 三、路径 B：22 篇文献逐篇抽取（进行中）

### B-1 待抽取清单

来源：`outputs/p01/DEEP_REVIEW_EXTRACT.csv` 中 `reports_d_values == "YES"` 的 **22 篇**。

| # | DOI | 提到的主要萃取剂 | 全文字符数 |
|---|---|---|---:|
| 1 | `10.1021/acsomega.6c06153` | D2EHPA, Cyanex 272/923, Aliquat 336, HDEHP | 58,112 |
| 2 | `10.1021/acsomega.6c07645` | D2EHPA, P204 | 41,163 |
| 3 | `10.3390/membranes16080268` | D2EHPA, P507, P204, TBP | 115,731 |
| 4 | `10.1021/acsomega.6c07482` | （未提取） | 32,281 |
| 5 | `10.3390/polym18141742` | D2EHPA, P507, P204, Cyanex 923, TODGA | 55,417 |
| 6 | `10.1039/d6sc03531k` | P507, P204 | 61,630 |
| 7 | `10.1021/acs.est.5c16688` | （未提取） | 63,514 |
| 8 | `10.1038/s41598-026-48985-3` | （未提取） | 68,724 |
| 9 | `10.1039/d6sc00975a` | （未提取） | 63,069 |
| 10 | `10.1007/s44211-026-00889-y` | diglycolamide | 39,695 |
| 11 | `10.1021/acssuschemeng.5c11109` | D2EHPA, Cyanex 272/572, TBP, TOPO, TODGA, DGA | 64,665 |
| 12 | `10.3390/membranes16020069` | D2EHPA, PC88A, P507, Cyanex 272, TBP, TOPO, TODGA, DGA | 107,184 |
| 13 | `10.55730/1300-0527.3745` | D2EHPA, P507, Cyanex 923, TBP, TOPO | 32,579 |
| 14 | `10.1021/acs.iecr.5c02137` | D2EHPA, Cyanex 272/923/572, TBP, TOPO, TODGA | 85,332 |
| 15 | `10.1038/s42004-025-01668-y` | TBP, TODGA, DGA | 80,474 |
| 16 | `10.3390/membranes15070188` | D2EHPA, P204, Cyanex 272, TBP, malonamide, HDEHP | 65,315 |
| 17 | `10.1038/s42004-025-01565-4` | Cyanex 572, DGA | 74,357 |
| 18 | `10.1039/d4ra08474h` | D2EHPA, PC88A, Cyanex 272/301/923, TBP, Aliquat | 44,687 |
| 19 | `10.1039/d4gc01089b` | TBP, TOPO | 25,091 |
| 20 | `10.1039/d4sc05061d` | TOPO, TODGA, DMDOHEMA, malonamide, DGA | 43,573 |
| 21 | `10.1021/acsomega.4c06091` | TBP, TODGA, DMDOHEMA, DGA | 57,451 |
| 22 | `10.3390/ma17112648` | D2EHPA | 27,282 |

### B-2 执行方式

- 执行人：`litscout`（P01 阶段的文献审计人）
- 每篇一个 JSON：`outputs/p04/extract/<ref_no>_<doi_suffix>.json`
- **不直接产出 CSV**——P01 阶段 `LITERATURE_DATABASE.csv` / `DEEP_REVIEW.csv` 因未加引号被破坏
  （30 列头 vs 27–35 列数据行，只有 5/39 与 5/37 行可用），已全部作废重建。
  P04 的 CSV 一律由 Lead 用 `csv.QUOTE_ALL` 统一组装。

### B-3 已知环境障碍（实测，非推测）

| 障碍 | 实测证据 | 应对 |
|---|---|---|
| Europe PMC `fullTextXML` 极慢 | 单篇 `PMC13756713` 返回 120,691 B 耗时 **56.1 s**；20 s timeout 必然失败 | timeout 设 90 s，失败 2 次后降级 `ABSTRACT_ONLY` |
| Europe PMC 偶发 13 s 超时 | 2026-11-30 12:18 批量测试全部 13.0–13.1 s 超时 | 同上 |
| 部分 SI 被 Cloudflare 403 | D02 论文 SI 实测 403 | 标 `BLOCKED_CF`，不绕 |

### B-4 抽取的硬约束（违反即整批作废）

1. **绝不编造数值**——每条 D/logD 必须能定位到具体图表行列
2. **不把摘要里的「我们报道了 X」当数据**——摘要说 SF=27 但没有逐金属 D 的，不凭空造
3. **区分实测与拟合**——「line fit」「slope analysis」「DFT」「predicted」→ `derived_only: true`
4. **不绕付费墙**——403/CF 标 `BLOCKED`
5. **`records: []` 是完全可接受的答案**——0 条不扣分，编 1 条整批作废

---

## 四、抽取结果统计（路径 A）

| 指标 | D01 | D16 | 合计 |
|---|---:|---:|---:|
| 原始行数 | 764 | 1202 | **1966** |
| 成功录入 Measurement | 764 | 1202 | **1966** |
| 录入失败/丢弃 | **0** | **0** | **0** |
| `source_grade=A` | 0 | 0 | **0** |
| `source_grade=B` | 0 | 1202 | 1202（61.1%） |
| `source_grade=D` | 764 | 0 | 764（38.9%） |
| `quality_grade=Q1` | 0 | 1202 | 1202（61.1%） |
| `quality_grade=Q3` | 764 | 0 | 764（38.9%） |
| 来源可解析 DOI | 0/640 | 17/45 | 17/685（2.5%） |
| 严格同条件配对 | **0** | **5923** | 5923 |
| 降级配对（仅方向参考） | 837 | — | 837 |

**「录入失败/丢弃 = 0」的含义**：两源的每一行原始数据都进了库，没有一行被静默丢弃。
缺失的是**条件字段**（温度、相比等），不是**数据行**。这两个概念不能混。

---

## 五、本阶段未能完成的事项

| ID | 事项 | 原因 | 归类 |
|---|---|---|---|
| **E-01** | 22 篇文献的逐篇 JSON 抽取 | 执行中；Europe PMC 单篇 56 s | `IN_PROGRESS` |
| **E-02** | 22 篇抽取结果的第二 Agent 复核 | 依赖 E-01 | `BLOCKED_BY_E01` |
| **E-03** | D16 剩余 28 条引文的 DOI | Crossref 429 限速；OpenAlex 作者名解析不全 | `PARTIAL` |
| **E-04** | D01 的原始论文 DOI | MARIS 未提供来源列表 | `UNRESOLVED`（项目内不可解） |
| **E-05** | D16 配体的 SMILES/名称 | SI 不含结构信息 | `BLOCKED`（项目内不可解） |
| **E-06** | 删失标记 | 两源均无 | `UNRESOLVED`（D01 回不去原文） |

> 按报告纪律：**「未找到」≠「不存在」**。E-03/E-04/E-05/E-06 全部是「本项目未能获取」，
> 不是「这些数据不存在」。E-01/E-02 是进行中，不是失败。

---

## 六、可复现

```bash
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
export PYTHONIOENCODING=utf-8
"$PY" scripts/p04_raw_manifest.py
"$PY" scripts/p04_source_doi.py
"$PY" scripts/p04_d16_doi_lookup.py
"$PY" scripts/p04_build_db.py
"$PY" scripts/p04_pairs.py
"$PY" scripts/p04_coverage.py
"$PY" scripts/p04_verify.py
```
