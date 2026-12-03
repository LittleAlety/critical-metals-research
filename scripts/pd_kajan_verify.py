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
  A  Assumption   : Europe PMC XML 中配位数表是 **table-wrap-group id=tab3**，
                    其内部含两张 <table>（d64e1145 = 烷烃+仲醇 11 行；
                    d64e1252 = 伯醇+仲酮 12 行），合计 23 行。
                    ★ 2026-12-03 修正（DEC-922）：原用正则按 <table-wrap> 逐个切分，
                    会把两张子表当成两个独立表（index 2、3）——恰好对，但不知其关系。
                    现改用 ElementTree 按 id 定位 group 后遍历内部 table，与
                    independent-auditor 的方法一致。
  L  Limitation   : 若原文有合并单元格或脚注行，解析会偏移；需打印原始单元格逐行人工核对。
  I  Input        : PLAN_D/raw/literature/kajan2021_fulltext.xml
  B  Bounds       : 只读；输出到 PLAN_D/raw/literature/
  E  Expectation  : 打印每行原始单元格 + 解析结果，供逐项核对
  R  Reproduce    : python scripts/pd_kajan_verify.py
"""
import os
import csv
import xml.etree.ElementTree as ET

XML = "PLAN_D/raw/literature/kajan2021_fulltext.xml"
CSV_OUT = "PLAN_D/raw/literature/kajan2021_ligand_numbers.csv"


def cell_text(c):
    return " ".join("".join(c.itertext()).split())


def cells_of(tr):
    out = []
    for c in list(tr):
        if c.tag in ("td", "th"):
            out.append(cell_text(c))
    return out


def main():
    root = ET.parse(XML).getroot()
    groups = root.findall(".//table-wrap-group") + root.findall(".//table-wrap")
    print("表元素总数（table-wrap + table-wrap-group）：%d" % len(groups))
    for g in groups:
        print("  tag=%-18s id=%s" % (g.tag, g.get("id")))

    target = None
    for g in groups:
        if g.get("id") == "tab3":
            target = g
            break
    if target is None:
        print("[失败] 未找到 id=tab3")
        return 1

    tables = target.findall(".//table")
    print("\n★ tab3 是 %s，内含 %d 张 <table>（DEC-922）"
          % (target.tag, len(tables)))

    parsed = []
    for ti, t in enumerate(tables):
        rows = t.findall(".//tr")
        print("\n" + "=" * 78)
        print("子表 %d：%d 行" % (ti + 1, len(rows)))
        print("=" * 78)
        for ri, tr in enumerate(rows):
            cs = cells_of(tr)
            print("  row%-2d (%d cells): %s" % (ri, len(cs), " | ".join(cs)))
            if not cs or cs[0].lower().startswith("diluent"):
                continue
            if len(cs) >= 6:
                if cs[0]:
                    parsed.append(dict(diluent=cs[0], n_Eu=cs[1], n_Am=cs[2],
                                       sub=ti + 1, half="left"))
                if cs[3]:
                    parsed.append(dict(diluent=cs[3], n_Eu=cs[4], n_Am=cs[5],
                                       sub=ti + 1, half="right"))
            elif len(cs) >= 3:
                parsed.append(dict(diluent=cs[0], n_Eu=cs[1], n_Am=cs[2],
                                   sub=ti + 1, half="?"))

    print("\n" + "=" * 78)
    print("解析结果：%d 行" % len(parsed))
    print("=" * 78)
    print("%-14s %-18s %-18s %s" % ("diluent", "n_Eu", "n_Am", "来源"))
    for p in parsed:
        print("%-14s %-18s %-18s 子表%d/%s"
              % (p["diluent"], p["n_Eu"], p["n_Am"], p["sub"], p["half"]))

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
