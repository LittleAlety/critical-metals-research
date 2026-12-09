#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_zoom3.py — 按暗像素行分布自动定位方程文字行并高倍放大
=======================================================
CALIBER_CARD
  C  Context      : 手工估裁切框多次落空。改为先统计目标 x 区间内的暗像素行分布，
                    找出连续的文字行带（高度 10-20 px），再按带裁切放大。
  A  Assumption   : 方程文字为独立文字行，行间有空白；拟合线为细斜线，暗像素计数低。
  L  Limitation   : 与数据点/曲线重叠处行带会变宽，可能把相邻两行并入一带。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png
  B  Bounds       : 只读；输出到 _zoom/
  E  Expectation  : 打印检测到的文字行带，并输出每带 8 倍放大图。
  R  Reproduce    : python scripts/pd_zoom3.py
"""
import os
import numpy as np
from PIL import Image

SRC = "PLAN_D/raw/figure_crops/_extracted/"
OUT = "PLAN_D/raw/figure_crops/_zoom"
DARK = 128

# (标签, 文件, x 区间, y 区间)
REGIONS = [
    ("Liu2020_Fig3_p1", "LIU2020_obj221_2032x598.png", (470, 690), (10, 518)),
    ("Liu2020_Fig3_p2", "LIU2020_obj221_2032x598.png", (1190, 1376), (10, 518)),
    ("Liu2020_Fig3_p3", "LIU2020_obj221_2032x598.png", (1860, 2032), (10, 518)),
]


def runs(idx, gap=3):
    if len(idx) == 0:
        return []
    out = [[int(idx[0]), int(idx[0])]]
    for v in idx[1:]:
        v = int(v)
        if v - out[-1][1] <= gap:
            out[-1][1] = v
        else:
            out.append([v, v])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for tag, fn, (xa, xb), (ya, yb) in REGIONS:
        b = np.asarray(Image.open(SRC + fn).convert("L"), dtype=np.uint8) < DARK
        sub = b[ya:yb, xa:xb]
        rows = sub.sum(1)
        idx = np.where(rows >= 12)[0]
        bands = [r for r in runs(idx, 3) if 8 <= (r[1] - r[0] + 1) <= 26]
        print("\n%s  x[%d..%d]  检出文字行带 %d 条" % (tag, xa, xb, len(bands)))
        for k, (a, z) in enumerate(bands):
            y0, y1 = ya + a, ya + z
            print("   band%-2d y[%d..%d] 高=%d  暗像素=%d" % (k, y0, y1, z - a + 1, rows[a:z + 1].sum()))
            im = Image.open(SRC + fn).convert("RGB").crop((xa, max(0, y0 - 3), xb, y1 + 4))
            im = im.resize((im.width * 6, im.height * 6), Image.LANCZOS)
            p = os.path.join(OUT, "%s_band%d.png" % (tag, k))
            im.save(p)
            print("        -> %s  (%dx%d)" % (p, im.width, im.height))


if __name__ == "__main__":
    main()
