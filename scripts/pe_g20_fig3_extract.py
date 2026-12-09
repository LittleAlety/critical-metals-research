#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g20_fig3_extract.py — Liu 2022 Fig. 3：Lᴵᴵ 的 D_Ln 随酸度曲线（H07 的完整曲线）
=====================================================================================
CALIBER_CARD
  C  Context      : H07（取代基移动选择性平台位置）的 `new_data_required` 是
                    「**matched full curves with uncertainties**」。
                    **Liu 2022 的 Fig. 3 正是本介质下的完整酸度曲线**：
                    「Effect of HNO₃ on the extraction of Ln(III) by Lᴵᴵ in
                    40/60 (v/v)% n-octanol/kerosene (O:A = 1:1, [Ln³⁺]init = 3 mM)」，
                    酸度范围 **0.5–6 M HNO₃**（原文正文明示）。
                    **★ 该图块是 PDF 内嵌的原始位图**（xref=10，非矢量）⇒ 可直接高分辨率提取。
  A  Assumption   : ①先以高分辨率导出图块；
                    ②用**图内可读的元素标记与坐标刻度**做像素标定
                       （**用 Table 1 在 3 M HNO₃ 的 D 值作自校验**，同 PE-G14 纪律）；
                    ③若图内为多色分线，则按颜色分割提取各元素曲线。
  L  Limitation   : ①位图分辨率决定读图精度；
                    ②若 3 M HNO₃ 处的读数与 Table 1 偏差过大 ⇒ 拒绝输出。
  I  Input        : PLAN_D/raw/source_pdf/d1ra07020g.pdf 的图像块 xref=10
  B  Bounds       : 只读；输出 PNG + 提取结果 + 校验报告
  E  Expectation  : 至少 Lᴵᴵ 一条曲线在多个酸度点的 D 值，且 3 M 点能复现 Table 1
  R  Reproduce    : python scripts/pe_g20_fig3_extract.py
"""
import os
import sys

import pymupdf

PDF = "PLAN_D/raw/source_pdf/d1ra07020g.pdf"
OUT_DIR = "PLAN_E/g20_liu2022_fig3"
FIGS = os.path.join(OUT_DIR, "figs")


def main():
    if not os.path.exists(PDF):
        print("缺 %s" % PDF)
        return 1
    os.makedirs(FIGS, exist_ok=True)
    doc = pymupdf.open(PDF)
    page = doc[1]

    # ---- 1) 导出图像块 ----
    out = []
    for im in page.get_images(full=True):
        xref = im[0]
        rects = page.get_image_rects(xref)
        if not rects:
            continue
        r = rects[0]
        d = doc.extract_image(xref)
        p = os.path.join(FIGS, "xref%d.%s" % (xref, d["ext"]))
        with open(p, "wb") as f:
            f.write(d["image"])
        out.append((xref, r, p, d["width"], d["height"]))
        print("  xref=%-3d 位置(%.0f,%.0f)-(%.0f,%.0f)  原图 %dx%d  → %s"
              % (xref, r.x0, r.y0, r.x1, r.y1, d["width"], d["height"], p))

    # ---- 2) 也渲染裁剪区域（矢量版可能更清晰）----
    for xref, r, p, w, h in out:
        clip = pymupdf.Rect(r.x0, r.y0, r.x1, r.y1)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(600 / 72.0, 600 / 72.0), clip=clip)
        pc = os.path.join(FIGS, "xref%d_render600.png" % xref)
        pix.save(pc)
        print("  裁剪渲染 600dpi → %s (%dx%d)" % (pc, pix.width, pix.height))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
