#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_kajan_verify.py — 独立核对 Kajan 2021 配位数表的提取（双栏布局）
================================================================
CALIBER_CARD
  C  Context      : Kajan 2021 的配位数显示「仅换稀释剂 n 从 3.7 掉到 2.74」，
                    是 LI/LII 结构效应（0.069）的 14 倍，直接影响「结构 vs 条件」
                    的判断。但该表是双栏布局（左半=烷烃/伯醇，右半=仲醇/仲酮），
                    正则提取易错位，必须独立核对。
  A  Assumption   : Europe PMC XML 的 table-wrap 第 3、4 个为配位数表；
                    每行 6 个单元格时左半=前 3、右半=后 3。
  L  Limitation   : 若原文有合并单元格或脚注行，解析会偏移；需打印原始单元格逐行人工核对。
  I  Input        : PLAN_D/raw/literature/kajan2021_fulltext.xml
  B  Bounds       : 只读；输出到 PLAN_D/raw/literature/
  E  Expectation  : 打印每行原始单元格 + 解析结果，供逐项核对
  R  Reproduce    : python scripts/pd_kajan_verify.py
"""
import os
import re
import csv

XML = "PLAN_D/raw/literature/kajan2021_fulltext.xml"
CSV_OUT = "PLAN_D/raw/literature/kajan2021_ligand_numbers.csv"


def cells(row_html):
    out = []
    for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row_html, re.S):
        t = re.sub(r"<[^>]+>", "", c)
        t = re.sub(r"\s+", " ", t).strip()
        out.append(t)
    return out


def main():
    s = open(XML, "rb").read().decode("utf-8", "ignore")
    tabs = list(re.finditer(r"<table-wrap[^>]*>(.*?)</table-wrap>", s, re.S))
    print("XML 中 table-wrap 数：%d" % len(tabs))

    parsed = []
    for idx in (2, 3):
        if idx >= len(tabs):
            print("[缺失] 表 %d" % (idx + 1))
            continue
        seg = tabs[idx].group(1)
        lab = re.search(r"<label>(.*?)</label>", seg, re.S)
        cap = re.search(r"<caption>(.*?)</caption>", seg, re.S)
        L = re.sub(r"<[^>]+>", "", lab.group(1)).strip() if lab else "?"
        C = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cap.group(1))).strip() if cap else ""
        print("\n" + "=" * 78)
        print("table-wrap #%d   label=%s" % (idx + 1, L))
        print("caption: %s" % C[:160])
        print("=" * 78)

        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", seg, re.S)
        print("原始行数：%d" % len(rows))
        for ri, r in enumerate(rows):
            cs = cells(r)
            print("  row%-2d (%d cells): %s" % (ri, len(cs), " | ".join(cs)))
            if not cs:
                continue
            if cs[0].lower().startswith("diluent"):
                continue
            if len(cs) >= 6:
                parsed.append(dict(diluent=cs[0], n_Eu=cs[1], n_Am=cs[2],
                                   table=idx + 1, half="left"))
                parsed.append(dict(diluent=cs[3], n_Eu=cs[4], n_Am=cs[5],
                                   table=idx + 1, half="right"))
            elif len(cs) >= 3:
                parsed.append(dict(diluent=cs[0], n_Eu=cs[1], n_Am=cs[2],
                                   table=idx + 1, half="?"))

    print("\n" + "=" * 78)
    print("解析结果：%d 行" % len(parsed))
    print("=" * 78)
    print("%-14s %-18s %-18s %s" % ("diluent", "n_Eu", "n_Am", "来源"))
    for p in parsed:
        print("%-14s %-18s %-18s 表%d/%s"
              % (p["diluent"], p["n_Eu"], p["n_Am"], p["table"], p["half"]))

    # 与已保存的 CSV 对比
    if os.path.exists(CSV_OUT):
        print("\n" + "=" * 78)
        print("与已保存 CSV 对比")
        print("=" * 78)
        old = {}
        with open(CSV_OUT, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                old[r["diluent"].strip()] = (r["n_Eu"].strip(), r["n_Am"].strip())
        mismatch = 0
        for p in parsed:
            d = p["diluent"].strip()
            if d in old:
                if old[d] != (p["n_Eu"], p["n_Am"]):
                    print("  ★不一致 %-14s CSV=%s/%s  XML=%s/%s"
                          % (d, old[d][0], old[d][1], p["n_Eu"], p["n_Am"]))
                    mismatch += 1
        only_csv = set(old) - {p["diluent"].strip() for p in parsed}
        only_xml = {p["diluent"].strip() for p in parsed} - set(old)
        print("  数字不一致：%d 项" % mismatch)
        print("  仅在 CSV：%s" % (sorted(only_csv) if only_csv else "无"))
        print("  仅在 XML：%s" % (sorted(only_xml) if only_xml else "无"))
        print("  CSV 共 %d 行，XML 解析 %d 行" % (len(old), len(parsed)))


if __name__ == "__main__":
    main()
