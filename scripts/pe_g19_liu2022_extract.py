#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g19_liu2022_extract.py — Liu 2022 (RSC Adv.)：本介质下的 LI/LII 全镧系 log D 提取
=====================================================================================
CALIBER_CARD
  C  Context      : 本项目介质（3 M HNO₃ / 1-辛醇-煤油 / [L]=0.024 M）下的
                    **LI(=DMDODGA) 与 LII** 的全镧系数据，是 H01/H15/H16 的关键缺口。
                    Liu et al. 2022, *RSC Adv.* 12, 790（DOI 10.1039/D1RA07020G），
                    **PDF 已在库**（PLAN_D/raw/source_pdf/d1ra07020g.pdf）。
                    本脚本用**图像级提取 + Table 1 反标定自校验**（同 PE-G14 方法）
                    读取该文图中的全镧系 log D。
  A  Assumption   : ①先定位含 LI/LII 全镧系曲线的图页；
                    ②对该页渲染 PNG；
                    ③按颜色分割提取数据点；
                    ④用该文 **Table 1 的印刷 D 值**反标定并自校验。
  L  Limitation   : ①若该文的图不是分色（可能黑白/灰度），颜色分割失效 ⇒ 需改用形状；
                    ②读图精度 ±0.05–0.1 log 单位（L1）。
  I  Input        : PLAN_D/raw/source_pdf/d1ra07020g.pdf
  B  Bounds       : 只读；输出 PNG + 提取结果 + 校验报告
  E  Expectation  : LI/LII 的全镧系 log D，且能被 Table 1 复现
  R  Reproduce    : python scripts/pe_g19_liu2022_extract.py
"""
import os
import re
import sys
import zlib

import pymupdf

PDF = "PLAN_D/raw/source_pdf/d1ra07020g.pdf"
OUT_DIR = "PLAN_E/g19_liu2022"


def main():
    if not os.path.exists(PDF):
        print("缺 %s" % PDF)
        return 1
    os.makedirs(os.path.join(OUT_DIR, "figs"), exist_ok=True)
    doc = pymupdf.open(PDF)
    print("页数: %d" % doc.page_count)

    # ---- 1) 找出含 LI/LII 曲线与图注的页 ----
    for pi in range(doc.page_count):
        page = doc[pi]
        txt = page.get_text()
        head = " ".join(txt.split())[:130]
        hits = []
        for kw in ("Fig. 3", "Fig. 4", "Fig. 5", "Table 1", "Table 2",
                   "distribution ratio", "separation factor"):
            if kw in txt:
                hits.append(kw)
        print("  p%-2d %-38s %s" % (pi + 1, head[:38], ",".join(hits)))
        if pi >= 8:
            break

    # ---- 2) 渲染候选页 ----
    for pi in range(doc.page_count):
        page = doc[pi]
        txt = page.get_text()
        if "Fig. 3" in txt or "Fig. 4" in txt:
            pix = page.get_pixmap(matrix=pymupdf.Matrix(300 / 72.0, 300 / 72.0))
            p = os.path.join(OUT_DIR, "figs", "page%d.png" % (pi + 1))
            pix.save(p)
            print("\n已渲染 p%d -> %s (%d×%d)" % (pi + 1, p, pix.width, pix.height))
            # 打印该页图注
            for m in re.finditer(r"(Fig\.\s*\d+[^\n]{0,240})", txt):
                s = " ".join(m.group(1).split())
                if "D" in s or "lanthanide" in s.lower():
                    print("   ", s[:220])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
