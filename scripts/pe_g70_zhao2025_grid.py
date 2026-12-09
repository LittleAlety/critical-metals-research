#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g70_zhao2025_grid.py — Zhao 2025 Figure 5 的刻度网格与标记盘点（确定性标定的准备）
=====================================================================================
CALIBER_CARD
  C  Context      : Figure 5 的刻度文字是**路径化文字**（不可用文字 bbox），
                    但**刻度短线**是矢量路径 ⇒ **可确定性地找出刻度位置（等距网格）**。
                    **★ 标定方案**：①由刻度短线得 y 轴的等距网格（对数刻度 ⇒ 等距）；
                    ②需要一个**绝对锚点**（一个已知 logD 值对应的像素 y）——
                    可用「Li 曲线在某个已知值」或「图内标注的方程」或
                    「另一处已知 D 值」锚定；
                    ③若无法绝对锚定 ⇒ 退而给出**相对量**（LI/LII 的 D 比值序列），
                    **而这正是 H01/H02 需要的**。
  A  Assumption   : ①刻度短线 = 短直线段（长度 < 6 pt），位于坐标框边缘外侧；
                    ②标记点（marker）= 小矩形/圆形路径，位于曲线附近；
                    ③**对数 y 轴**：相邻刻度间隔相等。
  L  Limitation   : 若刻度短线也是路径化文字的一部分，则需换锚点方案。
  I  Input        : zhao2025_net_branched.pdf 第 3 页的矢量路径
  B  Bounds       : 只读；输出
  E  Expectation  : y 轴刻度网格 + x 轴刻度网格 + 标记点清单
  R  Reproduce    : python scripts/pe_g70_zhao2025_grid.py
"""
import glob
import json
import os

import pymupdf

OUT_DIR = 'PLAN_E/g67_zhao2025_figs'
AX = dict(x0=323.0, x1=513.0, y0=550.0, y1=688.0)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
    doc = pymupdf.open(pdf)
    page = doc[2]

    shorts = []
    markers = []
    for dr in page.get_drawings():
        r = dr['rect']
        w, h = r.width, r.height
        items = dr['items']
        # 短直线段
        if dr.get('fill') is None and len(items) >= 1:
            if (0 < w <= 6 and h < 0.6) or (0 < h <= 6 and w < 0.6):
                shorts.append((round(r.x0, 2), round(r.y0, 2),
                               round(r.x1, 2), round(r.y1, 2),
                               dr.get('color'), dr.get('width')))
        # 小标记（矩形/圆形填充）
        if dr.get('fill') is not None and 1.0 <= w <= 6.0 and 1.0 <= h <= 6.0:
            markers.append((round(r.x0, 2), round(r.y0, 2), round(w, 2),
                            round(h, 2), dr.get('fill'), dr.get('color')))

    # ---- 坐标框外的短刻度线 ----
    y_ticks = sorted(set(round(s[1], 1) for s in shorts
                         if s[0] >= AX['x0'] - 8 and s[0] <= AX['x0'] + 1
                         and AX['y0'] - 12 <= s[1] <= AX['y1'] + 12))
    x_ticks = sorted(set(round(s[0], 1) for s in shorts
                         if s[1] >= AX['y1'] - 1 and s[1] <= AX['y1'] + 8
                         and AX['x0'] - 12 <= s[0] <= AX['x1'] + 12))

    print("=" * 94)
    print("★ Figure 5 的刻度网格盘点")
    print("=" * 94)
    print("  坐标框：x[%.0f..%.0f]  y[%.0f..%.0f]" % (
        AX['x0'], AX['x1'], AX['y0'], AX['y1']))
    print("\n  短直线段总数：%d" % len(shorts))
    print("\n  ★ y 轴刻度候选（位于左轴外侧）：%d 个" % len(y_ticks))
    for v in y_ticks:
        print("     y = %.2f" % v)
    if len(y_ticks) >= 3:
        diffs = [round(y_ticks[i + 1] - y_ticks[i], 2)
                 for i in range(len(y_ticks) - 1)]
        print("     间隔：%s" % diffs)
    print("\n  ★ x 轴刻度候选（位于下轴外侧）：%d 个" % len(x_ticks))
    for v in x_ticks:
        print("     x = %.2f" % v)
    if len(x_ticks) >= 3:
        diffs = [round(x_ticks[i + 1] - x_ticks[i], 2)
                 for i in range(len(x_ticks) - 1)]
        print("     间隔：%s" % diffs)

    # ---- 标记点（数据点符号）----
    print("\n  ★ 小标记（数据点符号）%d 个：" % len(markers))
    in_box = [m for m in markers
              if AX['x0'] - 5 <= m[0] <= AX['x1'] and AX['y0'] - 5 <= m[1] <= AX['y1']]
    for m in sorted(in_box, key=lambda z: (z[1], z[0]))[:30]:
        print("     @(%.2f,%.2f) w=%.2f h=%.2f fill=%s"
              % (m[0], m[1], m[2], m[3], m[4]))

    fp = os.path.join(OUT_DIR, 'grid.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump({'y_ticks': y_ticks, 'x_ticks': x_ticks,
                   'markers_in_box': in_box}, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % fp)


if __name__ == "__main__":
    raise SystemExit(main())
