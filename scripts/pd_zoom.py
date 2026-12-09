#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_zoom.py — 任意区域高倍放大裁切，用于精读图内印制文字（拟合方程/图例）
=====================================================================
CALIBER_CARD
  C  Context      : 拟合方程是图内的关键定量信息，但原生位图下字符高仅 12-14 px，
                    且方程与数据点/拟合线重叠，缩略图目视会把 5 读成 3。
                    必须局部放大 4 倍以上逐字核对。
  A  Assumption   : 方程文字为深色、背景白，放大用 LANCZOS 即可分辨字符。
  L  Limitation   : 放大不产生新信息；若原字符已粘连则仍不可辨，须以"拟合自洽性"
                    交叉验证（数字化点回归 vs 印制方程）。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/*.png
  B  Bounds       : 只读；输出到 _zoom/
  E  Expectation  : 生成指定区域的放大 PNG。
  R  Reproduce    : python scripts/pd_zoom.py
"""
import os
import sys
from PIL import Image

SRC = "PLAN_D/raw/figure_crops/_extracted/"
OUT = "PLAN_D/raw/figure_crops/_zoom"

# (输出名, 源文件, 裁切框, 放大倍数)
JOBS = [
    ("Liu2020_Fig3_p1_eq", "LIU2020_obj221_2032x598.png", (520, 20, 700, 330), 5),
    ("Liu2020_Fig3_p2_eq", "LIU2020_obj221_2032x598.png", (1230, 20, 1380, 330), 5),
    ("Liu2020_Fig3_p3_eq", "LIU2020_obj221_2032x598.png", (1900, 20, 2032, 300), 5),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn, box, sc in JOBS:
        fp = SRC + fn
        if not os.path.exists(fp):
            print("[缺失] %s" % fp)
            continue
        im = Image.open(fp).convert("RGB").crop(box)
        im = im.resize((im.width * sc, im.height * sc), Image.LANCZOS)
        out = os.path.join(OUT, "%s.png" % name)
        im.save(out)
        print("%-24s %s  %dx%d" % (name, out, im.width, im.height))


if __name__ == "__main__":
    main()
