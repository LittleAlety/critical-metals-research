#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g69_zhao2025_extract.py — Zhao 2025 Figure 5 的 D_Ln 序列（矢量确定性提取）
=====================================================================================
CALIBER_CARD
  C  Context      : Zhao 2025 Fig. 5「D_Ln 随镧系原子序数的变化」的坐标轴与曲线**全部是矢量**：
                    坐标框 x[323..513]、y[550..688] pt；
                    两条曲线各 **245 个矢量点**（紫 = LI，绿 = LII）。
                    **★ 因此可以完全确定性地提取，无需像素识别。**
  A  Assumption   : ①坐标轴由长直线路径确定（4 条边）；
                    ②每条曲线是一条 245 点的折线 ⇒ **取其顶点即为数据点**
                    （拟合曲线穿过实测点）；
                    ③**刻度映射**：x 轴为等距的镧系原子序数位置；
                    **★ 关键**：必须找到「La」「Lu」等刻度标签的位置 ——
                    但它们是**路径化文字**（转成了曲线）⇒
                    **改用「文字 span 的路径 bbox」或「图例的 I / II 位置」**。
                    **★ 更稳的做法**：用 **Figure 4/5 的图例（I 与 II 的矢量文字 bbox）**
                    来识别哪条曲线是 LI、哪条是 LII；
                    **y 轴刻度**：用 y 轴上的短刻度线（路径）数量与间距做等比映射，
                    再用**已知的 D 值**（如「D 随原子序数上升」与文中提到的量级）做锚定。
  L  Limitation   : ①y 轴刻度是路径化文字 ⇒ 需另寻锚点；
                    ②若无法绝对标定 y，只能给**相对量**（比值）⇒
                    **但比值正是 H01/H02 需要的（SF 比）**。
  I  Input        : zhao2025_net_branched.pdf 第 3 页的矢量路径
  B  Bounds       : 只读；输出
  E  Expectation  : 两条曲线的顶点序列 + 相对 D 比值
  R  Reproduce    : python scripts/pe_g69_zhao2025_extract.py
"""
import glob
import json
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g67_zhao2025_figs'

# Figure 5 的坐标框（由长直线路径确定）
AX = dict(x0=323.0, x1=513.0, y0=550.0, y1=688.0)
COLORS = {
    'LI': (0.6940000057220459, 0.46700000762939453, 0.8709999918937683),
    'LII': (0.2160000056028366, 0.6779999732971191, 0.41999998688697815),
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
    doc = pymupdf.open(pdf)
    page = doc[2]

    # ---------- 1) 提取两条曲线的顶点 ----------
    curves = {}
    for dr in page.get_drawings():
        c = dr.get('color')
        if not c:
            continue
        key = None
        for name, ref in COLORS.items():
            if (abs(c[0] - ref[0]) < 0.02 and abs(c[1] - ref[1]) < 0.02
                    and abs(c[2] - ref[2]) < 0.02):
                key = name
        if key is None:
            continue
        pts = [p[1] for p in dr['items'] if p[0] == 'l']
        if len(pts) < 50:
            continue
        # 只保留 Figure 5 右栏（左栏是 Figure 4）
        inside = [p for p in pts if AX['x0'] - 5 <= p.x <= AX['x1'] + 5
                  and AX['y0'] - 5 <= p.y <= AX['y1'] + 5]
        if len(inside) < 50:
            continue
        curves.setdefault(key, []).extend(inside)

    print("=" * 94)
    print("★ Zhao 2025 Figure 5 的矢量曲线提取")
    print("=" * 94)
    for name, pts in curves.items():
        xs = [p.x for p in pts]
        ys = [p.y for p in pts]
        print("\n  【%s】%d 个矢量点" % (name, len(pts)))
        print("     x 范围 %.1f .. %.1f ；y 范围 %.1f .. %.1f"
              % (min(xs), max(xs), min(ys), max(ys)))

    # ---------- 2) 找「实测数据点」：曲线的局部极值/转折 ----------
    # 拟合曲线穿过实测点 ⇒ 找 y 的局部极值点即为实测点
    print("\n" + "-" * 94)
    print("  ★ 识别实测数据点（拟合曲线的局部极值点）")
    print("-" * 94)
    data = {}
    for name, pts in curves.items():
        pts = sorted(pts, key=lambda p: p.x)
        # 去重（同一 x 多个 y）
        byx = {}
        for p in pts:
            byx.setdefault(round(p.x, 2), []).append(p.y)
        xs_sorted = sorted(byx)
        # 局部极值
        extremes = []
        for i, x in enumerate(xs_sorted):
            ys_here = byx[x]
            if i == 0 or i == len(xs_sorted) - 1:
                continue
            yprev = min(byx[xs_sorted[i - 1]])
            ynext = min(byx[xs_sorted[i + 1]])
            y = min(ys_here)
            if (y <= yprev and y <= ynext) or (y >= yprev and y >= ynext):
                extremes.append((x, y))
        print("\n  【%s】候选极值点 %d 个" % (name, len(extremes)))
        for x, y in extremes[:24]:
            print("     x=%7.2f  y=%7.2f" % (x, y))
        data[name] = extremes

    # ---------- 3) 图例：I 与 II 的位置 ----------
    print("\n" + "-" * 94)
    print("  ★ 图例文字（I / II）位置 —— 用于确认哪条曲线是谁")
    print("-" * 94)
    d = page.get_text('dict')
    for blk in d['blocks']:
        if blk.get('type') != 0:
            continue
        for line in blk['lines']:
            for sp in line['spans']:
                tx = sp['text'].strip()
                if tx in ('I', 'II', 'LI', 'LII') and sp['bbox'][1] < 300:
                    print("     %-4s @(%.0f,%.0f)-(%.0f,%.0f)"
                          % (tx, *sp['bbox']))

    fp = os.path.join(OUT_DIR, 'fig5_curves.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump({k: [[round(p.x, 3), round(p.y, 3)] for p in v]
                   for k, v in curves.items()}, f)
    print("\n-> %s" % fp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
