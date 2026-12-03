#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_step_a3_panels.py — 按面板裁切并放大，用于逐字核对图内印制的拟合方程
======================================================================
CALIBER_CARD
  C  Context      : 登记表 _FIGURE_REGISTRY.csv 中 Liu2022_Fig4 的拟合方程经核对
                    实为 van't Hoff 图(obj037)的方程，属张冠李戴。必须在原生分辨率下
                    逐面板放大重读，不能依赖缩略图目视。
  A  Assumption   : 各图面板横向等分（多面板图在 PDF 内为单幅位图横向拼接）。
  L  Limitation   : 等分裁切可能与实际面板边界有几像素偏差，但方程区不会被切断。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/{4 张目标图}.png
  B  Bounds       : 只读；输出到 _panels/
  E  Expectation  : 每面板一张 2x 放大 PNG，供逐字读方程。
  R  Reproduce    : python scripts/pd_step_a3_panels.py
"""
import os
from PIL import Image

SRC = "PLAN_D/raw/figure_crops/_extracted"
OUT = "PLAN_D/raw/figure_crops/_panels"

# fig_id -> (源文件, 面板数)
FIGS = [
    ("Liu2020_Fig2", "LIU2020_obj095_969x815.png", 1),
    ("Liu2020_Fig3", "LIU2020_obj221_2032x598.png", 3),
    ("Liu2022_Fig3", "LIU2022_obj010_916x436.png", 2),
    ("Liu2022_Fig4", "LIU2022_obj021_1743x540.png", 3),
]
SCALE = 2


def main():
    os.makedirs(OUT, exist_ok=True)
    for fig_id, fn, n in FIGS:
        fp = os.path.join(SRC, fn)
        if not os.path.exists(fp):
            print("[缺失] %s" % fp)
            continue
        im = Image.open(fp).convert("RGB")
        W, H = im.size
        print("%s  %dx%d  %d 面板" % (fig_id, W, H, n))
        step = W / n
        for i in range(n):
            x0 = int(round(i * step))
            x1 = int(round((i + 1) * step)) if i < n - 1 else W
            box = (x0, 0, x1, H)
            sub = im.crop(box)
            nw, nh = sub.width * SCALE, sub.height * SCALE
            sub = sub.resize((nw, nh), Image.LANCZOS)
            out = os.path.join(OUT, "%s_p%d.png" % (fig_id, i + 1))
            sub.save(out)
            print("   p%d  x[%d,%d)  -> %s  (%dx%d)" % (i + 1, x0, x1, os.path.basename(out), nw, nh))


if __name__ == "__main__":
    main()
