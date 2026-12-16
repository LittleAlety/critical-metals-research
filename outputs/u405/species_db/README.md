# U405-A 物种数据库（SPECIES DATABASE）

**状态**：`PASS`（仓库证据已汇总）/ `BLOCKED`（缺晶体结构、键长、配位数、酸/水负载）
**上游**：`outputs/u405/U405_P6_METAL_CONDITIONED_ENSEMBLE.md` §4（U405-A）
**脚本**：`scripts/u405/u405_a_species_db.py`
**产物**：`outputs/u405/species_db/SPECIES_DATABASE.csv`（30 行）

---

## CALIBER_CARD

| 项 | 内容 |
|---|---|
| **C** Context | U405-A：汇总镧系–DGA 配位计量、物种、反应与证据等级，供 U405-C/E 使用 |
| **A** Assumption | 仓库内 `u38`/`u063`/`u386` 是当前可得最全来源；不引入仓库外未核实数据 |
| **L** Limitation | 无晶体坐标、无键长、无配位数；酸/水负载/聚集全部缺失；来源间机制不可直接合并 |
| **I** Input | `U382_STOICHIOMETRY_EVIDENCE.csv`、`SPECIES_REGISTRY.csv`、`U386_REACTION_CATALOG.csv`、`U386_SPECIES_IDENTIFIABILITY.md` |
| **B** Bounds | `outputs/u405/species_db/` |
| **E** Expectation | 每条可追溯到源文件+行号；缺口明确列出；不引入未验证数据 |
| **R** Reproduce | `python scripts/u405/u405_a_species_db.py` |

---

## 1. 数据库结构

| `record_type` | 条数 | 说明 |
|---|---|---|
| `STOICHIOMETRY_EVIDENCE` | 5 | 计量/机制证据（U382） |
| `SPECIES` | 13 | 物种登记（U063，DGA 与 D2EHPA 两族） |
| `REACTION` | 4 | 配平反应式（U386） |
| `GAP` | 8 | 关键缺口 |
| **合计** | **30** | |

字段：`record_type, record_id, species_or_system, mechanism_class, ligand_class,
metal_scope, condition_scope, evidence_type, assignment_status,
free_ligand_basis, doi, notes, source_file, row_ref`。

**证据等级**（沿用 U382 的 `assignment_status`）：

| 等级 | 含义 |
|---|---|
| `DIRECT_OR_SOURCE_REPORTED` | 来源直接报告 |
| `SOURCE_SPECIFIC_INFERRED` | 由来源的斜率/数据推断 |
| `MECHANISTIC_MODEL_NOT_EQUILIBRIUM_SPECIES` | 机理模型，**不是**平衡物种 |
| `ASSUMPTION` / `REFERENCE` | 假设 / 参考值（U063） |

---

## 2. ★ 三条对 U405-C 有直接约束的事实

### 2.1 配位计量**不唯一**：ML2 与 ML3 并存于记录中

| 来源 | 报告计量 | 证据等级 |
|---|---|---|
| U38-LIU2022（异构 DGA，La–Lu 除 Pm） | **La–Ce–Pr: M:L = 1:2；其余 1:3** | `SOURCE_SPECIFIC_INFERRED` |
| U38-TRIPODAL（三脚 DGA） | 1:2 配合物 | `DIRECT_OR_SOURCE_REPORTED` |
| U386 R1（中性 DGA 溶剂化） | `ligand_stoich = 3` | `BALANCED` |
| U386 R4（ML2 路径） | `ligand_stoich = 2` | `BALANCED` |

**★ 关键后果**（U386 原文已警示）：
> 若真存在 ML2 物种，其条件常数与 ML3 路径**量纲不同，不可直接相减**。

**⇒ 对 U405-C 的硬约束**：
- 四态**必须**固定同一 `n`（要么全 ML2，要么全 ML3），**不得混用**；
- 若要做计量对比，须**另立一套四态**，并注意 ML2 与 ML3 的 `K′` 量纲差 1 个浓度幂次；
- **不得**把"La–Ce–Pr 是 1:2、其余 1:3"直接用于 La/Lu 对比——
  La 与 Lu 正好分属两侧 ⇒ **La 用 ML2、Lu 用 ML3 会让 F 变成计量差异，而不是化学选择性**。

**★★ 这是本数据库最重要的一条警告**：
> **T-U405-1 的 `F` 只有在四态 `n` 相同、`lnD` 才可加；若 La 用 ML2、Lu 用 ML3，
> 则 `F` 测的是「计量差 × 化学差」的混合，不是纯选择性。**
> **U405-C 必须为 La 与 Lu 选择**同一个 `n`**，并报告该选择的依据。**

### 2.2 仓库内**没有**晶体结构坐标、键长、配位数

| 缺什么 | 状态 | 后果 |
|---|---|---|
| 晶体结构坐标 | `MISSING` | U405-C 无法直接取键长 |
| Ln–O 键长 | `MISSING` | U405-B R4 的几何判据（≤0.05 Å）**无法在仓库内验证** |
| 配位数 CN | `MISSING` | U405-C 需自行判断（镧系 DGA 通常 8–9，**须标注为假设**） |

**⇒ U405-C 必须**：
- 自行用量子化学优化初始结构（不能用现成晶体坐标）；
- 把 CN 与键长作为**假设**写入 CALIBER_CARD；
- R4 的参照值只能来自**外部文献**（须新检索并标 DOI），不能在仓库内闭环。

### 2.3 酸加合物 / 水加合物 / 聚集 **全部缺失**

| 缺什么 | 状态 | 后果 |
|---|---|---|
| 酸加合物（HNO₃ 共萃） | `MISSING`（`acid_loading` 100%） | 无法确定是否需显式 HNO₃ |
| 水加合物 | `MISSING`（`water_loading` 100%） | 需假设水分子数并做收敛测试 |
| 聚集/寡聚 | `MISSING` | 只能按单体处理，需在 U405-F 声明 |

**⇒ U405-C/D 必须做敏感性测试**：水分子数 `0/1/2`、是否含 HNO₃、是否含第二配体。

---

## 3. 与 U405 主协议的对接

| U405 条款 | 本数据库的贡献 |
|---|---|
| §3.1 四态必须匹配的量（计量 `n`） | 2.1 节：ML2/ML3 并存 ⇒ 必须固定 `n` |
| §4 U405-C 构建四态 | 2.1–2.3 节：三条硬约束与必须做的假设 |
| §6 双重计数防护 | `free_ligand_basis` 字段记录了每个来源的配体基准 |
| §8 门禁（不得把 p_I/p_II 当选择性） | 数据库**不含** LI/LII 选择性答案 |

---

## 4. 交付物

| 文件 | 内容 |
|---|---|
| `outputs/u405/species_db/SPECIES_DATABASE.csv` | 30 行（5 计量 + 13 物种 + 4 反应 + 8 缺口） |
| `outputs/u405/species_db/README.md` | 本文件 |
| `scripts/u405/u405_a_species_db.py` | 提取脚本（含 CALIBER_CARD） |
| `outputs/u405/species_db/SHA256SUMS.txt` | 校验和 |
