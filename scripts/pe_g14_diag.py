#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g14_diag.py — 诊断 Figure 4d 提取失败的原因（逐元素位像素分布）
=====================================================================================
CALIBER_CARD
  C  Context      : 首次像素级提取自校验未通过（最大偏差 2.13 log 单位），
                    脚本按设计拒绝输出。需诊断：哪些 (配体,元素) 的像素簇是正确的、
                    哪些被污染（误差棒、图例、邻面板）。
  A  Assumption   : 对每个 (配体,元素) 打印像素数、y 的 min/max/中位/均值，
                    与 Table 1 的期望 log D 区间对照，定位污染源。
  L  Limitation   : 仅诊断，不产出数据。
  I  Input        : PLAN_E/g12_stamberga2020/figs/fig4d.png
  B  Bounds       : 只读
  E  Expectation  : 定位污染来源，给出修复方案
  R  Reproduce    : python scripts/pe_g14_diag.py
"""
import math
import os
from collections import defaultdict

from PIL import Image

PNG = "PLAN_E/g12_stamberga2020/figs/fig4d.png"
ELEMENTS = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy",
            "Ho", "Er", "Tm", "Yb", "Lu"]
COLORS = {
    "1": [(26, 77, 158), (40, 95, 180), (15, 60, 135)],
    "3": [(120, 120, 120), (140, 140, 140), (100, 100, 100)],
    "9": [(235, 140, 95), (245, 155, 110), (225, 125, 85)],
    "10": [(30, 150, 75), (45, 170, 90), (20, 130, 60)],
}
KNOWN = {"1": {"La": 0.00, "Sm": 5.99, "Pr": 0.34, "Nd": 0.85},
         "3": {"La": 4.13, "Sm": 259.0, "Pr": 17.5, "Nd": 482.0}}


def classify(r, g, b):
    if r > 232 and g > 232 and b > 232:
        return None
    best, bd = None, 1e9
    for lig, cols in COLORS.items():
        for c in cols:
            d = (r - c[0]) ** 2 + (g - c[1]) ** 2 + (b - c[2]) ** 2
            if d < bd:
                best, bd = lig, d
    return best if bd < 6000 else None


def main():
    im = Image.open(PNG).convert("RGB")
    W, H = im.size
    px = im.load()
    pts = defaultdict(list)
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            lig = classify(r, g, b)
            if lig:
                pts[lig].append((x, y))

    # 元素位：用配体 1（蓝，最干净）与 10（绿）的 x 位置
    xs1 = sorted(set(x for (x, y) in pts["1"] if 175 <= x <= 900 and 175 <= y <= 745))
    xs10 = sorted(set(x for (x, y) in pts["10"]))
    print("配体1 的 x 数：%d；配体10 的 x 数：%d" % (len(xs1), len(xs10)))

    # 找 x 方向的峰（用所有配体的 x 并集，任何真实数据点处必有多个配体重叠）
    allx = defaultdict(int)
    for lig, ps in pts.items():
        for (x, y) in ps:
            if 175 <= x <= 900 and 175 <= y <= 745:
                allx[x] += 1
    peaks = sorted(x for x, c in allx.items() if c >= 6)
    centers = []
    for p in peaks:
        if centers and p - centers[-1] <= 12:
            continue
        centers.append(p)
    print("元素位候选（并集峰）：%d 个 → %s" % (len(centers), centers[:16]))
    if len(centers) < 12:
        print("★ 不足")
        return 1

    x_la, x_lu = centers[0], centers[-1]
    step = (x_lu - x_la) / 13.0
    elem_x = {e: x_la + i * step for i, e in enumerate(ELEMENTS)}
    print("La x=%.1f Lu x=%.1f step=%.2f" % (x_la, x_lu, step))

    # 打印每个 (配体,元素) 的 y 分布
    print("\n%-4s %-4s %6s %6s %6s %6s %6s %8s" %
          ("配体", "元素", "npx", "ymin", "ymax", "y中位", "y均值", "期望logD"))
    for lig in ("1", "3", "9", "10"):
        for el in ELEMENTS:
            ex = elem_x[el]
            ys = [y for (x, y) in pts[lig]
                  if abs(x - ex) <= 8 and 175 <= y <= 745]
            if not ys:
                continue
            ys_s = sorted(ys)
            med = ys_s[len(ys_s) // 2]
            exp = KNOWN.get(lig, {}).get(el)
            es = ("%.3f" % math.log10(exp)) if exp else "—"
            print("%-4s %-4s %6d %6d %6d %6d %6.1f %8s"
                  % (lig, el, len(ys), min(ys), max(ys), med,
                     sum(ys) / len(ys), es))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
