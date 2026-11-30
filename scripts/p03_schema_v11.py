#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P03 Schema v1.1：扩展以覆盖已知的三个缺陷。

## 决定依据（Lead 自决，用户授权第 4 项）
SCHEMA_DESIGN_RATIONALE.md §Q5 列出了四个「不能表达」的东西：
  1. 时间序列        → D22 有 7 个时间点，P04/P05 会撞上
  2. 多组分协同萃取  → D2EHPA+TBP 这类体系无法表达
  3. 温度依赖曲线    → 有 temperature_K 但无「同一样品多温度」关联
  4. 测量间相关结构  → 无协方差位置

## 决定：扩展 1、2、4；不扩展 3
理由见本脚本生成的 P03_SCHEMA_V11_DECISION.md。

## 口径卡
1. 量      ：七表 Schema 的字段
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：字段计数
5. 来源    ：SCHEMA_DESIGN_RATIONALE.md §Q5
6. 独立 n  ：1 处扩展 = 1 条
7. 阈值    ：见决策文档
"""
import json
import os

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P03 = os.path.join(ROOT, "outputs", "p03")

p = os.path.join(P03, "database_schema.json")
S = json.load(open(p, encoding="utf-8"))

S["version"] = "1.1"
S["changelog"] = [
    "1.1: 新增 TimeSeries 表（时间序列）",
    "1.1: 新增 LigandCombination 表 + Experiment.ligand_combination_id（多组分协同）",
    "1.1: Measurement 新增 correlation_group_id（测量间相关结构）",
    "1.1: **未** 扩展温度依赖曲线（理由见 P03_SCHEMA_V11_DECISION.md）",
]

# ---- 扩展 1：时间序列 ----
S["tables"]["TimeSeries"] = {
    "pk": "timeseries_id",
    "fk": {"experiment_id": "Experiment.experiment_id"},
    "fields": {
        "timeseries_id": {"type": "TEXT"},
        "experiment_id": {"type": "TEXT"},
        "contact_time": {"type": "REAL",
                         "note": "接触时间数值（与 time_unit 配对）"},
        "time_unit": {"type": "ENUM",
                      "values": ["s", "min", "h", "d"]},
        "time_sequence_index": {"type": "INTEGER",
                                "note": "同一实验内时间点序号，从 0 起"},
        "is_equilibrium": {"type": "BOOLEAN", "nullable": True,
                           "note": "原文是否声明已达到平衡；NULL = 未声明"},
        "note": {"type": "TEXT", "nullable": True},
    },
    "constraint": (
        "同一 experiment_id 下 time_sequence_index 必须唯一；"
        "contact_time + time_unit 组合决定实际物理时间"
    ),
}

# Measurement 增加指向时间序列的外键（可空：非时间序列数据留空）
S["tables"]["Measurement"]["fields"]["timeseries_id"] = {
    "type": "TEXT", "nullable": True,
    "note": "若非时间序列实验则为空；指向 TimeSeries.timeseries_id",
}

# ---- 扩展 2：多组分协同 ----
S["tables"]["LigandCombination"] = {
    "pk": "ligand_combination_id",
    "fields": {
        "ligand_combination_id": {"type": "TEXT"},
        "component_ligand_ids": {"type": "TEXT",
                                 "note": "逗号分隔的 ligand_id 列表，如 L_D2EHPA,L_TBP"},
        "component_mole_fractions": {"type": "TEXT", "nullable": True,
                                     "note": "与 component_ligand_ids 一一对应的摩尔分数，逗号分隔"},
        "combination_type": {"type": "ENUM",
                             "values": ["SINGLE", "SYNERGISTIC", "MIXED",
                                        "MASKING_AGENT_PAIR"]},
        "note": {"type": "TEXT", "nullable": True},
    },
    "constraint": (
        "combination_type != SINGLE 时 component_ligand_ids 必须含 ≥2 个 ligand_id；"
        "component_mole_fractions 若存在，其元素数必须与 component_ligand_ids 相同"
    ),
}
S["tables"]["Experiment"]["fields"]["ligand_combination_id"] = {
    "type": "TEXT", "nullable": True,
    "note": "指向 LigandCombination；单配体体系也可建一条 SINGLE 记录",
}

# ---- 扩展 4：测量间相关结构 ----
S["tables"]["Measurement"]["fields"]["correlation_group_id"] = {
    "type": "TEXT", "nullable": True,
    "note": ("共享同一相关组 id 的 measurement 来自同一批实验，"
             "误差可能相关（如 ICP 批次、同一次配液）。"
             "用于下游的协方差估计，本层不存协方差数值"),
}

# ---- 新增两条约束说明 ----
S["constraints_v11"] = {
    "C6": {
        "rule": "TimeSeries.experiment_id 必须存在；同 experiment 内 time_sequence_index 唯一",
        "function": "check_timeseries()",
    },
    "C7": {
        "rule": ("LigandCombination.combination_type != SINGLE "
                 "⇒ component_ligand_ids 必须列出 ≥2 个不同 ligand_id；"
                 "每个 ligand_id 必须存在于 Ligand 表"),
        "function": "check_ligand_combination()",
    },
    "C8": {
        "rule": ("correlation_group_id 非空时，同组内至少要有 2 条 measurement"
                 "（否则「相关」无意义）"),
        "function": "check_correlation_group()",
    },
}

with open(p, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(S, fh, ensure_ascii=False, indent=1)

n_tables = len(S["tables"])
print(f"database_schema.json → v{S['version']}，{n_tables} 表")
for t, d in S["tables"].items():
    print(f"  {t:20} {len(d['fields'])} 字段")

# ---- 决策文档 ----
D = """# P03 Schema v1.1 扩展决定（Lead 自决）

> 用户授权：「第四个自行决定」。本文件记录我决定扩什么、不扩什么、为什么。

## 口径卡

```
1. 量      ：SCHEMA_DESIGN_RATIONALE.md §Q5 列出的四个缺陷
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：P03 Schema v1.0
6. 独立 n  ：1 处缺陷 = 1 条
7. 阈值    ：见 §2
```

---

## 一、四个缺陷与我的决定

| # | 缺陷 | 决定 | 理由 |
|---|---|---|---|
| 1 | **无时间序列** | ✅ **扩展** | P04/P05 立刻会撞上（D22 有 7 个时间点）；不扩就得临时改结构 |
| 2 | **无多组分协同** | ✅ **扩展** | D2EHPA+TBP 是工业常见体系；不扩就只能把组合当「一个假配体」，会污染 Ligand 表 |
| 3 | **无温度依赖曲线** | ❌ **不扩展** | 见 §2 |
| 4 | **无测量间相关结构** | ✅ **扩展（最小形式）** | 只加 `correlation_group_id` 标签，**不存协方差数值** |

**⇒ 扩 3 条，不扩 1 条。**

---

## 二、为什么不扩展温度依赖曲线

**现有 Schema 已经有 `Condition.temperature_K`，问题只是「同一个样品多个温度」缺少关联。**

**但我不扩，理由是：**

1. **可以复用 `correlation_group_id`**：把「同一配体、同一 pH、不同温度」的
   多个 condition 用同一个 `correlation_group_id` 标出，下游就能知道它们是配对系列。
   **⇒ 不需要新表。**

2. **温度曲线是一个分析产物，不是数据实体。**
   存表里会诱导「把拟合曲线当原始数据」——本项目明令禁止把模型输出混进实验标签。

3. **D01 根本没有温度列**（P00/P02 已证）。R06 有温度但几乎全是 298 K
   （P02 实测：只有 295/298 两种）。**现在建温度曲线表是为不存在的需求设计。**

**⇒ 结论：用 `correlation_group_id` 覆盖，不建新表。**

---

## 三、为什么相关结构只用「组标签」而不是存协方差

**存协方差的代价**：
- 一个 n 条测量的组需要 n×n 矩阵
- 矩阵从哪来？**我们的数据里没有任何一篇报告协方差**
- 若由模型估计，那就违反「不把估算当实验」

**⇒ 只存「哪些测量属于同一批」这个**事实**，把协方差估计留给 P09 的建模层，并标明它是估计而非测量。**

---

## 四、新增的三条约束

| 编号 | 规则 | 为什么需要 |
|---|---|---|
| **C6** | TimeSeries 的 experiment 必须存在；同 experiment 内 `time_sequence_index` 唯一 | 防止两个时间点被标成同一序号 |
| **C7** | `combination_type != SINGLE` ⇒ 必须列 ≥2 个不同 ligand_id，且都在 Ligand 表 | 防止「协同体系」只有一个配体的假记录 |
| **C8** | `correlation_group_id` 非空 ⇒ 同组 ≥2 条 measurement | 防止「相关组」只有一条（那样谈不上相关） |

---

## 五、这次扩展没做什么

| 没做 | 为什么 |
|---|---|
| 不建 Solvent 表 | 溶剂在 R06 里是 14 个数值描述符，不是实体；等 P07 |
| 不建 Instrument 表 | 分析方法在 Experiment/Evidence 里已有字段，够用 |
| 不建 Uncertainty 矩阵表 | 见 §3 |
| 不把 Ligand 拆成 Atom/FunctionalGroup 表 | 那是 P07 的描述符层，不该进原始数据 Schema |

---

## 六、这个版本仍有缺陷（如实记录）

1. **TimeSeries 只能表示「单一接触时间序列」**，不能表示「随时间连续采样」的动力学曲线
2. **LigandCombination 用逗号分隔字符串**，不是规范化的多对多表——
   查「含 D2EHPA 的所有组合」需要字符串匹配，效率低但可接受（数据量小）
3. **`correlation_group_id` 只有标签，没有组内结构的语义**（是对角相关还是全相关？未知）
4. **仍无 pH 缓冲剂 / 离子强度来源字段**——D01/R06 都不提供

**⇒ P04 实际录入时若发现还需要别的，再迭代。**
"""

with open(os.path.join(P03, "P03_SCHEMA_V11_DECISION.md"), "w",
          encoding="utf-8", newline="\n") as fh:
    fh.write(D)
print("P03_SCHEMA_V11_DECISION.md 已生成")
