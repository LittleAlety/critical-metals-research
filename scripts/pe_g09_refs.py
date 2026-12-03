#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g09_refs.py — 从 Kolesar 2024 全文 XML 提取参考文献，并标注哪些是 DGA 实验数据源
=====================================================================================
CALIBER_CARD
  C  Context      : Kolesar 2024 的 Table 1 为每种不对称 DGA 标注了原始文献编号
                    （Tokheim28、Stamberga29、Liu30、Ravi24/22/28/31/33/34、Mossand21/32 等）。
                    **★ 反查这些引文的 DOI 与标题**，即可定位「含镧系 SF 数据」的原始文献，
                    这是解决 H01「需镧系 SF」的直接路径。
  A  Assumption   : 参考文献编号与正文中的 ref 标签对应；Europe PMC 的 ref-list 中
                    每条含 label、作者、标题、期刊、年份、DOI（若 PMC 有记录）。
  L  Limitation   : PMC 的 XML 有时会缺 DOI；缺则用 Crossref 按标题+作者反查。
  I  Input        : PLAN_E/g09_kolesar2024/PMC11635462_kolesar2024_fulltext.xml
  B  Bounds       : 只读；输出 CSV + 标注
  E  Expectation  : DGA 实验数据源文献的 DOI 清单，并按「是否含镧系」标注
  R  Reproduce    : python scripts/pe_g09_refs.py
"""
import csv
import os
import re
import xml.etree.ElementTree as ET

XML = "PLAN_E/g09_kolesar2024/PMC11635462_kolesar2024_fulltext.xml"
OUT_DIR = "PLAN_E/g09_kolesar2024"

# Table 1 里标注的 DGA 实验数据源编号 → 作者姓氏
DGA_SOURCES = {
    21: "Mossand", 22: "Ravi", 24: "Ravi", 28: "Ravi/Tokheim",
    29: "Stamberga", 30: "Liu", 31: "Ravi", 32: "Mossand/Mowafy",
    33: "Ravi", 34: "Ravi",
}


def text_of(el):
    return " ".join("".join(el.itertext()).split())


def main():
    if not os.path.exists(XML):
        print("缺 %s" % XML)
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    root = ET.parse(XML).getroot()

    refs = {}
    # PMC 的 XML 参考文献顺序即编号顺序（无 label 标签）
    for i, ref in enumerate(root.iter("ref"), start=1):
        title = ""
        for at in ref.iter("article-title"):
            title = text_of(at)
            break
        if not title:
            for st in ref.iter("source"):
                title = text_of(st)
                break
        if not title:
            title = text_of(ref)[:220]
        doi = ""
        for pid in ref.iter("pub-id"):
            if (pid.get("pub-id-type") or "").lower() == "doi":
                doi = text_of(pid)
                break
        if not doi:
            m = re.search(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+\b", text_of(ref))
            if m:
                doi = m.group(0).rstrip(".")
        jt = ""
        jte = ref.find("journal-title")
        if jte is not None:
            jt = text_of(jte)
        else:
            for st in ref.iter("source"):
                jt = text_of(st)
                break
        yr = ""
        for y in ref.iter("year"):
            yr = text_of(y)
            break
        refs[i] = dict(label=i, title=title, doi=doi,
                       journal=jt, year=yr, raw=text_of(ref)[:260])

    print("参考文献条数：%d" % len(refs))

    # 标出 DGA 数据源
    print("\n【1】Table 1 标注的 DGA 实验数据源")
    print("  %-5s %-14s %-38s %s" % ("编号", "作者", "DOI", "标题"))
    marked = []
    for num in sorted(DGA_SOURCES):
        if num not in refs:
            print("  %-5d %-14s 【不在本文参考文献中】" % (num, DGA_SOURCES[num]))
            continue
        r = refs[num]
        r["role"] = "DGA_experimental_source"
        r["author_hint"] = DGA_SOURCES[num]
        marked.append(r)
        print("  %-5d %-14s %-38s %s"
              % (num, DGA_SOURCES[num], r["doi"] or "—", r["title"][:66]))

    # 全部参考文献落表
    fp = os.path.join(OUT_DIR, "kolesar2024_references.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["label", "doi", "journal", "year", "title",
                    "is_dga_experimental_source", "author_hint", "raw"])
        for k in sorted(refs):
            r = refs[k]
            w.writerow([r["label"], r["doi"], r["journal"], r["year"], r["title"],
                        "YES" if r.get("role") else "", r.get("author_hint", ""),
                        r["raw"]])
    print("\n-> %s（%d 行）" % (fp, len(refs)))

    fp2 = os.path.join(OUT_DIR, "kolesar2024_dga_source_refs.csv")
    with open(fp2, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["label", "author_hint", "doi", "journal", "year", "title"])
        for r in marked:
            w.writerow([r["label"], r["author_hint"], r["doi"], r["journal"],
                        r["year"], r["title"]])
    print("-> %s（%d 行）" % (fp2, len(marked)))

    # 缺 DOI 的列出来，供 Crossref 反查
    missing = [r for r in marked if not r["doi"]]
    if missing:
        print("\n【2】缺 DOI（需 Crossref 反查）：%d 条" % len(missing))
        for r in missing:
            print("  [%d] %s | %s" % (r["label"], r["title"][:64], r["journal"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
