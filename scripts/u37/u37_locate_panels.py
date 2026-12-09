# -*- coding: utf-8 -*-
"""
u37_locate_panels.py — 定位 Figure 4 的 8 个子图坐标轴框（用于标定）
=====================================================================================
CALIBER_CARD
  C  Context      : Figure 4 有 8 个子图(a-h)，每图 14 镧系 × 2-4 配体曲线。
                    数字化前必须先精确找到每个子图的【绘图区边框】，
                    才能把像素坐标映射到 (元素序号, logD)。
                    ★ 本脚本用像素投影法自动找黑色轴框。
  A  Assumption   : 轴框是深色直线，背景白色。
  L. Limitation   : 若轴框不完整或有网格线，需人工校正。
  I  Input        : research/validation/u37/stamberga_fig4.png（200 dpi）
  B  Bounds       : 只打印，不写数据
  E  Expectation  : 打印每个子图的 (x0,x1,y0,y1)。
  R  Reproduce    : python scripts/u37/u37_locate_panels.py
"""
import os

import numpy as np
from PIL import Image

IMG = os.path.join('research', 'validation', 'u37', 'stamberga_fig4.png')


def main():
    im = Image.open(IMG).convert('L')
    a = np.array(im)
    H, W = a.shape
    print("image %dx%d" % (W, H))
    dark = a < 120

    # 行/列投影
    rowsum = dark.sum(axis=1)
    colsum = dark.sum(axis=0)

    # 找长横线（轴框上下边）：rowsum 超过宽度 20%
    thr_r = 0.18 * W
    rows = np.where(rowsum > thr_r)[0]
    thr_c = 0.12 * H
    cols = np.where(colsum > thr_c)[0]

    def group(idx, gap=8):
        if len(idx) == 0:
            return []
        g = [[idx[0]]]
        for v in idx[1:]:
            if v - g[-1][-1] <= gap:
                g[-1].append(v)
            else:
                g.append([v])
        return [(int(np.mean(x)), len(x)) for x in g]

    print("\n候选横线 (y, 厚度):")
    for y, n in group(rows):
        print("  y=%-5d thick=%d  span=%d" % (y, n, rowsum[y]))
    print("\n候选竖线 (x, 厚度):")
    for x, n in group(cols):
        print("  x=%-5d thick=%d  span=%d" % (x, n, colsum[x]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())