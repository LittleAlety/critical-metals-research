#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_zoom2.py — 高倍放大被数据点遮挡的方程数字
==========================================
CALIBER_CARD
  C  Context      : Liu2020 Fig3 p1 第一条方程 y=3.0950x+?7359 的截距数字被 ▼ 标记
                    遮挡；用拟合自洽性判定（其余三条方程均可复现实测点）后怀疑为 5.7359。
  A  Assumption   : 遮挡仅覆盖单个字符，相邻字符笔画可辨。
  L  Limitation   : 若原图该处已完全覆盖则无法直读，只能以自洽性反推并在台账标注。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png
  B  Bounds       : 只读；输出到 _zoom/
  E  Expectation  : 生成 8 倍放大图，逐字确认截距首位。
  R  Reproduce    : python scripts/pd_zoom2.py
"""
import os
from PIL import Image

SRC = "PLAN_D/raw/figure_crops/_extracted/"
OUT = "PLAN_D/raw/figure_crops/_zoom"

JOBS = [
    ("Liu2020_Fig3_p1_eq1_detail", "LIU2020_obj221_2032x598.png", (560, 28, 700, 52), 8),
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
