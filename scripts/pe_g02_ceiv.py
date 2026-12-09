#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_ceiv.py — 深挖 Ce(IV) 论文：第三相聚集趋势与配位化学证据
============================================================================
CALIBER_CARD
  C  Context      : Ce(IV) 论文（Sep. Purif. Technol. 2019, DOI 10.1016/j.seppur.2019.02.007）
                    标题含「Experimental evidence and quantum chemical insights into extraction
                    and third phase aggregation trends」——**H12（聚集非单调）与 H14（三相）**
                    的潜在直接证据。本脚本做定向挖掘。
  A  Assumption   : 关键词段落检索 + 数值邻接抽取；结果仅作线索，采纳须回原文核对。
  L  Limitation   : 该 PDF 文本层较完整（表头以「Page N of M」标记），但数学字体子集
                    会拆字；表格数值可能残缺。
  I  Input        : PLAN_E/g02_papers/Experimental evidence...pdf 的提取文本
  B  Bounds       : 只读；输出到 PLAN_E/g02_papers/
  E  Expectation  : 第三相/聚集趋势的定性定量线索
  R  Reproduce    : python scripts/pe_g02_ceiv.py
"""
import os
import re

TXT = ("PLAN_E/g02_papers/Experimental evidence and quantum chemical insights into "
       "extraction and third phase aggregation trends in Ce(IV) organophosphates.txt")
OUT = "PLAN_E/g02_papers/CEIV_EXTRACT.md"

PATTERNS = [
    ("第三相形成", r"third[- ]phase"),
    ("聚集/反胶束", r"aggregat|reverse micelle|micell"),
    ("临界聚集浓度", r"critical aggregation|CAC|limiting organic|LOC"),
    ("聚集度/分子数", r"aggregation number|degree of aggregation|aggregates of|tetramer|trimer|dimer"),
    ("选择性", r"separation factor|selectivity"),
    ("分配比", r"distribution ratio"),
    ("量子化学/键", r"QTAIM|BCP|bond critical|charge|electron density"),
    ("溶剂化/水", r"solvat|hydrat|water"),
    ("锕系对比", r"actinide|uranium|thorium|Pu|Am\(III\)|Np"),
]


def main():
    if not os.path.exists(TXT):
        print("提取文本不在：%s" % TXT)
        return 1
    lines = []
    for l in open(TXT, encoding="utf-8", errors="replace"):
        l = l.rstrip("\n")
        if "\t" in l:
            head, rest = l.split("\t", 1)
            if head.strip() and all(c in "0123456789" for c in head.strip()):
                lines.append((int(head.strip()), rest))
                continue
        if l.strip():
            lines.append((len(lines), l))
    print("行数 %d" % len(lines))

    L = []
    A = L.append
    A("# Ce(IV) 论文定向挖掘（第三相 / 聚集趋势）")
    A("")
    A("**论文**：Aditi Chandrasekar, N. Sivaraman, Tapan K. Ghanty, A. Suresh,")
    A("「Experimental evidence and quantum chemical insights into extraction and third phase "
      "aggregation trends in Ce(IV) organophosphates」")
    A("**DOI**：10.1016/j.seppur.2019.02.007（*Sep. Purif. Technol.* 2019）")
    A("**获取**：scihub（1.4 MB）")
    A("")
    A("**★ 纪律**：以下为关键词段落线索，采纳前须回原文核对表号/条件。")
    A("")

    stats = {}
    for name, pat in PATTERNS:
        rx = re.compile(pat, re.I)
        hits = []
        for i, (ln, txt) in enumerate(lines):
            if rx.search(txt):
                hits.append((ln, txt))
            if len(hits) >= 12:
                break
        if not hits:
            continue
        stats[name] = len(hits)
        A("## %s（%d 段命中）" % (name, len(hits)))
        A("")
        for ln, txt in hits:
            A("- L%-5d %s" % (ln, txt[:250]))
        A("")

    A("---")
    A("")
    A("## 覆盖统计")
    A("")
    A("| 主题 | 命中段数 |")
    A("|---|---|")
    for name, _ in PATTERNS:
        A("| %s | %d |" % (name, stats.get(name, 0)))

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("-> %s" % OUT)
    for name, _ in PATTERNS:
        print("  %-16s %d" % (name, stats.get(name, 0)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
