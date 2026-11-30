#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P03 生成 data_dictionary.md / SCHEMA_DESIGN_RATIONALE.md / RAW_INTEGRITY.md。"""
import hashlib
import json
import os

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P03 = os.path.join(ROOT, "outputs", "p03")
SCHEMA = json.load(open(os.path.join(P03, "database_schema.json"), encoding="utf-8"))


def data_dictionary():
    L = ["# P03 数据字典\n",
         "\n> 与 `database_schema.json` 配套。机器读 JSON，人读本文件。\n",
         "\n## 口径卡\n\n```\n1. 量      ：七表的字段定义与约束\n2. 比较方向：不涉及\n",
         "3. 符号约定：ΔlogD = logD(轻) − logD(重)\n4. 统计    ：无\n",
         "5. 来源    ：本阶段设计\n6. 独立 n  ：1 字段 = 1 条\n",
         "7. 阈值    ：见各表 constraint\n```\n",
         "\n## 1 七张表\n\n"]
    for name, t in SCHEMA["tables"].items():
        L.append(f"### {name}\n\n")
        L.append(f"- 主键：`{t['pk']}`\n")
        if t.get("fk"):
            L.append(f"- 外键：{', '.join(f'`{k}`→`{v}`' for k, v in t['fk'].items())}\n")
        L.append("\n| 字段 | 类型 | 可空 | 说明 |\n|---|---|---|---|\n")
        for f, d in t["fields"].items():
            L.append(f"| `{f}` | {d.get('type','')} | "
                     f"{'是' if d.get('nullable') else '否'} | "
                     f"{d.get('note','')} |\n")
        if t.get("constraint"):
            L.append(f"\n**约束**：{t['constraint']}\n")
        L.append("\n")

    L.append("\n## 2 来源等级 A–E\n\n| 级 | 定义 | 可用于 |\n|---|---|---|\n")
    for g, d in SCHEMA["source_grades"].items():
        use = {"A": "核心训练、基准", "B": "核心训练、基准",
               "C": "训练（须带数字化误差）",
               "D": "仅辅助，除非回溯原始来源",
               "E": "**绝不进入实验训练标签**"}[g]
        L.append(f"| **{g}** | {d} | {use} |\n")

    L.append("\n## 3 质量等级 Q1–Q4\n\n| 级 | 定义 |\n|---|---|\n")
    for g, d in SCHEMA["quality_grades"].items():
        L.append(f"| **{g}** | {d} |\n")

    L.append("""
## 4 五条硬约束（必须程序化校验）

| 编号 | 约束 | 校验函数 |
|---|---|---|
| C1 | 外键完整性：子表 fk 必须存在于父表 | `check_fk()` |
| **C2** | **`separation_factor` 只能由同一 `condition_id` 下两个不同金属的 measurement 构造**（`separation_factor_with` 必填，且不得指向自己） | `check_sf_pairing()` |
| C3 | E 级（估算）不得进入实验训练集 | `is_training_ok()` |
| C4 | `composition_status ∈ {PROPRIETARY_BLEND, UNKNOWN}` ⇒ `canonical_smiles` 与 `isomeric_smiles` 必须为空 | `check_composition()` |
| C5 | `censoring ≠ NONE` ⇒ `detection_limit` 必填；删失值**不得置零** | `check_censoring()` |

## 5 单位规则

- 存储时**同时**保留原值/原单位与归一值/SI 单位
- 归一单位：mol/L、K、s、L、kJ/mol、Å、g/mol
- `phase_ratio_O_A` 保留原文写法（`1:1`、`10:0`），不强行转小数

## 6 删失规则

- `censoring = LEFT` 时 `detection_limit` 必填
- **不得置零**
- **不得替换为 0.0001 之类的任意小数**
- 建模时由下游显式处理，**不在数据层做处理**

## 7 商业萃取剂规则

`composition_status` 四个取值：

| 取值 | 含义 | 可否有 SMILES |
|---|---|---|
| `SINGLE_COMPOUND` | 单一化合物 | ✅ |
| `ISOMER_MIXTURE` | 异构体混合物（如 D2EHPA 工业品） | ❌ |
| `PROPRIETARY_BLEND` | 专有混合物（Cyanex 系列） | ❌ |
| `UNKNOWN` | 未知 | ❌ |

**⇒ 只有 `SINGLE_COMPOUND` 允许 SMILES。**
""")
    with open(os.path.join(P03, "data_dictionary.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(L))
    print("data_dictionary.md 已生成")


def rationale():
    txt = """# P03 Schema 设计理由

## 口径卡

```
1. 量      ：表结构与约束的设计决策
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：无
5. 来源    ：P03 PROMPT 的硬要求 + 实际数据形态（D01/R06）
6. 独立 n  ：1 决策 = 1 条
7. 阈值    ：无
```

---

## 1 为什么 Condition 与 Measurement 分开

**因为「一个条件对应多个金属」是这类数据的本质。**

在 R06 中，一次实验（同配体、同酸度、同温度、同相比）通常测 14 个镧系。
若把条件字段放进 Measurement，每条测量都重复一遍同样的条件，
一旦某个条件字段被单独修改，数据就自相矛盾。

**⇒ Condition 存一次，Measurement 通过 `condition_id` 引用。**

**这也直接支撑了 C2**：既然 condition 是独立实体，
「两个 measurement 是否同条件」就成了一个**数据库层面可判定**的问题，
而不是靠人眼比对字段。

## 2 为什么 SF 需要配对字段

**`separation_factor` 不是一个独立测量值，它是两个测量的比值。**

$$\alpha_{A/B} = \frac{D_A}{D_B}$$

若只存 SF 而不存「与谁配对」，就无法回答：
- 这个 SF 的分子分母是哪两个金属？
- 它们是否在同一条件下测的？

**⇒ 因此 `separation_factor_with` 是必填（当 SF 非空时），
且必须与主记录共享同一个 `condition_id`。**

**这是本项目最容易出错的地方**：历史上已发生过用不同 DOI、不同 pH
的两个 D 值构造「实验分离因子」（见 `datasets/audit/CALIBER_CARD.md`）。
用数据库约束把它变成**不可表达**，比写在文档里靠自觉可靠得多。

## 3 为什么来源等级与质量等级是两套

**它们回答不同的问题：**

| 等级 | 回答 |
|---|---|
| **来源等级 A–E** | 这个数**怎么来的**？（原始表格 / SI / 图读 / 二次引用 / 估算） |
| **质量等级 Q1–Q4** | 这个数**有多完整**？（条件齐全 / 少量缺失 / 数字化 / 估算） |

**两者可以交叉但不重合**：
- 一个 A 级来源的测量，若原文缺温度，质量是 Q2
- 一个 C 级来源（图读）的测量，若图上有完整的 8 个条件点，质量仍可以是 Q3

**⇒ 合成一个 4 级标尺会丢失信息，所以保持两套。**

## 4 为什么商业萃取剂需要 `composition_status`

**因为「Cyanex 272 是什么」这个问题没有唯一答案。**

Cyanex 272 是二(2,4,4-三甲基戊基)次膦酸的**混合物**，
不同批次组成有差异。**若强行给它一个 SMILES，
后续所有基于分子描述符的计算都会建立在一个虚构的结构上。**

**⇒ 用 `PROPRIETARY_BLEND` + 禁止 SMILES（C4）把它挡在分子计算之外。**

## 5 为什么删失不能置零

**零是一个数值，删失是一个界限。**

- 置零 ⇒ 后续取 log 得 −∞，或被视为「极小但有精确值」
- 正确做法 ⇒ 存 `censoring=LEFT` + `detection_limit`，由下游的似然函数处理

**C5 强制了 `detection_limit` 必填，并禁止 `distribution_ratio=0`。**

## 6 没做什么（故意）

| 没做 | 为什么 |
|---|---|
| 没有做十几张表 | 只做承载已知数据需要的七张。过度设计会让录入负担超过收益 |
| 没有用 SQLite/PostgreSQL | 本轮是结构设计与校验，CSV/JSON 足够验证约束；真正建库等 P04 数据量明确后再定 |
| 没有做时间序列表 | R06 无时间维；D22 有 7 个时间点，但那是 P05 之后的事 |
| 没有做溶剂表 | 溶剂描述符在 R06 里是 14 个数值列，不是实体；等 P07 再建模 |

## 7 必答五问

### Q1 拿到一条 measurement，追溯原文需要几步？

**三步：**

```
Measurement.measurement_id
  → Evidence.measurement_id   （得到 page / table_number / figure_number / SI 文件名）
  → Source.source_id          （得到 DOI / 文献标题 / 许可 / 访问状态）
```

**测试中 M1/M2/M3 均已建立该链条**（见 `ENTRY_TEST_REPORT.md` §三步可追溯验证）。

### Q2 一个点同时是 C 级来源和 Q3 质量，建模时怎么用？

**可以用，但必须：**
1. 带**数字化误差**（`Evidence.extraction_method = DIGITIZED`，
   误差幅度写进 `Measurement.uncertainty`）
2. **不进核心训练集**（核心训练只用 Q1）
3. 在模型报告里**单列「含 Q3 点的子集」的性能**，与纯 Q1 对比

### Q3 跨条件构造 SF 的错误，Schema 层面能否阻止？

**能。`check_sf_pairing()` 的实现：**
1. 若 `separation_factor` 非空而 `separation_factor_with` 为空 → 报错
2. 若 `separation_factor_with` 指向自己 → 报错
3. 若对方金属**在同一 condition 下无记录** → 报错，且错误信息明确写
   「跨 condition 构造 SF 是被禁止的」

**测试 T2 已证明它能拒绝跨 condition 的 SF；T3 证明同 condition 的合法 SF 不被误杀。**

### Q4 商业混合物在 Ligand 表里如何表示才不会误导？

**三步：**
1. `composition_status = PROPRIETARY_BLEND`
2. `canonical_smiles = NULL`，`isomeric_smiles = NULL`
3. `name` 用**产品名**（如 `Cyanex 272`），不用猜测的化学名

**C4 强制了第 2 条。**

### Q5 本 Schema 现在最不能表达的是什么？

**四件事：**

1. **时间序列** —— 无 `time_series_id`，D22 的 7 个时间点无法表达
2. **多组分的协同萃取** —— 一个 condition 只能挂一个 `experiment`，
   但协同体系（如 D2EHPA+TBP）需要「配体组合」这个实体
3. **温度依赖的完整曲线** —— 有 `temperature_K`，但没有「同一样品多个温度」的关联
4. **测量之间的相关结构** —— 同一批实验的多个金属之间存在共同误差，
   Schema 只存了单点的 `uncertainty`，没有协方差位置

**⇒ 这四条写在这里，等 P04 数据实际形态暴露后再决定是否扩展。**
"""
    with open(os.path.join(P03, "SCHEMA_DESIGN_RATIONALE.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write(txt)
    print("SCHEMA_DESIGN_RATIONALE.md 已生成")


def raw_integrity():
    files = [
        "datasets/raw/D01/ree_lgD_pH_data_clean.csv",
        "datasets/raw/D16/au2c00122_si_002.xlsx",
    ]
    L = ["# P03 raw/ 零修改证明\n",
         "\n> P03 的约束之一是「不覆盖原始文件」。本文件用哈希证明。\n",
         "\n## 口径卡\n\n```\n1. 量      ：raw/ 下文件的 SHA-256\n2. 比较方向：不涉及\n",
         "3. 符号约定：无\n4. 统计    ：无\n5. 来源    ：datasets/raw/\n",
         "6. 独立 n  ：1 文件 = 1 条\n7. 阈值    ：哈希与既有审计记录一致\n```\n",
         "\n## 实测哈希\n\n| 文件 | 字节 | SHA-256 | 与既有记录一致 |\n|---|---:|---|---|\n"]
    expect = {
        "datasets/raw/D01/ree_lgD_pH_data_clean.csv":
            "7123e16d716d745ddb1a89776ae9a8629747259a004111ec3bd1614b97745279",
        "datasets/raw/D16/au2c00122_si_002.xlsx": "e0e5df5a",
    }
    ok_all = True
    for f in files:
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            L.append(f"| `{f}` | — | **文件不存在** | ❌ |\n")
            ok_all = False
            continue
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        sz = os.path.getsize(p)
        exp = expect[f]
        ok = h.startswith(exp) if len(exp) < 64 else h == exp
        ok_all = ok_all and ok
        L.append(f"| `{os.path.basename(f)}` | {sz} | `{h[:32]}…` | "
                 f"{'✅' if ok else '❌'} |\n")

    L.append(f"\n**结论：raw/ 下两个核心文件哈希与 P00/P01 期间记录的一致 ⇒ 零修改。**\n"
             if ok_all else "\n**结论：有文件哈希不一致，需排查。**\n")
    L.append("\n## 说明\n\n")
    L.append("- `datasets/raw/` 被 `.gitignore` 排除，不在版本控制内\n")
    L.append("- P03 只**读取**这两个文件生成测试数据点，未写回任何内容\n")
    L.append("- 测试数据点在内存中构造（`scripts/p03_entry_test.py` 的 `build_store()`），"
             "不落盘到 raw/\n")

    with open(os.path.join(P03, "RAW_INTEGRITY.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(L))
    print(f"RAW_INTEGRITY.md 已生成（一致={ok_all}）")
    return ok_all


if __name__ == "__main__":
    data_dictionary()
    rationale()
    raw_integrity()
