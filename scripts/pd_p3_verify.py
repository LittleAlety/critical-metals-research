#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_p3_verify.py — 验证 p3 的真实数据点列，并对比 A/B 使用的 x 位置
===============================================================
CALIBER_CARD
  C  Context      : A 与 B 在 p3 上结果差异大（A 的 Er |Δb|=0.116 vs B 的 0.384），
                    且两者用的 x 像素位置互不相同。用"竖直厚度"探测发现 p3 的真实
                    数据点列在 px≈1535/1591/1703/1816，与 A、B 用的都不符。
                    本脚本验证该发现，并量化"用错 x 位置"的后果。
  A  Assumption   : 标记+误差棒竖直厚度 >=8 px；拟合线 <=3 px；数据点列处厚度和显著高于邻列。
  L  Limitation   : 曲线重叠严重处误差棒融合，厚度和会虚高；方程文字区已排除。
  I  Input        : LIU2020_obj221_2032x598.png
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D01_digitization/_lead_ref/
  E  Expectation  : 真实列位置 + A/B 各自 x 位置的厚度对比 + 结论
  R  Reproduce    : python scripts/pd_p3_verify.py
"""
import os
import csv
import numpy as np
from PIL import Image

IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png"
OUT = "PLAN_D/analysis/D01_digitization/_lead_ref"
DARK = 128
FX0, FY0, FX1, FY1 = 1466, 10, 2030, 518


def thickness_profile(sub, minlen=8):
    W = sub.shape[1]
    thick = np.zeros(W)
    for x in range(W):
        total = 0
        run = 0
        for v in sub[:, x]:
            if v:
                run += 1
            else:
                if run >= minlen:
                    total += run
                run = 0
        if run >= minlen:
            total += run
        thick[x] = total
    return thick


def main():
    os.makedirs(OUT, exist_ok=True)
    g = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8)
    m = g < DARK
    sub = m[FY0 + 5:FY1 - 5, FX0 + 5:FX1 - 5].copy()
    sub[:max(0, 315 - FY0 - 5), max(0, 1850 - FX0 - 5):] = False
    thick = thickness_profile(sub, 8)

    def th(px):
        i = int(px) - (FX0 + 5)
        if 0 <= i < len(thick):
            return thick[max(0, i - 2):i + 3].max()
        return -1

    print("=" * 78)
    print("p3 面板真实数据点列验证")
    print("=" * 78)

    # 真实列（厚度局部峰）
    idx = np.where(thick >= 8)[0]
    groups = []
    if len(idx):
        groups = [[idx[0]]]
        for v in idx[1:]:
            if v - groups[-1][-1] <= 8:
                groups[-1].append(v)
            else:
                groups.append([v])
    real = []
    for gp in groups:
        seg = thick[gp[0]:gp[-1] + 1]
        xc = FX0 + 5 + gp[0] + int(np.argmax(seg))
        real.append((xc, float(seg.max())))
    real.sort()
    print("\n真实数据点列（竖直厚度 >=8 px 的局部峰）：")
    for xc, s in real:
        xv = -2.0 + (xc - 1486) / (2010 - 1486) * 1.2
        print("  px=%4d  峰值厚度=%5.1f  log[L]=%.3f" % (xc, s, xv))

    print("\n" + "-" * 78)
    print("对比：A 与 B 使用的 x 位置是否落在真实列上")
    print("-" * 78)
    A_X = [1792.8, 1855.4, 1953.2]
    B_X = [1660.7, 1748.0, 1835.3, 1922.7]
    real_xs = [r[0] for r in real]

    for name, pxs in (("A", A_X), ("B", B_X)):
        print("\n[%s]" % name)
        for px in pxs:
            s = th(px)
            near = min(real_xs, key=lambda r: abs(r - px))
            dist = abs(near - px)
            hit = "命中" if dist <= 6 else "**偏离 %d px**" % dist
            print("  px=%7.1f  厚度=%5.1f  最近真实列=%4d  %s" % (px, s, near, hit))

    print("\n" + "=" * 78)
    print("结论")
    print("=" * 78)
    print("真实数据点列: %s" % real_xs)
    print("A 用的 x: %s" % [int(v) for v in A_X])
    print("B 用的 x: %s" % [int(v) for v in B_X])
    print()
    print("★ 若 A/B 的 x 位置偏离真实列，则它们在该 x 处读到的是【拟合线】而非标记，")
    print("  质心会落在线上 —— 这解释了为什么 p3 的斜率偏差远大于 p1/p2，")
    print("  也解释了 A 与 B 在 p3 上结果差异大（它们各自偏离到了不同的位置）。")


if __name__ == "__main__":
    main()
