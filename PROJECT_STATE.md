# Project state

> **2026-11-30 重大更新**：项目已切换到 **v2.1 增量接管**（交接包 `Critical-Metals-Research-v2.1-Handoff-2026-11-30.zip`）。
> v1.0 Master Plan 的 P00–P04 作为历史基线保留，**不推倒重来**，但 P04 的若干结论已被 C210/C211 修正（见下）。
> 新的研究框架：**Condition-Aware, Coordination-Informed Selectivity and Robust Screening for Rare-Earth Extraction**。


## C215 预注册（2026-11-30，已冻结）

> Gate G-A 通过后进入。**核心产出是一个否定性判定**：H1 在 D16 内部不可识别。

| 交付物 | 状态 |
|---|---|
| `STATISTICAL_ANALYSIS_PLAN.md` | ✅ 已冻结（含 §0.1 重大修正） |
| `HYPOTHESIS_REGISTRY.csv` | ✅ 5 条假设 |
| `SPLIT_MANIFEST.json` | ✅ 主拆分 = L3 leave-reference-out，随机拆分禁用 |
| `GROUP_BALANCE.csv` | ✅ 分组平衡量化 |
| `IDENTIFIABILITY_CHECK.md` | ✅ **决定性证据** |
| `PREREGISTRATION_FREEZE.json` | ✅ 4 个产出哈希已锁 |

### 第一步：暴露分组（好消息）

用 D16 自带 RDKit 描述符（**不从 ECFP 反推结构**）：

| 组 | ECFP 类 | 行数 |
|---|---:|---:|
| 含醚酰胺 `fr_amide>0 & fr_ether>0` | 32 | 489 |
| **无醚酰胺 `fr_amide>0 & fr_ether==0`** | **38** | **509** |

**无醚对照组在 D16 内部存在且不小。** 这修正了「无醚数据完全缺失」的直觉判断
（W54 说的是「独立外部来源」缺失，与本轮内部对照不矛盾）。

### 第二步：可识别性检查（坏消息，决定性）

| 金属对 | 酰胺对 | 来源 | **同时含两组的来源** | 内 pair | 可估? |
|---|---:|---:|---:|---:|---|
| **Nd/Dy** | 55 | 18 | **1** | **2** | ❌ |
| Eu/Gd | 50 | 18 | 1 | 2 | ❌ |
| Sm/Eu | 51 | 18 | 1 | 2 | ❌ |
| Pr/Nd | 39 | 15 | 1 | 2 | ❌ |
| Tb/Dy | 44 | 16 | 1 | 2 | ❌ |

**`H1_NOT_IDENTIFIABLE_WITHIN_SOURCE`**

> 含醚酰胺与无醚酰胺在 D16 里**几乎从不在同一篇文献中同时出现**。
> 唯一同时含两组的是 `ref=5`，只有 2 对。
> ⇒ **不是样本量不够，是「对比本身不存在」。**

### 第三步：主终点降级

原定 M5（来源固定效应）作废 → 改为**来源级生态关联（EXPLORATORY）**，
n = 18 个来源，每份结果必须随附「无法分离醚氧与来源身份/配体家族/酸体系」。

### C216 判定：不启动

Gate G-B（机制可区分性）不满足：无 matched linker series，93 类全无结构。
**强行做 DFT = 「用计算证明假说」，v2.1 明确禁止。**

---

## P01 结构修复（Lead 自主裁决，2026-11-30）

> 用户授权「少量修正与少量自主裁决」，Lead 直接修复了 P01 两个结构性损坏的 CSV。

| 文件 | 修复前 | 修复后 |
|---|---|---|
| `LITERATURE_DATABASE.csv` | 45 行，**8/45 列数正确（17.8%）** | **42 行，42/42 列数正确** |
| `DEEP_REVIEW.csv` | 27 行，25/27 列数正确 | **25 行，25/25 列数正确** |
| `LITERATURE_MATRIX.csv` | 44 行（与 DATABASE 不同步） | **42 行，与 DATABASE 完全同步** |

**自检结果：17/17 PASS**（`outputs/p01/P01_SELFCHECK.md`）

### 三项自主裁决

| 裁决 | 依据 |
|---|---|
| **保留 P041、P043、P044** | OpenAlex 实测：`10.3390/ma19194242`、`10.1155/tswj/8446347`、`10.1021/acsomega.6c06153` 均返回真实标题。此前「删除」的声称是错的 |
| **删除 P038、P039、P045** | 分别与 P016、P032、P031 **DOI 完全相同**，属重复条目而非假 DOI |
| **完整度分三口径报告** | 书目 8 字段 **85.4%**（达标）；深审 4 字段 64.3%；条件类 18 字段属 P04 职责，索引阶段不该强求 |

### 损坏的根因（已写进脚本注释）

标题里含未加引号的逗号（`1,202`、`1,10-Phenanthroline-2,9-Diamide`），
配合 `csv.QUOTE_MINIMAL` 导致整行错位。修复脚本统一使用 `csv.QUOTE_ALL`，
并在落盘后立即跑列数断言。

---

## v2.1 第一波状态（C210–C214）

| 阶段 | 状态 | 关键结果 |
|---|---|---|
| **阶段 0** 冻结 | ✅ | 本地 HEAD `61ff982`，远端 main `1afae01`；两包 SHA256 已记录 |
| **C210** 字段语义审计 | ✅ 自检 10/10 | **发现 6 项 P0 缺陷**，含 1 项此前未察觉的 off-by-one |
| **C211** 配对重建 | ✅ 自检 12/12 | 5,923 → **6,170 对**；三层：STRICT_SINGLE_PROXY 4,761 / METADATA_MATCHED 1,309 / INVALID 100；**STRICT_MIXTURE = 0** |
| **C212** 数据包整合 | ✅ | 3 组文件哈希相同；146/146 记录级重复；**492 = 146 + 346 逐条成立** |
| **C213** 定向获取 | ✅ 流程 PASS | **0 条新数据**（如实报告）；6 个缺口 4 个 NOT_SATISFIED |
| **C214** 配体身份 | ✅ | 124 条注册；93 个 D16 指纹全部 `UNRESOLVED_STRUCTURAL`；C4 违反 0 |
| **Gate G-A** | ✅ **PASS** | reviewer 五阶段全 PASS；**C215 可解锁（带 4 项强制条件）** |

### C210 发现的 6 项 P0 缺陷

| ID | 缺陷 | 影响 |
|---|---|---|
| **R-01** | `volume ratio of solvent a/b` 被误当 O/A | **1202 行全部错**；SI 实际无 O/A 列 |
| **R-02** | 金属初始浓度未进条件键 | 结构性（当前 0 冲突） |
| **R-03** | 偶数样本用上中位数 | 82 组 / 374 对，最大 Δ **1.33** log |
| **R-04** | **ECFP off-by-one**（`range(1,2049)` 应为 `range(0,2048)`） | 修正后 93 个指纹（原 95），与 P01 吻合 |
| **R-05** | 同键同金属重复行靠 `aicd dipole` 区分，含义未知 | 90 个重复组；**BLOCKED** |
| **R-06** | 溶剂身份未进键 | 1140/1202 可识别 A，B 仅 114/1202 |

### reviewer 审核结果与 Lead 回应

| 项 | 结果 |
|---|---|
| reviewer 总判定 | **PASS**（C210–C214 五阶段全部） |
| 抽检执行 | 10 原始记录 + 5 配对 + 5 配体身份 + 6 项 P0 风险 + 3 个关键结论质疑，**全部完成** |
| N-1（命名冗长） | 部分采纳（保留三值区分，C215 增加 reason 列） |
| N-2（validation 覆盖不足） | ❌ **误判** — 实测 91.5% vs train 92.6%，不存在 underrepresented |
| **N-2'（跨集配对 1,088 = 17.6%）** | ✅ **新发现 P1 风险** — 论文作者的 train/valid split 不独立，C217 必须按 `reference` 分组 |
| H1 措辞 | 修正为「尚未获取」而非「不可用」 |

### auditor 全量复算结果（第二路独立核验）

| 项 | 结果 |
|---|---|
| 五任务复算 | ✅ **全部一致**（solvent a+b 恒和 10 / ECFP index / 指纹 93 / 三层 4761-1309-100 / Nd/Dy 11:9:3） |
| auditor 的一处解释错误 | ❌ 称 `MaxEStateIndex` "恒定" — **实测有 104 个不同取值**；两种指纹数量都 93 但**集合不相交（对称差 186）** |
| **N-3（由此暴露）** | ✅ **新发现 P1** — **ECFP 不足以唯一标识配体**：9/93 组内含多个 MolWt，**273 行（22.7%）** 受影响，典型差值 **112.216 ≈ C₈H₁₆** |
| 对 C214 的影响 | 93 条应表述为「**93 个 ECFP 子结构类别**」而非「93 个配体」 |

> **三路核验（Lead 自检 / reviewer 抽样 / auditor 全量）各自发现了一个 Lead 单独没发现的问题。**
> 这是"多路独立核验 > 自己检查自己"的直接证据。

### 三个必须带进 C215 的结论

1. **`STRICT_MIXTURE = 0`** —— D16 是单金属实验表，**没有任何真实竞争数据**。
   「4,761 个竞争选择性数据点」是**错误表述**；正确说法是「条件匹配的单金属近似比较对」。

2. **Nd/Dy 方向在 23 个来源中 11 正 : 9 负** —— P02「Nd/Dy 是 primary」依据的是合并中位数，
   掩盖了来源间的方向分歧。H4 必须改写为「高幅度但方向依赖来源」。

3. **无醚 O 酰胺数据完全缺失** —— 触发 v2.1 的 Stop/pivot 规则，
   C215 定位应从「检验醚氧因果」降级为「在有醚子集内刻画边界」。

---

## 历史基线（v1.0 P00–P04，保留供追溯）

- Version: **v2.1 增量接管**（2026-11-30）
- Status: **P00–P04 已冻结为历史基线；v2.1 第一波 C210–C214 已完成并自检通过；待 reviewer 独立审核后决定是否解锁 C215**

## 当前阶段

| 阶段 | 状态 | 交付物 | 备注 |
|---|---|---|---|
| **P00** 仓库审计 | ✅ **COMPLETE_WITH_CAVEAT** | `outputs/p00/` 6 文件 | 5 个缺陷、4 项 BLOCKED、448 条公式 |
| **P01** 文献审计 | ✅ **PASS-WITH-CAVEAT** | 初筛 206（≥40）✅、深审 51（≥20）✅、6 个假 DOI 已清、检索日志完整 | caveat：数据集 DOI 重叠只能部分完成、HYPOTHESES 未逐条核 |
| **P02** 体系选择 | ⚠ **frozen=false** | 12 变体敏感性分析完成；Nd/Dy 全变体前3；**两项验收未达标** | 缺温度/相比列；无阳性对照 |
| **P03** 数据规范 | ✅ **PASS** | 九表 Schema（v1.1）+ 八条硬约束 + 6/6 测试通过 + raw 零修改 | 过程中发现并修正 SF 自配对缺陷；v1.1 新增 TimeSeries / LigandCombination / correlation_group_id |
| **P04** 数据收集 | 🔄 **路径 A 完成 / 路径 B 进行中** | `outputs/p04/` 20 文件 + `db/` 九表 | 1966 条入库、5923 严格配对、**14/14 独立核验 PASS**；22 篇文献抽取待 litscout |

## P04 当前状态（2026-11-30）

### 路径 A：已下载原始表 —— ✅ 完成

| 项 | D01 MARIS | D16 JACS Au SI | 合计 |
|---|---:|---:|---:|
| 原始行数 | 764 | 1202 | **1966** |
| 入库 Measurement | 764 | 1202 | **1966** |
| 丢弃行 | **0** | **0** | **0** |
| `source_grade` | 全 **D** | 全 **B** | A 级 0% |
| `quality_grade` | 全 **Q3** | 全 **Q1** | Q1 61.1% |
| 来源可解析 DOI | **0/640（0%）** | **17/45（37.8%）** | 17/685 |
| 严格同条件配对 | **0** | **5923** | 5923 |
| 降级配对（仅方向参考） | 837 | — | 837 |

**九表落库**：Source 685 / Experiment 344 / Ligand 119 / Metal 17 / Condition 917 /
Measurement 1966 / Evidence 1966 / TimeSeries 0 / LigandCombination 6。
**外键零违规，Evidence 与 Measurement 1:1。**

**独立核验 14/14 PASS**（`outputs/p04/VERIFY_REPORT.md`）——全部从 `datasets/raw/` 重算，
含 D01 764 行逐行比对、D16 logD 极值比对、17 个 raw 文件 SHA-256 零修改。

### 三个必须记住的实测结论

1. **D01 严格同条件配对 = 0 对**，因为 191 个 subgroup **全部内部只有单一金属**。
   P02 报的「D01 有 11 对 Nd/Dy」用的是跨 subgroup 降级键 —— P04 已把它显式命名为
   `APPROX_condition` 并**单独落盘**（837 对），绝不与 D16 严格层合并。

2. **D16 的 93 个配体只有 ECFP 指纹，没有名称和 SMILES**。指纹必须进条件键：
   不加指纹 3533 对，加指纹 **5923 对（+40%）**。每个指纹登记为独立 `Ligand`。

3. **能进核心训练的 Q1 数据全部来自 D16 一个来源**。D01 虽占 39% 行数，
   但全是 Q3（数字化值）+ D 级（无法回溯原文）⇒ 按 P05 要求 **D01 只能做方向性交叉验证**。

### 路径 B：22 篇文献逐篇抽取 —— 🔄 进行中

- 来源：`outputs/p01/DEEP_REVIEW_EXTRACT.csv` 中 `reports_d_values=="YES"` 的 22 篇
- 执行人：`litscout`，每篇一个 JSON 到 `outputs/p04/extract/`
- 校验器已就绪并通过**元校验 10/10**（7 反例全拒 + 3 正例通过）
- **硬约束**：绝不编造数值；只有 SF 无逐金属 D 的记 0 条；`records: []` 是正确结果

### 环境障碍（实测，非推测）

| 障碍 | 证据 | 应对 |
|---|---|---|
| Europe PMC `fullTextXML` 极慢 | 单篇 120,691 B 耗时 **56.1 s** | timeout 90 s，失败 2 次降级 `ABSTRACT_ONLY` |
| Crossref `api.crossref.org` 持续 429 | 实测 0.7–1.1 s 即拒，25 分钟零进度 | 改用 **OpenAlex**（`filter=year,raw_author_name`） |
| 标题相似度判据在 ACS 引文上失效 | 首轮 **0/45** | 改「年 + 首作者姓 + (卷 OR 起页)」→ 17/45 |

---

## P00 的四个 caveat（已写入 BASELINE_MANIFEST.json）

1. **本地 HEAD 与远端不同步** —— `git fetch` 失败（github.com:443 连接重置），无法核对 `origin/main`
2. 5 个已跟踪的 `check_*.py` 仍在 `datasets/audit/`（移动会违反零修改约束）
3. **公式推导正确性未验证**（BLOCKED：无 sympy 且需领域判断）
4. `datasets/raw/` 17 个第三方文件只登记未分类

## P00 的五个缺陷

| ID | 严重度 | 问题 |
|---|---|---|
| D-01 | HIGH | 本地 HEAD（`61ff982`）与远端不同步，9 条未提交改动 |
| D-02 | MEDIUM（部分修复） | 3 个未跟踪脚手架已移到 `scripts/`；5 个已跟踪 `check_*.py` 故意保留 |
| D-03 | MEDIUM | 40 个 `w*.py` 中 21 个（w1–w23）无 CALIBER_CARD 口径卡 |
| D-04 | MEDIUM | `MANIFEST.sha256` 未纳入 `datasets/raw/`，第三方数据可被替换无察觉 |
| D-05 | LOW | 448 条公式无一条有审计状态字段 |

## 环境硬约束

- Python: `C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe`
- **有**：numpy / pandas / openpyxl / lxml / **scipy 1.18.1 / scikit-learn 1.9.1 / rdkit 2026.09.2**（2026-11-30 安装并 import 验证）
- **无**：sympy / pyscf / ase ⇒ **P06 的符号求根与 P08 的量化计算仍待定**
- **B-4 阻塞已解除**（原「缺计算依赖」条目关闭）

## 团队

| 成员 | 模型 | 职责 |
|---|---|---|
| lead | （自己的） | 编排、审议、写关键交付物 |
| reviewer (rev) | aiclub/deepseek-v4.1-flash | 独立审校 |
| auditor (aud) | aiclub/deepseek-v4.1-flash | P00 仓库审计 |
| litscout (lit) | aiclub/deepseek-v4.1-flash | P01 文献审计 |

## 已知工具限制

- **`team_task_add` / `team_task_update` 不可用**：每次返回整个任务板（约 90KB），
  任务积累到 17 个后会导致 Lead 上下文超限（实测 481K > 262K）。
  **规避：用 `team_message` 派活 + 文件系统记录状态。**
- **`autoAssign` 会误派**：t17 曾被自动派给 reviewer 而非 auditor。
- **`syncMemberModels` 已关闭**（`cordis.patch.yml`），Lead 保持自己的模型。

## P01 最终状态

**PASS-WITH-CAVEAT** — 详见 `outputs/p01/P01_DELIVERY_SUMMARY.md`

| 项 | 要求 | 实际 |
|---|---:|---:|
| 初筛 | ≥40 | **206** ✅ |
| 深审 | ≥20 | **51** ✅ |
| 结构化 | ≥10 | 51 ✅ |
| 2026 三篇 AI 对比 | 3 | 3 ✅ |
| 数据集 DOI 重叠 | 必须 | ⚠ 部分（MARIS/R08-R09 源 DOI 不可得）|
| 假 DOI | 0 | 6 个已清 ✅ |

## P01 过程中发现的问题（Lead 独立核验）

| 项 | 结果 |
|---|---|
| DOI 核验（43 个，双渠道） | **42 EXISTS_CONFIRMED，1 NOT_FOUND** |
| 累计假 DOI | **6 个**（5 个已删，1 个待处理：`10.1038/s41467-026-49406-5`）|
| `DEEP_REVIEW.csv` | **结构损坏**：表头 34 列，数据行 31/32/33/34/35 列混杂，37 行全错位 |
| `LITERATURE_MATRIX.csv` | 非法 CSV（前 4 行是 `#` 注释）；且「openpyxl unavailable」说法**错误**（实测可用）|
| 初筛 | 36（要求 ≥40）❌ |
| 深审 | 0（要求 ≥20）❌ |
| 结构化 | 10（要求 ≥10）✅ |

## P02 结论（frozen = false）

**主体系候选：Nd/Dy** —— 六项评分 4.664（第 1），且在 **12 个权重变体全部稳居前 3**（唯一做到的对）。
78 个配对、26 个独立 ref，D01 与 R06 的 Δ 中位同号（−0.93 / −0.22）。

**但两项验收未达标，故 frozen=false：**

1. **关键条件覆盖率 < 80%** —— D01/MARIS 结构性缺失温度列与相比列（不是遗漏）；
   稀释剂两源均只有密度/logP 等代理
2. **无阳性对照** —— R06 全为酰胺类，ΔlogD 中位普遍 |Δ|<0.3，缺 α≥10 的易分体系

**两个 blocker 都不是靠再分析能解决的，需要新数据或新数据源。**

## 收口三件套（P00–P03）

| 文件 | 内容 |
|---|---|
| `outputs/PHASE_0_1_COMPLETION_REPORT.md` | 四阶段逐条结论 + 合计量 |
| `outputs/PHASE_0_1_RECOMMENDATION.md` | **必答 8 问全部作答** |
| `outputs/PHASE_0_1_BLOCKERS.md` | 7 个 blocker（4 硬 + 3 软）|

## 人工审核关口：需要你决定的四件事

1. **是否接受 P02 的 `frozen=false`**（缺温度/相比列、无阳性对照）就进 P04？
2. **是否先补阳性对照**（从 P01 的 206 篇 CORE 里筛 α≥10 的有机磷体系）？
3. **是否安装 rdkit/scipy/sklearn**（否则 P06/P07/P09 无法执行）？
4. **P03 的 Schema 是否够用**（已知缺陷：无时间序列、无多组分协同、无协方差位置）？

## P04 的前置条件（已具备）

- 51 篇可取全文的 CORE 文献（`outputs/p01/DEEP_REVIEW_EXTRACT.csv`）
- 206 篇有 DOI 的初筛池（`outputs/p01/P01_CORE_CANDIDATES.csv`）
- 七表 Schema + 五条校验（`outputs/p03/`）
- 两套可直接使用的数据（D01 CC BY 4.0、R06 开放获取）

## P04 的已知风险

- **D01 的 `source_ref` 是图号不是 DOI** ⇒ 逐篇追溯路径不通
- **R06 的配体无 SMILES** ⇒ 只能靠 RDKit 描述符反推
- **P03 Schema 不含时间序列** ⇒ D22 的 7 个时间点在 P04 无法录入
