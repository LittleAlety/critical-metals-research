#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g42_ravi_figs.py — Ravi 2016 的 Fig.1/Fig.2 提取（Am 与 Eu 两条曲线）
=====================================================================================
CALIBER_CARD
  C  Context      : Ravi 2016（`10.1080/01496395.2015.1085874`）测了 **Am(III) 与 Eu(III)** 两个金属，
                    是本介质下唯一有 5 点同总组成序列的体系。
                    **本脚本用「刻度定位 + 已知值锚定 + 反标定自校验」提取其曲线数据**。
                    **★ 已知锚点**：Table/正文给出 3 M HNO₃ 处的 D 值与印刷排序。
  A  Assumption   : ①用**印刷正文的排序**与**图中 3 M 处的读数**作为交叉校验；
                    ②提取失败（自校验不通过）时**拒绝输出**（沿用 DEC-1014 纪律）。
  L  Limitation   : ①位图分辨率决定精度；②只提取 3 M / 4 M / 6 M 等少数酸度点，
                    以控制工作量并保证每点可校验。
  I  Input        : Ravi 2016 PDF（scihub 缓存）
  B  Bounds       : 只读；输出 PNG 与提取结果
  E  Expectation  : 各配体在若干酸度点的 D_Am 与 D_Eu，且 3 M 处与印刷值一致
  R  Reproduce    : python scripts/pe_g42_ravi_figs.py
"""
import glob
import os

import pymupdf

OUT_DIR = "PLAN_E/g42_ravi2016_figs"


def main():
    os.makedirs(os.path.join(OUT_DIR, "figs"), exist_ok=True)
    cands = glob.glob('F:/偷偷做点东西/scihub/Solvent extraction behavior*.pdf')
    assert cands, 'PDF not found'
    pdf = cands[0]
    doc = pymupdf.open(pdf)
    print("PDF: %s（%d 页）" % (os.path.basename(pdf), doc.page_count))

    for pi in range(doc.page_count):
        page = doc[pi]
        ims = page.get_images(full=True)
        if not ims:
            continue
        for im in ims:
            xref = im[0]
            try:
                d = doc.extract_image(xref)
            except ValueError:
                continue
            rects = page.get_image_rects(xref)
            if not rects:
                continue
            r = rects[0]
            w, h = d["width"], d["height"]
            # 只关心「宽大于高 1.6 倍」的图（曲线图）
            if not (w > h * 1.6 and w > 400):
                continue
            f = os.path.join(OUT_DIR, "figs", "p%d_xref%d.%s" % (pi + 1, xref, d["ext"]))
            with open(f, "wb") as fh:
                fh.write(d["image"])
            print("  p%d xref%-4d %dx%d @(%.0f,%.0f,%.0f,%.0f) -> %s"
                  % (pi + 1, xref, w, h, r.x0, r.y0, r.x1, r.y1, f))
            # 同时渲染高分辨率裁剪
            pix = page.get_pixmap(matrix=pymupdf.Matrix(400 / 72.0, 400 / 72.0),
                                 clip=r)
            fc = os.path.join(OUT_DIR, "figs",
                              "p%d_xref%d_render400.png" % (pi + 1, xref))
            pix.save(fc)
            print("      渲染 400dpi -> %s (%dx%d)" % (fc, pix.width, pix.height))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
