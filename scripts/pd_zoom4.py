#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_zoom4.py — 放大被数据点标记遮挡的方程（Liu2020 Fig3 p2 中部）
=============================================================
CALIBER_CARD
  C  Context      : p2 有 5 条方程，其中一条与 Sm/Eu 标记重叠，行带暗像素仅 143-150，
                    直读不可靠。必须放大该带并逐字确认。
  A  Assumption   : 标记遮挡为局部，方程数字的上下笔画仍可辨。
  L  Limitation   : 若字符被完全覆盖则以拟合自洽性反推，并在台账标注"遮挡推定"。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png
  B  Bounds       : 只读；输出到 _zoom/
  E  Expectation  : 输出被遮挡带的 8 倍放大图。
  R  Reproduce    : python scripts/pd_zoom4.py
"""
import os
from PIL import Image

SRC = "PLAN_D/raw/figure_crops/_extracted/"
OUT = "PLAN_D/raw/figure_crops/_zoom"

JOBS = [
    ("Liu2020_Fig3_p2_obscured", "LIU2020_obj221_2032x598.png", (1180, 150, 1376, 200), 9),
    ("Liu2020_Fig3_p2_full", "LIU2020_obj221_2032x598.png", (1180, 35, 1376, 290), 6),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn, box, sc in JOBS:
        im = Image.open(SRC + fn).convert("RGB").crop(box)
        im = im.resize((im.width * sc, im.height * sc), Image.LANCZOS)
        out = os.path.join(OUT, "%s.png" % name)
        im.save(out)
        print("%-28s %dx%d -> %s" % (name, im.width, im.height, out))


if __name__ == "__main__":
    main()
