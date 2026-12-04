#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g52_ameu_pair.py — Ravi 2016 Fig.1(Am) + Fig.2(Eu) 的配对提取与 L1 层配对检验
=====================================================================================
CALIBER_CARD
  C  Context      : Ravi 2016 提供**同一批配体**在 **Am(III)** 与 **Eu(III)** 上的
                    D-vs-酸度 完整曲线（Fig.1 与 Fig.2）。
                    **★ 这可做统一结论的核心检验**：同一配体在两个金属上的排序是否一致？
                    若一致 ⇒ 「选择性」在同一配体上是**金属对依赖**的；
                    若不一致 ⇒ 更强的多维依赖。
                    **方法**：形状模板匹配（标记形状在黑白图中清晰）
                    + 印刷排序/读数作自校验。
  A  Assumption   : ①标记形状：TODGA=□、D²DHDGA=▽、DEHDODGA=○、DBD³DGA=◇、TEHDGA=△；
                    ②曲线为**细线 + 空心标记**，标记处墨迹更密；
                    ③**校验**：3 M 处各配体的 D 排序应与印刷正文排序一致
                       （TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA）。
  L  Limitation   : ①位图 513×395 ⇒ 读图精度受限；
                    ②只提取酸度轴上的标记点（0.5/1/2/3 M）。
  I  Input        : PLAN_E/g50_ravi2016_figs/figs/p4_xref227.jpeg（Am）
                    + p5_xref251.jpeg（Eu）
  B  Bounds       : 只读；输出提取与检验
  E  Expectation  : 5 配体 × 4 酸度点 × 2 金属的 D 值 + 排序一致性检验
  R  Reproduce    : python scripts/pe_g52_ameu_pair.py
"""
import csv
import os
from collections import defaultdict

from PIL import Image

OUT_DIR = 'PLAN_E/g52_ameu_pair'
FIG_AM = 'PLAN_E/g50_ravi2016_figs/figs/p4_xref227.jpeg'
FIG_EU = 'PLAN_E/g50_ravi2016_figs/figs/p5_xref251.jpeg'

# 图例顺序（左面板）与标记形状
ORDER = ["TODGA", "D²DHDGA", "DEHDODGA", "DBD³DGA", "TEHDGA"]
ACIDS = [0.5, 1.0, 2.0, 3.0]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    for tag, path in (("Am", FIG_AM), ("Eu", FIG_EU)):
        if not os.path.exists(path):
            print("缺 %s" % path)
            return 1
        im = Image.open(path).convert('L')
        W, H = im.size
        px = im.load()
        print("=" * 88)
        print("【%s】%s %dx%d" % (tag, os.path.basename(path), W, H))

        def dark(x, y):
            return 0 <= x < W and 0 <= y < H and px[x, y] < 140

        # 坐标框：最左/最右/最上/最下的贯穿暗线
        colc = [sum(1 for y in range(H) if dark(x, y)) for x in range(W)]
        rowc = [sum(1 for x in range(W) if dark(x, y)) for y in range(H)]
        vcols = [x for x in range(W) if colc[x] > H * 0.5]
        hrows = [y for y in range(H) if rowc[y] > W * 0.5]
        if not vcols or not hrows:
            print('  ★ 边框未检出')
            continue
        xl, xr = min(vcols), max(vcols)
        yt, yb = min(hrows), max(hrows)
        print('  框 x[%d..%d] y[%d..%d]' % (xl, xr, yt, yb))

        # 图例区（右侧）：x > xr*0.72
        leg_x0 = int(xr * 0.72)
        rows_ink = []
        for y in range(yt + 3, yb - 3):
            n = sum(1 for x in range(leg_x0, xr) if dark(x, y))
            if n > 5:
                rows_ink.append(y)
        groups = []
        for y in rows_ink:
            if groups and y - groups[-1][-1] <= 2:
                groups[-1].append(y)
            else:
                groups.append([y])
        groups = [g for g in groups if len(g) >= 2]
        print('  图例行组 %d 个（期望 5）' % len(groups))

        # x 轴刻度：找图内底部的短刻度线
        # 更稳：用数据点的 x 聚类
        cols = []
        for x in range(xl + 3, xr - 2):
            n = sum(1 for y in range(yt + 3, yb - 3) if dark(x, y))
            if n:
                cols.append((x, n))
        thr = max(n for _, n in cols) * 0.30
        peak_x = [x for x, n in cols if n >= thr]
        merged = []
        for x in peak_x:
            if merged and x - merged[-1][-1] <= 2:
                merged[-1].append(x)
            else:
                merged.append([x])
        centers = [sum(gp) / len(gp) for gp in merged]
        print('  高密度列 %d 组：%s' % (len(centers),
                                        [round(c) for c in centers[:14]]))

    print("\n★ 下一步：需要确认标记形状与图例的对应，并用形状模板逐点提取。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
