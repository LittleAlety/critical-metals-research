# -*- coding: utf-8 -*-
"""
u37_calibrate.py — 标定 Figure 4 每个子图的 (x=元素, y=logD) 像素映射
=====================================================================================
CALIBER_CARD
  C  Context      : 数字化 Figure 4 需要把像素坐标精确映射到 (元素序号, logD)。
                    ★ 本脚本用「刻度线检测」标定：在左轴内侧找短横刻度 → logD 整数位置；
                    在底轴内侧找短竖刻度 → 元素位置。**不假设边框即量程端点**。
  A  Assumption   : 刻度线为深色短线，长度 4–10 px。
  L. Limitation   : 若刻度线与数据点重叠可能误判；需用线性回归残差自检。
  I  Input        : research/validation/u37/stamberga_fig4.png
  B  Bounds       : 打印标定结果 + 写 calibration json
  E  Expectation  : 每个子图的 y=logD 线性映射与 x=元素 线性映射，R²≈1。
  R  Reproduce    : python scripts/u37/u37_calibrate.py
"""
import json
import os

import numpy as np
from PIL import Image

IMG = os.path.join('research', 'validation', 'u37', 'stamberga_fig4.png')
OUT = os.path.join('research', 'validation', 'u37')

PANELS = {
    'a': (340, 829, 231, 608),
    'b': (960, 1450, 231, 608),
    'c': (340, 829, 663, 1040),
    'd': (960, 1450, 663, 1040),
    'e': (340, 829, 1097, 1473),
    'f': (960, 1450, 1097, 1473),
    'g': (340, 829, 1530, 1907),
    'h': (960, 1450, 1530, 1907),
}
ELEMENTS = ['La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy',
            'Ho', 'Er', 'Tm', 'Yb', 'Lu']


def ticks_left(a, x0, y0, y1, dark_thr=150):
    """在左轴 x0 内侧 [-12,-2] px 找短横刻度，返回候选 y 中心"""
    sub = a[y0:y1, x0 - 12:x0 - 1] < dark_thr
    rowfill = sub.sum(axis=1)
    ys = np.where(rowfill >= 5)[0]
    return ys + y0


def ticks_bottom(a, y1, x0, x1, dark_thr=150):
    """在底轴 y1 上方 [-12,-1] px 找短竖刻度，返回候选 x 中心"""
    sub = a[y1 - 12:y1 - 1, x0:x1] < dark_thr
    colfill = sub.sum(axis=0)
    xs = np.where(colfill >= 5)[0]
    return xs + x0


def group(idx, gap=6):
    if len(idx) == 0:
        return []
    g = [[idx[0]]]
    for v in idx[1:]:
        if v - g[-1][-1] <= gap:
            g[-1].append(v)
        else:
            g.append([v])
    return [float(np.mean(x)) for x in g]


def main():
    a = np.array(Image.open(IMG).convert('L'))
    calib = {}
    print("=" * 90)
    print("★ Figure 4 子图标定")
    print("=" * 90)
    for name, (x0, x1, y0, y1) in PANELS.items():
        ty = group(ticks_left(a, x0, y0, y1))
        tx = group(ticks_bottom(a, y1, x0, x1))
        print("\n[panel %s] %dx%d-%dx%d" % (name, x0, x1, y0, y1))
        print("  y 刻度(px): %s" % ['%.0f' % v for v in ty])
        print("  x 刻度(px): %d 个: %s" % (len(tx), ['%.0f' % v for v in tx]))
        calib[name] = dict(box=[x0, x1, y0, y1],
                           y_ticks=ty, x_ticks=tx)
    p = os.path.join(OUT, 'fig4_calibration_raw.json')
    json.dump(calib, open(p, 'w'), indent=1)
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())