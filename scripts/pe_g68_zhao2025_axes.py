#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g68_zhao2025_axes.py — Zhao 2025 Figure 5 的矢量坐标轴定位（矢量图 ⇒ 文字有精确 bbox）
=====================================================================================
CALIBER_CARD
  C  Context      : Zhao 2025 的 Fig. 5「D_Ln 随镧系原子序数的变化」是**矢量绘制**"
                    "（p3 有 718 个 drawing 对象）⇒ **坐标轴刻度是矢量文字，有精确 bbox**"
                    "⇒ **可确定性定位**，比位图方法可靠得多"
                    "（这是本项目在 Ravi 2016 上失败后的正确转向）。
  A  Assumption   : ①用 `page.get_text('dict')` 取每个文字 span 的 bbox；
                    ②用 `page.get_drawings()` 取矢量路径（曲线与坐标轴）的 bbox；
                    ③把刻度标签（x: La..Lu；y: 10^n）映射到坐标轴。
  L  Limitation   : ①若刻度是「路径化文字」（转成曲线），则文字法失效 ⇒ 需改用路径端点；
                    ②曲线与拟合线都是矢量路径，需按颜色/线型区分。
  I  Input        : zhao2025_net_branched.pdf 第 3 页
  B  Bounds       : 只读；输出
  E  Expectation  : Figure 5 的坐标轴 bbox + 刻度映射 + 两条曲线的路径
  R  Reproduce    : python scripts/pe_g68_zhao2025_axes.py
"""
import glob
import json
import os
import re
from collections import defaultdict

import pymupdf

OUT_DIR = 'PLAN_E/g67_zhao2025_figs'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2025_net_branched.pdf')[0]
    doc = pymupdf.open(pdf)
    page = doc[2]
    print("页面 %.0f x %.0f pt" % (page.rect.width, page.rect.height))

    # ---------- 1) 矢量文字 ----------
    spans = []
    d = page.get_text('dict')
    for blk in d['blocks']:
        if blk.get('type') != 0:
            continue
        for line in blk['lines']:
            for sp in line['spans']:
                tx = sp['text'].strip()
                if tx:
                    spans.append((tx, sp['bbox'], sp['size']))
    print("矢量文字 span 数：%d" % len(spans))
    print("\n★ 全部文字 span（按 y 排序）：")
    for tx, bb, sz in sorted(spans, key=lambda s: (round(s[1][1]), s[1][0]))[:80]:
        print("   %-16s @(%.0f,%.0f)-(%.0f,%.0f) size %.1f"
              % (tx[:16], bb[0], bb[1], bb[2], bb[3], sz))

    # ---------- 2) 矢量路径 ----------
    drawings = page.get_drawings()
    print("\n矢量路径数：%d" % len(drawings))
    # 找长横线/长竖线（坐标轴）
    rects = []
    for dr in drawings:
        r = dr['rect']
        w, h = r.width, r.height
        if (w > 120 and h < 4) or (h > 120 and w < 4):
            rects.append((round(r.x0), round(r.y0), round(r.x1), round(r.y1),
                          round(w), round(h), dr.get('color'), dr.get('type')))
    print("长直线（候选坐标轴）%d 条：" % len(rects))
    for r in sorted(rects, key=lambda z: (z[1], z[0]))[:30]:
        print("   %s  w=%d h=%d color=%s" % (r[:6], r[4], r[5], r[6]))

    # ---------- 3) 多段折线（数据曲线）----------
    polys = []
    for dr in drawings:
        pts = [p for p in dr['items'] if p[0] == 'l']
        if len(pts) < 6:
            continue
        xs = [p[1].x for p in pts]
        ys = [p[1].y for p in pts]
        if max(xs) - min(xs) < 80 or max(ys) - min(ys) < 40:
            continue
        polys.append((len(pts), round(min(xs)), round(min(ys)),
                      round(max(xs)), round(max(ys)),
                      dr.get('color'), dr.get('fill'), dr.get('width')))
    print("\n长折线（候选数据曲线）%d 条：" % len(polys))
    for p in sorted(polys, key=lambda z: -z[0])[:16]:
        print("   n=%-4d bbox=(%d,%d)-(%d,%d) color=%s fill=%s w=%s"
              % (p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7]))

    fp = os.path.join(OUT_DIR, 'vector_inventory.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump({
            'spans': [[t, [round(v, 1) for v in b], round(s, 1)]
                      for t, b, s in spans],
            'axes': rects[:60],
            'polylines': polys[:40],
        }, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % fp)


if __name__ == "__main__":
    raise SystemExit(main())
