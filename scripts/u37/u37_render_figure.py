# -*- coding: utf-8 -*-
"""
u37_render_figure.py — 渲染指定 PDF 页为 PNG（供人工/视觉核验与数字化）
=====================================================================================
CALIBER_CARD
  C  Context      : Stamberga2020 Figure 4（p.4）含 14 镧系 × 多配体的 log D 曲线，
                    必须数字化。PLAN U3.7 明确允许图像数字化，但要求标注为
                    `IMAGE_DIGITIZED`，且不得仅靠 OCR 读取图例/检出限。
                    ★ 先渲染高分辨率 PNG 供视觉核验曲线数、图例、检出限线。
  A  Assumption   : PDF 页面为矢量或高分辨率位图。
  L. Limitation   : 渲染分辨率受 DPI 限制；重叠标记可能难以区分。
  I  Input        : ../scihub/<pdf>
  B  Bounds       : 只写 research/ligand_structures/u37/ 或 research/validation/u37/
  E  Expectation  : 输出 PNG，可 read_image 查看。
  R  Reproduce    : python scripts/u37/u37_render_figure.py <pdf> <page1based> <outname> [dpi]
"""
import os
import sys

OUTDIR = os.path.join('research', 'validation', 'u37')


def main():
    if len(sys.argv) < 4:
        print("usage: u37_render_figure.py <pdf> <page1based> <outname> [dpi]")
        return 1
    fn, page, outname = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    dpi = int(sys.argv[4]) if len(sys.argv) > 4 else 220
    src = None
    for d in ('../scihub', 'scihub'):
        c = os.path.join(d, fn)
        if os.path.exists(c):
            src = c
            break
    if not src:
        print("NOT FOUND: %s" % fn)
        return 1
    import pymupdf
    os.makedirs(OUTDIR, exist_ok=True)
    doc = pymupdf.open(src)
    pg = doc[page - 1]
    pix = pg.get_pixmap(dpi=dpi)
    p = os.path.join(OUTDIR, outname + '.png')
    pix.save(p)
    print("%s  %dx%d  dpi=%d" % (p, pix.width, pix.height, dpi))
    doc.close()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())