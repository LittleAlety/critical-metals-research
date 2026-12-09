#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g23_strain.py — Ellis et al. 2020 (Inorg. Chem.)：应变 vs 协调能的竞争（H06）
=====================================================================================
CALIBER_CARD
  C  Context      : **Ellis, Brigham, Delmau, Ivanov, Williams, Vo, Reinhart, Moyer,
                    Bryantsev, 「"Straining" to Separate the Rare Earths: How the Lanthanide
                    Contraction Impacts Chelation by Diglycolamide Ligands」, *Inorg. Chem.*
                    2020, 59, DOI `10.1021/acs.inorgchem.6b02156`**（ORNL + 阿贡 + 匹兹堡）。
                    **★★ 这是本项目 H06（镧系收缩结合增益与配位应变竞争）的目标文献**：
                    H06 的 `new_data_required` 是「**deformation energies and comparable
                    complex geometry**」，而该文正是
                    **「液-液萃取实验 + 溶液相 XAS + DFT 模拟」跨镧系系列**，
                    并给出**应变能（strain energies）**与**协调能（coordination energies）**的分解。
                    摘要关键句：「**An interplay between steric strain and coordination energies
                    apparently gives rise to a nonlinear trend in discriminatory lanthanide ion
                    complexation across the series.**」
  A  Assumption   : 数值逐条从**印刷正文/表格**提取（L2）；引文原句逐字引用。
  L  Limitation   : ①介质与本项目不同（需核实）；②该文的 DGA 种类需核实是否含本项目 LI。
  I  Input        : scihub 得到的 Inorg. Chem. 2020 PDF（9 页）
  B  Bounds       : 只读；输出结构化 CSV + 分析
  E  Expectation  : 应变/协调能的分解数据与「非线性趋势」的判据
  R  Reproduce    : python scripts/pe_g23_strain.py
"""
import csv
import os
import re

import pymupdf

PDF = "F:/偷偷做点东西/scihub/strain2020_lanthanide_contraction.pdf"
OUT_DIR = "PLAN_E/g23_strain2020"


def main():
    if not os.path.exists(PDF):
        print("缺 %s" % PDF)
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    doc = pymupdf.open(PDF)
    pages = [p.get_text() for p in doc]
    t = "\n".join(pages)
    print("页数 %d，文本 %d 字" % (doc.page_count, len(t)))

    # ---- 抽取关键段落 ----
    keys = [
        ("abstract_conclusion",
         r"An interplay between steric strain and coordination energies[^.]{0,400}\."),
        ("highlight",
         r"Our results highlight the importance[^.]{0,400}\."),
        ("strain_decomposition",
         r"[^.]{0,300}strain energ[^.]{0,400}\."),
        ("nonlinear",
         r"[^.]{0,300}nonlinear[^.]{0,400}\."),
        ("XAS_complex",
         r"[^.]{0,250}homoleptic[^.]{0,350}\."),
    ]
    quotes = []
    for topic, pat in keys:
        for m in re.finditer(pat, t, re.I):
            s = " ".join(m.group(0).split())
            if len(s) > 60:
                quotes.append((topic, s))
                break

    print("\n" + "=" * 92)
    print("Ellis 2020 (Inorg. Chem.)：H06 的目标文献")
    print("=" * 92)
    for topic, s in quotes:
        print("\n【%s】" % topic)
        print("  " + s[:520])

    # ---- 实验条件 ----
    print("\n" + "=" * 92)
    print("实验条件与方法")
    print("=" * 92)
    for pat in (r"[^.]{0,200}(?:TBP| tributyl phosphate)[^.]{0,200}\.",
                r"[^.]{0,200}\d+\s*M\s*HNO3[^.]{0,200}\.",
                r"[^.]{0,200}(?:isopar|kerosene|dodecane|octanol)[^.]{0,200}\.",
                r"[^.]{0,200}\bTODGA\b[^.]{0,200}\.",
                r"[^.]{0,200}DMDODGA[^.]{0,200}\.",
                r"[^.]{0,200}(?:XAS|X-ray absorption)[^.]{0,250}\.",
                r"[^.]{0,200}deformation[^.]{0,300}\."):
        for m in re.finditer(pat, t, re.I):
            s = " ".join(m.group(0).split())
            if 50 < len(s) < 420 and "REFERENCES" not in s:
                print("  •", s[:380])
                break

    # ---- 表格 ----
    print("\n" + "=" * 92)
    print("表格与图")
    print("=" * 92)
    for m in re.finditer(r"Table\s*\d+[^\n]{0,200}", t):
        print("  ", " ".join(m.group(0).split())[:190])
    for m in re.finditer(r"Figure\s*\d+[^\n]{0,200}", t):
        print("  ", " ".join(m.group(0).split())[:190])

    # ---- 保存引文 ----
    fp = os.path.join(OUT_DIR, "ellis2020_key_quotes.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["topic", "quote", "source"])
        for topic, s in quotes:
            w.writerow([topic, s, "10.1021/acs.inorgchem.6b02156, Inorg. Chem. 2020"])
    print("\n-> %s（%d 条）" % (fp, len(quotes)))

    # ---- 保存全文文本便于后续定位 ----
    fp2 = os.path.join(OUT_DIR, "ellis2020_fulltext.txt")
    with open(fp2, "w", encoding="utf-8") as f:
        f.write(t)
    print("-> %s（%d 字）" % (fp2, len(t)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
