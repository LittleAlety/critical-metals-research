#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g09_kolesar.py — Kolesar et al. 2024 (ACS Omega)：对称性降低与分离因子的关系
=====================================================================================
CALIBER_CARD
  C  Context      : **Kolesar et al., 「Improving Americium/Curium Separation Factors in the
                    AmSel Process through Symmetry Lowering of the Diglycolamide Extractant」,
                    *ACS Omega* 2024, DOI `10.1021/acsomega.4c06426`**
                    （**完全开放获取**，Europe PMC 全文 PMC11635462，181 KB XML）。
                    **★ 主题正是 H01「两端取代基均衡」**：通过**降低 DGA 的对称性**
                    （对称 TODGA → 非对称 iPDdDGA/iBDdDGA/BDdDGA/PDdDGA/PnDdDGA/pipDdDGA）
                    来改变萃取与分离行为。
  A  Assumption   : 数值从 Europe PMC 的**结构化全文 XML** 中提取（表格 → 逐格），
                    并保留表号/图号出处。
  L  Limitation   : ①主体是 **Am/Cm**（锕系）分离，镧系部分有限；
                    ②有机相含 5 vol% 1-辛醇（与本项目条件不同）；
                    ③「对称性降低」与本项目 H01 的「两端取代基均衡」**概念相关但不完全等同**
                    （H01 关注的是两端等价性本身）。
  I  Input        : Europe PMC fullTextXML (PMC11635462)
  B  Bounds       : 只读；输出结构化 CSV + 分析
  E  Expectation  : 对称性降低与萃取/分离行为的定量关系
  R  Reproduce    : python scripts/pe_g09_kolesar.py
"""
import csv
import os
import re
import xml.etree.ElementTree as ET

XML = "PLAN_E/g09_kolesar2024/PMC11635462_kolesar2024_fulltext.xml"
OUT_DIR = "PLAN_E/g09_kolesar2024"


def text_of(el):
    return " ".join("".join(el.itertext()).split())


def main():
    if not os.path.exists(XML):
        print("缺 %s" % XML)
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    tree = ET.parse(XML)
    root = tree.getroot()

    # ---- 抓表格 ----
    rows_out = []
    for tw in root.iter("table-wrap"):
        label = ""
        cap = ""
        for c in tw:
            if c.tag == "label":
                label = text_of(c)
            if c.tag == "caption":
                cap = text_of(c)
        for tb in tw.iter("table"):
            for tr in tb.iter("tr"):
                cells = []
                for c in tr:
                    if c.tag in ("td", "th"):
                        cells.append(text_of(c))
                if cells:
                    rows_out.append((label, cap, cells))

    print("=" * 92)
    print("Kolesar et al. 2024 (ACS Omega)：对称性降低与分离")
    print("=" * 92)
    print("表格数（含行）：%d" % len(rows_out))

    # 摘要
    print("\n【1】摘要")
    for ab in root.iter("abstract"):
        t = text_of(ab)
        print("  " + t[:1400])
        break

    # 所有表格逐个打印
    print("\n【2】表格内容")
    for label, cap, cells in rows_out:
        print("\n  --- %s ---" % (label or "(无编号)"))
        print("  caption: %s" % cap[:200])
        print("  " + " | ".join(cells[:14]))

    # 关键引述检索
    print("\n【3】关键段落检索")
    KEY = ["symmetry", "stereochem", "diastereomer", "asymmetric", "slope analysis",
           "1:3", "separation factor", "distribution ratio", "third phase"]
    body_text = " ".join(text_of(p) for p in root.iter("p"))
    sents = re.split(r"(?<=[.!?])\s+", body_text)
    shown = 0
    for s in sents:
        sl = s.lower()
        if any(k.lower() in sl for k in KEY) and len(s) > 60:
            print("  • " + s[:400])
            shown += 1
            if shown >= 14:
                break

    # 保存结构化表格
    fp = os.path.join(OUT_DIR, "kolesar2024_tables.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["label", "caption", "cell_index", "cell"])
        for label, cap, cells in rows_out:
            for i, c in enumerate(cells):
                w.writerow([label, cap[:300], i, c])
    print("\n-> %s（%d 行）" % (fp, len(rows_out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
