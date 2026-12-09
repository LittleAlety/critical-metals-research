#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_targeted.py — 在 scihub 论文中定向提取 LOC/CAC、配位数、聚集数等定量指标
============================================================================
CALIBER_CARD
  C  Context      : 首轮挖掘发现「critical aqueous concentration」「limiting organic
                    concentration」「stoichiometry」等关键线索。H17（溶解度）目前是
                    NOT_IDENTIFIABLE，而 LOC/CAC 正是 DGA 体系描述溶解/聚集的标准指标，
                    可能提供可量化的新维度。
  A  Assumption   : 数值紧邻关键词抽取（同一行或相邻 2 行内出现数字即关联）。
  L  Limitation   : 纯文本正则抽取，不是表格解析；数字可能来自正文叙述而非表格。
                    采纳前必须回原文核对表号与条件。
  I  Input        : PLAN_E/g02_papers/*.txt
  B  Bounds       : 只读；输出 CSV + Markdown 到 PLAN_E/g02_papers/
  E  Expectation  : LOC/CAC/配位数/聚集数 的定量抽取结果
  R  Reproduce    : python scripts/pe_g02_targeted.py
"""
import csv
import glob
import os
import re

OUT_DIR = "PLAN_E/g02_papers"

TARGETS = [
    ("CAC", r"critical aqueous concentration|CAC\b"),
    ("LOC", r"limiting organic concentration|LOC\b"),
    ("coordination_number", r"coordination number|stoichiometry of the extracted|"
                            r"ML\d|1:2|1:3|2:1|3:1"),
    ("aggregation_number", r"aggregation number|number of aggregates|"
                           r"aggregation degree|reverse micelle"),
    ("third_phase", r"third[- ]phase"),
    ("distribution_ratio", r"distribution ratio"),
    ("separation_factor", r"separation factor"),
    ("solubility", r"solubility"),
]


def load(fp):
    out = []
    for l in open(fp, encoding="utf-8", errors="replace"):
        l = l.rstrip("\n")
        if "\t" in l:
            head, rest = l.split("\t", 1)
            if head.strip() and all(c in "0123456789" for c in head.strip()):
                out.append((rest, int(head.strip())))
                continue
            out.append((l, len(out)))
            continue
        if l.strip():
            out.append((l, len(out)))
    return out


NUM = re.compile(r"[-+]?\d+(?:\.\d+)?")


def main():
    files = sorted(glob.glob(os.path.join(OUT_DIR, "*.txt")))
    rows = []
    for fp in files:
        base = os.path.basename(fp)[:60]
        lines = load(fp)
        for name, pat in TARGETS:
            rx = re.compile(pat, re.I)
            for i, (txt, ln) in enumerate(lines):
                if not rx.search(txt):
                    continue
                # 在该行与后 2 行内找数字
                window = " ".join(lines[j][0] for j in range(i, min(i + 3, len(lines))))
                nums = NUM.findall(window)
                # 过滤年份/页码等
                keep = []
                for n in nums:
                    v = float(n)
                    if v in (2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026):
                        continue
                    keep.append(n)
                if not keep:
                    continue
                rows.append(dict(
                    paper=base, metric=name, line=ln,
                    values=";".join(keep[:8]),
                    context=window[:320]))
                break   # 每篇每指标取首个命中，避免噪声
    fp_csv = os.path.join(OUT_DIR, "TARGETED_METRICS.csv")
    with open(fp_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["paper", "metric", "line", "values", "context"])
        w.writeheader()
        w.writerows(rows)

    fp_md = os.path.join(OUT_DIR, "TARGETED_METRICS.md")
    L = ["# 定向指标抽取（LOC/CAC/配位数/聚集/三相）", "",
         "**脚本**：`scripts/pe_g02_targeted.py`", "",
         "**★ 纪律**：正则抽取自正文，**不是表格解析**；采纳前必须回原文核对表号与条件。", ""]
    for name, _ in TARGETS:
        sel = [r for r in rows if r["metric"] == name]
        if not sel:
            continue
        L.append("## %s" % name)
        L.append("")
        for r in sel:
            L.append("### %s（L%d）" % (r["paper"], r["line"]))
            L.append("")
            L.append("- 数值候选：`%s`" % r["values"])
            L.append("- 上下文：%s" % r["context"].replace("\n", " "))
            L.append("")
    open(fp_md, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")

    print("-> %s（%d 行）" % (fp_csv, len(rows)))
    print("-> %s" % fp_md)
    print()
    from collections import Counter
    for k, v in Counter(r["metric"] for r in rows).items():
        print("  %-22s %d 篇命中" % (k, v))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
