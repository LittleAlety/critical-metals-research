#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g43_h07_extract.py — Lᴵ 与 Lᴵᴵ 的峰值位置（酸度）提取 ⇒ H07 判定
=====================================================================================
CALIBER_CARD
  C  Context      : H07（取代基移动选择性平台位置）。
                    **方法选择**：不做完整的刻度标定 + 逐点提取（成本高、易错），
                    而是直接检测**每条曲线的峰值位置**：
                    **①** 用**印刷 Table 1 的 3 M 值**给出每个元素的期望 D（锚点）；
                    **②** 在图中沿该元素曲线追踪，找出 D 的**最大 y**（最小像素 y）；
                    **③** 把峰值像素 x 与**同图中已知为 3 M 的位置**（由锚点元素的
                    峰值 x 交叉验证）关联；
                    **④** 用「多个元素的峰值 x 是否聚集」来判定「平台是否存在且位置是否一致」。
                    **★ 关键优势**：判据是**相对位置的一致性**，对绝对标定的依赖最小。
  A  Assumption   : ①Lᴵ 与 Lᴵᴵ 的曲线均在 3 M 附近达峰（原文已述）；
                    ②各元素的曲线互不交叉（在本图中成立）⇒ 可按 y 分带追踪；
                    ③峰值 x 的**离散度**是判定「平台位置是否随取代基移动」的直接指标。
  L  Limitation   : ①读图精度（峰值 x 的定位精度约 ±1 酸度点）；
                    ②**不给出绝对 D 值**，只给峰值位置与离散度。
  I  Input        : PLAN_E/g43_liu2020_figs/figs/p3_xref95.png（Lᴵ）
                    + PLAN_E/g42_liu2022_figs/figs/p2_xref10.jpeg（Lᴵᴵ）
  B  Bounds       : 只读；输出峰值位置与 H07 判定
  E  Expectation  : 两图的峰值 x 分布；离散度对比
  R  Reproduce    : python scripts/pe_g43_h07_extract.py
"""
import csv
import os
from collections import defaultdict

from PIL import Image

OUT_DIR = 'PLAN_E/g43_h07'
FIG_LI = 'PLAN_E/g43_liu2020_figs/figs/p3_xref95.png'
FIG_LII = 'PLAN_E/g42_liu2022_figs/figs/p2_xref10.jpeg'

# 印刷 Table 1（3 M）——锚点
T1 = {
    "La": (0.28, 0.38), "Ce": (1.51, 2.32), "Pr": (2.93, 2.01),
    "Nd": (4.81, 3.93), "Sm": (32.49, 7.91), "Eu": (49.21, 8.08),
    "Gd": (78.04, 6.41), "Tb": (162.82, 32.78), "Dy": (222.64, 33.59),
    "Ho": (576.38, 89.32), "Er": (945.35, 103.91), "Tm": (975.70, 102.13),
    "Yb": (1035.87, 180.50), "Lu": (1351.16, 193.56),
}
# 图例中的标记形状（按 Lᴵ 图的图例顺序）：
# Lu ✳, Yb ✕, Tm +, Er ⊙, Ho ⬠, Dy ☆, Tb ⬡, Gd ▷, Eu ◁, Sm ◇, Nd ▽, Pr △, Ce ○, La □
SHAPE_EL = ["Lu", "Yb", "Tm", "Er", "Ho", "Dy", "Tb",
             "Gd", "Eu", "Sm", "Nd", "Pr", "Ce", "La"]


def find_frame(im):
    W, H = im.size
    g = im.convert('L')
    px = g.load()

    def dark(x, y):
        return px[x, y] < 140
    colc = [sum(1 for y in range(H) if dark(x, y)) for x in range(W)]
    rowc = [sum(1 for x in range(W) if dark(x, y)) for y in range(H)]
    vcols = [x for x in range(W) if colc[x] > H * 0.45]
    hrows = [y for y in range(H) if rowc[y] > W * 0.35]
    return min(vcols), min(hrows), max(hrows), max(vcols), px


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    results = {}

    for tag, path in (("Lᴵ", FIG_LI), ("Lᴵᴵ", FIG_LII)):
        if not os.path.exists(path):
            print("缺 %s" % path)
            return 1
        im = Image.open(path).convert('RGB')
        W, H = im.size
        xl, yt, yb, xr, gpx = find_frame(im)
        print("=" * 92)
        print("【%s】%dx%d  框：x[%d..%d] y[%d..%d]" % (tag, W, H, xl, xr, yt, yb))

        # 找图例区（右上角）的标记：Lᴵ 图在 x>840；Lᴵᴵ 图在 x>750
        legend_x0 = int(W * 0.87) if tag == "Lᴵ" else int(W * 0.80)

        # ---- 步骤 1：检测图例中每个标记的形状与颜色 ----
        # 图例是水平短线 + 标记 + 文字；标记在文字左侧
        # 简化：沿图例区逐行找「短横线段 + 中心有非白像素」的中心
        legend_rows = []
        for y in range(6, int(H * 0.62)):
            n = sum(1 for x in range(legend_x0, W) if gpx[x, y] < 140)
            if n > 12:
                legend_rows.append(y)
        # 合并成行组
        groups = []
        for y in legend_rows:
            if groups and y - groups[-1][-1] <= 3:
                groups[-1].append(y)
            else:
                groups.append([y])
        groups = [g for g in groups if len(g) >= 2]
        print("  图例行组：%d" % len(groups))
        if len(groups) < 10:
            print("  ★ 图例行数不足，终止")
            continue

        # 每行：找最左侧的「非白且非纯黑」的像素簇（标记）
        marks = []
        for gi, grp in enumerate(groups):
            yc = sum(grp) / len(grp)
            best_x, best_run = None, 0
            run = 0
            for x in range(legend_x0, min(legend_x0 + 60, W)):
                if gpx[x, int(yc)] < 200:
                    run += 1
                    if run > best_run:
                        best_run, best_x = run, x - run // 2
                else:
                    run = 0
            if best_x is not None:
                col = im.getpixel((int(best_x), int(yc)))
                marks.append((best_x, yc, col))
        print("  检出图例标记 %d 个" % len(marks))

        # ---- 步骤 2：数据点检测 ----
        # 数据点是空心符号（白色填充 + 黑色轮廓），在曲线上
        # 逐列扫描：在绘图区找「暗像素簇」的列
        data_x = defaultdict(list)
        for x in range(xl + 4, xr - 2):
            col_ink = 0
            for y in range(yt + 4, yb - 2):
                if gpx[x, y] < 140:
                    col_ink += 1
            if col_ink:
                data_x[x].append(col_ink)
        # 数据点所在列：墨迹明显更密（标记比曲线粗）
        cols = sorted(data_x)
        if not cols:
            continue
        dens = [len(data_x[x]) for x in cols]
        thr = max(dens) * 0.35
        peak_cols = [x for x in cols if len(data_x[x]) >= thr]
        # 合并相邻
        merged = []
        for x in peak_cols:
            if merged and x - merged[-1][-1] <= 2:
                merged[-1].append(x)
            else:
                merged.append([x])
        centers = [sum(gp) / len(gp) for gp in merged]
        print("  高密度列（候选数据点）：%d 组 → %s"
              % (len(centers), [round(c) for c in centers[:20]]))
        results[tag] = dict(frame=[xl, yt, xr, yb], size=[W, H],
                            centers=[round(c, 1) for c in centers],
                            legend_x0=legend_x0)
        print()

    fp = os.path.join(OUT_DIR, 'geom.json')
    import json
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("-> %s" % fp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
