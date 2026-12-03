#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g14_render_crop.py — 用 PyMuPDF 渲染并裁出 Figure 4d 面板
=====================================================================================
CALIBER_CARD
  C  Context      : 需要把 Stamberga 2020 的 Figure 4d 渲染为 PNG 以做像素级数据点提取。
                    ★ **本轮发现：PyMuPDF（fitz）在本环境现已可用** ——
                    早前 DEC-881 记录的「无 fitz/PyMuPDF」**已过期**（运行环境更新），
                    故本记录同时**撤销**该环境限制的时效性。
  A  Assumption   : 直接用 pymupdf 渲染页面（dpi 300），
                    再按比例裁出 4d 面板（页面右上第二行）。
  L  Limitation   : 面板裁剪框按比例估计；提取脚本会用 Table 1 的已知值反标定坐标轴，
                    若标定失败则裁剪框需调整。
  I  Input        : scihub 得到的 Inorg. Chem. 2020 PDF
  B  Bounds       : 只读；输出 PNG 到 PLAN_E/g12_stamberga2020/figs/
  E  Expectation  : 一张含 Figure 4d 的 PNG
  R  Reproduce    : python scripts/pe_g14_render_crop.py
"""
import os
import sys

import pymupdf

PDF = ("F:/偷偷做点东西/scihub/"
       "Structure Activity Relationship Approach toward the Improved Separation of "
       "Rare-Earth Elements Using Diglycolamids.pdf")
if not os.path.exists(PDF):
    # 实际文件名可能不同，glob 匹配
    import glob
    cands = glob.glob("F:/偷偷做点东西/scihub/Structure Activity*")
    if not cands:
        print("未找到 PDF")
        sys.exit(1)
    PDF = cands[0]
print("PDF:", PDF)

OUT = "PLAN_E/g12_stamberga2020/figs"
os.makedirs(OUT, exist_ok=True)

doc = pymupdf.open(PDF)
print("页数:", doc.page_count)
# Figure 4 在 PDF 第 4 页（索引 3）
for pi in range(min(6, doc.page_count)):
    page = doc[pi]
    txt = page.get_text()[:400].replace("\n", " ")
    print("  p%d: %s" % (pi + 1, txt[:110]))

page = doc[3]          # 第 4 页
r = page.rect
print("\n页面尺寸: %.1f × %.1f pt" % (r.width, r.height))

dpi = 300
zoom = dpi / 72.0
pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
full = os.path.join(OUT, "page4_full.png")
pix.save(full)
print("整页已存: %s (%d × %d)" % (full, pix.width, pix.height))

# Figure 4 面板 a) b) 在上行，c) d) 在下行，e) f) 再下，g) h) 最下
# 4d = 右侧第二行
for name, frac in (
        ("fig4d", (0.50, 0.24, 1.00, 0.50)),
        ("fig4c", (0.02, 0.24, 0.50, 0.50)),
):
    x0, y0, x1, y1 = frac
    clip = pymupdf.Rect(r.x0 + r.width * x0, r.y0 + r.height * y0,
                        r.x0 + r.width * x1, r.y0 + r.height * y1)
    p2 = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip)
    p = os.path.join(OUT, name + ".png")
    p2.save(p)
    print("%s: %s (%d × %d)" % (name, p, p2.width, p2.height))
