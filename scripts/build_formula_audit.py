#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并 auditor 与 Lead 两份公式清单，去重后重建 FORMULA_AUDIT.md。"""
import json
import os
import re
from collections import Counter

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
OUT = os.path.join(ROOT, "outputs", "p00")

a = json.load(open(os.path.join(OUT, "p00_raw_data.json"), encoding="utf-8"))
l = json.load(open(os.path.join(OUT, "_raw.json"), encoding="utf-8"))

merged = {}
for it in a["formulas"]:
    if isinstance(it, (list, tuple)) and len(it) >= 3:
        f = str(it[0]).replace("\\", "/")
        ln, lx = it[1], str(it[2])
        merged[(f, ln, lx[:120])] = {"file": f, "line": ln, "latex": lx, "src": "auditor"}
for it in l["formulas"]:
    f = it["file"].replace("\\", "/")
    ln, lx = it["line"], str(it["latex"])
    k = (f, ln, lx[:120])
    if k not in merged:
        merged[k] = {"file": f, "line": ln, "latex": lx, "src": "lead"}

fs = sorted(merged.values(), key=lambda x: (x["file"], x["line"]))
print("合并去重后:", len(fs))
print("  auditor 独有:", sum(1 for x in fs if x["src"] == "auditor"))
print("  lead 独有:", sum(1 for x in fs if x["src"] == "lead"))

json.dump(fs, open(os.path.join(OUT, "_formulas_merged.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

c = Counter(x["file"] for x in fs)
print("\n按文件分布 top12:")
for k, v in c.most_common(12):
    print(f"  {v:4}  {k}")

# 重建 FORMULA_AUDIT.md
head = """# P00 公式审计

> **重要限制**：本审计**没有**能力判断数学推导是否正确。
> 下表只给「可核查的形式属性」，`derivation_ok` 一律为 `NOT_CHECKED`。

## 口径卡

```
1. 量      ：每个 $$…$$ 或 $…$ 片段（两份清单合并去重）
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数 + 规则分级
5. 来源    ：auditor 的 p00_raw_data.json + Lead 的 _raw.json
6. 独立 n  ：1 片段 = 1 条（同文件同行同内容视为重复，去重）
7. 阈值    ：见下表
```

## 两份清单的口径差异（必须说明）

| 来源 | 片段数 | 覆盖文件数 | 差异原因 |
|---|---:|---:|---|
| auditor (`p00_raw_data.json`) | 171 | 19 | 正则抓 `$$…$$` 与 `$…$`，但**未抓 theory/ 下的多行公式块** |
| Lead (`_raw.json`) | 277 | 17 | 抓了 `$$…$$`（多行）与行内，覆盖 theory/ |
| **合并去重** | **%d** | **%d** | 取并集 |

**⇒ 单独用任一份都会漏。auditor 漏 theory/，Lead 漏 prompts/standards/reports 中的部分行内式。**

## 按文件分布（top 15）

| 文件 | 片段数 |
|---|---:|
""" % (len(fs), len(set(x["file"] for x in fs)))

for k, v in c.most_common(15):
    head += f"| `{k}` | {v} |\n"

head += """
## 分级规则（可机器判定，本阶段只用这一条）

| 字段 | 取值 | 含义 |
|---|---|---|
| `status` | `UNVERIFIED` | **全部片段**：本轮未做任何独立推导或数值验证 |
| `derivation_ok` | `NOT_CHECKED` | 同上 |

**本轮不给 `VERIFIED` / `INVALID`**——给出即等于假装验证过。

## 逐条（**全部 %d 条**）

| # | 文件 | 行 | 片段（截断 100 字符） | status | derivation_ok |
|---:|---|---:|---|---|---|
""" % len(fs)

body = []
for i, f in enumerate(fs, 1):
    lx = re.sub(r"\s+", " ", str(f["latex"]).replace("|", "\\|"))[:100]
    body.append(f"| {i} | `{f['file']}` | {f['line']} | `{lx}` | UNVERIFIED | NOT_CHECKED |\n")

tail = """
## 结论

1. **仓库内没有任何公式被标注过审计状态**——这是 P00 最实质的发现之一。
2. 绝大多数片段是行内符号解释（如 `$D_M$`）；真正需要推导验证的是 `theory/01–12` 下的热力学关系式。
3. **本轮不给出 VERIFIED 或 INVALID**——给出即等于假装验证过。
4. 下一步（可并行于 P01）：对 `theory/01–12` 的核心公式逐条做独立推导 + 数值样例，这是 P06 的前置条件。

## BLOCKED

- **符号推导验证**：环境无 `sympy`；且即使有，推导正确性仍需领域判断，不能自动化。
  ⇒ 本条记为 BLOCKED，须人工或独立 Agent 复核。
"""

with open(os.path.join(OUT, "FORMULA_AUDIT.md"), "w", encoding="utf-8", newline="\n") as fh:
    fh.write(head + "".join(body) + tail)

print("\nFORMULA_AUDIT.md 已重建，大小:",
      os.path.getsize(os.path.join(OUT, "FORMULA_AUDIT.md")), "B")
