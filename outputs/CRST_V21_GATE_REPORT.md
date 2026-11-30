# v2.1 Gate G-A 报告（CRST_V21_GATE_REPORT）

- 阶段：v2.1 第一波（C210–C214）
- 日期：2026-11-30
- Gate 定义：`00_START_HERE/02_PHASE_ROADMAP_AND_GATES.md` §Gate G-A
  > C210–C214 的 reviewer 全部 PASS/REVISE 已处理，数据独立单位、匹配等级、重叠关系、
  > 缺失字段、许可和适用域明确后，才解锁 C215。

---

## 一、Gate G-A 逐条判定

| Gate 条件 | 状态 | 证据 |
|---|---|---|
| **C210 reviewer PASS** | ✅ **PASS** | `outputs/reviews/C210_C214_INDEPENDENT_REVIEW.md` §5 |
| **C211 reviewer PASS** | ✅ **PASS** | 同上；6,170 对、三层、logα 可复算 |
| **C212 reviewer PASS** | ✅ **PASS** | 同上；492=146+346 经集合运算验证 |
| **C213 reviewer PASS** | ✅ **PASS**（带 caveat） | 同上；0 数据如实报告，SAFE 未绕过 |
| **C214 reviewer PASS** | ✅ **PASS** | 同上；C4 零违反 |
| **数据独立单位明确** | ✅ | D16: condition_id（110 个）；pilot: record_id（146）；CRST: condition_id（35） |
| **匹配等级明确** | ✅ | 五级定义 + 三层实测分布（4,761 / 1,309 / 100 / 0 / 0） |
| **重叠关系明确** | ✅ | 3 组文件 SHA-256 相同；146/146 记录级完全相同；492 = 146 + 346 逐条成立 |
| **缺失字段明确** | ✅ | `MISSINGNESS.csv`（P04）+ C210 §6/§7 + C212 十七类分层 |
| **许可明确** | ✅ | D01 CC BY 4.0；D16 CC BY 4.0；两数据包未标注重分发许可（仅本地分析） |
| **适用域明确** | ✅ | 见 §三 |

**结论：Gate G-A 判定 PASS。**

reviewer 独立审核完成（`outputs/reviews/C210_C214_INDEPENDENT_REVIEW.md`），五阶段全部 PASS。
Lead 回应见 `outputs/reviews/LEAD_RESPONSE_TO_REVIEW.md`：接受 PASS，1 项误判已用数据更正
（validation 覆盖率实测 91.5% vs train 92.6%，不存在 underrepresented），
但由此**新发现一个 P1 风险**：**1,088 个跨集配对（17.6%）** 说明论文作者的 train/valid split
不是独立的，C217 必须按 `reference` 分组排除，不能依赖该 split。

---

## 二、C210–C214 交付清单

| 阶段 | 主要交付物 | 行数/条数 | 自检结果 |
|---|---|---:|---|
| **阶段 0** | `c210/PHASE0_FREEZE.{md,json}` | — | 冻结完成 |
| **C210** | `SCHEMA_SEMANTICS_AUDIT.md` | — | 10/10 对抗测试 PASS |
| | `FIELD_MAPPING.csv` | 14 | |
| | `IMPACTED_RECORDS.csv` | 1,202 | |
| | `DUPLICATE_ROW_ANALYSIS.md` | — | 90 重复组 |
| | `CONDITION_KEY_TESTS.md` | 10 用例 | |
| **C211** | `PAIR_RECONSTRUCTION_REPORT.md` | — | 12/12 验证 PASS |
| | `PAIRS_REBUILT.csv` | **6,170** | |
| | `PAIR_DIFF.csv` | 91 金属对 | |
| | `PAIR_STATS_BY_TIER.json` | 3 层 | |
| **C212** | `DATASET_INTEGRATION_REPORT.md` | — | |
| | `FILE_HASHES.csv` | 69 | |
| | `DUPLICATE_MAP.csv` | 3 组 + 2 记录级 | |
| | `CANONICAL_MEASUREMENTS.csv` | **492** | |
| | `CANONICAL_PAIRS.csv` | **414** | |
| | `DATA_LINEAGE.json` | 17 类 | |
| **C213** | `TARGETED_ACQUISITION_REPORT.md` | — | |
| | `TARGETED_DATA_ACQUISITION.csv` | 54 | |
| | `ATTEMPT_LOG.csv` | 42 | |
| | `BLOCKED_ACCESS_LOG.md` | — | |
| | `GAP_ANALYSIS.md` | 6 缺口 | |
| **C214** | `STRUCTURE_EVIDENCE.md` | — | C4 违反 0 |
| | `LIGAND_IDENTITY_REGISTRY.csv` | **124** | |
| | `UNRESOLVED_IDENTITIES.csv` | 110 | |

---

## 三、适用域（v2.1 要求"适用域明确"）

### 3.1 数据可以支持什么

| 用途 | 可用的数据层 | 限制 |
|---|---|---|
| 单金属 logD 建模 | D16 1,202 条（Q1） | 配体匿名（93 个 ECFP） |
| 金属对方向分析 | D16 4,761 对 STRICT_SINGLE_PROXY | **不是真实竞争**；来源间方向不一致（§四） |
| 条件响应曲线 | D16 110 个 condition | 无 O/A、无 pH、无离子强度、酸类型未指定 |
| 跨源对照 | D01（Q3，方向性）+ pilot/CRST | **三源不可合并** |
| 配体结构分析 | 仅 5 个配体有 SMILES | D16 的 93 个**无结构** |

### 3.2 数据**不能**支持什么（必须写进 C215）

| 不可支持 | 原因 | 依据 |
|---|---|---|
| ❌ 真实竞争选择性 | `STRICT_MIXTURE = 0` | C211 §0 |
| ❌ 无醚 vs 有醚的对照 | 无醚 O 酰胺数据完全缺失 | C213 §1.2 |
| ❌ O/A 相关的 E↔D 换算 | SI 无 O/A 列 | C210 §1 |
| ❌ 酸类型效应 | 全部 `NOT_SPECIFIED_IN_SI` | C210 §7 |
| ❌ 跨骨架泛化 | 93 个配体无结构，无法做 scaffold 拆分 | C214 §2.1 |
| ❌ **把 ligand_fp 当分子身份** | **9/93 个指纹内部含多个 MolWt（差 112.216≈C₈H₁₆），273 行受影响（22.7%）** | **N-3（auditor 复算发现）** |
| ❌ 条件独立性检验 | 可比酸度层仅 4 个（W53） | 沿用 |

---

## 四、三个必须带进 C215 的科学结论

### 4.1 `STRICT_MIXTURE = 0` —— 不存在真实竞争数据

D16 的 SI 是**单金属实验表**，无任何同瓶混合进料证据。
所有 4,761 个"严格"配对最多是 `STRICT_SINGLE_PROXY`（受控近似比较）。

> **禁止表述**："D16 提供了 4,761 个竞争选择性数据点。"
> **正确表述**："D16 提供了 4,761 个条件匹配的单金属近似比较对。"

### 4.2 Nd/Dy 方向在来源间不一致（11 正 : 9 负）

| 金属对 | 来源数 | 正 | 负 | 近零 | 来源中位范围 |
|---|---:|---:|---:|---:|---|
| **Nd/Dy** | 23 | **11** | **9** | 3 | **[−2.60, +1.31]** |
| Pr/Nd | 20 | 3 | 12 | 5 | [−0.66, +0.35] |
| Tb/Dy | 20 | 4 | 11 | 5 | [−0.36, +0.24] |
| Sm/Eu | 23 | 8 | 6 | 9 | [−0.30, +0.48] |

**这直接影响 H4 的表述。** v2.1 架构 §8 说"Nd/Dy 作为较强方向指示对"：
- ✅ 幅度上确实最强（29 个 |logα|≥1）
- ❌ 方向在来源间几乎五五开

**C215 必须把 H4 改写成**："Nd/Dy 是高幅度但方向依赖来源的对，
适合检验'条件如何放大/反转选择性'，不适合作为方向已知的基准对。"

### 4.3 无醚半边数据完全缺失 → 触发 Stop/pivot 规则

v2.1 的 Stop/pivot 规则：
> 「如果新数据无法提供结构/条件重叠，停止因果语言，改为边界研究。」

C213 已确认 G1（无醚 O 酰胺）**本次未能获取到数据**。
因此 C215 的研究定位应从"检验醚氧因果效应"调整为
**"在有醚 O 酰胺子集内刻画选择性的可迁移边界"**。

> **重要修订（C213 §7）**：G1 的 13 条命中里确实存在 **malonamide（无醚）/ diamide** 类文献，
> 其中 `malonamide vs diglycolamide` 是 H_ether 最干净的 matched pair（只差 `-CH2-` vs `-O-`）。
> **它们不在 Europe PMC 的 OA 覆盖内**（T&F / Elsevier / RSC），不是不存在。
> 所以准确表述是：**"数据存在但本次未获取到"**，而非"无醚数据不存在"。
> 这使 C215 的"改为边界研究"从**唯一选择**变为**当前默认**——
> 若后续拿到这 5 篇，仍可回到因果检验。

---

## 五、未解决 / BLOCKED 汇总

| ID | 项 | 状态 | 能否在项目内解决 |
|---|---|---|---|
| B-11 | `aicd dipole` 物理含义 | **BLOCKED** | 需回原文/联系作者 |
| B-12 | 30 个残余重复组 | **BLOCKED** | SI 缺批次列 |
| B-13 | 无 STRICT_MIXTURE | **结构性** | 否 |
| B-14 | 62 行溶剂 A 未识别 | UNRESOLVED | 否 |
| B-15 | 酸类型未指定 | ABSENT_STRUCTURAL | 否 |
| B-16 | 93 个配体无结构 | **结构性** | 否（需 C213 型获取） |
| B-21 | 346 条新 D 全部来自 1 篇论文 | **结构性** | 否 |
| B-22 | pilot 4 个出版物块独立性未证 | UNRESOLVED | 需核原文 |
| B-23 | single_mixed / window = 0 | **结构性** | 需 LBNL SAFE 或 DOE |
| B-24 | 两包未做独立数据库审计 | UNRESOLVED | 需回原文 |
| B-25 | G1 无醚 O 酰胺缺失 | **BLOCKED** | 需 SAFE 或作者 |
| **N-3** | **ECFP 不足以唯一标识配体**（9/93 组、273 行、22.7%） | **结构性** | 否（SI 无结构）；C215 必须声明为"子结构类别" |
| **N-2'** | **1,088 个跨集配对（17.6%）** ⇒ 作者 train/valid split 不独立 | **结构性** | 否；C217 必须按 reference 分组 |

---

## 六、是否解锁 C215

### 技术判断：**可以解锁，但必须带条件**

| 条件 | 说明 |
|---|---|
| 1. reviewer 对 C210–C214 出 PASS（或 REVISE 已处理） | 硬性 |
| 2. C215 预注册**必须**采用 §四 的三条修正表述 | 硬性 |
| 3. C215 主假设必须从"醚氧因果"降级为"有醚子集内的边界" | 建议，但技术上必要 |
| 4. **不得**在 C215 中声称竞争选择性 | 红线 |
| 5. **不得**用 D2EHPA/DDHPA 冒充"无醚酰胺" | 红线 |

### 不建议现在就做 C216（DFT）

**Gate G-B（机制可区分性）不满足**：
- 需要 matched ligand series 才能区分醚氧与柔性
- 现有 93 个配体**无结构**（C214），且无醚半边缺失（C213）
- **强行做 DFT 就是"用计算证明假说"，v2.1 明确禁止**

---

## 七、可复现

```bash
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
export PYTHONIOENCODING=utf-8

# 阶段 0
"$PY" scripts/c210_phase0_freeze.py
# C210
"$PY" scripts/c210_field_semantics.py
"$PY" scripts/c210_duplicate_rows.py
"$PY" scripts/c210_key_tests.py
# C211
"$PY" scripts/c211_rebuild_pairs.py
"$PY" scripts/c211_validate.py
# C212
"$PY" scripts/c212_integrate.py
# C213
"$PY" scripts/c213_targeted.py
"$PY" scripts/c213_attempt_fetch.py
# C214
"$PY" scripts/c214_ligand_identity.py
```
