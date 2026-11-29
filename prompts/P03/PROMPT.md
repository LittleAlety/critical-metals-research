# P03 执行 Prompt：实验数据结构设计

> **你正在执行 Master Research Plan v1.0 的 P03 阶段。**
> 目标是建立**能承载来源关系**的数据结构。
>
> **本阶段的成功标准不是「表多」，而是：拿到一条测量值，能在 3 步内追到它的原文页码。**

---

## 0. 硬性约束

1. **不得把所有数据压进一张平表。**
2. **每条 measurement 必须可回溯到 source + page/table/figure。**
3. **A–E 五级来源必须都能表达。**
4. **删失数据不得置零、不得替换为任意极小数。**
5. **模拟/估算值（E 级）不得与实验值（A/B 级）混在同一训练标签字段。**
6. Schema 只要能表达**已知**数据即可；**不要为想象中的未来需求过度设计**。

---

## 1. 输入

- `outputs/p00/DATA_INVENTORY.csv`（现有数据形态）
- `outputs/p02/SYSTEM_FREEZE.json`（首轮体系）

---

## 2. 七个核心表

### Source
```sql
source_id          TEXT PRIMARY KEY
doi                TEXT UNIQUE
title              TEXT
journal            TEXT
year               INTEGER
source_url         TEXT
license            TEXT
access_status      TEXT  -- OA_FULL / OA_SUPPLEMENT / ABSTRACT_ONLY / BLOCKED_*
```

### Experiment
```sql
experiment_id      TEXT PRIMARY KEY
source_id          TEXT REFERENCES Source
experiment_type    TEXT  -- BATCH_LLE / COLUMN / SOLID_PHASE / ...
temperature_K      REAL
aqueous_phase      TEXT
organic_phase      TEXT
diluent            TEXT
modifier           TEXT
phase_ratio_O_A    TEXT  -- 保留原文写法，如 "1:1"
contact_time       TEXT  -- 保留原文单位
equilibrium_method TEXT
analytical_method  TEXT
```

### Ligand
```sql
ligand_id           TEXT PRIMARY KEY
name                TEXT
cas                 TEXT
canonical_smiles    TEXT
isomeric_smiles     TEXT
inchi_key           TEXT
molecular_weight    REAL
purity              TEXT
supplier            TEXT
composition_status  TEXT  -- SINGLE_COMPOUND / ISOMER_MIXTURE / PROPRIETARY_BLEND / UNKNOWN
```

### Metal
```sql
metal_id            TEXT PRIMARY KEY
element             TEXT
oxidation_state     INTEGER
ionic_charge        INTEGER
ionic_radius_A      REAL
coordination_number INTEGER
radius_source       TEXT  -- 必须是可追溯来源（Shannon 等）
counterion          TEXT
aqueous_speciation  TEXT  -- 引用式描述，不在此表展开
```

### Condition
```sql
condition_id              TEXT PRIMARY KEY
experiment_id             TEXT REFERENCES Experiment
pH_initial                REAL
pH_equilibrium            REAL
extractant_concentration  REAL
extractant_conc_unit      TEXT
metal_initial_concentration REAL
metal_conc_unit           TEXT
ionic_strength            REAL
acid_concentration        REAL
acid_type                 TEXT
phase_ratio_O_A           TEXT
temperature_K             REAL
```

### Measurement
```sql
measurement_id       TEXT PRIMARY KEY
condition_id         TEXT REFERENCES Condition
metal_id             TEXT REFERENCES Metal
distribution_ratio   REAL
log_distribution_ratio REAL
extraction_efficiency  REAL
separation_factor    REAL
separation_factor_with TEXT  -- 与哪个 metal_id 配对
uncertainty          REAL
uncertainty_type     TEXT  -- SD / STDERR / CI95 / NONE
replicate_count      INTEGER
censoring            TEXT  -- NONE / LEFT / RIGHT
detection_limit      REAL
quality_grade        TEXT  -- Q1 / Q2 / Q3 / Q4
source_grade         TEXT  -- A / B / C / D / E
```

### Evidence
```sql
evidence_id        TEXT PRIMARY KEY
measurement_id     TEXT REFERENCES Measurement
source_id          TEXT REFERENCES Source
page               TEXT
table_number       TEXT
figure_number      TEXT
supplementary_file TEXT
extraction_method  TEXT  -- MANUAL / OCR / DIGITIZED / TABULAR
confidence_level   TEXT  -- HIGH / MEDIUM / LOW
reviewer_status    TEXT  -- UNAUDITED / CHECKED / DISPUTED
```

---

## 3. 强制规则（写进 `data_dictionary.md`）

### 3.1 来源等级 A–E

| 级 | 定义 | 可用于 |
|---|---|---|
| **A** | 原始论文表格，条件完整 | 核心训练、基准 |
| **B** | 原始 SI 数据 | 核心训练、基准 |
| **C** | 图表数字化 | 训练（**必须带数字化误差**）|
| **D** | 二次引用/整理 | 仅辅助，除非回溯到原始来源 |
| **E** | 模型估算/理论推算 | **绝不进入实验训练标签** |

### 3.2 分离因子的配对规则（**最容易出错的地方**）

**`separation_factor` 只能由同一 `condition_id` 下的两个 measurement 构造。**

- 必须填 `separation_factor_with`
- **禁止**用不同 condition、不同 DOI 的两个 D 值构造分离因子
- 若原文报告了 SF 但没给两个 D，仍记录 SF，但 `log_distribution_ratio` 留空并标 `SF_ONLY`

### 3.3 单位规则

- 存储时**同时**保留原值/原单位与归一值/SI 单位
- 归一单位：mol/L、K、s、L、kJ/mol、Å、g/mol
- `phase_ratio_O_A` 保留原文写法（如 `"1:1"`、`"10:0"`），不强行转小数

### 3.4 删失规则

- `censoring` = `LEFT` 时，`detection_limit` 必填，`distribution_ratio` 可为 `<DL`
- **不得置零**
- **不得替换为 0.0001 之类的任意小数**
- 建模时由下游显式处理，不在数据层做处理

### 3.5 质量等级

`Q1` 原始值+条件完整 / `Q2` 原始值+少量缺失 / `Q3` 数字化 / `Q4` 二次来源或估算
**核心模型优先 Q1；Q3 必须有数字化误差；Q4 不进核心训练。**

---

## 4. 目录结构

```
data/
    raw/
        maris/
        papers/
        supplementary/
        digitized_figures/
    processed/
        normalized/
        quality_checked/
        benchmark/
    metadata/
        source_registry.csv
        experiment_registry.csv
        ligand_registry.csv
        metal_registry.csv
    schema/
        data_dictionary.md
        database_schema.json
```

**铁律：任何清洗必须保留原始版本，`raw/` 只增不改。**

---

## 5. 输出文件（全部在 `outputs/p03/`）

- `database_schema.json` — 机器可读（表、字段、类型、外键、枚举值）
- `data_dictionary.md` — 人读版，含 §3 的全部强制规则
- `SCHEMA_DESIGN_RATIONALE.md` — **为什么这样设计**，特别是：
  - 为什么 Condition 与 Measurement 分开
  - 为什么 SF 需要配对字段
  - 为什么来源等级与质量等级是两套
- `ENTRY_TEST_REPORT.md` — **端到端录入测试结果**
- `entry_test.py` — 可复跑的测试脚本

### 录入测试要求（强制）

至少用 **3 个真实数据点**做端到端测试：
1. 一个 A 级（原文表格）
2. 一个 B 级（SI）
3. 一个 C 级（图表数字化）**或** 一个带删失的数据点

每个测试必须验证：
- 六表关联能建立
- `measurement → evidence → source` 三步可追溯
- 单位双记录正确
- 配对 SF 规则生效（**故意构造一个跨条件 SF 应被拒绝**）

---

## 6. 验收标准

- [ ] Schema 能表达 A–E 五级来源
- [ ] 每个 measurement 可回溯到 source + page/table/figure
- [ ] 单位字段同时保留原值与归一值
- [ ] 删失有独立标记 + 检测限字段
- [ ] **SF 配对规则能被程序化检查**（提供校验函数）
- [ ] **通过 3 个真实数据点的端到端录入测试**
- [ ] 故意违规（跨条件 SF）能被测试捕获
- [ ] `raw/` 无任何修改（用哈希证明）

---

## 7. 失败预案

| 情形 | 处置 |
|---|---|
| 原文缺关键条件 | 字段留空 + `missing_reason`；**不填补**；标 `Q2` 或更低 |
| 同一配体多名称/多编号 | 用 InChIKey 归一；无结构时保留多名并标 `composition_status=UNKNOWN` |
| Schema 表达不了某类数据 | **记录为 Schema 缺陷**，进 P03 迭代；**不硬塞进现有字段** |
| 没有 openpyxl / sqlite | 用 CSV + JSON 实现；在报告中说明等价性 |
| 找不到 3 个真实数据点 | 用 `datasets/raw/` 现有数据；若仍不足，**明确说明测试不完整** |

---

## 8. 完成后必须回答的问题（写在 `SCHEMA_DESIGN_RATIONALE.md` 末尾）

1. **拿到一条 measurement，追溯原文需要几步？给出实际步骤。**
2. **如果一个数据点同时是 C 级来源和 Q3 质量，建模时应如何使用？**
3. **跨条件构造 SF 的错误，Schema 层面能否阻止？如何阻止？**
4. **商业混合物（PROPRIETARY_BLEND）在 Ligand 表里如何表示才不会误导？**
5. **本 Schema 现在最不能表达的是什么？**

---

## 9. 禁止事项

- ❌ 为想象中的未来需求设计几十张表
- ❌ 把 SF 直接存成两个 D 的除法而不留配对信息
- ❌ 把删失数据置零
- ❌ 让 E 级数据进同一训练标签字段
- ❌ 声称「Schema 完善」而没有跑过录入测试
