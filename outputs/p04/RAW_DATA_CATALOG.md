# P04 原始数据目录（RAW_DATA_CATALOG）

- 生成时间：2026-11-30
- 版本：`P04-v1.0`（见 [`DATASET_VERSION.json`](DATASET_VERSION.json)）
- 原始文件基线：[`RAW_HASH_MANIFEST.csv`](RAW_HASH_MANIFEST.csv)（17 文件 / 30,660,666 字节 / SHA-256 全量）
- 零修改验证：`scripts/p04_verify.py` T12 → **17/17 raw 文件哈希未变**

---

## 一、总览

| 数据集 | 原始文件 | 行数 | 金属 | 来源数 | 来源 DOI 可解析 | 数据等级 | 质量等级 |
|---|---|---:|---:|---:|---:|---|---|
| **D01** MARIS v1 | `ree_lgD_pH_data_clean.csv` | 764 | 17 | 191 subgroup | **0 / 191（0%）** | 全 **D** | 全 **Q3** |
| **D16** JACS Au 2022 SI | `au2c00122_si_002.xlsx` | 1202 | 14 | 45 refs | **17 / 45（37.8%）** | 全 **B** | 全 **Q1** |
| **合计** | — | **1966** | 17 | — | — | — | — |

> **A/B 级占比（按 Measurement 行数计）**：**B 级 1202/1966 = 61.1%**，**D 级 764/1966 = 38.9%**，A 级 0%。
> **Q1 占比 61.1%**，Q3 占比 38.9%，Q2/Q4 为 0。
>
> 这个分布是本阶段最重要的结论之一：**能进核心训练的 Q1 数据全部来自 D16 一个来源**。
> D01 虽然行数占 39%，但全部是 Q3（作者数字化值）+ D 级（无法回溯原始论文），
> 按 P05 的「核心模型优先 Q1」要求，D01 只能用于方向性交叉验证，不能进主训练集。

---

## 二、逐数据集详情

### D01 — MARIS v1（Mendeley Data）

| 项 | 值 |
|---|---|
| DOI | `10.17632/v2ntys72b6.1` |
| 许可 | **CC BY 4.0**（API `data_licence` 实测） |
| 本地文件 | `datasets/raw/D01/ree_lgD_pH_data_clean.csv` |
| 字节 | 53,507 |
| SHA-256 | `7123e16d716d745ddb1a89776ae9a8629747259a004111ec3bd1614b97745279` |
| 列 | `group_id, subgroup_id, extractant, concentration_M, ree, pH, lg_D, source_ref, confidence, note` |

**结构实测**

| 维度 | 实测值 |
|---|---:|
| 行数 | 764 |
| group_id | 35 |
| subgroup_id | 191 |
| extractant 字符串 | 26 |
| 金属（含 Pm、Sc、Y） | 17 |
| 唯一 pH | 308 |
| 唯一 lg_D | 466 |
| 唯一 source_ref | 640 |
| **concentration_M 缺失** | **92 行（12.0%）** |

**已建库映射**

- `Source`：640 个 `source_ref` 标签，逐条登记
- `Experiment`：191 个（每 subgroup 一条）
- `Condition`：**764 条**（键 = extractant × concentration × pH；每个条件键内恰好只有 1 个金属，这正是严格层 0 对的根源）
- `Measurement`：764 条，全部 `source_grade=D`、`quality_grade=Q3`
- `LigandCombination`：6 条（形如 `EHEHPA (0.5 M) + Cyanex 272 (0.5 M)` 的混合体系）

**来源可追溯性：不可追溯**

`source_ref` 是**图表标签**（`Fig1_Ce_EHEHPA`、`Table2_...`），**不是 DOI**。
640 个唯一标签中，含 DOI 形态的：**0 个**。
MARIS 数据集本身**未提供来源文献列表**。

> 这不是本项目能修复的缺陷。结论：**D01 的全部 764 行都无法回溯到原始论文**，
> 因此 `source_grade` 只能给 D（二次来源）。详见 [`D01_SOURCE_REFS.csv`](D01_SOURCE_REFS.csv)。

**关键缺失（结构性，`MISSINGNESS.csv` 实测）**

| 条件字段 | 缺失率 | 判定 |
|---|---:|---|
| 温度 | **100%** | `ABSENT_STRUCTURAL`（CSV 无此列） |
| 相比 O/A | **100%** | `ABSENT_STRUCTURAL` |
| 离子强度 | **100%** | `ABSENT_STRUCTURAL` |
| 金属初始浓度 | **100%** | `ABSENT_STRUCTURAL` |
| 酸浓度 / 酸类型 / 初始 pH | **100%** | `ABSENT_STRUCTURAL` |
| 萃取剂浓度 | 12.0% | `MISSING_VALUE`（混合物体系浓度写在字符串里） |
| 平衡 pH | 0% | `PRESENT` |

**这直接解释了 P02 的 frozen=false**：温度与相比两列不存在，条件覆盖率无法达 80%。

---

### D16 — JACS Au 2022 SI（R06）

| 项 | 值 |
|---|---|
| 论文 | `10.1021/jacsau.2c00122`，PMC9241157 |
| 许可 | **CC BY 4.0**（Crossref `license` 实测） |
| 本地文件 | `datasets/raw/D16/au2c00122_si_002.xlsx` |
| 字节 | 9,901,597 |
| SHA-256 | `e0e5df5a89f724969147062baa5ad89627173fafe92a8326c1c61578c096cde1` |
| 工作表 | `training set`(1085) / `validation set`(117) / `organic solvents descriptors` / `lanthanides descriptors` / `references`(45) / `new ligands 1-4 as the test set`(56) |
| 列数 | 2293（**前 2048 列为 ECFP 指纹**） |

**条件列完整度（实测，非推断）**

| 条件字段 | 唯一值数 | 高频取值 | 缺失率 |
|---|---:|---|---:|
| 温度 | 5 | 298 K（946 行）、273、295、293、303 | **0%** |
| 相比 solvent a | 5 | 10（842 行）、7、5、9、3 | **0%** |
| 相比 solvent b | 5 | 0（842 行）、3、5、1、7 | **0%** |
| 酸浓度 | 18 | 3 M（328）、1 M（160）、0.1 M（135） | **0%** |
| 配体浓度 | 18 | 100 mM（352）、10、200、50 | **0%** |
| 金属初始浓度 | 12 | 0（272）、0.5、0.01、5 mM | **0%** |
| 平衡 pH | — | — | **100%** `ABSENT_STRUCTURAL` |
| 离子强度 | — | — | **100%** `ABSENT_STRUCTURAL` |
| 酸类型 | — | 列存在但全为 `NOT_SPECIFIED_IN_SI` | 100%（语义缺失） |

**已建库映射**

- `Source`：45（每个 reference 一条）
- `Experiment`：153（键 = ref × 配体指纹 × 配体浓度 × 酸浓度 × 温度 × 相比a × 相比b）
- `Condition`：**153 条**（与 Experiment 一一对应）
- `Measurement`：**1202 条**，全部 `source_grade=B`、`quality_grade=Q1`
- `Ligand`：D16 部分 **93 个 ECFP2048 指纹**分别登记为独立条目（无名称、无 SMILES）

**配体身份问题（必须明示）**

D16 的 93 个配体**只以 2048 位 ECFP 指纹存在**，SI 不含 SMILES、不含名称。
本项目的处理：

1. 每个指纹的 2048 位串做 SHA-256 取前 12 位，作为稳定标识（`ECFP2048:<hash>`）
2. 每个指纹登记为一条独立的 `Ligand` 记录，`composition_status=UNKNOWN`
3. **指纹必须进条件键**——D16_audit 已警告：漏掉指纹会把不同配体混进同一条件键

> 这是本项目**无法解决**的限制：没有结构就无法做 Tanimoto 相似度、无法做 scaffold 拆分、
> 无法与文献配体做同一性判定。P06 以后若要建模，只能把这 93 个指纹当**匿名类别变量**。

**来源 DOI 反查（`D16_REFERENCES.csv`）**

| 状态 | 条数 | 说明 |
|---|---:|---|
| `MATCHED` | **17** | 年 + 首作者姓 + (卷 OR 起页) 三项全过 |
| `AMBIGUOUS` | 2 | 多候选同时通过，**不赋 DOI** |
| `NO_ACCEPTABLE_MATCH` | 24 | 有候选但三项判据未全过 |
| `LOOKUP_ERROR` | 2 | 作者名解析不全，无法检索 |
| **合计** | **45** | **解析率 37.8%** |

反查方法：OpenAlex `filter=publication_year:<年>,raw_author_name.search:<首作者姓>`。
**未使用标题相似度**——ACS 引文串不含完整标题，用标题相似度会全灭（实测 Crossref 路径 0/45）。

> **Crossref 路径失败**：本机 IP 对 `api.crossref.org` 持续返回 429（实测单次 0.7–1.1 s 即 429），
> 45 条 × 6s 退避 = 超过 25 分钟零进度。已如实记录为**环境限制**，
> 不是「Crossref 没有这些文献」。24 条 `NO_ACCEPTABLE_MATCH` 是**待人工复核**，不是「不存在」。

---

## 三、同条件配对（P03 约束 C2 的落地）

[`PAIRS.csv`](PAIRS.csv) / [`PAIRS_D01_APPROX.csv`](PAIRS_D01_APPROX.csv) / [`PAIR_STATS.json`](PAIR_STATS.json)

| 层 | 源 | 配对数 | 条件键 | 可配对条件 | 说明 |
|---|---|---:|---|---:|---|
| **STRICT** | D16 | **5923** | ref × 指纹 × 配体浓度 × 酸浓度 × T × 相比a × 相比b | **101 / 917** | 严格同条件 |
| **STRICT** | D01 | **0** | extractant × conc × pH（每个条件键内只有 1 个金属） | **0 / 764** | 见下 |
| **APPROX** | D01 | **837** | extractant × conc × pH（**跨 subgroup**） | 116 | 仅方向参考 |

### D01 严格层为 0 对——这是源的结构，不是 bug

`scripts/p04_verify.py` **T14** 直接验证：D01 的 **191 个 subgroup 中，191 个内部只有单一金属**。
每个 subgroup 是一条「某金属在某萃取剂下的 pH 序列」。同一 subgroup 内不存在两个金属，
跨金属配对必然跨 subgroup，即跨图/表，条件不再严格相同。

> **这修正了 P02 的一个表述**：P02 报的「D01 有 11 对 Nd/Dy、24 对 Pr/Nd」，
> 用的是跨 subgroup 的降级键。P04 把这个降级层显式命名为 `APPROX_condition` 并**单独落盘**，
> 绝不与 D16 的严格层合并统计。

### D16 严格层的关键数字（可直接供 P05/P06 用）

| 金属对 | 配对数 | logα 中位 | 范围 | \|logα\|≥1 |
|---|---:|---:|---|---:|
| **Nd/Dy** | **78** | −0.214 | [−2.68, +1.98] | **28** |
| **Pr/Nd** | **65** | −0.067 | [−3.00, +0.95] | 1 |
| Tb/Dy | 65 | −0.023 | [−0.70, +0.40] | 0 |
| Sm/Eu | 77 | −0.000 | [−0.51, +0.73] | 0 |
| Er/Ho | 62 | +0.018 | [−0.51, +0.34] | 0 |

> **与 P02 交叉验证一致**：P02 报的 D16 配对数 Nd/Dy=78、Pr/Nd=65 与本次独立重算**逐字吻合**。
>
> **重要观察**：Nd/Dy 是唯一在 D16 严格层有 **28 个 |logα|≥1** 的金属对；
> 其余四个对（含工业痛点的 Pr/Nd）严格层里几乎全部 |logα|<1。
> 这支持 P02 选 Nd/Dy 为 primary，同时说明 **Pr/Nd 作为「hard task」的定位是准确的**——
> 它难，恰恰因为数据里它确实分不开。

### 跨源一致性（58 个共同金属对）

- 方向一致：**46 / 58 = 79.3%**
- 最大分歧：`La/Yb` D01 −5.940 vs D16 −0.452（Δ=5.49）、`Pr/Yb` Δ=3.48、`Ho/Tm` Δ=3.26
- 方向反转：**12 对**，含 `Eu/Nd`（D01 −2.29 vs D16 +0.005）

> 这不是错误，是**「跨源不可合并」的直接量化证据**：
> 同一金属对在不同来源的介质/配体/条件下，连方向都可能相反。
> 因此本项目的所有统计**禁止跨源求平均**（P02 已定的纪律，P04 用 58 个对实测确认）。

---

## 四、九表 Schema 落库情况

`outputs/p04/db/` — 按 P03 v1.1 Schema 逐字段落盘，**外键零违规**

| 表 | 行数 | 说明 |
|---|---:|---|
| `Source` | 685 | D01 **640** 个 source_ref 标签 + D16 **45** 个 reference |
| `Experiment` | 344 | D01 191 个 subgroup + D16 153 个条件组合 |
| `Ligand` | 119 | D01 26 个萃取剂字符串 + D16 93 个 ECFP 指纹 |
| `Metal` | 17 | La–Lu（除 Pm 的部分）+ Y + Sc，三价、Shannon CN6 半径 |
| `Condition` | 917 | D01 764 + D16 153 |
| `Measurement` | **1966** | D01 764 + D16 1202 |
| `Evidence` | 1966 | 与 Measurement **1:1** |
| `TimeSeries` | 0 | **两源均无时间序列数据**（不是遗漏，是源没有） |
| `LigandCombination` | 6 | D01 的混合萃取剂体系 |

**独立核验：14/14 PASS**（[`VERIFY_REPORT.md`](VERIFY_REPORT.md)）

---

## 五、未解决项（如实登记）

| ID | 事项 | 状态 | 能否在项目内解决 |
|---|---|---|---|
| **U-01** | D01 的 640 个 source_ref 无一带 DOI，无法回溯原始论文 | `UNRESOLVED` | **否** — MARIS 未提供来源列表 |
| **U-02** | D16 的 93 个配体无名称/无 SMILES | `BLOCKED` | **否** — SI 本身不含结构 |
| **U-03** | D16 45 条引文中 28 条未解析到 DOI | `PARTIAL`（17 已解析） | **部分** — 需人工逐条核，或等 Crossref 限速解除 |
| **U-04** | D01 无温度/相比/离子强度/金属浓度列 | `ABSENT_STRUCTURAL` | **否** — 源结构 |
| **U-05** | D16 无 pH/离子强度列，酸类型未按行区分 | `ABSENT_STRUCTURAL` | **否** — 源结构 |
| **U-06** | 两源均无删失标记，低于检出可能被记为点值 | `UNRESOLVED` | **否** — 需回原始论文，而 D01 回不去 |
| **U-07** | 51 篇全文 CORE 文献的逐篇数据抽取 | **进行中**（litscout） | **是** |
| **U-08** | 22 篇报告 D 值的文献，第二 Agent 独立复核 | `NOT_STARTED`（依赖 U-07） | **是** |

> **「未找到」≠「不存在」**：U-01/U-03 是「本项目未能获取」，不是「这些文献没有 DOI」。
> 按报告纪律，一律记 `UNRESOLVED` / `PARTIAL` / `BLOCKED`，不写「没有」。

---

## 六、可复现路径

```bash
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
export PYTHONIOENCODING=utf-8

"$PY" scripts/p04_raw_manifest.py    # → RAW_HASH_MANIFEST.csv, FIELD_CHECK.csv
"$PY" scripts/p04_source_doi.py      # → D01_SOURCE_REFS.csv
"$PY" scripts/p04_d16_doi_lookup.py  # → D16_REFERENCES.csv (OpenAlex)
"$PY" scripts/p04_build_db.py        # → db/*.csv (九表), IMPORT_STATS.json
"$PY" scripts/p04_pairs.py           # → PAIRS.csv, PAIRS_D01_APPROX.csv, PAIR_STATS.json
"$PY" scripts/p04_coverage.py        # → SOURCE_COVERAGE.csv, MISSINGNESS.csv, DATASET_VERSION.json
"$PY" scripts/p04_verify.py          # → VERIFY_REPORT.md (14/14 PASS)
```

每个脚本头部都有 7 项口径卡（目的/输入/输出/单位/口径/局限/可复现）。
