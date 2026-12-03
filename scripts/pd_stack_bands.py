#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_stack_bands.py — 把同一面板的方程文字行竖向拼接，便于一次读完
==============================================================
CALIBER_CARD
  C  Context      : 逐张 read_image 读取 11 条方程带成本高。把同一面板的文字行
                    竖向拼成一张长图，一次目视即可全部核对。
  A  Assumption   : 各文字行宽度一致（同一 x 区间裁切），可直接竖向堆叠。
  L  Limitation   : 拼接图仅用于阅读，不作为数据源。
  I  Input        : PLAN_D/raw/figure_crops/_zoom/<panel>_band*.png
  B  Bounds       : 只读；输出 _STACK_<panel>.png
  E  Expectation  : 每个面板一张拼接图。
  R  Reproduce    : python scripts/pd_stack_bands.py
"""
import os
import glob
import re
from PIL import Image

ZOOM = "PLAN_D/raw/figure_crops/_zoom"
PANELS = ["Liu2020_Fig3_p1", "Liu2020_Fig3_p2", "Liu2020_Fig3_p3"]


def main():
    for p in PANELS:
        files = sorted(glob.glob(os.path.join(ZOOM, "%s_band*.png" % p)),
                       key=lambda f: int(re.search(r"band(\d+)", f).group(1)))
        if not files:
            print("[无] %s" % p)
            continue
        ims = [Image.open(f).convert("RGB") for f in files]
        W = max(i.width for i in ims)
        gap = 10
        H = sum(i.height for i in ims) + gap * (len(ims) - 1)
        sheet = Image.new("RGB", (W, H), (255, 255, 255))
        y = 0
        for i in ims:
            sheet.paste(i, (0, y))
            y += i.height + gap
        out = os.path.join(ZOOM, "_STACK_%s.png" % p)
        sheet.save(out)
        print("%-20s %d 行 -> %s (%dx%d)" % (p, len(ims), out, W, H))


if __name__ == "__main__":
    main()
