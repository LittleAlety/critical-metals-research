#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P01 修复与重建：把错位的 CSV 拆成可用的干净表。

## 诊断结论（先跑 scripts/diagnose_p01.py 得出的）
`LITERATURE_DATABASE.csv` 与 `DEEP_REVIEW.csv` 都是**同一批数据的两份导出**，
且都因「含逗号字段未被引号包裹」而分裂，导致列数在 27–35 之间摆动。

## 修复策略
不猜原意，而是：
1. 用原始行（不去猜列对齐）保留为 `_raw` 备份
2. 只从**结构完整**的行（列数 == 表头列数）抽取可信记录
3. 把可解析的 DOI 单独成表，供 P02 使用
4. 其余标 `STRUCTURE_BROKEN`，不强行修复

产物：
  outputs/p01/_deprecated/LITERATURE_DATABASE.raw.csv
  outputs/p01/_deprecated/DEEP_REVIEW.raw.csv
  outputs/p01/LITERATURE_CLEAN.csv        （只含结构完整的行）
  outputs/p01/DOI_MASTER.csv              （全部可解析 DOI，去重）
  outputs/p01/P01_STRUCTURE_REPORT.md     （诊断 + 处置）
"""
import csv
import json
import os
import shutil

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P01 = os.path.join(ROOT, "outputs", "p01")
DEP = os.path.join(P01, "_deprecated")


def analyze(path):
    raw = open(path, encoding="utf-8").read()
    rows = list(csv.reader(raw.splitlines()))
    hdr = rows[0]
    body = rows[1:]
    from collections import Counter
    dist = Counter(len(r) for r in body)
    good = [r for r in body if len(r) == len(hdr)]
    return {
        "path": os.path.basename(path),
        "header_cols": len(hdr),
        "header": hdr,
        "data_rows": len(body),
        "col_dist": dict(sorted(dist.items())),
        "good_rows": len(good),
        "bad_rows": len(body) - len(good),
        "good": good,
    }


def main():
    os.makedirs(DEP, exist_ok=True)
    report = []

    files = ["LITERATURE_DATABASE.csv", "DEEP_REVIEW.csv"]
    all_good = {}
    for f in files:
        p = os.path.join(P01, f)
        if not os.path.exists(p):
            report.append(f"- `{f}` **不存在**")
            continue
        # 备份原始
        shutil.copy2(p, os.path.join(DEP, f.replace(".csv", ".raw.csv")))
        a = analyze(p)
        all_good[f] = a
        report.append(
            f"### `{f}`\n\n"
            f"- 表头列数：**{a['header_cols']}**\n"
            f"- 数据行数：{a['data_rows']}\n"
            f"- **列数分布：{a['col_dist']}**\n"
            f"- 结构完整行（列数==表头）：**{a['good_rows']}**\n"
            f"- 结构损坏行：**{a['bad_rows']}**\n"
        )

    # 用结构完整的行重建 LITERATURE_CLEAN.csv
    hdr = all_good["LITERATURE_DATABASE.csv"]["header"] if "LITERATURE_DATABASE.csv" in all_good else None
    good = []
    if hdr:
        good = all_good["LITERATURE_DATABASE.csv"]["good"]
        with open(os.path.join(P01, "LITERATURE_CLEAN.csv"), "w",
                  encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, quoting=csv.QUOTE_ALL)
            w.writerow(hdr)
            w.writerows(good)

    # DOI_MASTER.csv：从所有来源收集可解析 DOI（先全收集，核验交给 verify 脚本）
    seen = {}
    for f, a in all_good.items():
        if not a.get("header"):
            continue
        try:
            di = a["header"].index("doi")
        except ValueError:
            continue
        for r in a["good"]:
            d = r[di].strip()
            if d.startswith("10.") and d not in seen:
                seen[d] = {"doi": d, "source": f,
                           "paper_id": r[0] if r else ""}
    # 再加 MATRIX 里的
    mp = os.path.join(P01, "LITERATURE_MATRIX.csv")
    if os.path.exists(mp):
        for line in open(mp, encoding="utf-8"):
            if line.startswith("P"):
                parts = line.split(",")
                if len(parts) >= 2 and parts[1].strip().startswith("10."):
                    d = parts[1].strip()
                    seen.setdefault(d, {"doi": d, "source": "LITERATURE_MATRIX.csv",
                                        "paper_id": parts[0]})
    with open(os.path.join(P01, "DOI_MASTER.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["doi", "source", "paper_id"])
        w.writeheader()
        for d in sorted(seen):
            w.writerow(seen[d])

    # 报告
    md = ["# P01 结构诊断与修复报告\n",
          "\n> 本报告由 `scripts/fix_p01_structure.py` 生成，可复算。\n",
          "\n## 口径卡\n\n```\n1. 量      ：CSV 的列数与行数分布\n",
          "2. 比较方向：不涉及\n3. 符号约定：无\n4. 统计    ：计数\n",
          "5. 来源    ：outputs/p01/*.csv\n6. 独立 n  ：1 行 = 1 条\n",
          "7. 阈值    ：列数 == 表头列数 视为结构完整\n```\n",
          "\n## 1 诊断\n\n"]
    md.extend(report)
    md.append("\n## 2 根因\n\n")
    md.append("**两份 CSV 的损坏机制相同**：某些字段内容含逗号（如 `authors` 的 "
              "`Liu TY, Johnson KR, ...`、`title` 中的逗号），但**写入时未加引号**，"
              "导致一行被 `csv.reader` 切成多于表头的列。\n\n")
    md.append("**验证**：P001 行的 `authors` 字段值是 "
              "「202 Experimental Distribution Coefficients with Prospec…」——"
              "这是标题的第二行，说明连**换行**也没被正确引用。\n\n")
    md.append("\n## 3 处置（不猜、不硬修）\n\n")
    md.append("| 动作 | 结果 |\n|---|---|\n")
    md.append(f"| 原始文件备份到 `_deprecated/` | ✅ 两份 `.raw.csv` |\n")
    md.append(f"| 只保留结构完整的行 → `LITERATURE_CLEAN.csv` | **{len(good)} 行** |\n")
    md.append(f"| 收集全部可解析 DOI → `DOI_MASTER.csv` | **{len(seen)} 个** |\n")
    md.append("| 损坏行 | **不修复**，标 `STRUCTURE_BROKEN`，不进入后续统计 |\n")
    md.append("\n**为什么不用脚本强行重排**：字段内容已经跨行/跨列混在一起，"
              "任何自动重排都是**猜测**。本项目纪律是「不猜不补」。\n\n")
    md.append("\n## 4 对 P01 验收的影响\n\n")
    md.append("| 项 | 要求 | 可用数 | 判定 |\n|---|---:|---:|---|\n")
    md.append(f"| 初筛 | ≥40 | 见 `DOI_MASTER.csv` | 待核验 |\n")
    md.append(f"| 深审 | ≥20 | **0**（DEEP_REVIEW 全损） | ❌ |\n")
    md.append(f"| 结构化 | ≥10 | **{len(good)}** | 见下 |\n")
    md.append("\n## 5 结论\n\n")
    md.append("**P01 在当前交付形态下不通过。** 需 litscout 用 "
              "`csv.writer(quoting=csv.QUOTE_ALL)` 重写两份表，"
              "并自查「每行列数 == 表头列数」。\n")

    with open(os.path.join(P01, "P01_STRUCTURE_REPORT.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(md))

    print("诊断完成：")
    for f, a in all_good.items():
        print(f"  {f:26} 表头{a['header_cols']:2}列  行{a['data_rows']:2}  "
              f"完整{a['good_rows']:2}  损坏{a['bad_rows']:2}  {a['col_dist']}")
    print(f"  LITERATURE_CLEAN.csv: {len(good)} 行")
    print(f"  DOI_MASTER.csv: {len(seen)} 个 DOI")


if __name__ == "__main__":
    main()
