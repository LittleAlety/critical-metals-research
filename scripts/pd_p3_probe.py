#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_p3_probe.py — 用"竖直厚度"定位 Liu2020 Fig3 p3 面板的真实数据点列
================================================================
CALIBER_CARD
  C  Context      : A 与 B 在 p3 面板用了不同的 x 像素位置（A: 1792/1855/1953；
                    B: 1660/1748/1835/1922），且二者结果差异大（A 的 Er |Δb|=0.116
                    vs B 的 0.384）。放大目视发现 p3 实际只有 4 个数据点簇，
                    且标记带误差棒、5 条曲线严重重叠。需用"竖直厚度"把标记
                    （含误差棒，厚度 >8 px）与拟合线（厚度 1-2 px）分开。
  A  Assumption   : 标记+误差棒的竖直连续厚度 >=8 px；拟合线 <=3 px。
  L  Limitation   : 曲线重叠处多条误差棒会融合成一块，无法逐金属分离；
                    方程文字区需排除。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png
  B  Bounds       : 只读；仅诊断输出
  E  Expectation  : 打印 p3 的真实数据点列及其竖直厚度
  R  Reproduce    : python scripts/pd_p3_probe.py
"""
import numpy as np
from PIL import Image

IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png"
DARK = 128
FX0, FY0, FX1, FY1 = 1466, 10, 2030, 518


def runs(mask_col, minlen):
    """返回该列中长度 >= minlen 的连续暗段总长"""
    total = 0
    run = 0
    for v in mask_col:
        if v:
            run += 1
        else:
            if run >= minlen:
                total += run
            run = 0
    if run >= minlen:
        total += run
    return total


def main():
    g = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8)
    m = g < DARK
    sub = m[FY0 + 5:FY1 - 5, FX0 + 5:FX1 - 5].copy()
    # 排除方程文字区（x>1850 且 y<315）
    sub[:max(0, 315 - FY0 - 5), max(0, 1850 - FX0 - 5):] = False

    H, W = sub.shape
    print("p3 子图尺寸: %dx%d" % (W, H))

    for minlen in (6, 8, 10):
        thick = np.zeros(W)
        for x in range(W):
            thick[x] = runs(sub[:, x], minlen)
        idx = np.where(thick >= minlen)[0]
        groups = []
        if len(idx):
            groups = [[idx[0]]]
            for v in idx[1:]:
                if v - groups[-1][-1] <= 8:
                    groups[-1].append(v)
                else:
                    groups.append([v])
        print("\n=== 竖直厚度 >= %d px ===" % minlen)
        found = []
        for gp in groups:
            seg = thick[gp[0]:gp[-1] + 1]
            xc = FX0 + 5 + gp[0] + int(np.argmax(seg))
            found.append((xc, float(seg.sum())))
        for xc, s in found:
            xv = -2.0 + (xc - 1486) / (2010 - 1486) * (-0.8 + 2.0)
            print("  px=%4d  厚度和=%5.0f  log[L]=%.3f" % (xc, s, xv))
        print("  共 %d 个候选列" % len(found))


if __name__ == "__main__":
    main()
